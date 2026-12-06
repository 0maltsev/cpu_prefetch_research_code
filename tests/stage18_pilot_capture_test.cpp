#include "cpu_prefetch/runner/software_prefetch.hpp"
#include "cpu_prefetch/runner/stage18_pilot_capture.hpp"
#include "cpu_prefetch/workload/working_set.hpp"
#include "discovery_backend_test_support.hpp"
#include "worker_stack_test_support.hpp"
#include <fcntl.h>
#include <gtest/gtest.h>
#include <limits>
#include <linux/memfd.h>
#include <optional>
#include <sys/syscall.h>
#include <unistd.h>
namespace {
using namespace cpu_prefetch;
namespace c = calibration;
namespace e = runner::stage18;
struct Memory final {
  platform::LinuxOwnerMemoryOperations native;
  auto base_page_bytes() noexcept { return native.base_page_bytes(); }
  auto map_private(std::size_t size) noexcept { return native.map_private(size); }
  auto bind_pages(std::span<std::byte>, std::uint32_t) noexcept
      -> platform::LinuxCallResult {
    return {0, 0};
  }
  auto disable_huge_pages(std::span<std::byte> bytes) noexcept {
    return native.disable_huge_pages(bytes);
  }
  auto bind_current_thread(std::uint32_t) noexcept -> platform::LinuxCallResult {
    return {0, 0};
  }
  auto observe_current_thread(std::uint32_t cpu) noexcept {
    return platform::OwnerThreadObservation{
        {0, 0}, {cpu, 0}, {::gettid(), 0}, {0, 0}, 0, 0, 1, true};
  }
  auto lock_pages(std::span<std::byte> bytes) noexcept {
    static_cast<void>(bytes);
    return platform::LinuxCallResult{0, 0};
  }
  auto protect_read_only(std::span<std::byte> bytes) noexcept {
    return native.protect_read_only(bytes);
  }
  auto unlock_pages(std::span<std::byte> bytes) noexcept {
    static_cast<void>(bytes);
    return platform::LinuxCallResult{0, 0};
  }
  auto unmap(std::span<std::byte> bytes) noexcept { return native.unmap(bytes); }
};
auto plan(protocol::QueuePackage package) -> c::MappedFormalServicePlan {
  c::MappedFormalServicePlan result{
      package,
      {{{{1'000'000U, 2048U, 4096U, 20'000'000U},
         {1'000'000U, 2048U, 4096U, 20'000'000U}}},
       5'000'000U},
      {512U, 64U, test::software_stack_plan().verified_base_page_bytes,
       workload::MasterSeed::from_hex(std::string(64U, '0')), "service-mapped-test"},
      {test_support::discovery_test_run_id("service-warmup"),
       test_support::discovery_test_run_id("service-measured")},
      {17U},
      {{{2048U, 2048U}, {2048U, 2048U}}},
      std::nullopt,
      std::nullopt};
  if (package == protocol::QueuePackage::l0 || package == protocol::QueuePackage::l1) {
    result.linked_order =
        c::FormalLinkedOrderPlan{workload::MasterSeed::from_hex(std::string(64U, '1')),
                                 "service-node-test", result.arena.base_page_bytes};
  } else if (package == protocol::QueuePackage::r1) {
    result.ring_distance = c::FormalRingDistancePlan{1U, ""};
  } else if (package == protocol::QueuePackage::r2) {
    result.ring_distance = c::FormalRingDistancePlan{2U, "software-only-prior-d2"};
  }
  return result;
}

struct Source final {
  std::array<std::uint64_t, 4U> warmup{1000U, 2000U, 2000U, 3000U};
  std::array<std::uint64_t, 4U> measured{101000U, 102000U, 102000U, 103000U};
  auto input(protocol::QueuePackage package) const -> c::MappedFormalScheduledPlan {
    auto service = plan(package);
    service.session.phases[0U].duration_ticks = 5'000'000'000'000U;
    return {std::move(service),
            {{{1000U, 5'000'000'001'000U, warmup.size(),
               protocol::ScheduleId::parse("warmup-schedule", "$test").value(),
               protocol::NamespaceId::parse("warmup-source", "$test").value()},
              {100000U, 1100000U, measured.size(),
               protocol::ScheduleId::parse("measured-schedule", "$test").value(),
               protocol::NamespaceId::parse("measured-source", "$test").value()}}},
            {warmup, measured}};
  }
};
auto data_plan(const c::MappedFormalServicePlan& service, std::uint32_t cpu)
    -> c::MappedPilotDataPlan {
  return {{protocol::Placement::near, protocol::WorkingSetClass::l2_resident},
          service.arena,
          {workload::MasterSeed::from_hex(std::string(64U, '1')), "service-node-test",
           service.arena.base_page_bytes},
          cpu,
          0U};
}
class Memfd final {
public:
  std::vector<std::byte> bytes;
  int writer{-1}, reader{-1};
  explicit Memfd(std::span<const std::uint64_t> words, bool seal = true) {
    for (const auto word : words)
      for (unsigned shift = 64U; shift != 0U; shift -= 8U)
        bytes.push_back(static_cast<std::byte>((word >> (shift - 8U)) & 255U));
    writer = static_cast<int>(::syscall(SYS_memfd_create, "s180-source-test",
                                        MFD_CLOEXEC | MFD_ALLOW_SEALING));
    if (writer < 0 || ::write(writer, bytes.data(), bytes.size()) !=
                          static_cast<ssize_t>(bytes.size()))
      throw std::runtime_error("test memfd write failed");
    if (seal && ::fcntl(writer, F_ADD_SEALS,
                        F_SEAL_WRITE | F_SEAL_GROW | F_SEAL_SHRINK | F_SEAL_SEAL) != 0)
      throw std::runtime_error("test memfd seal failed");
    reader = ::open(("/proc/self/fd/" + std::to_string(writer)).c_str(),
                    O_RDONLY | O_CLOEXEC);
    if (reader < 0)
      throw std::runtime_error("test memfd read-only reopen failed");
  }
  ~Memfd() {
    static_cast<void>(::close(reader));
    static_cast<void>(::close(writer));
  }
  Memfd(const Memfd&) = delete;
  auto operator=(const Memfd&) -> Memfd& = delete;
};
auto shared_plan() -> c::MappedPilotDataPlan {
  auto p = data_plan(plan(protocol::QueuePackage::r0), 0U);
  p.arena.capacity = 4096U;
  return p;
}
struct Fixture final {
  Source values;
  c::MappedPilotData<Memory> data{shared_plan()};
  Memfd warmup{values.warmup}, measurement{values.measured};
  std::array<platform::HardwarePrefetchMsrValue, 3U> prestate{
      {{0U, 0U}, {1U, 0U}, {8U, 0U}}};
  Fixture() {
    if (!data.prepare())
      throw std::runtime_error("synthetic shared preparation failed");
  }
  auto input(protocol::QueuePackage pkg = protocol::QueuePackage::r0)
      -> c::NativePilotCapturePlan {
    auto p = values.input(pkg);
    p.service.arena = shared_plan().arena;
    p.service.session.phases[1U].duration_ticks = 6000000000000U;
    p.phases[1U].source_horizon_ticks =
        p.phases[1U].source_origin_ticks + 6000000000000U;
    p.deadlines = {};
    for (std::size_t i = 0U; i < 2U; ++i) {
      p.service.session.phases[i].producer_attempt_limit = 4U;
      p.service.capacity[i] = {4U, 4U};
    }
    const auto page = p.service.arena.base_page_bytes;
    const auto stack = std::size_t{2U} * 1024U * 1024U;
    c::NativePilotCaptureControlPlan control{
        {{stack, page, 0U, 0U}, {stack, page, 1U, 0U}},
        {stack, page, 2U, 0U},
        32U,
        4096U,
        16384U,
        128U,
        {},
        {},
        {10U, 10U},
        1000000U,
        0U,
        {},
        {platform::kIntelFamily6, platform::kIntelModel3E},
        protocol::RequestedHardwareState::h0,
        prestate,
        {}};
    control.during_page_count.fill(1U);
    return {{std::move(p), {}},
            std::move(control),
            std::string(runner::kSoftwarePrefetchMappingIdT0Only)};
  }
  auto bindings(const c::NativePilotCapturePlan& p)
      -> std::array<e::PilotCaptureSource, 2U> {
    return {{{std::string(p.capture.scheduled.phases[0U].schedule_id.value()),
              workload::sha256(warmup.bytes).hex(), 4U,
              p.capture.scheduled.phases[0U].source_origin_ticks,
              p.capture.scheduled.phases[0U].source_horizon_ticks},
             {std::string(p.capture.scheduled.phases[1U].schedule_id.value()),
              workload::sha256(measurement.bytes).hex(), 4U,
              p.capture.scheduled.phases[1U].source_origin_ticks,
              p.capture.scheduled.phases[1U].source_horizon_ticks}}};
  }
  auto source_plan(const e::PilotCaptureDefinition& definition)
      -> e::PilotSourcePairPlan {
    const auto& b = definition.sources();
    return {0U,
            0U,
            {{{b[0U].artifact_id, b[0U].canonical_sha256, b[0U].offered_count,
               b[0U].origin_ticks, b[0U].horizon_ticks, warmup.reader},
              {b[1U].artifact_id, b[1U].canonical_sha256, b[1U].offered_count,
               b[1U].origin_ticks, b[1U].horizon_ticks, measurement.reader}}},
            96U,
            std::numeric_limits<std::uint64_t>::max()};
  }
};
TEST(Stage18Capture,
     AllFivePackagesBindOwnedOriginalsToSyntheticSharedDataWithoutExecution) {
  Fixture f;
  for (auto pkg : {protocol::QueuePackage::r0, protocol::QueuePackage::r1,
                   protocol::QueuePackage::r2, protocol::QueuePackage::l0,
                   protocol::QueuePackage::l1}) {
    auto p = f.input(pkg);
    auto definition =
        e::PilotCaptureDefinition::create(p, shared_plan(), f.bindings(p), 0U, 0U);
    ASSERT_TRUE(definition) << (definition ? "" : definition.errors().front().message);
    const auto prepared = e::prepare_pilot_capture(
        definition.value(), f.source_plan(*definition.value()), {});
    ASSERT_TRUE(prepared);
    const auto bound = prepared.value().bind(f.data.view());
    ASSERT_TRUE(bound) << (bound ? "" : bound.errors().front().message);
    const auto plan = bound.value().plan();
    EXPECT_EQ(plan.capture.scheduled.deadlines[0U].size(), 4U);
    EXPECT_EQ(plan.capture.scheduled.deadlines[1U][2U], f.values.measured[2U]);
    EXPECT_EQ(c::native_pilot_layout(plan).region_bytes,
              definition.value()->expected_layout().region_bytes);
  }
}
TEST(Stage18Capture,
     PrestatePathsAndVectorsSurviveOriginalStorageDescriptorsAndHandles) {
  Fixture f;
  std::optional<e::BoundPilotCapture> retained;
  {
    auto p = f.input();
    std::string path = "/software/d415/environment";
    p.controls.environment_sources.push_back(
        {path, 4096U, 512U, 8U, {true, true, true, true, true, true}});
    auto definition =
        e::PilotCaptureDefinition::create(p, shared_plan(), f.bindings(p), 0U, 0U);
    ASSERT_TRUE(definition);
    path = "/overwritten";
    f.prestate[0U].value = 65535U;
    auto prepared = e::prepare_pilot_capture(definition.value(),
                                             f.source_plan(*definition.value()), {});
    ASSERT_TRUE(prepared);
    auto bound = prepared.value().bind(f.data.view());
    ASSERT_TRUE(bound);
    retained = bound.value();
  }
  ASSERT_EQ(::close(f.warmup.reader), 0);
  f.warmup.reader = -1;
  ASSERT_EQ(::close(f.measurement.reader), 0);
  f.measurement.reader = -1;
  const auto p = retained->plan();
  EXPECT_EQ(p.controls.hardware_prestate[0U].value, 0U);
  EXPECT_EQ(p.controls.environment_sources[0U].path, "/software/d415/environment");
  EXPECT_EQ(p.capture.scheduled.deadlines[0U][1U], 2000U);
  auto copied = *retained;
  auto moved = std::move(copied);
  EXPECT_EQ(moved.plan().capture.scheduled.deadlines[1U][0U], 101000U);
}
TEST(Stage18Capture, CompleteContextIdentityIsRequiredEvenForRingPackages) {
  Fixture f;
  auto p = f.input();
  auto definition =
      e::PilotCaptureDefinition::create(p, shared_plan(), f.bindings(p), 0U, 0U);
  ASSERT_TRUE(definition);
  auto prepared = e::prepare_pilot_capture(definition.value(),
                                           f.source_plan(*definition.value()), {});
  ASSERT_TRUE(prepared);
  EXPECT_FALSE(prepared.value().bind({}));
  for (unsigned mutation = 0U; mutation < 8U; ++mutation) {
    auto data = shared_plan();
    switch (mutation) {
    case 0U:
      data.key.working_set = protocol::WorkingSetClass::beyond_llc;
      break;
    case 1U:
      data.node_order.seed_namespace = "different";
      break;
    case 2U:
      data.node_order.master_seed =
          workload::MasterSeed::from_hex(std::string(64U, '2'));
      break;
    case 3U:
      data.producer_cpu = 9U;
      break;
    case 4U:
      data.shared_node = 1U;
      break;
    case 5U:
      data.arena.seed_namespace = "different";
      break;
    case 6U:
      data.node_order.arena_alignment_bytes *= 2U;
      break;
    default:
      data.arena.capacity *= 2U;
      break;
    }
    auto view = f.data.view();
    view.plan = &data;
    EXPECT_FALSE(prepared.value().bind(view));
  }
}
TEST(Stage18Capture, SourceSubstitutionAndReservedAliasesRefuseBeforePreparation) {
  Fixture f;
  auto p = f.input();
  auto definition =
      e::PilotCaptureDefinition::create(p, shared_plan(), f.bindings(p), 0U, 0U);
  ASSERT_TRUE(definition);
  auto sources = f.source_plan(*definition.value());
  sources.phases[0U].canonical_sha256 = std::string(64U, '0');
  EXPECT_FALSE(e::prepare_pilot_capture(definition.value(), sources, {}));
  sources = f.source_plan(*definition.value());
  sources.context_ordinal = 1U;
  EXPECT_FALSE(e::prepare_pilot_capture(definition.value(), sources, {}));
  sources = f.source_plan(*definition.value());
  const std::array reserved{f.warmup.reader};
  EXPECT_FALSE(e::prepare_pilot_capture(definition.value(), sources, reserved));
}
TEST(Stage18Capture,
     DefinitionsRejectInlineSourcesLiveViewsWrongCountsAndEmptyMeasurement) {
  Fixture f;
  auto p = f.input();
  p.capture.shared = f.data.view();
  EXPECT_FALSE(
      e::PilotCaptureDefinition::create(p, shared_plan(), f.bindings(p), 0U, 0U));
  p = f.input();
  p.capture.scheduled.deadlines[0U] = f.values.warmup;
  EXPECT_FALSE(
      e::PilotCaptureDefinition::create(p, shared_plan(), f.bindings(p), 0U, 0U));
  p = f.input();
  auto sources = f.bindings(p);
  sources[0U].offered_count = 3U;
  EXPECT_FALSE(e::PilotCaptureDefinition::create(p, shared_plan(), sources, 0U, 0U));
  p = f.input();
  p.capture.scheduled.phases[1U].offered_count = 0U;
  sources = f.bindings(p);
  sources[1U].offered_count = 0U;
  EXPECT_FALSE(e::PilotCaptureDefinition::create(p, shared_plan(), sources, 0U, 0U));
  p = f.input();
  p.controls.workers.consumer_stack.requested_node = 1U;
  EXPECT_FALSE(
      e::PilotCaptureDefinition::create(p, shared_plan(), f.bindings(p), 0U, 0U));
}
} // namespace
