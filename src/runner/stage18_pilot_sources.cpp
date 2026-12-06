#include "cpu_prefetch/runner/stage18_pilot_sources.hpp"
#include "cpu_prefetch/runner/stage17_schedule_source.hpp"
#include <algorithm>
#include <chrono>
#include <fcntl.h>
#include <limits>
#include <stdexcept>
#include <sys/stat.h>

namespace cpu_prefetch::runner::stage18 {
namespace {
void need(bool ok, const char* message) {
  if (!ok)
    throw std::invalid_argument(message);
}
void before(std::uint64_t deadline) {
  const auto now = std::chrono::duration_cast<std::chrono::nanoseconds>(
                       std::chrono::steady_clock::now().time_since_epoch())
                       .count();
  need(now >= 0 && static_cast<std::uint64_t>(now) < deadline,
       "Stage18 source deadline expired");
}
auto identity(int fd) -> struct stat {
  struct stat info{};
  constexpr int seals = F_SEAL_WRITE | F_SEAL_GROW | F_SEAL_SHRINK | F_SEAL_SEAL;
  need(fd > 2 && ::fstat(fd, &info) == 0 && S_ISREG(info.st_mode) && info.st_size >= 0,
       "Stage18 source descriptor is not regular");
  const auto flags = ::fcntl(fd, F_GETFL), observed = ::fcntl(fd, F_GET_SEALS);
  need(flags >= 0 && (flags & O_ACCMODE) == O_RDONLY && observed >= 0 &&
           (observed & seals) == seals,
       "Stage18 source must be read-only and fully sealed");
  return info;
} auto same(const struct stat& a, const struct stat& b) -> bool {
  return a.st_dev == b.st_dev && a.st_ino == b.st_ino;
}
constexpr std::array<std::uint64_t, 18U> seconds{6U, 200U, 6U,   8U,  7U,   200U,
                                                 8U, 5U,   7U,   8U,  171U, 33U,
                                                 6U, 7U,   133U, 11U, 200U, 83U};
} // namespace
auto load_pilot_source_pair(const PilotSourcePairPlan& plan,
                            std::span<const int> reserved)
    -> protocol::Result<std::shared_ptr<const LoadedPilotSourcePair>> {
  using Result = protocol::Result<std::shared_ptr<const LoadedPilotSourcePair>>;
  try {
    before(plan.deadline_monotonic_ns);
    const bool demo = plan.profile == PilotFamilyProfile::exploratory_demo360;
    need(demo || plan.profile == PilotFamilyProfile::full_qhcb8,
         "Stage18 source profile invalid");
    need(plan.block_ordinal < (demo ? 2U : 8U) && plan.context_ordinal < seconds.size(),
         "Stage18 source context is outside its closed profile");
    std::array<struct stat, 2U> originals{};
    std::uint64_t retained = 0U;
    // Validate BOTH descriptors and all aggregate budgets before any vector.
    for (std::size_t i = 0U; i < 2U; ++i) {
      const auto& p = plan.phases[i];
      const auto duration = (i == 0U ? 5U
                             : demo  ? 1U
                                     : seconds[plan.context_ordinal]) *
                            1000000000000U;
      need(!p.artifact_id.empty() && p.artifact_id.size() <= 256U &&
               p.canonical_sha256.size() == 64U &&
               std::all_of(p.canonical_sha256.begin(), p.canonical_sha256.end(),
                           [](char c) {
                             return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f');
                           }) &&
               p.horizon_ticks > p.origin_ticks &&
               p.horizon_ticks - p.origin_ticks == duration,
           "Stage18 source identity/hash/window differs");
      need(retained <= plan.maximum_vector_bytes &&
               p.offered_count <= (plan.maximum_vector_bytes - retained) / 16U &&
               p.offered_count <=
                   static_cast<std::uint64_t>(std::numeric_limits<std::size_t>::max()) /
                       8U &&
               p.offered_count <=
                   static_cast<std::uint64_t>(std::numeric_limits<off_t>::max()) / 8U,
           "Stage18 source vector/transient budget exceeded");
      retained += p.offered_count * 8U;
      originals[i] = identity(p.descriptor);
      need(static_cast<std::uint64_t>(originals[i].st_size) == p.offered_count * 8U,
           "Stage18 original extent differs");
      for (int fd : reserved) {
        struct stat other{};
        need(fd >= 0 && ::fstat(fd, &other) == 0,
             "Stage18 reserved descriptor invalid");
        need(fd != p.descriptor && !same(originals[i], other),
             "Stage18 source aliases reserved descriptor");
      }
    }
    need(plan.phases[0U].artifact_id != plan.phases[1U].artifact_id &&
             !same(originals[0U], originals[1U]),
         "Stage18 phase originals alias");
    auto pair = std::make_shared<LoadedPilotSourcePair>();
    retained = 0U;
    for (std::size_t i = 0U; i < 2U; ++i) {
      const auto& p = plan.phases[i];
      auto loaded = stage17::load_sealed_schedule_source(
          p.descriptor,
          {p.artifact_id, p.canonical_sha256, p.offered_count, p.origin_ticks,
           p.horizon_ticks, plan.maximum_vector_bytes - retained,
           plan.deadline_monotonic_ns});
      if (!loaded)
        return Result::failure(loaded.errors());
      pair->deadlines[i] = std::move(loaded.value());
      retained += p.offered_count * 8U;
    }
    for (std::size_t i = 0U; i < 2U; ++i)
      need(same(originals[i], identity(plan.phases[i].descriptor)),
           "Stage18 source identity changed");
    before(plan.deadline_monotonic_ns);
    return Result::success(
        std::shared_ptr<const LoadedPilotSourcePair>(std::move(pair)));
  } catch (const std::exception& e) {
    return Result::failure({protocol::ErrorCategory::cross_field, "$stage18/sources",
                            "S18-OWNED-SOURCES", e.what()});
  }
}
} // namespace cpu_prefetch::runner::stage18
