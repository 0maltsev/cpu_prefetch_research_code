#include "cpu_prefetch/runner/stage18_pilot_contexts.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include <cerrno>
#include <chrono>
#include <cstdlib>
#include <fcntl.h>
#include <fstream>
#include <functional>
#include <gtest/gtest.h>
#include <iterator>
#include <linux/memfd.h>
#include <map>
#include <sys/syscall.h>
#include <unistd.h>
namespace {
namespace e = cpu_prefetch::runner::stage18;
namespace c = cpu_prefetch::calibration;
namespace p = cpu_prefetch::platform;
namespace protocol = cpu_prefetch::protocol;
inline constexpr std::uint64_t kMappingBudget = 64ULL * 1024ULL * 1024ULL;
using V = protocol::json::Value;
auto document() -> const V::Object& {
  static const auto saved = [] {
    const auto* path = std::getenv("CPU_PREFETCH_STAGE18_SOFTWARE_CONTEXT_REQUEST");
    if (!path)
      throw std::runtime_error("SOFTWARE context request required");
    std::ifstream in(path, std::ios::binary | std::ios::ate);
    const auto n = in.tellg();
    if (!in || n <= 0 || n > std::streamoff{64} * 1024 * 1024)
      throw std::runtime_error("bounded SOFTWARE request required");
    in.seekg(0);
    const std::string raw{std::istreambuf_iterator<char>(in), {}};
    auto parsed = protocol::json::parse(raw);
    if (!parsed || !parsed.value().as_object())
      throw std::runtime_error("SOFTWARE object required");
    return *parsed.value().as_object();
  }();
  return saved;
}
auto family() -> std::shared_ptr<const e::ExactPilotFamily> {
  static const auto parsed = [] {
    auto f = e::ExactPilotFamily::parse(*document().at("request").as_object());
    if (!f)
      throw std::runtime_error(f.errors().front().message);
    return f.value();
  }();
  return parsed;
}
struct Calls final {
  std::size_t maps{0U}, unmaps{0U}, fail_map{0U}, fail_unmap{0U};
};
auto calls() -> Calls& {
  static Calls value;
  return value;
}
struct Memory final {
  p::LinuxOwnerMemoryOperations native;
  auto base_page_bytes() noexcept { return native.base_page_bytes(); }
  auto map_private(std::size_t bytes) noexcept {
    if (++calls().maps == calls().fail_map)
      return p::LinuxMappingResult{nullptr, ENOMEM};
    return native.map_private(bytes);
  }
  auto bind_pages(std::span<std::byte>, std::uint32_t) noexcept -> p::LinuxCallResult {
    return {0, 0};
  }
  auto disable_huge_pages(std::span<std::byte> b) noexcept {
    return native.disable_huge_pages(b);
  }
  auto bind_current_thread(std::uint32_t) noexcept -> p::LinuxCallResult {
    return {0, 0};
  }
  auto observe_current_thread(std::uint32_t cpu) noexcept {
    return p::OwnerThreadObservation{{0, 0}, {cpu, 0}, {::gettid(), 0}, {0, 0}, 0, 0,
                                     1,      true};
  }
  auto lock_pages(std::span<std::byte>) noexcept -> p::LinuxCallResult {
    return {0, 0};
  }
  auto protect_read_only(std::span<std::byte> b) noexcept {
    return native.protect_read_only(b);
  }
  auto unlock_pages(std::span<std::byte>) noexcept -> p::LinuxCallResult {
    return {0, 0};
  }
  auto unmap(std::span<std::byte> b) noexcept {
    const auto result = native.unmap(b);
    if (++calls().unmaps == calls().fail_unmap)
      return p::LinuxCallResult{-1, EIO};
    return result;
  }
};
using Bank = e::PilotSharedContexts<Memory>;
struct Memfd final {
  int writer{-1}, reader{-1};
  explicit Memfd(std::uint64_t origin) {
    std::array<std::byte, 16U> bytes{};
    std::size_t i = 0U;
    for (auto word : {origin + 1U, origin + 2U})
      for (unsigned shift = 64U; shift > 0U; shift -= 8U)
        bytes[i++] = static_cast<std::byte>((word >> (shift - 8U)) & 255U);
    writer = static_cast<int>(::syscall(SYS_memfd_create, "stage18-software-two-events",
                                        MFD_CLOEXEC | MFD_ALLOW_SEALING));
    if (writer < 0 || ::write(writer, bytes.data(), bytes.size()) != 16 ||
        ::fcntl(writer, F_ADD_SEALS,
                F_SEAL_WRITE | F_SEAL_GROW | F_SEAL_SHRINK | F_SEAL_SEAL) != 0)
      throw std::runtime_error("SOFTWARE sealed source failed");
    reader = ::open(("/proc/self/fd/" + std::to_string(writer)).c_str(),
                    O_RDONLY | O_CLOEXEC);
    if (reader < 0)
      throw std::runtime_error("SOFTWARE read-only source failed");
  }
  ~Memfd() {
    static_cast<void>(::close(reader));
    static_cast<void>(::close(writer));
  }
  Memfd(const Memfd&) = delete;
  auto operator=(const Memfd&) -> Memfd& = delete;
};
auto source(std::size_t ordinal,
            const std::shared_ptr<const e::ExactPilotFamily>& f = family(),
            std::optional<e::PilotFamilyProfile> requested_profile = {})
    -> e::OwnedPilotCapture {
  const auto d = f->definition(ordinal).value();
  const auto& b = d->sources();
  Memfd warm(b[0U].origin_ticks), measured(b[1U].origin_ticks);
  e::PilotSourcePairPlan input{
      d->block_ordinal(),
      d->context_ordinal(),
      {{{b[0U].artifact_id, b[0U].canonical_sha256, 2U, b[0U].origin_ticks,
         b[0U].horizon_ticks, warm.reader},
        {b[1U].artifact_id, b[1U].canonical_sha256, 2U, b[1U].origin_ticks,
         b[1U].horizon_ticks, measured.reader}}},
      128U,
      std::numeric_limits<std::uint64_t>::max()};
  input.profile = requested_profile.value_or(d->profile());
  const auto owned = e::prepare_pilot_capture(d, input, {});
  if (!owned)
    throw std::runtime_error(owned.errors().front().message);
  return owned.value();
}
struct Sink final : cpu_prefetch::runner::stage17::ArtifactSink {
  std::size_t writes{0U};
  std::string checkpoint;
  auto publish(cpu_prefetch::runner::stage17::ArtifactPayload a)
      -> protocol::Result<cpu_prefetch::runner::stage17::ArtifactBinding> override {
    ++writes;
    checkpoint.assign(reinterpret_cast<const char*>(a.bytes.data()), a.bytes.size());
    return protocol::Result<cpu_prefetch::runner::stage17::ArtifactBinding>::success(
        {a.role, a.schema_identity, a.media_type, a.file_name, a.bytes.size(),
         cpu_prefetch::workload::sha256(a.bytes).hex()});
  }
};
auto binding(std::size_t ordinal) -> e::PilotPublicationBinding {
  return {*family()->report().at("declaration_sha256").as_string(),
          *document()
               .at("declaration")
               .as_object()
               ->at("captures")
               .as_array()
               ->at(ordinal)
               .as_object()};
}
auto limits() -> e::PilotWorkerLimits {
  const auto now = static_cast<std::uint64_t>(
      std::chrono::duration_cast<std::chrono::nanoseconds>(
          std::chrono::steady_clock::now().time_since_epoch())
          .count());
  constexpr std::uint64_t mib = std::uint64_t{1024U} * 1024U;
  return {{64U * mib, 16U * mib, 4U * mib, 4U * mib, now + 500000000000U},
          65U * mib,
          mib,
          now + 510000000000U};
}
struct Script final {
  std::size_t workers{0U}, envelopes{0U}, raw_calls{0U}, raw_fault_at{0U};
  bool scripted_raw{false};
  std::string mode, raw_fault;
  std::function<void()> during;
  std::map<std::size_t, c::PilotSharedData*> identities;
};
auto active() -> Script*& {
  static Script* value = nullptr;
  return value;
}
class ContextTest : public ::testing::Test {
protected:
  Script script;
  std::shared_ptr<Bank> bank;
  Sink sink;
  void SetUp() override {
    calls() = {};
    active() = &script;
    auto result = Bank::create(family(), kMappingBudget);
    ASSERT_TRUE(result);
    bank = result.value();
  }
  void TearDown() override {
    bank.reset();
    active() = nullptr;
  }
  auto run(std::size_t i) -> Bank::WorkerResult {
    auto owned = source(i);
    return bank->run_worker(i, owned, sink, binding(i), limits());
  }
};
} // namespace
extern "C" auto actual_clock_gettime(clockid_t, timespec*) noexcept
    -> int asm("__real_clock_gettime");
extern "C" auto software_clock_gettime(clockid_t, timespec*) noexcept
    -> int asm("__wrap_clock_gettime");
extern "C" auto software_clock_gettime(clockid_t id, timespec* value) noexcept -> int {
  auto* script = active();
  if (id != CLOCK_MONOTONIC_RAW || !script)
    return actual_clock_gettime(id, value);
  ++script->raw_calls;
  if (!script->scripted_raw)
    return actual_clock_gettime(id, value);
  if (script->raw_calls == script->raw_fault_at) {
    if (script->raw_fault == "call") {
      errno = EIO;
      return -1;
    }
    if (script->raw_fault == "invalid") {
      value->tv_sec = 0;
      value->tv_nsec = 1000000000L;
      return 0;
    }
    if (script->raw_fault == "overflow") {
      value->tv_sec = std::numeric_limits<time_t>::max();
      value->tv_nsec = 0;
      return 0;
    }
  }
  auto ns = 1000000000ULL + static_cast<std::uint64_t>(script->raw_calls) * 1000ULL;
  if (script->raw_calls == script->raw_fault_at && script->raw_fault == "regress")
    ns = 1000000000ULL;
  value->tv_sec = static_cast<time_t>(ns / 1000000000ULL);
  value->tv_nsec = static_cast<long>(ns % 1000000000ULL);
  return 0;
}
auto original_worker(cpu_prefetch::runner::stage17::ArtifactSink&,
                     const e::BoundPilotCapture&, const e::PilotPublicationBinding&,
                     e::PilotWorkerLimits)
    -> protocol::Result<e::PilotWorkerResult> asm(
        "__real__ZN12cpu_prefetch6runner7stage1823run_native_pilot_workerERNS0_"
        "7stage1712ArtifactSinkERKNS1_17BoundPilotCaptureERKNS1_"
        "23PilotPublicationBindingENS1_17PilotWorkerLimitsE");
auto software_worker(cpu_prefetch::runner::stage17::ArtifactSink&,
                     const e::BoundPilotCapture&, const e::PilotPublicationBinding&,
                     e::PilotWorkerLimits)
    -> protocol::Result<e::PilotWorkerResult> asm(
        "__wrap__ZN12cpu_prefetch6runner7stage1823run_native_pilot_workerERNS0_"
        "7stage1712ArtifactSinkERKNS1_17BoundPilotCaptureERKNS1_"
        "23PilotPublicationBindingENS1_17PilotWorkerLimitsE");
auto software_worker(cpu_prefetch::runner::stage17::ArtifactSink& sink,
                     const e::BoundPilotCapture& bound,
                     const e::PilotPublicationBinding& b, e::PilotWorkerLimits l)
    -> protocol::Result<e::PilotWorkerResult> {
  if (!active())
    throw std::logic_error("SOFTWARE worker required");
  auto& script = *active();
  ++script.workers;
  const auto plan = bound.plan();
  const auto& d = bound.definition();
  const auto slot = d.block_ordinal() * 6U + d.context_ordinal() / 3U;
  auto [it, inserted] = script.identities.emplace(slot, plan.capture.shared.data);
  EXPECT_EQ(it->second, plan.capture.shared.data);
  static_cast<void>(inserted);
  EXPECT_EQ(plan.capture.scheduled.deadlines[0U].size(), 2U);
  EXPECT_EQ(plan.capture.scheduled.deadlines[1U].size(), 2U);
  if (script.during)
    script.during();
  if (script.mode == "real")
    return original_worker(sink, bound, b, l);
  if (script.mode == "throw")
    throw std::runtime_error("injected worker exception");
  if (script.mode == "error")
    return protocol::Result<e::PilotWorkerResult>::failure(
        {protocol::ErrorCategory::cross_field, "$software", "SOFTWARE-FAIL",
         "constructed worker failure"});
  e::PilotWorkerResult r;
  r.native_complete = script.mode != "incomplete";
  r.checkpoint_deadline_met = true;
  r.checkpoint = cpu_prefetch::runner::stage17::ArtifactBinding{
      "STAGE18_CAPTURE_CHECKPOINT",
      std::string(e::kPilotCheckpointSchema),
      "application/json",
      "constructed-checkpoint.json",
      1U,
      std::string(64U, 'a')};
  return protocol::Result<e::PilotWorkerResult>::success(r);
}
auto software_envelope(const c::NativePilotCapturePlan&, c::NativePilotPublication)
    -> c::NativePilotCaptureResult
    asm("__wrap__ZN12cpu_prefetch11calibration24run_native_pilot_captureERKNS0_"
        "22NativePilotCapturePlanENS0_22NativePilotPublicationE");
auto software_envelope(const c::NativePilotCapturePlan&, c::NativePilotPublication)
    -> c::NativePilotCaptureResult {
  if (!active())
    throw std::logic_error("physical capture forbidden");
  ++active()->envelopes;
  c::NativePilotCaptureResult result;
  result.stop = c::NativeCaptureStop::mapping_failure;
  return result;
}
namespace {
TEST_F(ContextTest, ColdFactoryAndExactMappingBudgetPrecedeAllMappings) {
  EXPECT_EQ(calls().maps, 0U);
  EXPECT_GT(bank->mapping_bytes(), 0U);
  EXPECT_FALSE(Bank::create(family(), bank->mapping_bytes() - 1U));
  EXPECT_FALSE(Bank::create(family(), 0U));
  EXPECT_TRUE(Bank::create(family(), bank->mapping_bytes()));
  EXPECT_EQ(calls().maps, 0U);
  EXPECT_EQ(script.raw_calls, 0U);
}
TEST_F(ContextTest, PreparesEveryRequestedMappingPairAndRetainsRequestedEvidence) {
  ASSERT_TRUE(bank->prepare());
  EXPECT_EQ(calls().maps, family()->shape().contexts * 2U);
  for (const auto& r : bank->records()) {
    EXPECT_TRUE(r.preparation_succeeded);
    EXPECT_FALSE(r.release_attempted);
    for (const auto& m : r.mappings) {
      EXPECT_TRUE(m.mapping);
      EXPECT_TRUE(m.read_only || m.requested.bytes > 0U);
    }
  }
  ASSERT_TRUE(bank->release());
  EXPECT_EQ(calls().unmaps, family()->shape().contexts * 2U);
  for (const auto& r : bank->records()) {
    EXPECT_TRUE(r.release_succeeded);
    for (const auto& m : r.mappings)
      EXPECT_TRUE(m.cleanup_attempted);
  }
}
TEST_F(ContextTest, BorrowedSourcePlanCannotSwitchImmutableFamilyProfile) {
  const auto other = family()->profile() == e::PilotFamilyProfile::full_qhcb8
                         ? e::PilotFamilyProfile::exploratory_demo360
                         : e::PilotFamilyProfile::full_qhcb8;
  EXPECT_THROW(static_cast<void>(source(0U, family(), other)), std::runtime_error);
  EXPECT_EQ(script.workers, 0U);
}
TEST_F(ContextTest,
       EveryDefinitionSharesExactlyThirtyUsesPerContextWithoutExportingViews) {
  ASSERT_TRUE(bank->prepare());
  for (std::size_t i = 0U; i < family()->shape().captures; ++i) {
    ASSERT_TRUE(run(i)) << i;
    ASSERT_FALSE(bank->failed());
    const auto& interval = bank->last_worker_interval();
    ASSERT_TRUE(interval.has_value());
    if (interval) {
      EXPECT_EQ(interval->execution_ordinal, i);
      EXPECT_TRUE(interval->worker_entered);
      EXPECT_TRUE(interval->timing_verified);
      EXPECT_EQ(bank->last_worker_ordinal(), i);
    }
  }
  EXPECT_EQ(script.workers, family()->shape().captures);
  EXPECT_EQ(script.identities.size(), family()->shape().contexts);
  EXPECT_EQ(bank->attempted_workers(), family()->shape().captures);
  for (const auto& r : bank->records())
    EXPECT_EQ(r.worker_calls, 30U);
  EXPECT_TRUE(bank->release());
  EXPECT_EQ(calls().unmaps, family()->shape().contexts * 2U);
  EXPECT_EQ(script.raw_calls,
            2U * family()->shape().captures + 4U * family()->shape().contexts);
  EXPECT_FALSE(bank->raw_clock_failed());
  for (const auto& record : bank->records()) {
    EXPECT_TRUE(record.preparation_timing_verified);
    EXPECT_TRUE(record.release_timing_verified);
    ASSERT_TRUE(record.preparation_begin.has_value());
    ASSERT_TRUE(record.preparation_end.has_value());
    ASSERT_TRUE(record.release_begin.has_value());
    ASSERT_TRUE(record.release_end.has_value());
    if (record.preparation_begin && record.preparation_end && record.release_begin &&
        record.release_end) {
      EXPECT_LE(record.preparation_begin->absolute_nanoseconds,
                record.preparation_end->absolute_nanoseconds);
      EXPECT_LE(record.preparation_end->absolute_nanoseconds,
                record.release_begin->absolute_nanoseconds);
      EXPECT_LE(record.release_begin->absolute_nanoseconds,
                record.release_end->absolute_nanoseconds);
    }
  }
}
TEST_F(ContextTest, ReleaseDuringWorkerCannotInvalidateMappingsAndPoisonsHandoff) {
  ASSERT_TRUE(bank->prepare());
  script.during = [&] {
    EXPECT_FALSE(bank->release());
    EXPECT_EQ(calls().unmaps, 0U);
  };
  EXPECT_FALSE(run(0U));
  EXPECT_TRUE(bank->failed());
  const auto& retained = bank->last_worker_result();
  ASSERT_TRUE(retained.has_value());
  if (retained.has_value()) {
    ASSERT_TRUE(retained.value());
    EXPECT_TRUE(retained.value().value().native_complete);
  }
  EXPECT_EQ(script.workers, 1U);
  EXPECT_TRUE(bank->release());
}
TEST_F(ContextTest, ReentrantWorkerIsRejectedWithoutSecondDispatch) {
  ASSERT_TRUE(bank->prepare());
  script.during = [&] { EXPECT_FALSE(run(0U)); };
  EXPECT_FALSE(run(0U));
  EXPECT_EQ(script.workers, 1U);
  EXPECT_TRUE(bank->release());
}
TEST_F(ContextTest, CallerCanDropLastHandleWhileSynchronousWorkerKeepsMappingsAlive) {
  ASSERT_TRUE(bank->prepare());
  std::weak_ptr<Bank> weak = bank;
  script.during = [&] {
    bank.reset();
    EXPECT_FALSE(weak.expired());
    EXPECT_EQ(calls().unmaps, 0U);
  };
  auto owned = source(0U);
  auto* borrowed = bank.get();
  EXPECT_TRUE(borrowed->run_worker(0U, owned, sink, binding(0U), limits()));
  EXPECT_TRUE(weak.expired());
  EXPECT_EQ(calls().unmaps, family()->shape().contexts * 2U);
}
TEST_F(ContextTest, DuplicatePreparationNeverRemapsOrAllowsDispatch) {
  ASSERT_TRUE(bank->prepare());
  EXPECT_FALSE(bank->prepare());
  EXPECT_EQ(calls().maps, family()->shape().contexts * 2U);
  EXPECT_FALSE(run(0U));
  EXPECT_EQ(script.workers, 0U);
  EXPECT_TRUE(bank->release());
}
TEST_F(ContextTest,
       PartialPreparationFailureRetainsEvidenceAndReleasesEveryCreatedMapping) {
  for (const auto failure : {std::size_t{2U}, family()->shape().contexts * 2U - 1U}) {
    bank.reset();
    calls() = {};
    bank = Bank::create(family(), kMappingBudget).value();
    calls().fail_map = failure;
    EXPECT_FALSE(bank->prepare());
    EXPECT_TRUE(bank->failed());
    EXPECT_FALSE(run(0U));
    EXPECT_EQ(script.workers, 0U);
    EXPECT_TRUE(bank->release());
    EXPECT_EQ(calls().unmaps, failure - 1U);
    EXPECT_TRUE(bank->records()[(failure - 1U) / 2U].preparation_attempted);
  }
}
TEST_F(ContextTest, FailedUnmapObservationDoesNotSkipOtherContextsOrAuthorizeRetry) {
  ASSERT_TRUE(bank->prepare());
  calls().fail_unmap = 1U;
  EXPECT_FALSE(bank->release());
  EXPECT_EQ(calls().unmaps, family()->shape().contexts * 2U);
  EXPECT_FALSE(bank->records()[0U].release_succeeded);
  EXPECT_FALSE(bank->release());
  bank.reset();
  EXPECT_EQ(calls().unmaps, family()->shape().contexts * 2U);
}
TEST_F(ContextTest, ForeignFamilyDefinitionAndWrongOrderRejectBeforeWorker) {
  ASSERT_TRUE(bank->prepare());
  auto other = e::ExactPilotFamily::parse(*document().at("request").as_object());
  ASSERT_TRUE(other);
  auto owned = source(0U, other.value());
  EXPECT_FALSE(bank->run_worker(0U, owned, sink, binding(0U), limits()));
  EXPECT_EQ(script.workers, 0U);
  bank.reset();
  bank = Bank::create(family(), kMappingBudget).value();
  ASSERT_TRUE(bank->prepare());
  EXPECT_FALSE(run(1U));
  EXPECT_EQ(script.workers, 0U);
}
TEST_F(ContextTest, WorkerFailuresAndExceptionsRetainTheirFirstResultAndStop) {
  for (const auto* mode : {"incomplete", "error", "throw"}) {
    bank.reset();
    bank = Bank::create(family(), kMappingBudget).value();
    ASSERT_TRUE(bank->prepare());
    script.mode = mode;
    const auto before = script.workers;
    const auto result = run(0U);
    EXPECT_TRUE(bank->failed());
    EXPECT_TRUE(bank->last_worker_result());
    EXPECT_FALSE(run(1U));
    EXPECT_EQ(script.workers, before + 1U);
    if (std::string_view(mode) == "incomplete") {
      ASSERT_TRUE(result);
      EXPECT_FALSE(result.value().native_complete);
    } else
      EXPECT_FALSE(result);
    EXPECT_TRUE(bank->release());
  }
}
TEST_F(ContextTest,
       RealD428WorkerRetainsFailedNativeCheckpointInsideOwnedArenaLifetime) {
  ASSERT_TRUE(bank->prepare());
  script.mode = "real";
  const auto result = run(0U);
  ASSERT_TRUE(result) << (result ? "" : result.errors().front().message);
  EXPECT_EQ(script.envelopes, 1U);
  EXPECT_FALSE(result.value().native_complete);
  ASSERT_TRUE(result.value().checkpoint);
  EXPECT_TRUE(result.value().checkpoint_deadline_met);
  EXPECT_EQ(sink.writes, 1U);
  EXPECT_NE(sink.checkpoint.find("native_result_after_private_cleanup"),
            std::string::npos);
  EXPECT_TRUE(bank->failed());
  EXPECT_TRUE(bank->release());
}
TEST_F(ContextTest, ReleasedOrUnpreparedOwnerCannotDispatchOrRecreateMappings) {
  EXPECT_FALSE(run(0U));
  EXPECT_EQ(script.workers, 0U);
  bank.reset();
  bank = Bank::create(family(), kMappingBudget).value();
  ASSERT_TRUE(bank->prepare());
  ASSERT_TRUE(bank->release());
  const auto maps = calls().maps;
  EXPECT_FALSE(run(0U));
  EXPECT_FALSE(bank->prepare());
  EXPECT_EQ(calls().maps, maps);
  EXPECT_EQ(script.workers, 0U);
}
} // namespace

namespace {
TEST_F(ContextTest, FailedMalformedOrOverflowingPreparationBeginNeverMaps) {
  for (const auto* fault : {"call", "invalid", "overflow"}) {
    bank.reset();
    calls() = {};
    script = Script{};
    script.scripted_raw = true;
    script.raw_fault = fault;
    script.raw_fault_at = 1U;
    bank = Bank::create(family(), kMappingBudget).value();
    EXPECT_FALSE(bank->prepare());
    EXPECT_EQ(calls().maps, 0U);
    const auto& record = bank->records()[0U];
    ASSERT_TRUE(record.preparation_begin.has_value());
    EXPECT_FALSE(record.preparation_entered);
    EXPECT_FALSE(record.preparation_end.has_value());
    EXPECT_TRUE(bank->raw_clock_failed());
    EXPECT_TRUE(bank->failed());
    EXPECT_TRUE(bank->release());
    const auto count = script.raw_calls;
    EXPECT_FALSE(bank->prepare());
    EXPECT_TRUE(bank->release());
    EXPECT_EQ(script.raw_calls, count);
  }
}
TEST_F(ContextTest, PreparationEndClockFailureRetainsMappingsAndStopsDispatch) {
  script.scripted_raw = true;
  script.raw_fault = "call";
  script.raw_fault_at = 2U;
  EXPECT_FALSE(bank->prepare());
  EXPECT_EQ(calls().maps, 2U);
  const auto& record = bank->records()[0U];
  EXPECT_TRUE(record.preparation_succeeded);
  EXPECT_FALSE(record.preparation_timing_verified);
  EXPECT_FALSE(run(0U));
  EXPECT_EQ(script.workers, 0U);
  EXPECT_TRUE(bank->release());
  EXPECT_EQ(calls().unmaps, 2U);
}
TEST_F(ContextTest, WorkerBeginFailureDoesNotDispatchOrRelabelPreviousResult) {
  script.scripted_raw = true;
  ASSERT_TRUE(bank->prepare());
  ASSERT_TRUE(run(0U));
  script.raw_fault = "call";
  script.raw_fault_at = script.raw_calls + 1U;
  EXPECT_FALSE(run(1U));
  EXPECT_EQ(script.workers, 1U);
  EXPECT_EQ(bank->attempted_workers(), 1U);
  EXPECT_EQ(bank->last_worker_ordinal(), 0U);
  const auto& interval = bank->last_worker_interval();
  ASSERT_TRUE(interval.has_value());
  if (interval) {
    EXPECT_EQ(interval->execution_ordinal, 1U);
    EXPECT_FALSE(interval->worker_entered);
    EXPECT_FALSE(interval->end.has_value());
  }
  const auto& retained = bank->last_worker_result();
  ASSERT_TRUE(retained.has_value());
  if (retained) {
    ASSERT_TRUE(retained.value());
    EXPECT_TRUE(retained.value().value().native_complete);
  }
  EXPECT_TRUE(bank->release());
}
TEST_F(ContextTest, WorkerEndFailureRetainsActualResultWithoutSuccessfulHandoff) {
  script.scripted_raw = true;
  ASSERT_TRUE(bank->prepare());
  script.raw_fault = "call";
  script.raw_fault_at = script.raw_calls + 2U;
  EXPECT_FALSE(run(0U));
  EXPECT_EQ(script.workers, 1U);
  EXPECT_EQ(bank->last_worker_ordinal(), 0U);
  const auto& interval = bank->last_worker_interval();
  ASSERT_TRUE(interval.has_value());
  if (interval) {
    EXPECT_TRUE(interval->worker_entered);
    EXPECT_FALSE(interval->timing_verified);
    ASSERT_TRUE(interval->end.has_value());
    if (interval->end) {
      EXPECT_EQ(interval->end->status,
                cpu_prefetch::timing::ClockReadStatus::call_failed);
    }
  }
  const auto& retained = bank->last_worker_result();
  ASSERT_TRUE(retained.has_value());
  if (retained) {
    ASSERT_TRUE(retained.value());
    EXPECT_TRUE(retained.value().value().native_complete);
  }
  EXPECT_FALSE(run(1U));
  EXPECT_EQ(script.workers, 1U);
  EXPECT_TRUE(bank->release());
}
TEST_F(ContextTest, CleanupClockFailuresStillUnmapEveryContextAndNeverResample) {
  for (const auto offset : {1U, 2U}) {
    bank.reset();
    calls() = {};
    script = Script{};
    script.scripted_raw = true;
    bank = Bank::create(family(), kMappingBudget).value();
    ASSERT_TRUE(bank->prepare());
    script.raw_fault = "call";
    script.raw_fault_at = script.raw_calls + offset;
    EXPECT_FALSE(bank->release());
    EXPECT_EQ(calls().unmaps, family()->shape().contexts * 2U);
    EXPECT_FALSE(bank->records()[0U].release_timing_verified);
    for (const auto& record : bank->records())
      EXPECT_TRUE(record.release_succeeded);
    const auto reads = script.raw_calls;
    EXPECT_FALSE(bank->release());
    bank.reset();
    EXPECT_EQ(script.raw_calls, reads);
  }
}
TEST_F(ContextTest, RegressingSuccessfulSampleStaysVisibleAndCannotAdvance) {
  script.scripted_raw = true;
  script.raw_fault = "regress";
  script.raw_fault_at = 2U;
  EXPECT_FALSE(bank->prepare());
  const auto& record = bank->records()[0U];
  ASSERT_TRUE(record.preparation_begin.has_value());
  ASSERT_TRUE(record.preparation_end.has_value());
  if (record.preparation_begin && record.preparation_end) {
    EXPECT_EQ(record.preparation_end->status,
              cpu_prefetch::timing::ClockReadStatus::ok);
    EXPECT_LT(record.preparation_end->absolute_nanoseconds,
              record.preparation_begin->absolute_nanoseconds);
  }
  EXPECT_FALSE(record.preparation_timing_verified);
  EXPECT_TRUE(record.preparation_succeeded);
  EXPECT_TRUE(bank->raw_clock_failed());
  EXPECT_FALSE(run(0U));
  EXPECT_EQ(script.workers, 0U);
  EXPECT_TRUE(bank->release());
}
} // namespace
