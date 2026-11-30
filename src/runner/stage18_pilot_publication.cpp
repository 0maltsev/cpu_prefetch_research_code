#include "cpu_prefetch/runner/stage18_pilot_publication.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include "stage17_formal_input_detail.hpp"
#include "stage18_pilot_publication_detail.hpp"

#include <algorithm>
#include <ctime>
#include <limits>
#include <tuple>

namespace cpu_prefetch::runner::stage18 {
namespace {
using namespace stage17::formal_input_detail;
namespace c = calibration;
void need(bool ok, const char* reason) {
  if (!ok)
    throw std::invalid_argument(reason);
}
auto integer(std::uint64_t n) -> Value {
  return Value(protocol::json::Number{protocol::json::Number::Kind::unsigned_integer,
                                      std::to_string(n), n});
}
auto text_value(std::string_view s) -> Value { return Value(std::string(s)); }
auto now() -> std::uint64_t {
  timespec t{};
  need(::clock_gettime(CLOCK_MONOTONIC, &t) == 0 && t.tv_sec >= 0 && t.tv_nsec >= 0 &&
           t.tv_nsec < 1000000000L,
       "Stage18 publication clock failed");
  const auto sec = static_cast<std::uint64_t>(t.tv_sec),
             ns = static_cast<std::uint64_t>(t.tv_nsec);
  need(sec <= (std::numeric_limits<std::uint64_t>::max() - ns) / 1000000000U,
       "Stage18 publication clock overflow");
  return sec * 1000000000U + ns;
}
void before(std::uint64_t deadline) {
  need(now() < deadline, "Stage18 publication deadline expired");
}
struct Work final {
  std::uint64_t items, text_bytes, deadline;
  void item(std::uint64_t n) {
    before(deadline);
    need(n <= items, "Stage18 publication input-item quota");
    items -= n;
  }
  void text_bytes_used(std::uint64_t n) {
    need(n <= text_bytes, "Stage18 publication input-text quota");
    text_bytes -= n;
  }
  void json(const Value& v, unsigned depth = 0U) {
    need(depth <= 32U, "Stage18 publication metadata depth");
    item(1U);
    if (const auto* o = v.as_object()) {
      for (const auto& [k, child] : *o) {
        text_bytes_used(k.size());
        json(child, depth + 1U);
      }
    } else if (const auto* a = v.as_array()) {
      for (const auto& child : *a)
        json(child, depth + 1U);
    } else if (const auto* s = v.as_string())
      text_bytes_used(s->size());
    else if (const auto* n = v.as_number())
      need(n->kind == protocol::json::Number::Kind::unsigned_integer,
           "Stage18 publication requires exact unsigned metadata integers");
  }
  void scratch(const platform::ThreadMonitorScratch& s) {
    item(s.affinity.size());
    item(s.stat_before.size());
    item(s.status.size());
    item(s.stat_after.size());
  }
  void errors(std::span<const platform::Error> values) {
    item(values.size());
    for (const auto& e : values) {
      text_bytes_used(e.path.size());
      text_bytes_used(e.rule_id.size());
      text_bytes_used(e.message.size());
    }
  }
  void observations(const c::NativeCaptureObservationView& v) {
    item(v.regions.size());
    item(v.residency.size());
    item(v.controls.size());
    for (const auto& r : v.residency) {
      item(r.pages.page_addresses().size());
      item(r.pages.page_status().size());
    }
    for (std::size_t i = 0U; i < 6U; ++i) {
      need(v.tls_snapshots[i].used <= v.tls_modules[i].size(),
           "Stage18 TLS extent exceeds storage");
      item(v.tls_modules[i].size());
    }
    need(v.hardware.cpu_count <= v.hardware.cpus.size(),
         "Stage18 hardware extent exceeds storage");
    item(v.hardware.cpu_count);
    text_bytes_used(v.hardware.mapping_id.size());
    errors(v.hardware.resolver_errors);
    if (v.hardware.observed_identity)
      errors(v.hardware.observed_identity->errors());
    for (std::size_t i = 0U; i < 2U; ++i) {
      scratch(v.thread_preparation_scratch[i]);
      if (v.thread_preparations[i])
        item(v.thread_preparations[i]->initial.affinity_mask.size());
    }
    for (const auto& group : v.controls) {
      need(group.hardware.cpu_count <= group.hardware.cpus.size(),
           "Stage18 group hardware extent exceeds storage");
      item(group.hardware.cpu_count);
      text_bytes_used(group.hardware.mapping_id.size());
      for (std::size_t i = 0U; i < 2U; ++i) {
        scratch(group.scratch[i]);
        const auto& owner = group.workers[i];
        if (owner.has_value())
          item(owner.value().affinity_mask.size());
      }
    }
    item(v.environment_preparations.size());
    item(v.environment_samples.size());
    for (const auto& p : v.environment_preparations) {
      item(p.plan.path.size());
      text_bytes_used(p.plan.path.size());
    }
    for (const auto& s : v.environment_samples) {
      need(s.captured_bytes <= s.bytes.size() && s.data_reads <= s.reads.size(),
           "Stage18 environment extent exceeds storage");
      item(s.captured_bytes);
      item(s.data_reads);
    }
  }
};
auto geometry(const c::NativePilotCapturePlan& p) -> Object {
  const auto& a = p.capture.scheduled.service.arena;
  const auto& w = p.controls.workers;
  return {{"producer_cpu", integer(w.producer_stack.owner_cpu)},
          {"consumer_cpu", integer(w.consumer_stack.owner_cpu)},
          {"producer_node", integer(w.producer_stack.requested_node)},
          {"consumer_node", integer(w.consumer_stack.requested_node)},
          {"shared_node", integer(p.capture.shared.plan->shared_node)},
          {"capacity", integer(a.capacity)},
          {"cache_line_bytes", integer(a.cache_line_bytes)},
          {"base_page_bytes", integer(a.base_page_bytes)}};
}
auto same_layout(const c::NativePilotCaptureLayout& a,
                 const c::NativePilotCaptureLayout& b) -> bool {
  const auto& x = a.workers;
  const auto& y = b.workers;
  if (a.region_bytes != b.region_bytes || a.core_bytes != b.core_bytes ||
      a.monitor_bytes != b.monitor_bytes ||
      a.total_mapping_bytes != b.total_mapping_bytes ||
      x.records_bytes != y.records_bytes || x.producer_bytes != y.producer_bytes ||
      x.consumer_bytes != y.consumer_bytes ||
      x.schedule_offsets != y.schedule_offsets ||
      x.emitter_object != y.emitter_object || x.package_object != y.package_object)
    return false;
  for (std::size_t i = 0U; i < 2U; ++i) {
    const auto& p = x.phases[i];
    const auto& q = y.phases[i];
    if (p.producer_object != q.producer_object ||
        p.consumer_object != q.consumer_object || p.producer_raw != q.producer_raw ||
        p.consumer_raw != q.consumer_raw ||
        p.raw.producer_bytes != q.raw.producer_bytes ||
        p.raw.consumer_bytes != q.raw.consumer_bytes)
      return false;
  }
  return true;
}
template <class T> auto pattern(const T& p) {
  return std::tie(p.transition_count, p.distinct_line_count, p.distinct_page_count,
                  p.shortest_period, p.adjacent_line_transition_count,
                  p.modal_nonzero_delta_count, p.modal_nonzero_delta,
                  p.adjacent_fraction_at_most_one_percent,
                  p.modal_fraction_at_most_one_percent);
}
void bind(const BoundPilotCapture& bound, const PilotPublicationBinding& binding,
          const c::NativePilotPublicationView& v, Work& work) {
  need(binding.declaration_sha256.size() == 64U &&
           std::all_of(binding.declaration_sha256.begin(),
                       binding.declaration_sha256.end(),
                       [](char ch) {
                         return (ch >= '0' && ch <= '9') || (ch >= 'a' && ch <= 'f');
                       }),
       "Stage18 declaration hash required");
  for (const auto& [k, value] : binding.prospective_capture) {
    work.text_bytes_used(k.size());
    work.json(value);
  }
  const auto p = bound.plan();
  const auto& d = bound.definition();
  const auto& row = binding.prospective_capture;
  const auto ordinal = number(row, "execution_ordinal");
  need(ordinal < 1440U && ordinal / 180U == d.block_ordinal() &&
           number(row, "temporal_block_ordinal") == d.block_ordinal() &&
           number(row, "repetition_ordinal") == d.block_ordinal() &&
           number(row, "whole_plot_ordinal") == ordinal / 90U &&
           number(row, "shared_context_ordinal") ==
               d.block_ordinal() * 6U + d.context_ordinal() / 3U,
       "Stage18 capture/block/context ordinal binding differs");
  const auto& service = p.capture.scheduled.service;
  const auto& shared = p.capture.shared;
  constexpr std::array<std::string_view, 5U> packages{"R0", "R1", "R2", "L0", "L1"};
  constexpr std::array<std::string_view, 3U> classes{"L2_RESIDENT", "LLC_RESIDENT",
                                                     "BEYOND_LLC"};
  const auto package_index = static_cast<std::size_t>(service.package);
  const auto key = c::pilot_context_index(shared.plan->key);
  need(package_index < packages.size(), "Stage18 native package invalid");
  if (!key.has_value())
    throw std::invalid_argument("Stage18 native context invalid");
  const auto context_index = key.value();
  need(text(row, "run_id") == service.run_ids[1U].value() &&
           text(row, "warmup_run_id") == service.run_ids[0U].value() &&
           text(row, "package") == packages[package_index] &&
           text(row, "requested_hardware_state") ==
               (p.controls.hardware_state == protocol::RequestedHardwareState::h0
                    ? "H0"
                    : "H1") &&
           text(row, "placement") == (context_index < 3U ? "NEAR" : "FAR") &&
           text(row, "working_set_class") == classes[context_index % 3U] &&
           text(row, "arena_namespace") == shared.plan->arena.seed_namespace &&
           text(row, "node_order_namespace") == shared.plan->node_order.seed_namespace,
       "Stage18 run/package/state/shared identity differs");
  constexpr std::array<std::string_view, 3U> loads{"L025", "L050", "L075"};
  need(text(row, "load_level") == loads[d.context_ordinal() % 3U],
       "Stage18 paired load differs");
  for (const auto field : {"verified_hardware_state", "requested_geometry",
                           "verified_geometry", "native_layout"})
    need(member(row, field).is_null(),
         "Stage18 prospective unknowns must remain unknown");
  const auto& windows = array(row, "native_phase_windows", 2U);
  for (std::size_t i = 0U; i < 2U; ++i) {
    const auto* w = windows[i].as_object();
    need(w != nullptr, "Stage18 phase window object required");
    const auto& s = p.capture.scheduled.phases[i];
    need(number(*w, "source_ordinal") ==
                 d.block_ordinal() * 36U + d.context_ordinal() * 2U + i &&
             number(*w, "source_origin_ticks") == s.source_origin_ticks &&
             number(*w, "source_horizon_ticks") == s.source_horizon_ticks &&
             number(*w, "duration_ticks") == service.session.phases[i].duration_ticks &&
             number(row, i == 0U ? "warmup_ns" : "measurement_ns") ==
                 service.session.phases[i].duration_ticks / 1000U,
         "Stage18 source/window binding differs");
    const auto& prepared = v.schedules[i];
    if (prepared.has_value()) {
      const auto& actual = prepared.value();
      const auto expected = p.capture.scheduled.deadlines[i];
      work.item(expected.size());
      need(actual.origin_ticks == s.source_origin_ticks &&
               actual.horizon_ticks == s.source_horizon_ticks &&
               actual.deadline_ticks.size() == expected.size(),
           "Stage18 prepared source shape differs");
      for (std::size_t j = 0U; j < expected.size(); ++j) {
        if (j % 4096U == 0U)
          before(work.deadline);
        need(actual.deadline_ticks[j] == expected[j],
             "Stage18 prepared source bytes differ");
      }
    }
    const auto check = [&](const auto* phase, std::uint64_t capacity,
                           protocol::StreamKind kind) {
      if (!phase)
        return;
      const auto raw = phase->primary.snapshot();
      need(raw.run_id == service.run_ids[i].value() && raw.row_capacity == capacity &&
               storage::prepared_primary_stream_shape(raw, phase->layout, kind),
           "Stage18 original raw run/layout/capacity differs");
    };
    check(v.producer[i], service.capacity[i].producer_primary_rows,
          protocol::StreamKind::producer);
    check(v.consumer[i], service.capacity[i].consumer_primary_rows,
          protocol::StreamKind::consumer);
  }
  need(same_layout(v.layout, c::native_pilot_layout(p)),
       "Stage18 publication/native layout differs");
  need(v.shared.data == shared.data && v.shared.plan == shared.plan &&
           v.shared.mappings == shared.mappings &&
           v.shared.node_order.data() == shared.node_order.data() &&
           v.shared.node_order.size() == shared.node_order.size() &&
           pattern(v.shared.node_pattern) == pattern(shared.node_pattern),
       "Stage18 publication shared identity differs");
  c::validate_pilot_shared_view({p.capture.scheduled, v.shared});
  work.observations(v.observations);
}
class VerifiedSink final : public stage17::ArtifactSink {
public:
  VerifiedSink(stage17::ArtifactSink& sink, PilotPublicationLimits limits,
               detail::PublicationJournal* journal)
      : sink_(sink), remaining_(limits.total_output_bytes),
        deadline_(limits.deadline_monotonic_ns), journal_(journal) {
    bindings.reserve(6U);
  }
  auto publish(stage17::ArtifactPayload a)
      -> protocol::Result<stage17::ArtifactBinding> override {
    before(deadline_);
    need(a.bytes.size() <= remaining_, "Stage18 output quota exhausted");
    stage17::ArtifactBinding expected{a.role,         a.schema_identity,
                                      a.media_type,   a.file_name,
                                      a.bytes.size(), workload::sha256(a.bytes).hex()};
    if (journal_) {
      ++journal_->write_attempts;
      journal_->unconfirmed_write_may_exist = true;
    }
    auto result = sink_.publish(std::move(a));
    need(result.has_value(), "Stage18 sink failed; partial originals retained");
    const auto& b = result.value();
    need(b.role == expected.role && b.schema_identity == expected.schema_identity &&
             b.media_type == expected.media_type && b.file_name == expected.file_name &&
             b.size_bytes == expected.size_bytes && b.sha256 == expected.sha256,
         "Stage18 sink returned a false artifact binding");
    remaining_ -= b.size_bytes;
    if (journal_) {
      journal_->verified.push_back(std::move(expected));
      journal_->unconfirmed_write_may_exist = false;
    }
    bindings.push_back(b);
    before(deadline_);
    return result;
  }
  std::vector<stage17::ArtifactBinding> bindings;

private:
  stage17::ArtifactSink& sink_;
  std::uint64_t remaining_, deadline_;
  detail::PublicationJournal* journal_;
};
auto publish_capture(stage17::ArtifactSink& sink, const BoundPilotCapture& bound,
                     const PilotPublicationBinding& binding,
                     const c::NativePilotPublicationView& view,
                     PilotPublicationLimits limits, detail::PublicationJournal* journal)
    -> protocol::Result<std::vector<stage17::ArtifactBinding>> {
  try {
    const auto clock = now();
    need(clock < limits.deadline_monotonic_ns &&
             limits.deadline_monotonic_ns - clock <= 604800000000000U &&
             limits.total_output_bytes > 0U && limits.encoded_control_bytes > 0U &&
             limits.input_items > 0U && limits.input_text_bytes > 0U,
         "Stage18 finite publication quotas/deadline required");
    Work work{limits.input_items, limits.input_text_bytes,
              limits.deadline_monotonic_ns};
    bind(bound, binding, view, work);
    // The owned copy is intentional: sink callbacks can modify caller metadata.
    const auto frozen = binding; // NOLINT(performance-unnecessary-copy-initialization)
    auto remaining = limits.total_output_bytes;
    const auto charge = [&](std::uint64_t n) {
      need(n <= remaining, "Stage18 raw/node/control reserve exceeds output quota");
      remaining -= n;
    };
    charge(limits.encoded_control_bytes);
    for (std::size_t i = 0U; i < 2U; ++i) {
      if (view.producer[i])
        charge(view.producer[i]->primary.snapshot().bytes.size());
      if (view.consumer[i])
        charge(view.consumer[i]->primary.snapshot().bytes.size());
    }
    need(view.shared.node_order.size() <=
             std::numeric_limits<std::uint64_t>::max() / 8U,
         "Stage18 node extent overflow");
    charge(view.shared.node_order.size() * 8U);
    VerifiedSink checked(sink, limits, journal);
    const auto ordinal = number(frozen.prospective_capture, "execution_ordinal");
    const auto base = "s18-e" + std::to_string(ordinal);
    auto doc = detail::capture_payloads(checked, base, view);
    doc.emplace("schema_version", text_value(kPilotControlSchema));
    doc.emplace("method_id", text_value(kPilotControlMethod));
    doc.emplace("declaration_sha256", text_value(frozen.declaration_sha256));
    doc.emplace("execution_ordinal", integer(ordinal));
    doc.emplace("prospective_capture", Value(frozen.prospective_capture));
    doc.emplace("requested_geometry", Value(geometry(bound.plan())));
    doc.emplace("completion_rule",
                text_value("SCHEDULE-ONCE-IMMEDIATE-FINISHED-NORMAL-DRAIN-D036-v1"));
    for (const auto key :
         {"execution_authority", "inferential_validity_established",
          "repeated_temporal_block_covariance_claim", "phase18_authority"})
      doc.emplace(key, Value(false));
    before(limits.deadline_monotonic_ns);
    auto encoded = protocol::json::canonicalize(Value(std::move(doc)));
    need(encoded.has_value(), "Stage18 control canonicalization failed");
    need(encoded.value().size() <= limits.encoded_control_bytes,
         "Stage18 encoded control quota exceeded; partial originals retained");
    const auto bytes =
        std::as_bytes(std::span(encoded.value().data(), encoded.value().size()));
    static_cast<void>(checked.publish({"STAGE18_CAPTURE_CONTROL",
                                       std::string(kPilotControlSchema),
                                       "application/json",
                                       base + "-control.json",
                                       {bytes.begin(), bytes.end()}}));
    before(limits.deadline_monotonic_ns);
    return protocol::Result<std::vector<stage17::ArtifactBinding>>::success(
        checked.bindings);
  } catch (const std::exception& e) {
    return protocol::Result<std::vector<stage17::ArtifactBinding>>::failure(
        {protocol::ErrorCategory::cross_field, "$/stage18/publication",
         "S18-PUBLICATION", e.what()});
  }
}
} // namespace
auto publish_pilot_capture(stage17::ArtifactSink& sink, const BoundPilotCapture& bound,
                           const PilotPublicationBinding& binding,
                           const c::NativePilotPublicationView& view,
                           PilotPublicationLimits limits)
    -> protocol::Result<std::vector<stage17::ArtifactBinding>> {
  return publish_capture(sink, bound, binding, view, limits, nullptr);
}
namespace detail {
void preflight_pilot_worker(const BoundPilotCapture& bound,
                            const PilotPublicationBinding& binding,
                            PilotPublicationLimits limits) {
  const auto clock = now();
  need(clock < limits.deadline_monotonic_ns &&
           limits.deadline_monotonic_ns - clock <= 604800000000000U &&
           limits.total_output_bytes > 0U && limits.encoded_control_bytes > 0U &&
           limits.input_items > 0U && limits.input_text_bytes > 0U,
       "Stage18 finite worker publication quotas/deadline required");
  const auto p = bound.plan();
  const auto& layout = bound.definition().expected_layout();
  const c::NativePilotCaptureResult unknown{};
  const platform::PrefetchReadbackPreparation hardware{};
  const c::NativePilotPublicationView v{
      unknown, layout, {{}, {}, {}, {}, {}, hardware, {}, {}, {}}, p.capture.shared};
  Work work{limits.input_items, limits.input_text_bytes, limits.deadline_monotonic_ns};
  bind(bound, binding, v, work);
  auto remaining = limits.total_output_bytes;
  const auto charge = [&](std::uint64_t n) {
    need(n <= remaining, "Stage18 maximum raw/node/control reserve exceeds quota");
    remaining -= n;
  };
  charge(limits.encoded_control_bytes);
  for (const auto& phase : layout.workers.phases) {
    charge(phase.raw.producer_bytes);
    charge(phase.raw.consumer_bytes);
  }
  need(p.capture.shared.node_order.size() <=
           std::numeric_limits<std::uint64_t>::max() / 8U,
       "Stage18 worker node extent overflow");
  charge(p.capture.shared.node_order.size() * 8U);
}
auto publish_pilot_capture_tracked(stage17::ArtifactSink& sink,
                                   const BoundPilotCapture& bound,
                                   const PilotPublicationBinding& binding,
                                   const c::NativePilotPublicationView& view,
                                   PilotPublicationLimits limits,
                                   PublicationJournal& journal)
    -> protocol::Result<std::vector<stage17::ArtifactBinding>> {
  return publish_capture(sink, bound, binding, view, limits, &journal);
}
} // namespace detail
} // namespace cpu_prefetch::runner::stage18
