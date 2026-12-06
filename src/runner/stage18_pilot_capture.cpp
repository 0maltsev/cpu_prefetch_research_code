#include "cpu_prefetch/runner/stage18_pilot_capture.hpp"

#include <algorithm>
#include <stdexcept>

namespace cpu_prefetch::runner::stage18 {
namespace c = calibration;
namespace {
void need(bool ok, const char* message) {
  if (!ok)
    throw std::invalid_argument(message);
}
template <class T> auto failure(const std::exception& e) -> protocol::Result<T> {
  return protocol::Result<T>::failure({protocol::ErrorCategory::cross_field,
                                       "$stage18/capture", "S18-CAPTURE", e.what()});
}
auto same_data(const c::MappedPilotDataPlan& a, const c::MappedPilotDataPlan& b)
    -> bool {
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
auto same_layout(const c::NativePilotCaptureLayout& a,
                 const c::NativePilotCaptureLayout& b) -> bool {
  const auto& x = a.workers;
  const auto& y = b.workers;
  if (a.core_bytes != b.core_bytes || a.monitor_bytes != b.monitor_bytes ||
      a.total_mapping_bytes != b.total_mapping_bytes ||
      a.region_bytes != b.region_bytes || x.records_bytes != y.records_bytes ||
      x.producer_bytes != y.producer_bytes || x.consumer_bytes != y.consumer_bytes ||
      x.schedule_offsets != y.schedule_offsets ||
      x.emitter_object != y.emitter_object || x.package_object != y.package_object)
    return false;
  for (std::size_t i = 0U; i < 2U; ++i) {
    const auto& p = x.phases[i];
    const auto& q = y.phases[i];
    if (p.producer_object != q.producer_object || p.producer_raw != q.producer_raw ||
        p.consumer_object != q.consumer_object || p.consumer_raw != q.consumer_raw ||
        p.raw.producer_bytes != q.raw.producer_bytes ||
        p.raw.consumer_bytes != q.raw.consumer_bytes)
      return false;
  }
  return true;
}
auto checked_plan(const PilotCaptureDefinition& definition,
                  const LoadedPilotSourcePair& sources, c::PreparedPilotDataView view)
    -> c::NativePilotCapturePlan {
  need(view.plan && same_data(*view.plan, definition.data_plan()),
       "Stage18 shared context differs from capture definition");
  auto plan = definition.metadata_plan();
  plan.capture.shared = view;
  plan.capture.scheduled.deadlines = {sources.deadlines[0U], sources.deadlines[1U]};
  need(same_layout(c::native_pilot_layout(plan), definition.expected_layout()),
       "Stage18 bound capture layout differs from exact metadata");
  return plan;
}
} // namespace

struct PilotCaptureDefinition::State final {
  c::NativePilotCapturePlan plan;
  c::MappedPilotDataPlan data;
  std::array<PilotCaptureSource, 2U> sources;
  std::size_t block, context;
  PilotFamilyProfile profile;
  std::vector<platform::HardwarePrefetchMsrValue> prestate;
  std::vector<std::string> paths;
  c::NativePilotCaptureLayout layout;
};

auto PilotCaptureDefinition::create(c::NativePilotCapturePlan plan,
                                    c::MappedPilotDataPlan data,
                                    std::array<PilotCaptureSource, 2U> sources,
                                    std::size_t block, std::size_t context,
                                    PilotFamilyProfile profile)
    -> protocol::Result<std::shared_ptr<const PilotCaptureDefinition>> {
  using Result = protocol::Result<std::shared_ptr<const PilotCaptureDefinition>>;
  try {
    need(profile == PilotFamilyProfile::full_qhcb8 ||
             profile == PilotFamilyProfile::exploratory_demo360,
         "Stage18 capture profile invalid");
    need(block < (profile == PilotFamilyProfile::exploratory_demo360 ? 2U : 8U) &&
             context < 18U && c::pilot_context_index(data.key) == context / 3U,
         "Stage18 capture context is outside its declared block/context");
    const auto& producer = plan.controls.workers.producer_stack;
    const auto& consumer = plan.controls.workers.consumer_stack;
    need(producer.owner_cpu != consumer.owner_cpu &&
             plan.controls.controller_stack.owner_cpu != producer.owner_cpu &&
             plan.controls.controller_stack.owner_cpu != consumer.owner_cpu &&
             ((producer.requested_node == consumer.requested_node) ==
              (data.key.placement == protocol::Placement::near)),
         "Stage18 capture worker placement contradicts its requested context");
    for (std::size_t i = 0U; i < 2U; ++i) {
      const auto& s = sources[i];
      const auto& p = plan.capture.scheduled.phases[i];
      need(!s.artifact_id.empty() && s.artifact_id.size() <= 256U &&
               s.artifact_id == p.schedule_id.value() &&
               s.canonical_sha256.size() == 64U &&
               std::all_of(s.canonical_sha256.begin(), s.canonical_sha256.end(),
                           [](char ch) {
                             return (ch >= '0' && ch <= '9') ||
                                    (ch >= 'a' && ch <= 'f');
                           }) &&
               s.offered_count == p.offered_count &&
               s.origin_ticks == p.source_origin_ticks &&
               s.horizon_ticks == p.source_horizon_ticks,
           "Stage18 capture original source binding differs");
    }
    auto state = std::make_shared<State>(State{std::move(plan),
                                               std::move(data),
                                               std::move(sources),
                                               block,
                                               context,
                                               profile,
                                               {},
                                               {},
                                               {}});
    auto& controls = state->plan.controls;
    state->prestate.assign(controls.hardware_prestate.begin(),
                           controls.hardware_prestate.end());
    controls.hardware_prestate = state->prestate;
    state->paths.reserve(controls.environment_sources.size());
    for (const auto& source : controls.environment_sources)
      state->paths.emplace_back(source.path);
    for (std::size_t i = 0U; i < state->paths.size(); ++i)
      controls.environment_sources[i].path = state->paths[i];
    // The generic prospective seam rejects live shared views and inline sources.
    state->layout = c::prospective_native_pilot_layout(state->plan, state->data);
    auto definition = std::unique_ptr<PilotCaptureDefinition>(
        new PilotCaptureDefinition(std::move(state)));
    return Result::success(
        std::shared_ptr<const PilotCaptureDefinition>(std::move(definition)));
  } catch (const std::exception& e) {
    return failure<std::shared_ptr<const PilotCaptureDefinition>>(e);
  }
}
auto PilotCaptureDefinition::metadata_plan() const -> c::NativePilotCapturePlan {
  need(state_ != nullptr, "moved-from Stage18 capture definition");
  return state_->plan;
}
auto PilotCaptureDefinition::data_plan() const -> const c::MappedPilotDataPlan& {
  need(state_ != nullptr, "moved-from Stage18 capture definition");
  return state_->data;
}
auto PilotCaptureDefinition::expected_layout() const
    -> const c::NativePilotCaptureLayout& {
  need(state_ != nullptr, "moved-from Stage18 capture definition");
  return state_->layout;
}
auto PilotCaptureDefinition::sources() const
    -> const std::array<PilotCaptureSource, 2U>& {
  need(state_ != nullptr, "moved-from Stage18 capture definition");
  return state_->sources;
}
auto PilotCaptureDefinition::profile() const -> PilotFamilyProfile {
  need(state_ != nullptr, "moved-from Stage18 capture definition");
  return state_->profile;
}
auto PilotCaptureDefinition::block_ordinal() const -> std::size_t {
  need(state_ != nullptr, "moved-from Stage18 capture definition");
  return state_->block;
}
auto PilotCaptureDefinition::context_ordinal() const -> std::size_t {
  need(state_ != nullptr, "moved-from Stage18 capture definition");
  return state_->context;
}

auto prepare_pilot_capture(std::shared_ptr<const PilotCaptureDefinition> definition,
                           const PilotSourcePairPlan& plan,
                           std::span<const int> reserved)
    -> protocol::Result<OwnedPilotCapture> {
  try {
    need(definition && plan.profile == definition->profile() &&
             plan.block_ordinal == definition->block_ordinal() &&
             plan.context_ordinal == definition->context_ordinal(),
         "Stage18 capture/source pair context differs");
    for (std::size_t i = 0U; i < 2U; ++i) {
      const auto& a = definition->sources()[i];
      const auto& b = plan.phases[i];
      need(a.artifact_id == b.artifact_id && a.canonical_sha256 == b.canonical_sha256 &&
               a.offered_count == b.offered_count && a.origin_ticks == b.origin_ticks &&
               a.horizon_ticks == b.horizon_ticks,
           "Stage18 capture/source pair original binding differs");
    }
    auto loaded = load_pilot_source_pair(plan, reserved);
    if (!loaded)
      return protocol::Result<OwnedPilotCapture>::failure(loaded.errors());
    OwnedPilotCapture result;
    result.definition_ = std::move(definition);
    result.sources_ = std::move(loaded.value());
    return protocol::Result<OwnedPilotCapture>::success(result);
  } catch (const std::exception& e) {
    return failure<OwnedPilotCapture>(e);
  }
}
auto OwnedPilotCapture::bind(c::PreparedPilotDataView view) const
    -> protocol::Result<BoundPilotCapture> {
  try {
    need(definition_ && sources_, "moved-from or empty Stage18 owned capture");
    static_cast<void>(checked_plan(*definition_, *sources_, view));
    BoundPilotCapture result;
    result.definition_ = definition_;
    result.sources_ = sources_;
    result.shared_ = view;
    return protocol::Result<BoundPilotCapture>::success(result);
  } catch (const std::exception& e) {
    return failure<BoundPilotCapture>(e);
  }
}
auto BoundPilotCapture::plan() const -> c::NativePilotCapturePlan {
  need(definition_ && sources_, "moved-from or empty Stage18 bound capture");
  return checked_plan(*definition_, *sources_, shared_);
}
auto BoundPilotCapture::definition() const -> const PilotCaptureDefinition& {
  need(definition_ && sources_, "moved-from or empty Stage18 bound capture");
  return *definition_;
}
} // namespace cpu_prefetch::runner::stage18
