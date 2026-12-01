#ifndef CPU_PREFETCH_RUNNER_STAGE18_PILOT_CONTEXTS_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_PILOT_CONTEXTS_HPP
#include "cpu_prefetch/runner/stage18_pilot_layout.hpp"
#include "cpu_prefetch/runner/stage18_pilot_worker.hpp"
#include "cpu_prefetch/timing/clock.hpp"
#include <algorithm>
#include <limits>

namespace cpu_prefetch::runner::stage18 {
struct PilotContextRecord final {
  std::size_t ordinal{0U}, worker_calls{0U};
  std::array<platform::OwnerMappingEvidence, 2U> mappings{};
  std::optional<timing::AbsoluteClockReadResult> preparation_begin, preparation_end,
      release_begin, release_end;
  bool preparation_attempted{false}, preparation_entered{false},
      preparation_succeeded{false}, preparation_timing_verified{false},
      release_attempted{false}, release_succeeded{false},
      release_timing_verified{false};
};
struct PilotWorkerInterval final {
  std::size_t execution_ordinal{0U};
  std::optional<timing::AbsoluteClockReadResult> begin, end;
  bool worker_entered{false}, timing_verified{false};
};
namespace pilot_context_detail {
inline auto same(const calibration::MappedPilotDataPlan& a,
                 const calibration::MappedPilotDataPlan& b) -> bool {
  return a.key == b.key && a.arena.capacity == b.arena.capacity &&
         a.arena.cache_line_bytes == b.arena.cache_line_bytes &&
         a.arena.base_page_bytes == b.arena.base_page_bytes &&
         a.arena.master_seed == b.arena.master_seed &&
         a.arena.seed_namespace == b.arena.seed_namespace &&
         a.node_order.master_seed == b.node_order.master_seed &&
         a.node_order.seed_namespace == b.node_order.seed_namespace &&
         a.node_order.arena_alignment_bytes == b.node_order.arena_alignment_bytes &&
         a.producer_cpu == b.producer_cpu && a.shared_node == b.shared_node;
}
} // namespace pilot_context_detail
// Serialized synchronous D428 worker route; no concurrent external calls.
// Raw boundary samples bracket cold preparation/worker/cleanup calls only; they
// do not redefine measurement windows or qualify the accepted clock suite.
// Mapping cleanup facts remain separate from valid boundary timing. Failed reads
// and regressions stop dispatch, but never suppress necessary cleanup.
// No shared view/bound handle escapes this
// owner. Operations is a compile-time memory syscall seam, as in MappedPilotData;
// production uses the default Linux operations, with no runtime backend selector.
// This library can prepare mappings/call a native worker. It has no dispatcher or
// admission authority; source provenance, hardware/recovery, access and the exact
// release/original window must be authenticated separately before use.
template <class Operations = platform::LinuxOwnerMemoryOperations>
class PilotSharedContexts final
    : public std::enable_shared_from_this<PilotSharedContexts<Operations>> {
  using Bank = PilotSharedContexts<Operations>;
  using Data = calibration::MappedPilotData<Operations>;

public:
  using WorkerResult = protocol::Result<PilotWorkerResult>;
  [[nodiscard]] static auto create(std::shared_ptr<const ExactPilotFamily> family,
                                   std::uint64_t maximum_mapping_bytes)
      -> protocol::Result<std::shared_ptr<Bank>> {
    try {
      need(family && maximum_mapping_bytes > 0U &&
               maximum_mapping_bytes <= std::numeric_limits<std::int64_t>::max(),
           "explicit finite shared mapping budget and exact family required");
      auto bank = std::shared_ptr<Bank>(new Bank(std::move(family)));
      std::array<std::size_t, 48U> counts{};
      for (std::size_t i = 0U; i < bank->family_->shape().captures; ++i) {
        const auto definition = bank->family_->definition(i);
        need(definition.has_value(), "missing exact definition");
        const auto& d = *definition.value();
        const auto slot = d.block_ordinal() * 6U + d.context_ordinal() / 3U;
        need(slot < bank->family_->shape().contexts, "invalid shared context slot");
        bank->definitions_[i] = definition.value();
        bank->slots_[i] = slot;
        ++counts[slot];
        if (!bank->data_[slot]) {
          const auto layout = calibration::mapped_pilot_data_layout(d.data_plan());
          for (const auto bytes : {layout.records_bytes, layout.queues_bytes}) {
            need(bytes <= maximum_mapping_bytes - bank->mapping_bytes_,
                 "shared mapping budget exceeded before preparation");
            bank->mapping_bytes_ += bytes;
          }
          bank->data_[slot] = std::make_unique<Data>(d.data_plan());
          bank->context_definitions_[slot] = definition.value();
          bank->records_[slot].ordinal = slot;
          bank->snapshot(slot);
        } else
          need(pilot_context_detail::same(bank->context_definitions_[slot]->data_plan(),
                                          d.data_plan()),
               "shared context differs");
      }
      for (std::size_t i = 0U; i < bank->family_->shape().contexts; ++i)
        need(counts[i] == 30U, "exact thirty uses per shared context required");
      return protocol::Result<std::shared_ptr<Bank>>::success(bank);
    } catch (const std::exception& e) {
      return protocol::Result<std::shared_ptr<Bank>>::failure(error(e.what()));
    }
  }
  ~PilotSharedContexts() noexcept { static_cast<void>(release()); }
  PilotSharedContexts(const Bank&) = delete;
  auto operator=(const Bank&) -> Bank& = delete;
  [[nodiscard]] auto prepare() -> bool {
    if (preparation_attempted_ || released_ || busy_ || failed_) {
      failed_ = true;
      return false;
    }
    preparation_attempted_ = true;
    for (std::size_t i = 0U; i < family_->shape().contexts; ++i) {
      auto& record = records_[i];
      record.preparation_attempted = true;
      record.preparation_begin = timing::read_monotonic_raw_absolute();
      if (!ordered(*record.preparation_begin)) {
        failed_ = true;
        return false;
      }
      record.preparation_entered = true;
      const bool ok = data_[i]->prepare();
      record.preparation_succeeded = ok;
      snapshot(i);
      record.preparation_end = timing::read_monotonic_raw_absolute();
      record.preparation_timing_verified = ordered(*record.preparation_end);
      if (!ok || !record.preparation_timing_verified) {
        failed_ = true;
        return false;
      }
    }
    prepared_ = true;
    return true;
  }
  [[nodiscard]] auto run_worker(std::size_t ordinal, const OwnedPilotCapture& source,
                                stage17::ArtifactSink& sink,
                                const PilotPublicationBinding& binding,
                                PilotWorkerLimits limits) -> WorkerResult {
    // Hold the owner even when a synchronous sink callback drops its caller's
    // last shared_ptr. A callback cannot release mappings while this call runs.
    const auto lifetime = this->shared_from_this();
    if (!prepared_ || failed_ || released_ || busy_ || ordinal != attempted_ ||
        ordinal >= family_->shape().captures) {
      failed_ = true;
      return WorkerResult::failure(
          error("context owner not ready or capture order differs"));
    }
    const auto slot = slots_[ordinal];
    std::optional<BoundPilotCapture> bound;
    try {
      auto candidate = source.bind(data_[slot]->view());
      if (!candidate ||
          &candidate.value().definition() != definitions_[ordinal].get()) {
        failed_ = true;
        return WorkerResult::failure(
            error("original family capture/source definition differs"));
      }
      bound = candidate.value();
    } catch (const std::exception& e) {
      failed_ = true;
      return WorkerResult::failure(error(e.what()));
    }
    busy_ = true;
    struct Guard final {
      bool& busy;
      ~Guard() { busy = false; }
    } guard{busy_};
    last_worker_interval_ = PilotWorkerInterval{};
    auto& interval = *last_worker_interval_;
    interval.execution_ordinal = ordinal;
    interval.begin = timing::read_monotonic_raw_absolute();
    if (!ordered(*interval.begin)) {
      failed_ = true;
      return WorkerResult::failure(
          error("worker boundary clock failed before dispatch"));
    }
    interval.worker_entered = true;
    last_worker_ordinal_ = ordinal;
    ++attempted_;
    ++records_[slot].worker_calls;
    try {
      last_worker_ = run_native_pilot_worker(sink, bound.value(), binding, limits);
    } catch (const std::exception& e) {
      failed_ = true;
      last_worker_ = WorkerResult::failure(error(e.what()));
    } catch (...) {
      failed_ = true;
      last_worker_ =
          WorkerResult::failure(error("unknown worker exception; evidence retained"));
    }
    interval.end = timing::read_monotonic_raw_absolute();
    interval.timing_verified = ordered(*interval.end);
    if (!interval.timing_verified)
      failed_ = true;
    if (!last_worker_.has_value()) {
      failed_ = true;
      return WorkerResult::failure(error("worker returned without retained facts"));
    }
    const auto& observed = *last_worker_;
    const bool ok = observed && observed.value().native_complete &&
                    observed.value().checkpoint &&
                    observed.value().checkpoint_deadline_met &&
                    !observed.value().native_exception &&
                    !observed.value().unconfirmed_capture_write_may_exist &&
                    !observed.value().unconfirmed_checkpoint_write_may_exist;
    if (!ok)
      failed_ = true;
    if (failed_ && ok)
      return WorkerResult::failure(error("context lifetime or boundary clock failure; "
                                         "original worker result retained"));
    try {
      if (observed)
        return WorkerResult::success(observed.value());
      return WorkerResult::failure(observed.errors());
    } catch (...) {
      failed_ = true;
      throw;
    }
  }
  [[nodiscard]] auto release() noexcept -> bool {
    if (busy_) {
      failed_ = true;
      return false;
    }
    if (released_)
      return release_succeeded_;
    released_ = true;
    bool ok = true;
    for (std::size_t i = 0U; i < family_->shape().contexts; ++i)
      if (data_[i]) {
        auto& record = records_[i];
        record.release_attempted = true;
        bool begin_ok = true, end_ok = true;
        if (record.preparation_entered) {
          record.release_begin = timing::read_monotonic_raw_absolute();
          begin_ok = ordered(*record.release_begin);
        }
        // Clock failure must never withhold necessary memory cleanup.
        const bool result = data_[i]->release();
        record.release_succeeded = result;
        snapshot(i);
        if (record.preparation_entered) {
          record.release_end = timing::read_monotonic_raw_absolute();
          end_ok = ordered(*record.release_end);
          record.release_timing_verified = begin_ok && end_ok;
        }
        ok = result && begin_ok && end_ok && ok;
      }
    release_succeeded_ = ok;
    if (!ok)
      failed_ = true;
    return ok;
  }
  [[nodiscard]] auto records() const noexcept -> std::span<const PilotContextRecord> {
    return std::span(records_).first(family_->shape().contexts);
  }
  [[nodiscard]] auto last_worker_result() const noexcept
      -> const std::optional<WorkerResult>& {
    return last_worker_;
  }
  [[nodiscard]] auto last_worker_ordinal() const noexcept
      -> std::optional<std::size_t> {
    return last_worker_ordinal_;
  }
  [[nodiscard]] auto last_worker_interval() const noexcept
      -> const std::optional<PilotWorkerInterval>& {
    return last_worker_interval_;
  }
  [[nodiscard]] auto raw_clock_failed() const noexcept -> bool {
    return raw_clock_failed_;
  }
  [[nodiscard]] auto mapping_bytes() const noexcept -> std::uint64_t {
    return mapping_bytes_;
  }
  [[nodiscard]] auto attempted_workers() const noexcept -> std::size_t {
    return attempted_;
  }
  [[nodiscard]] auto failed() const noexcept -> bool { return failed_; }

private:
  explicit PilotSharedContexts(std::shared_ptr<const ExactPilotFamily> family)
      : family_(std::move(family)) {}
  static void need(bool ok, const char* why) {
    if (!ok)
      throw std::invalid_argument(why);
  }
  static auto error(std::string why) -> protocol::ValidationError {
    return {protocol::ErrorCategory::cross_field, "$stage18/contexts",
            "S18-CONTEXT-LIFETIME", std::move(why)};
  }
  auto ordered(timing::AbsoluteClockReadResult sample) noexcept -> bool {
    const bool ok = sample.status == timing::ClockReadStatus::ok &&
                    (!last_raw_ns_ || sample.absolute_nanoseconds >= *last_raw_ns_);
    if (sample.status == timing::ClockReadStatus::ok &&
        (!last_raw_ns_ || sample.absolute_nanoseconds > *last_raw_ns_))
      last_raw_ns_ = sample.absolute_nanoseconds;
    if (!ok)
      raw_clock_failed_ = true;
    return ok;
  }
  void snapshot(std::size_t i) noexcept {
    records_[i].mappings = {data_[i]->records_evidence(), data_[i]->queues_evidence()};
  }
  std::shared_ptr<const ExactPilotFamily> family_;
  std::array<std::shared_ptr<const PilotCaptureDefinition>, 1440U> definitions_;
  std::array<std::shared_ptr<const PilotCaptureDefinition>, 48U> context_definitions_;
  std::array<std::size_t, 1440U> slots_{};
  std::array<std::unique_ptr<Data>, 48U> data_;
  std::array<PilotContextRecord, 48U> records_{};
  std::optional<WorkerResult> last_worker_;
  std::optional<std::size_t> last_worker_ordinal_;
  std::optional<PilotWorkerInterval> last_worker_interval_;
  std::optional<std::uint64_t> last_raw_ns_;
  bool raw_clock_failed_{false};
  std::uint64_t mapping_bytes_{0U};
  std::size_t attempted_{0U};
  bool preparation_attempted_{false}, prepared_{false}, busy_{false}, failed_{false},
      released_{false}, release_succeeded_{false};
};
extern template class PilotSharedContexts<>;
} // namespace cpu_prefetch::runner::stage18
#endif
