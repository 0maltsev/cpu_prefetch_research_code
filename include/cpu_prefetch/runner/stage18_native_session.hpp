#ifndef CPU_PREFETCH_RUNNER_STAGE18_NATIVE_SESSION_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_NATIVE_SESSION_HPP

#include "cpu_prefetch/runner/stage18_pilot_contexts.hpp"
#include "cpu_prefetch/runner/stage18_pilot_recovery.hpp"
#include "cpu_prefetch/runner/stage18_source_channel.hpp"

namespace cpu_prefetch::runner::stage18 {
inline constexpr std::string_view kNativePilotLedgerSchema =
    "cpu-prefetch-stage18-native-session-ledger/1";
inline constexpr std::string_view kNativePilotCaptureRecordSchema =
    "cpu-prefetch-stage18-native-capture-record/1";
inline constexpr std::string_view kEncodedNativePilotLedgerSchema =
    "cpu-prefetch-stage18-native-session-ledger/2";
inline constexpr std::string_view kEncodedNativeDemoLedgerSchema =
    "cpu-prefetch-stage18-demo-native-session-ledger/1";
struct PilotEncodedCustodyBinding final {
  std::string store_scope_sha256, execution_admission_sha256;
};

struct PilotNativePublicationBudget final {
  std::uint64_t total_output_bytes, encoded_control_bytes, input_items,
      input_text_bytes;
};
struct PilotNativeSessionBudgets final {
  std::uint64_t maximum_input_bytes, maximum_input_nodes, maximum_shared_mapping_bytes,
      maximum_vector_bytes;
  std::uint64_t total_output_bytes, attempt_bytes, capture_record_bytes, ledger_bytes,
      worker_output_bytes, checkpoint_bytes, feedback_receipt_bytes;
  std::uint64_t setup_ns, source_loading_ns, worker_ns, checkpoint_ns, feedback_ns,
      finalization_ns;
  PilotNativePublicationBudget publication;
};
struct PilotNativeSessionInput final {
  std::shared_ptr<const ExactPilotFamily> family;
  protocol::json::Value::Object declaration;
  PilotCheckpointScope scope;
  PilotSessionWindow window;
  // Prospective namespace/request only. Strings do not authenticate a host,
  // boot, admission, release, scientific validity or physical qualification.
  std::string family_id, requested_boot_id;
  PilotNativeSessionBudgets budgets;
};
struct PilotNativeSessionChannels final {
  int source_descriptor, checkpoint_descriptor, controller_pid;
  std::vector<int> reserved_descriptors;
};
struct PilotNativeSessionResult final {
  PilotSessionResult session;
  std::optional<stage17::ArtifactBinding> ledger;
  std::vector<stage17::ArtifactBinding> artifacts;
  bool unconfirmed_write_may_exist{false};
};

namespace native_session_detail {
using Object = protocol::json::Value::Object;
class Journal final : public stage17::ArtifactSink {
public:
  static auto create(PilotNativeSessionInput, const PilotNativeSessionChannels&,
                     stage17::ArtifactSink&)
      -> protocol::Result<std::shared_ptr<Journal>>;
  static auto create_encoded(PilotNativeSessionInput, const PilotNativeSessionChannels&,
                             PilotEncodedCustodyBinding, stage17::ArtifactSink&)
      -> protocol::Result<std::shared_ptr<Journal>>;
  ~Journal() noexcept override;
  auto publish(stage17::ArtifactPayload)
      -> protocol::Result<stage17::ArtifactBinding> override;
  auto now() const noexcept -> std::optional<std::uint64_t>;
  auto live(std::uint64_t) const noexcept -> bool;
  void begin_finalization() noexcept;
  auto begin_record(std::size_t) -> bool;
  auto worker_limits() const -> PilotWorkerLimits;
  void retain_worker(const std::optional<PilotSharedContexts<>::WorkerResult>&,
                     const std::optional<PilotWorkerInterval>&);
  void diagnostic(std::string_view) noexcept;
  auto retain_record() -> bool;
  auto finalize(const PilotSessionResult&, std::span<const PilotContextRecord>,
                std::span<const PilotPlotRecoveryRecord>,
                std::span<const PilotPlotHardwareRecord>) -> bool;
  auto result(PilotSessionResult) const -> PilotNativeSessionResult;
  auto exchange_feedback(std::size_t, const std::optional<PilotCaptureOutcome>&)
      -> PilotArchiveOutcome;
  void set_source(Object);
  void set_outcome(PilotCaptureOutcome);
  PilotNativeSessionInput input;
  std::array<std::shared_ptr<const PilotCaptureDefinition>, 1440U> definitions;
  std::array<PilotPublicationBinding, 1440U> bindings;
  std::array<PilotCheckpointIdentity, 1440U> identities;
  std::shared_ptr<PilotSourceChannel> source;
  std::shared_ptr<PilotCheckpointChannel> checkpoint;
  std::vector<int> reserved;
  std::uint64_t setup_deadline{0U}, source_deadline{0U}, worker_deadline{0U},
      checkpoint_deadline{0U}, feedback_deadline{0U}, finalization_deadline{0U};

private:
  static auto create_impl(PilotNativeSessionInput, const PilotNativeSessionChannels&,
                          std::optional<PilotEncodedCustodyBinding>,
                          stage17::ArtifactSink&)
      -> protocol::Result<std::shared_ptr<Journal>>;
  explicit Journal(PilotNativeSessionInput, stage17::ArtifactSink&);
  std::optional<PilotEncodedCustodyBinding> encoded_;
  auto json(std::string, std::string, std::string, Object, std::uint64_t)
      -> protocol::Result<stage17::ArtifactBinding>;
  stage17::ArtifactSink& sink_;
  std::vector<int> owned_reserved_;
  std::vector<stage17::ArtifactBinding> artifacts_, records_;
  std::optional<stage17::ArtifactBinding> ledger_, current_checkpoint_;
  std::optional<PilotCaptureOutcome> current_outcome_;
  Object current_;
  protocol::json::Value::Array diagnostics_;
  protocol::json::Value::Array record_observations_;
  std::uint64_t used_{0U}, writes_{0U};
  std::size_t ordinal_{0U};
  bool pending_{false}, finalizing_{false}, uncertain_{false};
  mutable std::optional<std::uint64_t> monotonic_high_water_;
  mutable std::optional<timing::AbsoluteClockReadResult> clock_failure_;
  mutable bool clock_regressed_{false};
};
} // namespace native_session_detail

// Fixed synchronous composition. Production instantiates only Linux memory and
// accepted recovery A. Template seams are test-link construction, never runtime
// dispatch. The caller separately authenticates release/readiness/access and
// budgets blocking calls/process supervision. The borrowed sink must outlive us.
template <class Memory = platform::LinuxOwnerMemoryOperations,
          class Recovery = PilotRecoveryControl>
class NativePilotSessionOperations final
    : public PilotSessionOperations,
      public std::enable_shared_from_this<
          NativePilotSessionOperations<Memory, Recovery>> {
  using Backend = NativePilotSessionOperations<Memory, Recovery>;
  using Contexts = PilotSharedContexts<Memory>;
  struct CallbackGuard final {
    bool& busy;
    bool entered;
    explicit CallbackGuard(bool& value) : busy(value), entered(!value) {
      if (entered)
        busy = true;
    }
    ~CallbackGuard() {
      if (entered)
        busy = false;
    }
  };

public:
  [[nodiscard]] static auto create(PilotNativeSessionInput input,
                                   const PilotNativeSessionChannels& channels,
                                   stage17::ArtifactSink& sink)
      -> protocol::Result<std::shared_ptr<Backend>> {
    return from_journal(
        native_session_detail::Journal::create(std::move(input), channels, sink));
  }
  // Fixed release-backed composition. Binding strings do not establish admission;
  // its production caller must supply the independently admitted Store/release.
  [[nodiscard]] static auto create_encoded(PilotNativeSessionInput input,
                                           const PilotNativeSessionChannels& channels,
                                           PilotEncodedCustodyBinding binding,
                                           stage17::ArtifactSink& sink)
      -> protocol::Result<std::shared_ptr<Backend>> {
    return from_journal(native_session_detail::Journal::create_encoded(
        std::move(input), channels, std::move(binding), sink));
  }

private:
  static auto from_journal(
      protocol::Result<std::shared_ptr<native_session_detail::Journal>> journal)
      -> protocol::Result<std::shared_ptr<Backend>> {
    if (!journal)
      return protocol::Result<std::shared_ptr<Backend>>::failure(journal.errors());
    try {
      auto contexts =
          Contexts::create(journal.value()->input.family,
                           journal.value()->input.budgets.maximum_shared_mapping_bytes);
      if (!contexts)
        return protocol::Result<std::shared_ptr<Backend>>::failure(contexts.errors());
      return protocol::Result<std::shared_ptr<Backend>>::success(
          std::shared_ptr<Backend>(new Backend(journal.value(), contexts.value())));
    } catch (const std::exception& e) {
      return protocol::Result<std::shared_ptr<Backend>>::failure(error(e.what()));
    }
  }

public:
  [[nodiscard]] auto run() -> protocol::Result<PilotNativeSessionResult> {
    const auto lifetime = this->shared_from_this();
    if (invoked_)
      return protocol::Result<PilotNativeSessionResult>::failure(
          error("native session is single invocation; no retry"));
    invoked_ = active_ = true;
    struct Guard final {
      bool& active;
      ~Guard() { active = false; }
    } guard{active_};
    auto result =
        run_pilot_session(*journal_->input.family, journal_->input.window, *this);
    if (!result)
      return protocol::Result<PilotNativeSessionResult>::failure(result.errors());
    // The controller can reject its initial window before invoking prepare/finish.
    // Preserve that stopped result too, without preparing mappings or hardware.
    if (!finished_)
      result.value().final_publication_succeeded = finish(result.value());
    return protocol::Result<PilotNativeSessionResult>::success(
        journal_->result(result.value()));
  }
  auto now_monotonic_ns() const noexcept -> std::optional<std::uint64_t> override {
    return journal_->now();
  }
  auto prepare(const PilotSessionShape&) -> bool override {
    CallbackGuard guard(callback_busy_);
    if (!guard.entered || !active_ || prepared_ ||
        !journal_->live(journal_->setup_deadline))
      return false;
    prepared_ = true;
    auto recovery = Recovery::create(*journal_->input.family, journal_->input.window);
    if (!recovery) {
      journal_->diagnostic("recovery construction failed");
      return false;
    }
    recovery_ = recovery.value();
    const bool ready = contexts_->prepare();
    return ready && journal_->live(journal_->setup_deadline);
  }
  auto begin_plot(std::size_t ordinal, protocol::RequestedHardwareState state,
                  std::uint64_t recovery_ns) -> bool override {
    CallbackGuard guard(callback_busy_);
    if (!guard.entered || !active_ || !recovery_ ||
        recovery_ns != kPilotPlotRecoveryNs ||
        ordinal >= journal_->input.family->shape().plots ||
        journal_->definitions[ordinal * 90U]->metadata_plan().controls.hardware_state !=
            state)
      return false;
    return recovery_->begin_plot(ordinal);
  }
  auto mark_attempt(std::size_t ordinal) -> bool override {
    CallbackGuard guard(callback_busy_);
    return guard.entered && active_ && journal_->begin_record(ordinal);
  }
  auto capture(std::size_t ordinal, const PilotCaptureDefinition& definition)
      -> PilotCaptureOutcome override {
    CallbackGuard guard(callback_busy_);
    if (!guard.entered || !active_ ||
        ordinal >= journal_->input.family->shape().captures ||
        journal_->definitions[ordinal].get() != &definition)
      throw std::invalid_argument("native capture definition/order differs");
    auto transfer = journal_->source->acquire(
        journal_->definitions[ordinal], journal_->identities[ordinal],
        {journal_->input.budgets.maximum_vector_bytes, journal_->source_deadline},
        journal_->reserved);
    if (!transfer) {
      journal_->diagnostic(transfer.errors().front().message);
      return {};
    }
    journal_->set_source(std::move(transfer.value().report));
    auto worker =
        contexts_->run_worker(ordinal, transfer.value().capture, *journal_,
                              journal_->bindings[ordinal], journal_->worker_limits());
    retain_current_worker(ordinal);
    if (!worker)
      journal_->diagnostic(worker.errors().front().message);
    // A context boundary can fail while retaining an actual returned worker.
    // Preserve its counts, but never promote that boundary failure to success.
    const auto& saved = contexts_->last_worker_result();
    PilotCaptureOutcome outcome;
    if (contexts_->last_worker_ordinal() == ordinal && saved && *saved) {
      const auto& returned = saved->value();
      const auto& native = returned.native_final;
      if (native.has_value()) {
        const auto& lifecycle = native->session;
        if (lifecycle.has_value()) {
          const auto& producer = lifecycle->session.lifecycle.phases[1U].producer;
          outcome = {worker && returned.native_complete, producer.attempted,
                     producer.accepted, producer.full};
          journal_->set_outcome(outcome);
        }
      }
    }
    return outcome;
  }
  auto archive(std::size_t ordinal, const std::optional<PilotCaptureOutcome>& outcome)
      -> PilotArchiveOutcome override {
    CallbackGuard guard(callback_busy_);
    if (!guard.entered || !active_)
      return {};
    retain_current_worker(ordinal);
    auto feedback = journal_->exchange_feedback(ordinal, outcome);
    if (!journal_->retain_record())
      return {};
    return feedback;
  }
  auto restore_plot() noexcept -> bool override {
    CallbackGuard guard(callback_busy_);
    return guard.entered && active_ && recovery_ && recovery_->restore_plot();
  }
  auto release_contexts() noexcept -> bool override {
    CallbackGuard guard(callback_busy_);
    if (!guard.entered || !active_)
      return false;
    journal_->begin_finalization();
    return contexts_->release();
  }
  auto finish(const PilotSessionResult& result) -> bool override {
    CallbackGuard guard(callback_busy_);
    if (!guard.entered || !active_ || finished_)
      return false;
    finished_ = true;
    try {
      return journal_->finalize(result, contexts_->records(),
                                recovery_ ? recovery_->records()
                                          : std::span<const PilotPlotRecoveryRecord>{},
                                recovery_ ? recovery_->hardware_records()
                                          : std::span<const PilotPlotHardwareRecord>{});
    } catch (const std::exception& e) {
      journal_->diagnostic(e.what());
      return false;
    }
  }

private:
  NativePilotSessionOperations(std::shared_ptr<native_session_detail::Journal> journal,
                               std::shared_ptr<Contexts> contexts)
      : journal_(std::move(journal)), contexts_(std::move(contexts)) {}
  static auto error(std::string why) -> protocol::ValidationError {
    return {protocol::ErrorCategory::cross_field, "$stage18/native-session",
            "S18-NATIVE-SESSION", std::move(why)};
  }
  void retain_current_worker(std::size_t ordinal) {
    const auto& interval = contexts_->last_worker_interval();
    const auto matching =
        interval && interval->execution_ordinal == ordinal ? interval : std::nullopt;
    if (contexts_->last_worker_ordinal() == ordinal)
      journal_->retain_worker(contexts_->last_worker_result(), matching);
    else
      journal_->retain_worker(std::nullopt, matching);
  }
  std::shared_ptr<native_session_detail::Journal> journal_;
  std::shared_ptr<Contexts> contexts_;
  std::shared_ptr<Recovery> recovery_;
  bool invoked_{false}, active_{false}, prepared_{false}, finished_{false},
      callback_busy_{false};
};

[[nodiscard]] auto run_native_pilot_session(PilotNativeSessionInput,
                                            const PilotNativeSessionChannels&,
                                            stage17::ArtifactSink&)
    -> protocol::Result<PilotNativeSessionResult>;
[[nodiscard]] auto run_encoded_native_pilot_session(PilotNativeSessionInput,
                                                    const PilotNativeSessionChannels&,
                                                    PilotEncodedCustodyBinding,
                                                    stage17::ArtifactSink&)
    -> protocol::Result<PilotNativeSessionResult>;
} // namespace cpu_prefetch::runner::stage18
#endif
