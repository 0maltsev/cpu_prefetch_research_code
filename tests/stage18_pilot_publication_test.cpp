#include "cpu_prefetch/runner/software_prefetch.hpp"
#include "cpu_prefetch/runner/stage18_pilot_capture.hpp"
#include "cpu_prefetch/runner/stage18_pilot_publication.hpp"
#include "cpu_prefetch/workload/working_set.hpp"
#include "discovery_backend_test_support.hpp"
#include "worker_stack_test_support.hpp"
#include <algorithm>
#include <chrono>
#include <cstdlib>
#include <fcntl.h>
#include <filesystem>
#include <fstream>
#include <functional>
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
using V = protocol::json::Value;
using O = V::Object;
auto json_fixture() -> const O& {
  static const auto value = [] {
    std::ifstream in(std::string(CPU_PREFETCH_SOURCE_DIR) +
                     "/tests/fixtures/stage18-native-publication-v1.json");
    const std::string raw{std::istreambuf_iterator<char>(in),
                          std::istreambuf_iterator<char>()};
    auto result = protocol::json::parse(raw);
    if (!result || !result.value().as_object())
      throw std::runtime_error("software JSON fixture missing");
    return *result.value().as_object();
  }();
  return value;
}
auto text(const O& o, std::string_view k) -> const std::string& {
  return *o.at(std::string(k)).as_string();
}
auto number(const O& o, std::string_view k) -> std::uint64_t {
  return std::get<std::uint64_t>(o.at(std::string(k)).as_number()->value);
}
auto shared_plan(bool late = false) -> c::MappedPilotDataPlan {
  auto p = data_plan(plan(protocol::QueuePackage::r0), 0U);
  p.arena.capacity = 4096U;
  const auto& root = json_fixture();
  const auto& context = *root.at(late ? "late_context" : "context").as_object();
  p.arena.master_seed =
      workload::MasterSeed::from_hex(text(root, late ? "late_seed_hex" : "seed_hex"));
  p.arena.seed_namespace = text(context, "arena_namespace");
  p.node_order.master_seed = p.arena.master_seed;
  p.node_order.seed_namespace = text(context, "node_order_namespace");
  return p;
}
struct Fixture final {
  const O& row;
  bool long_window, late_block;
  Source values = [&] {
    Source result;
    const auto& windows = *row.at("native_phase_windows").as_array();
    for (auto& value : result.warmup)
      value += number(*windows[0U].as_object(), "source_origin_ticks");
    for (auto& value : result.measured)
      value += number(*windows[1U].as_object(), "source_origin_ticks");
    return result;
  }();
  c::MappedPilotData<Memory> data{shared_plan(late_block)};
  Memfd warmup{values.warmup}, measurement{values.measured};
  std::array<platform::HardwarePrefetchMsrValue, 3U> prestate{
      {{0U, 0U}, {1U, 0U}, {8U, 0U}}};
  explicit Fixture(std::size_t index = 0U, bool long_phase = false, bool late = false)
      : row(late ? *json_fixture().at("late_capture").as_object()
            : long_phase
                ? *json_fixture().at("long_capture").as_object()
                : *json_fixture().at("captures").as_array()->at(index).as_object()),
        long_window(long_phase), late_block(late) {
    if (!data.prepare())
      throw std::runtime_error("synthetic shared preparation failed");
  }
  auto input() -> c::NativePilotCapturePlan {
    constexpr std::array<std::string_view, 5U> names{"R0", "R1", "R2", "L0", "L1"};
    const auto found = std::find(names.begin(), names.end(), text(row, "package"));
    auto p = values.input(
        static_cast<protocol::QueuePackage>(std::distance(names.begin(), found)));
    p.service.arena = shared_plan(late_block).arena;
    p.service.session.phases[1U].duration_ticks = number(row, "measurement_ns") * 1000U;
    p.phases[1U].source_horizon_ticks =
        p.phases[1U].source_origin_ticks + p.service.session.phases[1U].duration_ticks;
    p.service.run_ids = {
        protocol::RunId::parse(text(row, "warmup_run_id"), "$test").value(),
        protocol::RunId::parse(text(row, "run_id"), "$test").value()};
    const auto& sources = *json_fixture()
                               .at(late_block    ? "late_sources"
                                   : long_window ? "long_sources"
                                                 : "sources")
                               .as_array();
    const auto& windows = *row.at("native_phase_windows").as_array();
    for (std::size_t i = 0U; i < 2U; ++i) {
      const auto& source = *sources[i].as_object();
      const auto& window = *windows[i].as_object();
      p.phases[i].schedule_id =
          protocol::ScheduleId::parse(text(source, "artifact_id"), "$test").value();
      p.phases[i].namespace_id =
          protocol::NamespaceId::parse(text(source, "namespace_id"), "$test").value();
      p.phases[i].source_origin_ticks = number(window, "source_origin_ticks");
      p.phases[i].source_horizon_ticks = number(window, "source_horizon_ticks");
    }
    if (p.service.linked_order)
      p.service.linked_order = shared_plan(late_block).node_order;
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
        text(row, "requested_hardware_state") == "H0"
            ? protocol::RequestedHardwareState::h0
            : protocol::RequestedHardwareState::h1,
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
    return {definition.block_ordinal(),
            definition.context_ordinal(),
            {{{b[0U].artifact_id, b[0U].canonical_sha256, b[0U].offered_count,
               b[0U].origin_ticks, b[0U].horizon_ticks, warmup.reader},
              {b[1U].artifact_id, b[1U].canonical_sha256, b[1U].offered_count,
               b[1U].origin_ticks, b[1U].horizon_ticks, measurement.reader}}},
            96U,
            std::numeric_limits<std::uint64_t>::max()};
  }
};
struct Clock final {
  std::atomic<std::uint64_t> next{1U};
  auto origin() const noexcept -> timing::ClockOrigin { return {0U}; }
  auto read() noexcept -> timing::ClockReadResult {
    const auto tick = next.fetch_add(1U);
    return {timing::ClockReadStatus::ok, {tick, tick * 1000U}};
  }
};
struct Emitter final {
  std::atomic<std::uint64_t> producer{0U}, consumer{0U}, successor{0U};
  void ring_producer_write(const void*) noexcept { producer.fetch_add(1U); }
  void ring_consumer_read(const void*) noexcept { consumer.fetch_add(1U); }
  void successor_header(const void*) noexcept { successor.fetch_add(1U); }
};
struct Observer final {
  bool fail_measurement{false};
  auto before_phase(c::ServicePhase phase) const noexcept -> bool {
    return !fail_measurement || phase != c::ServicePhase::measurement;
  }
  auto during_phase(c::ServicePhase, c::ServiceWindow,
                    const std::atomic<std::uint32_t>&) const noexcept -> bool {
    return true;
  }
  auto after_phase(c::ServicePhase) const noexcept -> bool { return true; }
};
using r = runner::stage17::ArtifactBinding;
class Sink final : public runner::stage17::ArtifactSink {
public:
  std::vector<runner::stage17::ArtifactPayload> artifacts;
  std::optional<std::size_t> fail_at, corrupt_at;
  std::function<void()> before_publish;
  auto publish(runner::stage17::ArtifactPayload a) -> protocol::Result<r> override {
    if (fail_at == artifacts.size())
      return protocol::Result<r>::failure({protocol::ErrorCategory::cross_field,
                                           "$test", "FAIL", "injected sink failure"});
    if (before_publish)
      before_publish();
    r b{a.role,      a.schema_identity, a.media_type,
        a.file_name, a.bytes.size(),    workload::sha256(a.bytes).hex()};
    if (corrupt_at == artifacts.size())
      b.sha256 = std::string(64U, '0');
    artifacts.push_back(std::move(a));
    return protocol::Result<r>::success(b);
  }
};
auto document(const Sink& sink) -> V {
  const auto& b = sink.artifacts.back().bytes;
  return protocol::json::parse(
             std::string_view(reinterpret_cast<const char*>(b.data()), b.size()))
      .value();
}
auto limits() -> e::PilotPublicationLimits {
  const auto current = std::chrono::duration_cast<std::chrono::nanoseconds>(
                           std::chrono::steady_clock::now().time_since_epoch())
                           .count();
  constexpr auto mib = std::uint64_t{1024U} * 1024U;
  return {64U * mib, 16U * mib, 4U * mib, 4U * mib,
          static_cast<std::uint64_t>(current) + 30000000000U};
}
auto binding(const Fixture& f) -> e::PilotPublicationBinding {
  return {text(json_fixture(), "declaration_sha256"), f.row};
}
template <class Check>
void run_case(Check check, std::size_t index = 0U, bool failed = false,
              bool long_window = false, bool late = false) {
  Fixture f(index, long_window, late);
  auto p = f.input();
  auto definition = e::PilotCaptureDefinition::create(
      p, shared_plan(late), f.bindings(p), number(f.row, "temporal_block_ordinal"),
      long_window ? 1U : 0U);
  ASSERT_TRUE(definition) << (definition ? "" : definition.errors().front().message);
  auto owned = e::prepare_pilot_capture(definition.value(),
                                        f.source_plan(*definition.value()), {});
  ASSERT_TRUE(owned);
  auto bound = owned.value().bind(f.data.view());
  ASSERT_TRUE(bound);
  const auto native = bound.value().plan();
  using Modules = std::array<platform::ThreadTlsModule, 128U>;
  std::array<Modules, 4U> tls{};
  alignas(64) std::array<std::byte, 128U> termination{};
  Clock clock;
  test_support::DiscoveryTestRelax relax;
  using Runtime = c::MappedServiceRuntime<
      Clock, test_support::DiscoveryTestRelax,
      c::PilotRuntimePolicy<protocol::QueuePackage::r0, Emitter>, Memory,
      test::SoftwareStackOperations>;
  // Runtime package is chosen by the typed policy. Metadata-only cases for other
  // packages below use empty retained views; no alternate production backend.
  auto owner = test::software_stack_plan();
  owner.owner_cpu = 0U;
  c::NativePilotCaptureResult result{};
  const auto layout = c::native_pilot_layout(native);
  platform::PrefetchReadbackPreparation hardware{};
  std::array<c::DiscoveryResidencyRegion, 9U> regions{};
  if (native.capture.scheduled.service.package == protocol::QueuePackage::r0) {
    Runtime runtime{
        native.capture,
        {owner, owner},
        {{{tls[0U], tls[1U]}}, {{tls[2U], tls[3U]}}},
        {std::span(termination).first(64U), std::span(termination).last(64U)},
        clock,
        relax};
    Observer observer{failed};
    result.session = runtime.run(observer);
    const auto workers = runtime.worker_regions();
    std::copy(workers.begin(), workers.end(), regions.begin());
    regions[7U] = f.data.view().regions[0U];
    regions[8U] = f.data.view().regions[1U];
    c::NativePilotPublicationView view{
        result, layout, {regions, {}, {}, {}, {}, hardware, {}, {}, {}}, f.data.view()};
    for (std::size_t i = 0U; i < 2U; ++i) {
      view.producer[i] = &runtime.preparation().producer_phase(i == 0U);
      view.consumer[i] = &runtime.preparation().consumer_phase(i == 0U);
      view.schedules[i] = runtime.preparation().schedule(
          i == 0U ? c::ServicePhase::warmup : c::ServicePhase::measurement);
    }
    check(f, bound.value(), view);
    EXPECT_TRUE(runtime.close());
  } else {
    c::NativePilotPublicationView view{
        result, layout, {{}, {}, {}, {}, {}, hardware, {}, {}, {}}, f.data.view()};
    check(f, bound.value(), view);
  }
}
TEST(Stage18Publication, OriginalSnapshotsAndHeadersUseDistinctStage18Bindings) {
  run_case([](auto& f, auto& bound, auto& view) {
    Sink sink;
    const auto result =
        e::publish_pilot_capture(sink, bound, binding(f), view, limits());
    ASSERT_TRUE(result) << (result ? "" : result.errors().front().message);
    ASSERT_EQ(sink.artifacts.size(), 6U);
    for (std::size_t i = 0U; i < 2U; ++i) {
      const auto p = view.producer[i]->primary.snapshot(),
                 q = view.consumer[i]->primary.snapshot();
      EXPECT_EQ(sink.artifacts[2U * i].bytes,
                (std::vector<std::byte>(p.bytes.begin(), p.bytes.end())));
      EXPECT_EQ(sink.artifacts[2U * i + 1U].bytes,
                (std::vector<std::byte>(q.bytes.begin(), q.bytes.end())));
      EXPECT_EQ(sink.artifacts[2U * i].role, "STAGE18_PRIMARY_RAW");
    }
    const auto doc = document(sink);
    const auto& o = *doc.as_object();
    EXPECT_EQ(text(o, "schema_version"), e::kPilotControlSchema);
    EXPECT_EQ(text(o, "method_id"), e::kPilotControlMethod);
    EXPECT_EQ(o.at("prospective_capture"), V(f.row));
    EXPECT_TRUE(
        o.at("prospective_capture").as_object()->at("verified_geometry").is_null());
    EXPECT_FALSE(*o.at("execution_authority").as_bool());
    EXPECT_FALSE(*o.at("phase18_authority").as_bool());
    EXPECT_FALSE(o.contains("schedules"));
    EXPECT_EQ(sink.artifacts[4U].role, "STAGE18_NODE_ORDER");
    EXPECT_EQ(result.value().back().sha256,
              workload::sha256(sink.artifacts.back().bytes).hex());
    if (const auto* path =
            std::getenv("CPU_PREFETCH_STAGE18_SOFTWARE_PUBLICATION_DIR")) {
      const std::filesystem::path dir(path);
      ASSERT_TRUE(std::filesystem::create_directory(dir));
      for (const auto& a : sink.artifacts) {
        std::ofstream out(dir / a.file_name, std::ios::binary);
        out.write(reinterpret_cast<const char*>(a.bytes.data()),
                  static_cast<std::streamsize>(a.bytes.size()));
        ASSERT_TRUE(out.good());
      }
    }
  });
}
TEST(Stage18Publication, AllTenPairedSettingsAndTwoHundredSecondWindowBindCold) {
  for (std::size_t i = 0U; i < 10U; ++i)
    run_case(
        [](auto& f, auto& b, auto& v) {
          Sink sink;
          auto result = e::publish_pilot_capture(sink, b, binding(f), v, limits());
          ASSERT_TRUE(result) << (result ? "" : result.errors().front().message);
          EXPECT_EQ(sink.artifacts.size(), 6U);
        },
        i);
  run_case(
      [](auto& f, auto& b, auto& v) {
        Sink sink;
        auto result = e::publish_pilot_capture(sink, b, binding(f), v, limits());
        ASSERT_TRUE(result);
        EXPECT_EQ(
            number(*document(sink).as_object()->at("prospective_capture").as_object(),
                   "measurement_ns"),
            200000000000U);
      },
      0U, false, true);
}
TEST(Stage18Publication, EighthBlockKeepsItsOwnIdentityBeyondS180OrdinalLimit) {
  run_case(
      [](auto& f, auto& b, auto& v) {
        Sink sink;
        const auto result = e::publish_pilot_capture(sink, b, binding(f), v, limits());
        ASSERT_TRUE(result) << (result ? "" : result.errors().front().message);
        const auto doc = document(sink);
        EXPECT_GE(number(*doc.as_object(), "execution_ordinal"), 1260U);
        EXPECT_EQ(doc.as_object()->at("prospective_capture"), V(f.row));
        EXPECT_EQ(sink.artifacts.size(), 6U);
      },
      0U, false, false, true);
}
TEST(Stage18Publication, BoundedInputSnapshotSurvivesSinkCallbacks) {
  run_case([](auto& f, auto& b, auto& v) {
    Sink sink;
    auto input = binding(f);
    const auto original = input.prospective_capture;
    sink.before_publish = [&] {
      input.prospective_capture.at("run_id") = V(std::string("CHANGED"));
    };
    const auto result = e::publish_pilot_capture(sink, b, input, v, limits());
    ASSERT_TRUE(result);
    EXPECT_EQ(document(sink).as_object()->at("prospective_capture"), V(original));
  });
}
TEST(Stage18Publication, FailedMeasurementRetainsWarmupAndUnknownHardware) {
  run_case(
      [](auto& f, auto& b, auto& v) {
        Sink sink;
        auto result = e::publish_pilot_capture(sink, b, binding(f), v, limits());
        ASSERT_TRUE(result);
        EXPECT_GT(sink.artifacts[0U].bytes.size(), 0U);
        EXPECT_TRUE(sink.artifacts[2U].bytes.empty());
        const auto doc = document(sink);
        EXPECT_FALSE(*doc.as_object()
                          ->at("hardware_preparation")
                          .as_object()
                          ->at("attempted")
                          .as_bool());
      },
      0U, true);
}
TEST(Stage18Publication,
     MismatchedBindingLayoutSourceAndSharedViewsRejectBeforeWrites) {
  run_case([](auto& f, auto& b, auto& v) {
    for (unsigned kind = 0U; kind < 5U; ++kind) {
      Sink sink;
      auto input = binding(f);
      c::NativePilotCaptureLayout wrong = v.layout;
      if (kind == 2U)
        wrong.workers.phases[1U].producer_raw += 64U;
      c::NativePilotPublicationView view{v.result,   wrong,      v.observations,
                                         v.shared,   v.producer, v.consumer,
                                         v.schedules};
      if (kind == 0U)
        input.declaration_sha256 = "WRONG";
      if (kind == 1U)
        input.prospective_capture.at("run_id") = V(std::string("WRONG"));
      if (kind == 3U)
        view.shared.data = nullptr;
      if (kind == 4U)
        view.schedules[1U]->origin_ticks += 1U;
      EXPECT_FALSE(e::publish_pilot_capture(sink, b, input, view, limits()));
      EXPECT_TRUE(sink.artifacts.empty());
    }
  });
}
TEST(Stage18Publication, ExplicitWorkOutputAndClockLimitsRejectBeforeWrites) {
  run_case([](auto& f, auto& b, auto& v) {
    for (unsigned kind = 0U; kind < 4U; ++kind) {
      Sink sink;
      auto q = limits();
      if (kind == 0U)
        q.input_items = 1U;
      if (kind == 1U)
        q.input_text_bytes = 1U;
      if (kind == 2U)
        q.total_output_bytes = 1U;
      if (kind == 3U)
        q.deadline_monotonic_ns = 0U;
      EXPECT_FALSE(e::publish_pilot_capture(sink, b, binding(f), v, q));
      EXPECT_TRUE(sink.artifacts.empty());
    }
  });
}
TEST(Stage18Publication, SinkFailureFalseBindingAndControlQuotaKeepPartialOriginals) {
  run_case([](auto& f, auto& b, auto& v) {
    for (unsigned kind = 0U; kind < 3U; ++kind) {
      Sink sink;
      auto q = limits();
      if (kind == 0U)
        sink.fail_at = 2U;
      if (kind == 1U)
        sink.corrupt_at = 0U;
      if (kind == 2U)
        q.encoded_control_bytes = 1U;
      EXPECT_FALSE(e::publish_pilot_capture(sink, b, binding(f), v, q));
      EXPECT_EQ(sink.artifacts.size(), kind == 0U ? 2U : kind == 1U ? 1U : 5U);
    }
  });
}
} // namespace
