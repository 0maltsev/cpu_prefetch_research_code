#include "cpu_prefetch/runner/stage18_native_session.hpp"
#include "cpu_prefetch/runner/stage17_s180_publication.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include "stage17_formal_input_detail.hpp"

#include <fcntl.h>
#include <limits>
#include <sys/stat.h>
#include <unistd.h>

namespace cpu_prefetch::runner::stage18 {
namespace native_session_detail {
namespace {
namespace in = stage17::formal_input_detail;
using V = protocol::json::Value;
using O = V::Object;
using A = V::Array;
using B = stage17::ArtifactBinding;
void need(bool ok, const char* why) {
  if (!ok)
    throw std::invalid_argument(why);
}
auto error(std::string why) -> protocol::ValidationError {
  return {protocol::ErrorCategory::cross_field, "$stage18/native-session",
          "S18-NATIVE-SESSION", std::move(why)};
}
auto n(std::uint64_t value) -> V {
  return V(protocol::json::Number{protocol::json::Number::Kind::unsigned_integer,
                                  std::to_string(value), value});
}
auto t(std::string_view value) -> V { return V(std::string(value)); }
auto canonical(const V& value) -> std::string {
  auto encoded = protocol::json::canonicalize(value);
  need(encoded.has_value(), "native session metadata cannot be canonicalized");
  return encoded.value();
}
auto sha(const V& value) -> std::string {
  const auto raw = canonical(value);
  return workload::sha256(std::as_bytes(std::span(raw))).hex();
}
auto ref(const B& value) -> V {
  return V(O{{"role", t(value.role)},
             {"schema_identity", t(value.schema_identity)},
             {"media_type", t(value.media_type)},
             {"file_name", t(value.file_name)},
             {"size_bytes", n(value.size_bytes)},
             {"sha256", t(value.sha256)}});
}
auto refs(std::span<const B> values) -> V {
  A result;
  result.reserve(values.size());
  for (const auto& value : values)
    result.push_back(ref(value));
  return V(std::move(result));
}
auto scope(const PilotCheckpointScope& value) -> O {
  return {{"session_id", t(value.session_id)},
          {"declaration_sha256", t(value.declaration_sha256)},
          {"exact_request_sha256", t(value.exact_request_sha256)},
          {"program_scope_sha256", t(value.program_scope_sha256)},
          {"source_bank_report_sha256", t(value.source_bank_report_sha256)},
          {"window_start_monotonic_ns", n(value.window_start_monotonic_ns)},
          {"window_end_monotonic_ns", n(value.window_end_monotonic_ns)}};
}
auto binding(const PilotCheckpointScope& sc, const PilotCheckpointIdentity& id) -> O {
  auto result = scope(sc);
  result.emplace("execution_ordinal", n(id.execution_ordinal));
  result.emplace("run_id", t(id.run_id));
  result.emplace("warmup_run_id", t(id.warmup_run_id));
  result.emplace("prospective_capture_sha256", t(id.prospective_capture_sha256));
  return result;
}
void no_authority(O& value) {
  for (const auto key : {"execution_authority", "phase18_authority",
                         "measurement_authority", "physical_qualification_verified",
                         "final_custody_verified", "native_process_exit_verified",
                         "storage_release_authority", "compression_authority"})
    value.emplace(key, V(false));
}
auto outcome(const PilotCaptureOutcome& value) -> V {
  return V(O{{"native_complete", V(value.native_complete)},
             {"measurement_offered", n(value.measurement_offered)},
             {"measurement_accepted", n(value.measurement_accepted)},
             {"measurement_full", n(value.measurement_full)}});
}
auto clock(const std::optional<timing::AbsoluteClockReadResult>& value) -> V {
  if (!value)
    return V();
  return V(O{{"status", n(static_cast<std::uint64_t>(value->status))},
             {"absolute_nanoseconds", n(value->absolute_nanoseconds)}});
}
auto contexts(std::span<const PilotContextRecord> values) -> V {
  A result;
  for (const auto& r : values) {
    const std::array<std::array<const platform::OwnerMappingEvidence*, 2U>, 1U> pair{
        {{&r.mappings[0U], &r.mappings[1U]}}};
    auto encoded = stage17::s180_context_cleanup_json(pair);
    result.emplace_back(
        O{{"ordinal", n(r.ordinal)},
          {"worker_calls", n(r.worker_calls)},
          {"mappings", encoded.as_array()->at(0U)},
          {"preparation_begin", clock(r.preparation_begin)},
          {"preparation_end", clock(r.preparation_end)},
          {"release_begin", clock(r.release_begin)},
          {"release_end", clock(r.release_end)},
          {"preparation_attempted", V(r.preparation_attempted)},
          {"preparation_entered", V(r.preparation_entered)},
          {"preparation_succeeded", V(r.preparation_succeeded)},
          {"preparation_timing_verified", V(r.preparation_timing_verified)},
          {"release_attempted", V(r.release_attempted)},
          {"release_succeeded", V(r.release_succeeded)},
          {"release_timing_verified", V(r.release_timing_verified)}});
  }
  return V(std::move(result));
}
auto observations(std::span<const PilotRestoreObservation> values) -> V {
  A result;
  for (const auto& r : values)
    result.emplace_back(
        O{{"cpu", n(r.cpu)},
          {"requested_prestate", n(r.requested_prestate)},
          {"observed_value", r.observed_value ? n(*r.observed_value) : V()}});
  return V(std::move(result));
}
auto baseline(const PilotBaselineObservation& value) -> V {
  return V(O{{"cpus", observations(value.cpus)},
             {"identity_verified", V(value.identity_verified)},
             {"verified", V(value.verified)}});
}
auto readbacks(std::span<const platform::HardwarePrefetchMsrValue> values) -> V {
  A result;
  for (const auto& r : values)
    result.emplace_back(O{{"cpu", n(r.cpu)}, {"complete_value", n(r.value)}});
  return V(std::move(result));
}
auto hardware(std::span<const PilotPlotHardwareRecord> values) -> V {
  A result;
  for (const auto& r : values)
    result.emplace_back(
        O{{"ordinal", n(r.ordinal)},
          {"requested_state",
           t(r.requested_state == protocol::RequestedHardwareState::h0 ? "H0" : "H1")},
          {"apply_readbacks", readbacks(r.apply_readbacks)},
          {"restore_readbacks", readbacks(r.restore_readbacks)},
          {"independent_restore_observations",
           observations(r.independent_restore_observations)},
          {"identity_verified", V(r.identity_verified)},
          {"entry_succeeded", V(r.entry_succeeded)},
          {"restoration_attempted", V(r.restoration_attempted)},
          {"restoration_verified", V(r.restoration_verified)}});
  return V(std::move(result));
}
auto recovery(std::span<const PilotPlotRecoveryRecord> values) -> V {
  A result;
  for (const auto& r : values) {
    A waits;
    for (const auto& w : r.waits)
      waits.emplace_back(
          O{{"requested_ns", n(w.requested_ns)},
            {"syscall_status",
             V(protocol::json::Number{protocol::json::Number::Kind::signed_integer,
                                      std::to_string(w.syscall_status),
                                      static_cast<std::int64_t>(w.syscall_status)})},
            {"raw_after", clock(w.raw_after)},
            {"monotonic_after", clock(w.monotonic_after)}});
    result.emplace_back(O{
        {"ordinal", n(r.ordinal)},
        {"profile", t(r.profile)},
        {"before_idle", baseline(r.before_idle)},
        {"after_idle", baseline(r.after_idle)},
        {"monotonic_before", clock(r.monotonic_before)},
        {"monotonic_before_idle", clock(r.monotonic_before_idle)},
        {"monotonic_before_application", clock(r.monotonic_before_application)},
        {"monotonic_after_application", clock(r.monotonic_after_application)},
        {"recovery_begin", clock(r.recovery_begin)},
        {"application_begin", clock(r.application_begin)},
        {"application_end", clock(r.application_end)},
        {"restore_call_begin", clock(r.restore_call_begin)},
        {"restore_begin", clock(r.restore_begin)},
        {"restore_end", clock(r.restore_end)},
        {"waits", V(std::move(waits))},
        {"recovery_verified", V(r.recovery_verified)},
        {"application_verified", V(r.application_verified)},
        {"restoration_attempted", V(r.restoration_attempted)},
        {"hardware_restored", V(r.hardware_restored)},
        {"restoration_timing_verified", V(r.restoration_timing_verified)},
        {"restoration_interval_conservative", V(r.restoration_interval_conservative)}});
  }
  return V(std::move(result));
}
auto session(const PilotSessionResult& r) -> V {
  return V(O{{"stop", n(static_cast<std::uint64_t>(r.stop))},
             {"attempted", n(r.attempted)},
             {"completed", n(r.completed)},
             {"retained", n(r.retained)},
             {"analyzed", n(r.analyzed)},
             {"unresolved", n(r.unresolved)},
             {"plots_attempted", n(r.plots_attempted)},
             {"restoration_attempts", n(r.restoration_attempts)},
             {"restoration_verified", V(r.restoration_verified)},
             {"cleanup_attempted", V(r.cleanup_attempted)},
             {"cleanup_verified", V(r.cleanup_verified)},
             {"final_publication_succeeded", V(r.final_publication_succeeded)},
             {"clock_or_deadline_failed", V(r.clock_or_deadline_failed)},
             {"archive_failed", V(r.archive_failed)},
             {"validation_failed", V(r.validation_failed)}});
}
void add(std::uint64_t& total, std::uint64_t value, std::uint64_t limit) {
  need(total <= limit && value <= limit - total,
       "native session finite aggregate budget exceeded");
  total += value;
}
auto bounded_end(std::uint64_t start, std::uint64_t duration, std::uint64_t end)
    -> std::uint64_t {
  need(start <= end, "native session deadline begins outside original window");
  return start + std::min(duration, end - start);
}
// Conservative bound before encoding/copying nested caller metadata. Depth and
// aggregate scalar/text work are bounded independently of the encoded byte cap.
void metadata(const V& value, std::uint64_t& nodes, std::uint64_t& bytes,
              const PilotNativeSessionBudgets& limits, std::size_t depth = 0U) {
  need(depth <= 32U, "native session metadata nesting exceeded");
  add(nodes, 1U, limits.maximum_input_nodes);
  add(bytes, 2U, limits.maximum_input_bytes);
  const auto string = [&](std::string_view s) {
    need(s.size() <= limits.maximum_input_bytes / 6U,
         "native session metadata text exceeded");
    add(bytes, 6U * s.size() + 2U, limits.maximum_input_bytes);
  };
  if (const auto* object = value.as_object()) {
    for (const auto& [key, child] : *object) {
      string(key);
      metadata(child, nodes, bytes, limits, depth + 1U);
    }
  } else if (const auto* array = value.as_array()) {
    for (const auto& child : *array)
      metadata(child, nodes, bytes, limits, depth + 1U);
  } else if (const auto* text = value.as_string()) {
    string(*text);
  } else {
    add(bytes, 24U, limits.maximum_input_bytes);
  }
}
auto stat_fd(int fd) -> struct stat {
  struct stat value{};
  need(fd > 2 && ::fstat(fd, &value) == 0, "native session descriptor unavailable");
  return value;
} auto same(const struct stat& a, const struct stat& b) -> bool {
  return a.st_dev == b.st_dev && a.st_ino == b.st_ino;
}
void validate(Journal& journal) {
  const auto& input = journal.input;
  const auto& b = input.budgets;
  constexpr auto max =
      static_cast<std::uint64_t>(std::numeric_limits<std::int64_t>::max());
  for (const auto value : {b.maximum_input_bytes,
                           b.maximum_input_nodes,
                           b.maximum_shared_mapping_bytes,
                           b.maximum_vector_bytes,
                           b.total_output_bytes,
                           b.attempt_bytes,
                           b.capture_record_bytes,
                           b.ledger_bytes,
                           b.worker_output_bytes,
                           b.checkpoint_bytes,
                           b.feedback_receipt_bytes,
                           b.setup_ns,
                           b.source_loading_ns,
                           b.worker_ns,
                           b.checkpoint_ns,
                           b.feedback_ns,
                           b.finalization_ns,
                           b.publication.total_output_bytes,
                           b.publication.encoded_control_bytes,
                           b.publication.input_items,
                           b.publication.input_text_bytes})
    need(value > 0U && value <= max,
         "every native session budget must be explicit, finite and positive");
  need(input.family && !input.family_id.empty() && input.family_id.size() <= 256U &&
           !input.requested_boot_id.empty() && input.requested_boot_id.size() <= 256U,
       "exact family and bounded requested family/boot strings required");
  need(b.checkpoint_bytes <= b.worker_output_bytes &&
           b.publication.total_output_bytes <=
               b.worker_output_bytes - b.checkpoint_bytes &&
           b.capture_record_bytes <= b.ledger_bytes,
       "native session checkpoint/record reserves inconsistent");
  std::uint64_t nodes = 0U, bytes = 0U;
  add(nodes, 1U, b.maximum_input_nodes);
  add(bytes, 2U, b.maximum_input_bytes);
  for (const auto& [key, child] : input.declaration) {
    need(key.size() <= b.maximum_input_bytes / 6U,
         "native session metadata key exceeded");
    add(bytes, 6U * key.size() + 2U, b.maximum_input_bytes);
    metadata(child, nodes, bytes, b, 1U);
  }
  const auto& report = input.family->report();
  const auto& s = input.scope;
  const auto& w = input.window;
  need(sha(V(input.declaration)) == s.declaration_sha256 &&
           s.declaration_sha256 == in::text(report, "declaration_sha256") &&
           s.exact_request_sha256 == in::text(report, "native_request_sha256") &&
           s.source_bank_report_sha256 ==
               in::text(report, "source_bank_report_sha256") &&
           s.session_id == w.session_id &&
           s.declaration_sha256 == w.declaration_sha256 &&
           s.exact_request_sha256 == w.exact_request_sha256 &&
           s.window_start_monotonic_ns == w.start_monotonic_ns &&
           s.window_end_monotonic_ns == w.end_monotonic_ns,
       "native session declaration/exact/scope/window/source-bank differs");
  auto shape = describe_pilot_session(*input.family, w);
  need(shape.has_value(), "native session exact family/window is invalid");
  const auto family_shape = input.family->shape();
  const auto cap = family_shape.operational_cap_ns;
  auto runtime = b.setup_ns;
  add(runtime, b.finalization_ns, cap);
  add(runtime, family_shape.plots * kPilotPlotRecoveryNs, cap);
  std::uint64_t per_capture = 0U;
  for (auto v : {b.source_loading_ns, b.worker_ns, b.checkpoint_ns, b.feedback_ns})
    add(per_capture, v, cap);
  need(per_capture <= (cap - runtime) / family_shape.captures,
       "native session aggregate cold/worker durations exceed original window");
  runtime += family_shape.captures * per_capture;
  need(runtime <= w.prospective_runtime_ns,
       "native session runtime excludes explicit cold/worker/final budgets");
  std::uint64_t per_output = 0U;
  for (auto v : {b.attempt_bytes, b.capture_record_bytes, b.worker_output_bytes,
                 b.feedback_receipt_bytes})
    add(per_output, v, max);
  need(b.ledger_bytes <= b.total_output_bytes &&
           per_output <=
               (b.total_output_bytes - b.ledger_bytes) / family_shape.captures,
       "native session output excludes complete marker/worker/feedback/record/ledger "
       "reserves");
  const auto& rows = in::array(input.declaration, "captures", family_shape.captures);
  constexpr std::array<std::string_view, 5U> packages{"R0", "R1", "R2", "L0", "L1"};
  constexpr std::array<std::string_view, 3U> classes{"L2_RESIDENT", "LLC_RESIDENT",
                                                     "BEYOND_LLC"};
  constexpr std::array<std::string_view, 3U> loads{"L025", "L050", "L075"};
  for (std::size_t i = 0U; i < family_shape.captures; ++i) {
    auto d = input.family->definition(i);
    need(d.has_value() && rows[i].as_object(),
         "native session immutable definition/row missing");
    const auto& def = *d.value();
    const auto p = def.metadata_plan();
    const auto& row = *rows[i].as_object();
    const auto key = calibration::pilot_context_index(def.data_plan().key);
    const auto package = static_cast<std::size_t>(p.capture.scheduled.service.package);
    need(key && package < packages.size() &&
             in::number(row, "execution_ordinal") == i &&
             in::number(row, "temporal_block_ordinal") == def.block_ordinal() &&
             in::number(row, "repetition_ordinal") == def.block_ordinal() &&
             in::number(row, "whole_plot_ordinal") == i / 90U &&
             in::number(row, "shared_context_ordinal") ==
                 shape.value().shared_contexts[i] &&
             in::text(row, "run_id") ==
                 p.capture.scheduled.service.run_ids[1U].value() &&
             in::text(row, "warmup_run_id") ==
                 p.capture.scheduled.service.run_ids[0U].value() &&
             in::text(row, "package") == packages[package] &&
             in::text(row, "requested_hardware_state") ==
                 (p.controls.hardware_state == protocol::RequestedHardwareState::h0
                      ? "H0"
                      : "H1") &&
             in::text(row, "placement") == (*key < 3U ? "NEAR" : "FAR") &&
             in::text(row, "working_set_class") == classes[*key % 3U] &&
             in::text(row, "load_level") == loads[def.context_ordinal() % 3U] &&
             in::text(row, "arena_namespace") == def.data_plan().arena.seed_namespace &&
             in::text(row, "node_order_namespace") ==
                 def.data_plan().node_order.seed_namespace,
         "native session original row/immutable capture identity differs");
    const auto& phases = in::array(row, "native_phase_windows", 2U);
    for (const auto field : {"verified_hardware_state", "requested_geometry",
                             "verified_geometry", "native_layout"})
      need(in::member(row, field).is_null(),
           "native session prospective unknowns must remain null");
    std::uint64_t duration = 0U, output = b.publication.encoded_control_bytes;
    for (std::size_t phase = 0U; phase < 2U; ++phase) {
      const auto& source = def.sources()[phase];
      const auto* observed = phases[phase].as_object();
      need(observed != nullptr, "native session declared phase is not an object");
      const auto& actual = *observed;
      need(in::number(actual, "source_ordinal") ==
                   def.block_ordinal() * 36U + def.context_ordinal() * 2U + phase &&
               in::number(actual, "source_origin_ticks") == source.origin_ticks &&
               in::number(actual, "source_horizon_ticks") == source.horizon_ticks,
           "native session declared original source coordinates differ");
      const auto& plan = p.capture.scheduled.service.session.phases[phase];
      need(in::number(actual, "duration_ticks") == plan.duration_ticks &&
               in::number(row, phase == 0U ? "warmup_ns" : "measurement_ns") ==
                   plan.duration_ticks / 1000U,
           "native session declared phase duration differs");
      for (auto ticks : {plan.duration_ticks, plan.drain_duration_ticks})
        add(duration, ticks / 1000U + (ticks % 1000U != 0U ? 1U : 0U), b.worker_ns);
      const auto& raw = def.expected_layout().workers.phases[phase].raw;
      add(output, raw.producer_bytes, b.publication.total_output_bytes);
      add(output, raw.consumer_bytes, b.publication.total_output_bytes);
    }
    const auto node_count =
        calibration::mapped_pilot_data_layout(def.data_plan()).linked.order_count;
    need(node_count <= b.publication.total_output_bytes / 8U,
         "native session node-order output budget exceeded");
    add(output, node_count * 8U, b.publication.total_output_bytes);
    const auto wcount = def.sources()[0U].offered_count;
    const auto mcount = def.sources()[1U].offered_count;
    need(wcount <= b.maximum_vector_bytes / 16U &&
             wcount <= b.maximum_vector_bytes / 8U &&
             mcount <= (b.maximum_vector_bytes - wcount * 8U) / 16U,
         "native session original vector/transient budget exceeded");
    journal.definitions[i] = d.value();
    journal.bindings[i] = {s.declaration_sha256, row};
    journal.identities[i] = {i, in::text(row, "run_id"), in::text(row, "warmup_run_id"),
                             sha(rows[i])};
  }
}
} // namespace

Journal::Journal(PilotNativeSessionInput value, stage17::ArtifactSink& sink)
    : input(std::move(value)), sink_(sink) {}
Journal::~Journal() noexcept {
  for (const int fd : owned_reserved_)
    static_cast<void>(::close(fd));
}
auto Journal::create(PilotNativeSessionInput input,
                     const PilotNativeSessionChannels& channels,
                     stage17::ArtifactSink& sink)
    -> protocol::Result<std::shared_ptr<Journal>> {
  return create_impl(std::move(input), channels, std::nullopt, sink);
}
auto Journal::create_encoded(PilotNativeSessionInput input,
                             const PilotNativeSessionChannels& channels,
                             PilotEncodedCustodyBinding binding,
                             stage17::ArtifactSink& sink)
    -> protocol::Result<std::shared_ptr<Journal>> {
  return create_impl(std::move(input), channels, std::move(binding), sink);
}
auto Journal::create_impl(PilotNativeSessionInput input,
                          const PilotNativeSessionChannels& channels,
                          std::optional<PilotEncodedCustodyBinding> encoded,
                          stage17::ArtifactSink& sink)
    -> protocol::Result<std::shared_ptr<Journal>> {
  try {
    if (encoded)
      need(protocol::Sha256::parse(encoded->store_scope_sha256, "$stage18/store")
                   .has_value() &&
               protocol::Sha256::parse(encoded->execution_admission_sha256,
                                       "$stage18/admission")
                   .has_value(),
           "native encoded Store/admission binding malformed");
    auto journal = std::shared_ptr<Journal>(new Journal(std::move(input), sink));
    journal->encoded_ = std::move(encoded);
    validate(*journal);
    const auto source_stat = stat_fd(channels.source_descriptor);
    const auto checkpoint_stat = stat_fd(channels.checkpoint_descriptor);
    need(S_ISSOCK(source_stat.st_mode) && S_ISSOCK(checkpoint_stat.st_mode) &&
             !same(source_stat, checkpoint_stat) &&
             channels.reserved_descriptors.size() <= 64U,
         "native source/checkpoint require different actual socket inodes and bounded "
         "reservations");
    journal->owned_reserved_.reserve(channels.reserved_descriptors.size());
    for (const auto fd : channels.reserved_descriptors) {
      static_cast<void>(stat_fd(fd));
      const int owned = ::fcntl(fd, F_DUPFD_CLOEXEC, 3);
      need(owned > 2, "native reserved descriptor duplication failed");
      journal->owned_reserved_.push_back(owned);
    }
    const bool demo =
        journal->input.family->profile() == PilotFamilyProfile::exploratory_demo360;
    need(!demo || journal->encoded_.has_value(),
         "demo requires release-backed encoded custody");
    const PilotCheckpointChannelContext source_context{
        channels.source_descriptor, channels.controller_pid, journal->input.scope};
    auto sources = demo ? PilotSourceChannel::create_demo(source_context)
                        : PilotSourceChannel::create(source_context);
    need(sources.has_value(), "native source channel authentication failed");
    PilotCheckpointChannelContext checkpoint_context{
        channels.checkpoint_descriptor, channels.controller_pid, journal->input.scope};
    auto checkpoints = [&] {
      if (journal->encoded_) {
        PilotEncodedCheckpointContext context{
            std::move(checkpoint_context), journal->encoded_->store_scope_sha256,
            journal->encoded_->execution_admission_sha256};
        return demo ? PilotCheckpointChannel::create_encoded_demo(std::move(context))
                    : PilotCheckpointChannel::create_encoded(std::move(context));
      }
      return PilotCheckpointChannel::create(std::move(checkpoint_context));
    }();
    need(checkpoints.has_value(), "native checkpoint channel authentication failed");
    need(sources.value()->profile() == journal->input.family->profile() &&
             checkpoints.value()->profile() == journal->input.family->profile(),
         "native family/source/checkpoint profiles differ");
    journal->source = sources.value();
    journal->checkpoint = checkpoints.value();
    journal->reserved = journal->owned_reserved_;
    journal->reserved.push_back(sources.value()->reserved_descriptor());
    journal->reserved.push_back(checkpoints.value()->reserved_descriptor());
    const auto captures = journal->input.family->shape().captures;
    journal->artifacts_.reserve(captures * 10U + 1U);
    journal->records_.reserve(captures);
    journal->record_observations_.reserve(captures);
    const auto clock = journal->now();
    if (!clock.has_value())
      throw std::invalid_argument("native session clock unavailable");
    need(journal->live(journal->input.window.end_monotonic_ns),
         "native session original window unavailable");
    journal->setup_deadline = bounded_end(*clock, journal->input.budgets.setup_ns,
                                          journal->input.window.end_monotonic_ns);
    return protocol::Result<std::shared_ptr<Journal>>::success(journal);
  } catch (const std::exception& e) {
    return protocol::Result<std::shared_ptr<Journal>>::failure(error(e.what()));
  }
}
auto Journal::now() const noexcept -> std::optional<std::uint64_t> {
  if (clock_failure_)
    return std::nullopt;
  timespec value{};
  if (::clock_gettime(CLOCK_MONOTONIC, &value) != 0) {
    clock_failure_ =
        timing::AbsoluteClockReadResult{timing::ClockReadStatus::call_failed, 0U};
    return std::nullopt;
  }
  const auto converted =
      timing::absolute_nanoseconds_from_timespec(value.tv_sec, value.tv_nsec);
  if (converted.status != timing::ClockReadStatus::ok ||
      (monotonic_high_water_ &&
       converted.absolute_nanoseconds < *monotonic_high_water_)) {
    clock_failure_ = converted;
    clock_regressed_ = converted.status == timing::ClockReadStatus::ok;
    return std::nullopt;
  }
  monotonic_high_water_ = converted.absolute_nanoseconds;
  return converted.absolute_nanoseconds;
}
auto Journal::live(std::uint64_t deadline) const noexcept -> bool {
  const auto value = now();
  return value && *value >= input.window.start_monotonic_ns && *value < deadline &&
         deadline <= input.window.end_monotonic_ns;
}
void Journal::begin_finalization() noexcept {
  if (finalization_deadline != 0U)
    return;
  const auto value = now();
  const auto end = input.window.end_monotonic_ns;
  finalization_deadline =
      value && *value < end
          ? *value + std::min(input.budgets.finalization_ns, end - *value)
          : end;
}
void Journal::diagnostic(std::string_view why) noexcept {
  try {
    const auto bounded = t(why.substr(0U, 2048U));
    if (diagnostics_.size() < 8U)
      diagnostics_.push_back(bounded);
    if (pending_) {
      auto errors = *current_.at("errors").as_array();
      if (errors.size() < 8U)
        errors.push_back(bounded);
      current_.at("errors") = V(std::move(errors));
    }
  } catch (...) {
    // Error reporting must never suppress restoration/context cleanup.
    return;
  }
}
auto Journal::publish(stage17::ArtifactPayload payload) -> protocol::Result<B> {
  try {
    const auto size = payload.bytes.size();
    const auto reserve = finalizing_ ? 0U : input.budgets.ledger_bytes;
    need(used_ <= input.budgets.total_output_bytes &&
             reserve <= input.budgets.total_output_bytes - used_ &&
             size <= input.budgets.total_output_bytes - used_ - reserve,
         "native session output quota/ledger reserve exceeded");
    for (const auto& previous : artifacts_)
      need(previous.file_name != payload.file_name,
           "native artifact name reused; no retry");
    const B expected{payload.role,
                     payload.schema_identity,
                     payload.media_type,
                     payload.file_name,
                     size,
                     workload::sha256(payload.bytes).hex()};
    // Charge attempted bytes too: a throwing/rejected sink may have written them.
    used_ += size;
    ++writes_;
    const bool previously_uncertain = uncertain_;
    uncertain_ = true;
    auto published = sink_.publish(std::move(payload));
    if (!published.has_value() && !published.errors().empty())
      diagnostic(published.errors().front().message);
    need(published.has_value() && ref(published.value()) == ref(expected),
         "native sink receipt missing or different; partial write retained");
    artifacts_.push_back(expected);
    uncertain_ = previously_uncertain;
    return protocol::Result<B>::success(expected);
  } catch (const std::exception& e) {
    diagnostic(e.what());
    return protocol::Result<B>::failure(error(e.what()));
  }
}
auto Journal::json(std::string name, std::string role, std::string schema, O document,
                   std::uint64_t bound) -> protocol::Result<B> {
  try {
    const auto raw = canonical(V(std::move(document)));
    need(raw.size() <= bound, "native encoded record exceeds explicit byte quota");
    const auto bytes = std::as_bytes(std::span(raw));
    return publish({std::move(role),
                    std::move(schema),
                    "application/json",
                    std::move(name),
                    {bytes.begin(), bytes.end()}});
  } catch (const std::exception& e) {
    diagnostic(e.what());
    return protocol::Result<B>::failure(error(e.what()));
  }
}
auto Journal::begin_record(std::size_t ordinal) -> bool {
  need(!pending_ && ordinal == records_.size() &&
           ordinal < input.family->shape().captures && !uncertain_,
       "native attempt repeated, incomplete or out of order");
  const auto start = now();
  if (!start.has_value())
    throw std::invalid_argument("native attempt clock unavailable");
  need(live(input.window.end_monotonic_ns), "native attempt window unavailable");
  ordinal_ = ordinal;
  current_checkpoint_.reset();
  current_outcome_.reset();
  const auto& b = input.budgets;
  const auto end = input.window.end_monotonic_ns;
  source_deadline = bounded_end(*start, b.source_loading_ns, end);
  worker_deadline = bounded_end(source_deadline, b.worker_ns, end);
  checkpoint_deadline = bounded_end(worker_deadline, b.checkpoint_ns, end);
  feedback_deadline = bounded_end(checkpoint_deadline, b.feedback_ns, end);
  O deadlines{{"marked_monotonic_ns", n(*start)},
              {"source_deadline_monotonic_ns", n(source_deadline)},
              {"worker_deadline_monotonic_ns", n(worker_deadline)},
              {"checkpoint_deadline_monotonic_ns", n(checkpoint_deadline)},
              {"feedback_deadline_monotonic_ns", n(feedback_deadline)}};
  current_ = {{"schema_version", t(kNativePilotCaptureRecordSchema)},
              {"binding", V(binding(input.scope, identities[ordinal]))},
              {"deadlines", V(deadlines)},
              {"attempt", V()},
              {"source_transfer", V()},
              {"worker_result", V()},
              {"worker_interval", V()},
              {"outcome", V()},
              {"checkpoint", V()},
              {"feedback", V()},
              {"errors", V(A{})},
              {"archive_attempted", V(false)},
              {"retention_deadline_met_before_write", V(false)}};
  no_authority(current_);
  pending_ = true;
  O marker{{"schema_version", t("cpu-prefetch-stage18-native-attempt/1")},
           {"binding", V(binding(input.scope, identities[ordinal]))},
           {"deadlines", V(std::move(deadlines))},
           {"retry_allowed", V(false)}};
  no_authority(marker);
  auto written = json("s18-e" + std::to_string(ordinal) + "-attempt.json",
                      "STAGE18_NATIVE_ATTEMPT", "cpu-prefetch-stage18-native-attempt/1",
                      std::move(marker), b.attempt_bytes);
  if (!written)
    return false;
  current_.at("attempt") = ref(written.value());
  return live(source_deadline);
}
auto Journal::worker_limits() const -> PilotWorkerLimits {
  const auto& b = input.budgets;
  return {{b.publication.total_output_bytes, b.publication.encoded_control_bytes,
           b.publication.input_items, b.publication.input_text_bytes, worker_deadline},
          b.worker_output_bytes,
          b.checkpoint_bytes,
          checkpoint_deadline};
}
void Journal::set_source(O report) {
  current_.at("source_transfer") = V(std::move(report));
}
void Journal::set_outcome(PilotCaptureOutcome value) {
  current_outcome_ = value;
  current_.at("outcome") = outcome(value);
}
void Journal::retain_worker(
    const std::optional<PilotSharedContexts<>::WorkerResult>& result,
    const std::optional<PilotWorkerInterval>& interval) {
  if (interval)
    current_.at("worker_interval") =
        V(O{{"execution_ordinal", n(interval->execution_ordinal)},
            {"begin", clock(interval->begin)},
            {"end", clock(interval->end)},
            {"worker_entered", V(interval->worker_entered)},
            {"timing_verified", V(interval->timing_verified)}});
  if (!result)
    return;
  if (!*result) {
    for (const auto& e : result->errors())
      diagnostic(e.message);
    return;
  }
  const auto& r = result->value();
  uncertain_ = uncertain_ || r.unconfirmed_capture_write_may_exist ||
               r.unconfirmed_checkpoint_write_may_exist;
  current_checkpoint_ = r.checkpoint;
  current_.at("checkpoint") = r.checkpoint ? ref(*r.checkpoint) : V();
  current_.at("worker_result") = V(O{
      {"native_final",
       r.native_final ? stage17::s180_capture_result_json(*r.native_final) : V()},
      {"verified_capture_artifacts", refs(r.verified_capture_artifacts)},
      {"checkpoint", r.checkpoint ? ref(*r.checkpoint) : V()},
      {"checkpoint_error", t(r.checkpoint_error)},
      {"callback_invocations", n(r.callback_invocations)},
      {"publication_write_attempts", n(r.publication_write_attempts)},
      {"native_exception", V(r.native_exception)},
      {"callback_succeeded", V(r.callback_succeeded)},
      {"native_complete", V(r.native_complete)},
      {"unconfirmed_capture_write_may_exist", V(r.unconfirmed_capture_write_may_exist)},
      {"checkpoint_write_attempted", V(r.checkpoint_write_attempted)},
      {"unconfirmed_checkpoint_write_may_exist",
       V(r.unconfirmed_checkpoint_write_may_exist)},
      {"checkpoint_deadline_met", V(r.checkpoint_deadline_met)}});
}
auto Journal::exchange_feedback(std::size_t ordinal,
                                const std::optional<PilotCaptureOutcome>& value)
    -> PilotArchiveOutcome {
  need(pending_ && ordinal == ordinal_, "native archive order differs");
  current_.at("archive_attempted") = V(true);
  if (!value || !current_outcome_ || outcome(*value) != outcome(*current_outcome_) ||
      !value->native_complete || !current_checkpoint_ || uncertain_ ||
      !live(feedback_deadline)) {
    diagnostic("no eligible complete on-time worker/checkpoint; originals retained "
               "without gate");
    return {};
  }
  const auto* worker = current_.at("worker_result").as_object();
  need(worker && worker->at("checkpoint_deadline_met") == V(true) &&
           worker->at("unconfirmed_capture_write_may_exist") == V(false) &&
           worker->at("unconfirmed_checkpoint_write_may_exist") == V(false),
       "uncertain/late worker checkpoint cannot obtain continuation feedback");
  auto ack = checkpoint->exchange(identities[ordinal], *current_checkpoint_, *value,
                                  feedback_deadline);
  if (!ack) {
    diagnostic(ack.errors().front().message);
    return {};
  }
  const auto& feedback = ack.value().feedback;
  need(ack.value().receipt.size_bytes <= input.budgets.feedback_receipt_bytes &&
           ack.value().receipt.size_bytes <=
               input.budgets.total_output_bytes - used_ - input.budgets.ledger_bytes,
       "native feedback receipt exceeds explicit quota");
  used_ += ack.value().receipt.size_bytes;
  artifacts_.push_back(ack.value().receipt);
  V gate;
  if (feedback.primary_gate)
    gate = t(*feedback.primary_gate == PilotEffectiveGate::pass   ? "PASS"
             : *feedback.primary_gate == PilotEffectiveGate::fail ? "FAIL"
                                                                  : "UNRESOLVED");
  current_.at("feedback") =
      V(O{{"retained", V(feedback.retained)},
          {"primary_gate", std::move(gate)},
          {"analyzed_capture",
           feedback.analyzed_capture ? outcome(*feedback.analyzed_capture) : V()},
          {"receipt", ref(ack.value().receipt)}});
  return feedback;
}
auto Journal::retain_record() -> bool {
  if (!pending_)
    return true;
  current_.at("retention_deadline_met_before_write") = V(live(feedback_deadline));
  auto written = json("s18-e" + std::to_string(ordinal_) + "-native-record.json",
                      "STAGE18_NATIVE_CAPTURE_RECORD",
                      std::string(kNativePilotCaptureRecordSchema), current_,
                      input.budgets.capture_record_bytes);
  if (!written)
    return false;
  const auto ended = now();
  const bool on_time = ended && live(feedback_deadline);
  records_.push_back(written.value());
  record_observations_.emplace_back(
      O{{"execution_ordinal", n(ordinal_)},
        {"artifact", ref(written.value())},
        {"write_end_monotonic_ns", ended ? n(*ended) : V()},
        {"deadline_monotonic_ns", n(feedback_deadline)},
        {"deadline_met", V(on_time)}});
  pending_ = false;
  current_.clear();
  return on_time;
}
auto Journal::finalize(const PilotSessionResult& result,
                       std::span<const PilotContextRecord> context_records,
                       std::span<const PilotPlotRecoveryRecord> recovery_records,
                       std::span<const PilotPlotHardwareRecord> hardware_records)
    -> bool {
  // Do not retry an uncertain record write. Keep its full facts in the ledger.
  begin_finalization();
  const auto final_clock = now();
  const auto ledger_schema =
      input.family->profile() == PilotFamilyProfile::exploratory_demo360
          ? kEncodedNativeDemoLedgerSchema
      : encoded_ ? kEncodedNativePilotLedgerSchema
                 : kNativePilotLedgerSchema;
  O ledger{{"schema_version", t(ledger_schema)},
           {"binding", V(scope(input.scope))},
           {"family_id", t(input.family_id)},
           {"requested_boot_id", t(input.requested_boot_id)},
           {"observed_boot_id", V()},
           {"host_binding_authenticated", V(false)},
           {"recovery_profile", t(kPilotRecoveryProfile)},
           {"session_result_before_final_publication", session(result)},
           {"contexts", contexts(context_records)},
           {"recovery", recovery(recovery_records)},
           {"hardware", hardware(hardware_records)},
           {"capture_records", V(record_observations_)},
           {"pending_capture_record", pending_ ? V(current_) : V()},
           {"artifacts", refs(artifacts_)},
           {"diagnostics", V(diagnostics_)},
           {"output_bytes", n(used_)},
           {"write_attempts", n(writes_)},
           {"unconfirmed_write_may_exist", V(uncertain_)},
           {"final_monotonic_ns", final_clock ? n(*final_clock) : V()},
           {"finalization_deadline_monotonic_ns", n(finalization_deadline)},
           {"original_window_expired",
            final_clock ? V(*final_clock >= input.window.end_monotonic_ns) : V()},
           {"monotonic_clock_failed", V(clock_failure_.has_value())},
           {"clock_failure_observation",
            clock_failure_
                ? V(O{{"status", n(static_cast<std::uint64_t>(clock_failure_->status))},
                      {"absolute_nanoseconds", n(clock_failure_->absolute_nanoseconds)},
                      {"regressed", V(clock_regressed_)}})
                : V()},
           {"final_publication_scope",
            t("BEFORE_FINAL_PUBLICATION_RETURNS_NO_PROCESS_EXIT_PROOF")}};
  no_authority(ledger);
  if (encoded_)
    ledger.emplace(
        "requested_encoded_custody",
        V(O{{"checkpoint_ack_schema", t("cpu-prefetch-stage18-live-checkpoint-ack/2")},
            {"store_scope_sha256", t(encoded_->store_scope_sha256)},
            {"execution_admission_sha256", t(encoded_->execution_admission_sha256)},
            {"admission_authenticated", V(false)}}));
  finalizing_ = true;
  auto written =
      json("s18-native-session-ledger.json", "STAGE18_NATIVE_SESSION_LEDGER",
           std::string(ledger_schema), std::move(ledger), input.budgets.ledger_bytes);
  if (written)
    ledger_ = written.value();
  return written.has_value() && live(finalization_deadline);
}
auto Journal::result(PilotSessionResult session) const -> PilotNativeSessionResult {
  return {session, ledger_, artifacts_, uncertain_};
}
} // namespace native_session_detail

template class NativePilotSessionOperations<>;
auto run_native_pilot_session(PilotNativeSessionInput input,
                              const PilotNativeSessionChannels& channels,
                              stage17::ArtifactSink& sink)
    -> protocol::Result<PilotNativeSessionResult> {
  auto backend =
      NativePilotSessionOperations<>::create(std::move(input), channels, sink);
  if (!backend)
    return protocol::Result<PilotNativeSessionResult>::failure(backend.errors());
  return backend.value()->run();
}
auto run_encoded_native_pilot_session(PilotNativeSessionInput input,
                                      const PilotNativeSessionChannels& channels,
                                      PilotEncodedCustodyBinding binding,
                                      stage17::ArtifactSink& sink)
    -> protocol::Result<PilotNativeSessionResult> {
  auto backend = NativePilotSessionOperations<>::create_encoded(
      std::move(input), channels, std::move(binding), sink);
  if (!backend)
    return protocol::Result<PilotNativeSessionResult>::failure(backend.errors());
  return backend.value()->run();
}
} // namespace cpu_prefetch::runner::stage18
