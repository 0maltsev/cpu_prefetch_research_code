// Test-only ELF link wrapping replaces only the native envelope call. The real
// worker, sealed source owner, publication, serialization and software raw runtime
// are exercised. Never link this wrapper into a production executable.
#include "cpu_prefetch/runner/stage18_pilot_worker.hpp"
#include "stage18_publication_test_support.hpp"
namespace fixture = cpu_prefetch::test::stage18_publication;
namespace {
using namespace fixture;
struct Wrapped final {
  const c::NativePilotPublicationView* view{nullptr};
  std::string mode;
  std::size_t calls{0U};
  std::function<void()> before_callback;
  std::optional<std::uint64_t> late_clock{}, clock_override{};
};
auto active() -> Wrapped*& {
  static thread_local Wrapped* current = nullptr;
  return current;
}
class Scope final {
public:
  explicit Scope(Wrapped& value) { active() = &value; }
  ~Scope() { active() = nullptr; }
  Scope(const Scope&) = delete;
  auto operator=(const Scope&) -> Scope& = delete;
};
class WorkerSink final : public runner::stage17::ArtifactSink {
public:
  Sink stored;
  std::size_t calls{0U};
  std::optional<std::size_t> fail_call, throw_call, corrupt_call;
  auto publish(runner::stage17::ArtifactPayload a) -> protocol::Result<r> override {
    const auto call = calls++;
    if (call == fail_call)
      return protocol::Result<r>::failure({protocol::ErrorCategory::cross_field,
                                           "$test", "FAIL",
                                           "one failed write; unknown partial bytes"});
    if (call == throw_call)
      throw std::runtime_error("injected sink exception");
    auto result = stored.publish(std::move(a));
    if (call == 6U && active() && active()->late_clock)
      active()->clock_override = active()->late_clock;
    if (call == corrupt_call && result)
      result.value().sha256.assign(64U, '0');
    return result;
  }
};
auto worker_limits() -> e::PilotWorkerLimits {
  auto p = limits();
  p.deadline_monotonic_ns += 300'000'000'000U;
  constexpr auto mib = std::uint64_t{1024U} * 1024U;
  return {p, p.total_output_bytes + mib, mib,
          p.deadline_monotonic_ns + 30'000'000'000U};
}
auto doc(const WorkerSink& sink) -> O { return *document(sink.stored).as_object(); }
} // namespace

extern "C" auto actual_clock_gettime(clockid_t, timespec*) noexcept
    -> int asm("__real_clock_gettime");
extern "C" auto software_clock_gettime(clockid_t, timespec*) noexcept
    -> int asm("__wrap_clock_gettime");
extern "C" auto software_clock_gettime(clockid_t id, timespec* value) noexcept -> int {
  const auto* context = active();
  if (id == CLOCK_MONOTONIC && context) {
    const auto observed = context->clock_override;
    if (observed.has_value()) {
      const auto ns = *observed;
      value->tv_sec = static_cast<time_t>(ns / 1000000000U);
      value->tv_nsec = static_cast<long>(ns % 1000000000U);
      return 0;
    }
  }
  return actual_clock_gettime(id, value);
}

auto software_native_pilot(const fixture::c::NativePilotCapturePlan&,
                           fixture::c::NativePilotPublication)
    -> fixture::c::NativePilotCaptureResult
    asm("__wrap__ZN12cpu_prefetch11calibration24run_native_pilot_captureERKNS0_"
        "22NativePilotCapturePlanENS0_22NativePilotPublicationE");
auto software_native_pilot(const fixture::c::NativePilotCapturePlan& plan,
                           fixture::c::NativePilotPublication pub)
    -> fixture::c::NativePilotCaptureResult {
  using namespace fixture;
  auto* current = active();
  if (!current || !current->view)
    throw std::logic_error("test forbids unwrapped physical capture");
  ++current->calls;
  const auto& original = *current->view;
  EXPECT_EQ(plan.capture.scheduled.service.run_ids[1U].value(),
            original.producer[1U] ? original.producer[1U]->primary.snapshot().run_id
                                  : plan.capture.scheduled.service.run_ids[1U].value());
  c::NativePilotCaptureResult final = original.result;
  if (current->mode == "early") {
    final.stop = c::NativeCaptureStop::mapping_failure;
    final.core_mapping.cleanup_attempted = true;
    return final;
  }
  if (current->mode == "throw")
    throw std::runtime_error("injected native exception before publication");
  if (current->before_callback)
    current->before_callback();
  final.stop = c::NativeCaptureStop::complete;
  final.publication_attempted = true;
  c::NativePilotPublicationView view{final,
                                     original.layout,
                                     original.observations,
                                     original.shared,
                                     original.producer,
                                     original.consumer,
                                     original.schedules};
  bool ok = pub.publish(pub.context, view);
  if (current->mode == "duplicate")
    ok = pub.publish(pub.context, view);
  if (current->mode == "throw-after")
    throw std::runtime_error("injected native exception after original publication");
  final.publication_succeeded = ok;
  final.stop =
      ok ? c::NativeCaptureStop::complete : c::NativeCaptureStop::publication_failed;
  // Explicit simulated cleanup, distinct from the earlier callback snapshot.
  final.core_mapping.cleanup_attempted = true;
  if (current->mode == "cleanup")
    final.stop = c::NativeCaptureStop::cleanup_failed;
  return final;
}
namespace {
using namespace fixture;
TEST(Stage18Worker, RealWorkerLinksOwnedSourcesPublicationAndFinalCheckpoint) {
  run_case([](Fixture& f, const auto& bound, const auto& view) {
    WorkerSink sink;
    Wrapped wrapped{&view, {}, 0U, {}};
    Scope scope(wrapped);
    const auto result =
        e::run_native_pilot_worker(sink, bound, binding(f), worker_limits());
    ASSERT_TRUE(result);
    const auto& value = result.value();
    EXPECT_EQ(wrapped.calls, 1U);
    EXPECT_TRUE(value.native_complete);
    EXPECT_EQ(value.verified_capture_artifacts.size(), 6U);
    ASSERT_TRUE(value.checkpoint);
    EXPECT_TRUE(value.checkpoint_deadline_met);
    EXPECT_EQ(sink.stored.artifacts.size(), 7U);
    const auto checkpoint = doc(sink);
    EXPECT_EQ(text(checkpoint, "schema_version"), e::kPilotCheckpointSchema);
    EXPECT_EQ(checkpoint.at("prospective_capture"), V(f.row));
    EXPECT_TRUE(checkpoint.at("primary_effective_gate").is_null());
    EXPECT_FALSE(*checkpoint.at("archive_custody_verified").as_bool());
    EXPECT_FALSE(*checkpoint.at("execution_authority").as_bool());
    const auto control = protocol::json::parse(std::string_view(
        reinterpret_cast<const char*>(sink.stored.artifacts[5U].bytes.data()),
        sink.stored.artifacts[5U].bytes.size()));
    ASSERT_TRUE(control);
    const auto& before = *control.value()
                              .as_object()
                              ->at("native_result_before_publication_returns")
                              .as_object();
    EXPECT_FALSE(
        *before.at("core_mapping").as_object()->at("cleanup_attempted").as_bool());
    EXPECT_TRUE(*checkpoint.at("native_result_after_private_cleanup")
                     .as_object()
                     ->at("core_mapping")
                     .as_object()
                     ->at("cleanup_attempted")
                     .as_bool());
    if (const auto* path = std::getenv("CPU_PREFETCH_STAGE18_SOFTWARE_WORKER_DIR")) {
      const std::filesystem::path directory(path);
      ASSERT_TRUE(std::filesystem::create_directory(directory));
      for (const auto& a : sink.stored.artifacts) {
        std::ofstream out(directory / a.file_name, std::ios::binary);
        out.write(reinterpret_cast<const char*>(a.bytes.data()),
                  static_cast<std::streamsize>(a.bytes.size()));
        ASSERT_TRUE(out.good());
      }
    }
  });
}
TEST(Stage18Worker, AllPairedSettingsLongWindowAndEighthBlockReachTheSameWorker) {
  const auto check = [](Fixture& f, const auto& bound, const auto& view) {
    WorkerSink sink;
    Wrapped wrapped{&view, {}, 0U, {}};
    Scope scope(wrapped);
    const auto result =
        e::run_native_pilot_worker(sink, bound, binding(f), worker_limits());
    ASSERT_TRUE(result);
    EXPECT_TRUE(result.value().native_complete);
    EXPECT_EQ(doc(sink).at("prospective_capture"), V(f.row));
  };
  for (std::size_t i = 0U; i < 10U; ++i)
    run_case(check, i);
  run_case(check, 0U, false, true);
  run_case(check, 0U, false, false, true);
}
TEST(Stage18Worker, BindingAndFiniteResourceFailuresNeverEnterNativeOrWrite) {
  run_case([](Fixture& f, const auto& bound, const auto& view) {
    for (unsigned bad = 0U; bad < 7U; ++bad) {
      WorkerSink sink;
      Wrapped wrapped{&view, {}, 0U, {}};
      Scope scope(wrapped);
      auto b = binding(f);
      auto q = worker_limits();
      switch (bad) {
      case 0U:
        b.declaration_sha256.clear();
        break;
      case 1U:
        b.prospective_capture["run_id"] = V(std::string("foreign"));
        break;
      case 2U:
        q.total_output_bytes = q.checkpoint_bytes;
        break;
      case 3U:
        q.checkpoint_bytes = 0U;
        break;
      case 4U:
        q.publication.total_output_bytes = 1U;
        break;
      case 5U:
        q.finalization_deadline_monotonic_ns = 1U;
        break;
      case 6U:
        q.publication.deadline_monotonic_ns =
            limits().deadline_monotonic_ns - 29'000'000'000U;
        break;
      default:
        break;
      }
      EXPECT_FALSE(e::run_native_pilot_worker(sink, bound, b, q));
      EXPECT_EQ(wrapped.calls, 0U);
      EXPECT_TRUE(sink.stored.artifacts.empty());
    }
  });
}
TEST(Stage18Worker, PublicationBindingSnapshotSurvivesNativeCallbackMutation) {
  run_case([](Fixture& f, const auto& bound, const auto& view) {
    auto b = binding(f);
    auto source_owner = bound;
    WorkerSink sink;
    Wrapped wrapped{&view, {}, 0U, [&] {
                      b.declaration_sha256.clear();
                      b.prospective_capture.clear();
                      source_owner = e::BoundPilotCapture{};
                    }};
    Scope scope(wrapped);
    const auto result =
        e::run_native_pilot_worker(sink, source_owner, b, worker_limits());
    ASSERT_TRUE(result);
    EXPECT_TRUE(result.value().native_complete);
    EXPECT_EQ(doc(sink).at("prospective_capture"), V(f.row));
  });
}
TEST(Stage18Worker, CleanupFailureAndDuplicateCallbackCannotClaimNativeCompletion) {
  run_case([](Fixture& f, const auto& bound, const auto& view) {
    for (const auto* mode : {"cleanup", "duplicate"}) {
      WorkerSink sink;
      Wrapped wrapped{&view, mode, 0U, {}};
      Scope scope(wrapped);
      const auto result =
          e::run_native_pilot_worker(sink, bound, binding(f), worker_limits());
      ASSERT_TRUE(result);
      EXPECT_FALSE(result.value().native_complete);
      EXPECT_EQ(result.value().verified_capture_artifacts.size(), 6U);
      EXPECT_TRUE(result.value().checkpoint);
      EXPECT_EQ(sink.stored.artifacts.size(), 7U);
    }
  });
}
TEST(Stage18Worker, EarlyFailureAndExceptionsKeepUnknownFinalFactsDistinct) {
  run_case([](Fixture& f, const auto& bound, const auto& view) {
    for (const auto* mode : {"early", "throw", "throw-after"}) {
      WorkerSink sink;
      Wrapped wrapped{&view, mode, 0U, {}};
      Scope scope(wrapped);
      const auto result =
          e::run_native_pilot_worker(sink, bound, binding(f), worker_limits());
      ASSERT_TRUE(result);
      EXPECT_FALSE(result.value().native_complete);
      EXPECT_TRUE(result.value().checkpoint);
      EXPECT_EQ(result.value().native_final.has_value(), wrapped.mode == "early");
      EXPECT_EQ(result.value().verified_capture_artifacts.size(),
                wrapped.mode == "throw-after" ? 6U : 0U);
      EXPECT_EQ(doc(sink).at("native_result_after_private_cleanup").is_null(),
                wrapped.mode != "early");
    }
  });
}
TEST(Stage18Worker,
     FailedThrowingOrFalseCaptureReceiptsKeepVerifiedPrefixAndUncertainty) {
  run_case([](Fixture& f, const auto& bound, const auto& view) {
    for (unsigned fault = 0U; fault < 3U; ++fault) {
      WorkerSink sink;
      if (fault == 0U)
        sink.fail_call = 2U;
      if (fault == 1U)
        sink.throw_call = 2U;
      if (fault == 2U)
        sink.corrupt_call = 2U;
      Wrapped wrapped{&view, {}, 0U, {}};
      Scope scope(wrapped);
      const auto result =
          e::run_native_pilot_worker(sink, bound, binding(f), worker_limits());
      ASSERT_TRUE(result);
      EXPECT_FALSE(result.value().native_complete);
      EXPECT_EQ(result.value().verified_capture_artifacts.size(), 2U);
      EXPECT_EQ(result.value().publication_write_attempts, 3U);
      EXPECT_TRUE(result.value().unconfirmed_capture_write_may_exist);
      EXPECT_TRUE(result.value().checkpoint);
      EXPECT_TRUE(*doc(sink).at("unconfirmed_capture_write_may_exist").as_bool());
    }
  });
}
TEST(Stage18Worker, FailedOrFalseCheckpointKeepsSixVerifiedOriginalsWithoutRetry) {
  run_case([](Fixture& f, const auto& bound, const auto& view) {
    for (unsigned fault = 0U; fault < 3U; ++fault) {
      WorkerSink sink;
      if (fault == 0U)
        sink.fail_call = 6U;
      if (fault == 1U)
        sink.throw_call = 6U;
      if (fault == 2U)
        sink.corrupt_call = 6U;
      Wrapped wrapped{&view, {}, 0U, {}};
      Scope scope(wrapped);
      const auto result =
          e::run_native_pilot_worker(sink, bound, binding(f), worker_limits());
      ASSERT_TRUE(result);
      EXPECT_TRUE(result.value().native_complete);
      EXPECT_EQ(result.value().verified_capture_artifacts.size(), 6U);
      EXPECT_FALSE(result.value().checkpoint);
      EXPECT_FALSE(result.value().checkpoint_error.empty());
      EXPECT_TRUE(result.value().unconfirmed_checkpoint_write_may_exist);
      EXPECT_EQ(sink.calls, 7U);
    }
  });
}
TEST(Stage18Worker, ControlAndCheckpointSizeFailuresRetainOriginalEvidence) {
  run_case([](Fixture& f, const auto& bound, const auto& view) {
    for (unsigned fault = 0U; fault < 2U; ++fault) {
      WorkerSink sink;
      Wrapped wrapped{&view, {}, 0U, {}};
      Scope scope(wrapped);
      auto q = worker_limits();
      if (fault == 0U)
        q.publication.encoded_control_bytes = 1U;
      else
        q.checkpoint_bytes = 1U;
      const auto result = e::run_native_pilot_worker(sink, bound, binding(f), q);
      ASSERT_TRUE(result);
      EXPECT_EQ(result.value().verified_capture_artifacts.size(),
                fault == 0U ? 5U : 6U);
      EXPECT_EQ(result.value().checkpoint.has_value(), fault == 0U);
      EXPECT_FALSE(result.value().unconfirmed_capture_write_may_exist);
    }
  });
}
TEST(Stage18Worker, LateCheckpointKeepsItsVerifiedReceiptButFailsTheDeadline) {
  run_case([](Fixture& f, const auto& bound, const auto& view) {
    WorkerSink sink;
    auto q = worker_limits();
    Wrapped wrapped{&view, {}, 0U, {}, q.finalization_deadline_monotonic_ns, {}};
    Scope scope(wrapped);
    const auto result = e::run_native_pilot_worker(sink, bound, binding(f), q);
    ASSERT_TRUE(result);
    EXPECT_TRUE(result.value().native_complete);
    EXPECT_TRUE(result.value().checkpoint);
    EXPECT_FALSE(result.value().checkpoint_deadline_met);
    EXPECT_FALSE(result.value().unconfirmed_checkpoint_write_may_exist);
    EXPECT_EQ(sink.calls, 7U);
  });
}
} // namespace
