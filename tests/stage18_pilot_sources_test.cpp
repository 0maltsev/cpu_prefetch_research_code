#include "cpu_prefetch/runner/stage18_pilot_sources.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include <fcntl.h>
#include <gtest/gtest.h>
#include <limits>
#include <linux/memfd.h>
#include <sys/syscall.h>
#include <unistd.h>
namespace {
namespace s = cpu_prefetch::runner::stage18;
constexpr std::array<unsigned char, 24U> golden{0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0,
                                                0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0};
class Source final {
public:
  explicit Source(std::span<const unsigned char> bytes, bool seal = true) {
    writer_ = static_cast<int>(
        ::syscall(SYS_memfd_create, "schedule-test", MFD_CLOEXEC | MFD_ALLOW_SEALING));
    if (writer_ < 0 || ::write(writer_, bytes.data(), bytes.size()) !=
                           static_cast<ssize_t>(bytes.size()))
      throw std::runtime_error("test memfd preparation failed");
    if (seal && ::fcntl(writer_, F_ADD_SEALS,
                        F_SEAL_WRITE | F_SEAL_GROW | F_SEAL_SHRINK | F_SEAL_SEAL) != 0)
      throw std::runtime_error("test sealing failed");
    reader_ = ::open(("/proc/self/fd/" + std::to_string(writer_)).c_str(),
                     O_RDONLY | O_CLOEXEC);
    if (reader_ < 0)
      throw std::runtime_error("test read-only reopen failed");
  }
  ~Source() {
    static_cast<void>(::close(reader_));
    static_cast<void>(::close(writer_));
  }
  Source(const Source&) = delete;
  auto operator=(const Source&) -> Source& = delete;
  auto reader() const noexcept -> int { return reader_; }
  auto writer() const noexcept -> int { return writer_; }

private:
  int writer_{-1};
  int reader_{-1};
};
auto plan(const Source& w, const Source& m) -> s::PilotSourcePairPlan {
  const auto hash =
      cpu_prefetch::workload::sha256(std::as_bytes(std::span(golden))).hex();
  return {0U,
          0U,
          {{{"warmup", hash, 3U, 0U, 5000000000000U, w.reader()},
            {"measurement", hash, 3U, 0U, 6000000000000U, m.reader()}}},
          72U,
          std::numeric_limits<std::uint64_t>::max()};
}
TEST(Stage18PilotSources,
     AllEighteenWindowsAndEightBlocksLoadGoldenAndPreserveOffsets) {
  Source w(golden), m(golden);
  constexpr std::array<std::uint64_t, 18U> seconds{6U, 200U, 6U,   8U,  7U,   200U,
                                                   8U, 5U,   7U,   8U,  171U, 33U,
                                                   6U, 7U,   133U, 11U, 200U, 83U};
  for (std::size_t block = 0U; block < 8U; ++block)
    for (std::size_t context = 0U; context < 18U; ++context) {
      auto p = plan(w, m);
      p.block_ordinal = block;
      p.context_ordinal = context;
      p.phases[1U].horizon_ticks = seconds[context] * 1000000000000U;
      ASSERT_EQ(::lseek(w.reader(), 7, SEEK_SET), 7);
      ASSERT_EQ(::lseek(m.reader(), 19, SEEK_SET), 19);
      auto result = s::load_pilot_source_pair(p, {});
      ASSERT_TRUE(result);
      for (const auto& values : result.value()->deadlines)
        EXPECT_EQ(values, (std::vector<std::uint64_t>{1U, 1U, 256U}));
      EXPECT_EQ(::lseek(w.reader(), 0, SEEK_CUR), 7);
      EXPECT_EQ(::lseek(m.reader(), 0, SEEK_CUR), 19);
    }
}
TEST(Stage18PilotSources, DemoLoadsOnlyTwoBlocksOfFixedOneSecondMeasurements) {
  Source w(golden), m(golden);
  for (std::size_t block = 0U; block < 2U; ++block)
    for (std::size_t context = 0U; context < 18U; ++context) {
      auto p = plan(w, m);
      p.profile = s::PilotFamilyProfile::exploratory_demo360;
      p.block_ordinal = block;
      p.context_ordinal = context;
      p.phases[1U].horizon_ticks = 1000000000000U;
      ASSERT_EQ(::lseek(w.reader(), 7, SEEK_SET), 7);
      ASSERT_EQ(::lseek(m.reader(), 19, SEEK_SET), 19);
      const auto result = s::load_pilot_source_pair(p, {});
      ASSERT_TRUE(result);
      for (const auto& values : result.value()->deadlines)
        EXPECT_EQ(values, (std::vector<std::uint64_t>{1U, 1U, 256U}));
      EXPECT_EQ(::lseek(w.reader(), 0, SEEK_CUR), 7);
      EXPECT_EQ(::lseek(m.reader(), 0, SEEK_CUR), 19);
    }
}
TEST(Stage18PilotSources, DemoProfileRejectsExtraBlockOldWindowAndUnknownProfile) {
  Source w(golden), m(golden);
  auto p = plan(w, m);
  p.profile = s::PilotFamilyProfile::exploratory_demo360;
  EXPECT_FALSE(s::load_pilot_source_pair(p, {})); // Original six-second horizon.
  p.phases[1U].horizon_ticks = 1000000000000U;
  p.block_ordinal = 2U;
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
  p.block_ordinal = 0U;
  // Deliberate malformed enum input to verify the closed profile boundary.
  // NOLINTNEXTLINE(clang-analyzer-optin.core.EnumCastOutOfRange)
  p.profile = static_cast<s::PilotFamilyProfile>(99U);
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
}
TEST(Stage18PilotSources,
     SharedOwnedResultOutlivesDescriptorsWithoutAnotherVectorCopy) {
  std::shared_ptr<const s::LoadedPilotSourcePair> retained;
  const std::uint64_t* address = nullptr;
  {
    Source w(golden), m(golden);
    auto result = s::load_pilot_source_pair(plan(w, m), {});
    ASSERT_TRUE(result);
    address = result.value()->deadlines[0U].data();
    retained = result.value();
    const auto copy = retained;
    EXPECT_EQ(copy->deadlines[0U].data(), address);
  }
  EXPECT_EQ(retained->deadlines[0U].data(), address);
  EXPECT_EQ(retained->deadlines[1U].back(), 256U);
}
TEST(Stage18PilotSources, BothOriginalEmptyArtifactsRemainEmpty) {
  Source w({}), m({});
  auto p = plan(w, m);
  p.maximum_vector_bytes = 0U;
  for (auto& phase : p.phases) {
    phase.offered_count = 0U;
    phase.canonical_sha256 = cpu_prefetch::workload::sha256({}).hex();
  }
  auto result = s::load_pilot_source_pair(p, {});
  ASSERT_TRUE(result);
  EXPECT_TRUE(result.value()->deadlines[0U].empty());
  EXPECT_TRUE(result.value()->deadlines[1U].empty());
}
TEST(Stage18PilotSources, ChecksSecondDescriptorBeforeReadingFirstSource) {
  Source w(golden), m(golden, false);
  auto p = plan(w, m);
  p.phases[0U].canonical_sha256 = std::string(64U, '0');
  const auto result = s::load_pilot_source_pair(p, {});
  ASSERT_FALSE(result);
  EXPECT_NE(result.errors().front().message.find("fully sealed"), std::string::npos);
}
TEST(Stage18PilotSources, AggregateTransientBudgetRejectsOneByteBelowExactBoundary) {
  Source w(golden), m(golden);
  auto p = plan(w, m);
  p.maximum_vector_bytes = 71U;
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
  p.maximum_vector_bytes = 72U;
  EXPECT_TRUE(s::load_pilot_source_pair(p, {}));
  p.phases[1U].offered_count = std::numeric_limits<std::uint64_t>::max();
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
}
TEST(Stage18PilotSources, ReservedPhysicalAliasesAndPhaseAliasesRefuse) {
  Source w(golden), m(golden);
  auto p = plan(w, m);
  const int alias = ::dup(w.reader());
  ASSERT_GT(alias, 2);
  const std::array reserved{alias};
  EXPECT_FALSE(s::load_pilot_source_pair(p, reserved));
  ASSERT_EQ(::close(alias), 0);
  p.phases[1U].descriptor = w.reader();
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
}
TEST(Stage18PilotSources, WritableSourceAndInvalidContextOrWindowRefuse) {
  Source w(golden), m(golden);
  auto p = plan(w, m);
  p.phases[0U].descriptor = w.writer();
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
  p = plan(w, m);
  p.context_ordinal = 18U;
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
  p = plan(w, m);
  p.block_ordinal = 8U;
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
  p = plan(w, m);
  p.phases[1U].horizon_ticks = 1000000000000U;
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
}
TEST(Stage18PilotSources, HashExtentOriginAndExpiredDeadlineRefuse) {
  Source w(golden), m(golden);
  auto p = plan(w, m);
  p.phases[0U].canonical_sha256 = std::string(64U, '0');
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
  p = plan(w, m);
  p.phases[0U].offered_count = 2U;
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
  p = plan(w, m);
  p.phases[0U].origin_ticks += 2U;
  p.phases[0U].horizon_ticks += 2U;
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
  p = plan(w, m);
  p.deadline_monotonic_ns = 1U;
  EXPECT_FALSE(s::load_pilot_source_pair(p, {}));
}
} // namespace
