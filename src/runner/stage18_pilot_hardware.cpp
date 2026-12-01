#include "cpu_prefetch/runner/stage18_pilot_hardware.hpp"
#include <algorithm>

namespace cpu_prefetch::runner::stage18 {
namespace {
void need(bool ok, const char* message) {
  if (!ok)
    throw std::invalid_argument(message);
}
auto values(std::span<const platform::HardwarePrefetchMsrValue> a,
            std::span<const platform::HardwarePrefetchMsrValue> b) -> bool {
  return std::ranges::equal(a, b);
}
} // namespace
struct PilotHardwareControl::State final {
  platform::CpuFamilyModel identity;
  std::vector<platform::HardwarePrefetchMsrValue> prestate;
  std::vector<std::uint32_t> cpus;
  std::array<protocol::RequestedHardwareState, 16U> states{};
  std::array<PilotPlotHardwareRecord, 16U> records;
  std::string declaration, request;
  platform::SystemPosixFileOperations writer_files, verifier_files;
  platform::LinuxHardwarePrefetchMsrBackend writer, verifier;
  std::unique_ptr<platform::HardwarePrefetchWholePlotControl> control;
  std::size_t attempted{0U}, restored{0U}, plot_count{16U};
  bool active{false}, failed{false};
  State(platform::CpuFamilyModel model,
        std::span<const platform::HardwarePrefetchMsrValue> original,
        std::span<const std::uint32_t> accepted)
      : identity(model), prestate(original.begin(), original.end()),
        cpus(accepted.begin(), accepted.end()),
        writer(writer_files, platform::FixedMsrAccess::read_write, cpus),
        verifier(verifier_files, platform::FixedMsrAccess::read_only, cpus) {
    for (auto& r : records) {
      r.apply_readbacks.reserve(prestate.size());
      r.restore_readbacks.reserve(prestate.size());
      r.independent_restore_observations.reserve(prestate.size());
    }
  }
};
PilotHardwareControl::PilotHardwareControl(std::unique_ptr<State> s)
    : state_(std::move(s)) {}
PilotHardwareControl::~PilotHardwareControl() noexcept { static_cast<void>(restore()); }
auto PilotHardwareControl::create(const ExactPilotFamily& family)
    -> protocol::Result<std::shared_ptr<PilotHardwareControl>> {
  try {
    const auto first = family.definition(0U);
    need(first.has_value(), "missing original Stage18 definition");
    const auto plan = first.value()->metadata_plan();
    const auto& controls = plan.controls;
    need(controls.hardware_identity ==
             platform::CpuFamilyModel{platform::kIntelFamily6, platform::kIntelModel3E},
         "Stage18 stand hardware mapping differs");
    const auto mapping =
        platform::find_hardware_prefetch_mapping(controls.hardware_identity);
    if (!mapping.has_value() || !mapping->control_cpus.has_value())
      throw std::invalid_argument("unresolved Stage18 control CPUs");
    const auto accepted = mapping->control_cpus.value();
    need(!accepted.empty(), "empty Stage18 control CPU mapping");
    need(controls.hardware_prestate.size() == accepted.size() &&
             std::equal(controls.hardware_prestate.begin(),
                        controls.hardware_prestate.end(), accepted.begin(),
                        [](const auto& value, auto cpu) { return value.cpu == cpu; }),
         "canonical mapped CPU order required");
    need(std::ranges::all_of(controls.hardware_prestate,
                             [](const auto& value) {
                               return (value.value &
                                       platform::kHardwarePrefetchDisableMask) == 0U;
                             }),
         "Stage18 H0 baseline must enable all hardware prefetch controls");
    const auto baseline = platform::make_hardware_prefetch_plan(
        controls.hardware_identity, protocol::RequestedHardwareState::h0,
        controls.hardware_prestate);
    need(baseline.has_value() && !baseline.value().mutating,
         "invalid complete H0 prestate");
    auto state = std::make_unique<State>(controls.hardware_identity,
                                         controls.hardware_prestate, accepted);
    state->plot_count = family.shape().plots;
    state->declaration = *family.report().at("declaration_sha256").as_string();
    state->request = *family.report().at("native_request_sha256").as_string();
    for (std::size_t i = 0U; i < family.shape().captures; ++i) {
      const auto definition = family.definition(i);
      need(definition.has_value(), "missing Stage18 definition");
      const auto p = definition.value()->metadata_plan();
      const auto plot = i / 90U;
      if (i % 90U == 0U)
        state->states[plot] = p.controls.hardware_state;
      need(p.controls.hardware_identity == state->identity &&
               values(p.controls.hardware_prestate, state->prestate) &&
               p.controls.hardware_state == state->states[plot] &&
               p.software_prefetch_mapping_id == plan.software_prefetch_mapping_id,
           "inconsistent Stage18 whole-plot hardware contract");
    }
    return protocol::Result<std::shared_ptr<PilotHardwareControl>>::success(
        std::shared_ptr<PilotHardwareControl>(
            new PilotHardwareControl(std::move(state))));
  } catch (const std::exception& e) {
    return protocol::Result<std::shared_ptr<PilotHardwareControl>>::failure(
        {protocol::ErrorCategory::cross_field, "$stage18/hardware",
         "S18-HARDWARE-CONTRACT", e.what()});
  }
}
auto PilotHardwareControl::enter(std::size_t ordinal) noexcept -> bool {
  auto& s = *state_;
  if (s.failed || s.active || ordinal != s.restored || ordinal >= s.plot_count) {
    s.failed = true;
    return false;
  }
  s.active = true;
  ++s.attempted;
  auto& r = s.records[ordinal];
  r.ordinal = ordinal;
  r.requested_state = s.states[ordinal];
  try {
    // Fresh control per plot: readback vectors must not accumulate across plots.
    s.control = std::make_unique<platform::HardwarePrefetchWholePlotControl>(
        s.identity, s.prestate,
        platform::HardwarePrefetchControlBackends{s.writer, s.verifier});
    const auto observed = platform::read_x86_family_model();
    r.identity_verified = observed && observed.value() == s.identity;
    if (!r.identity_verified) {
      s.failed = true;
      return false;
    }
    r.entry_succeeded = s.control->enter(observed.value(), r.requested_state);
    const auto readback = s.control->apply_readback();
    r.apply_readbacks.assign(readback.begin(), readback.end());
    if (!r.entry_succeeded)
      s.failed = true;
    return r.entry_succeeded;
  } catch (...) {
    s.failed = true;
    return false;
  }
}
auto PilotHardwareControl::observe_h0() noexcept -> PilotBaselineObservation {
  auto& s = *state_;
  PilotBaselineObservation out;
  if (s.active || s.failed) {
    s.failed = true;
    return out;
  }
  try {
    out.cpus.reserve(s.prestate.size());
    const auto identity = platform::read_x86_family_model();
    out.identity_verified = identity && identity.value() == s.identity;
    if (!out.identity_verified) {
      s.failed = true;
      return out;
    }
    bool ok = true;
    for (const auto& expected : s.prestate) {
      std::optional<std::uint64_t> value;
      try {
        const auto actual = s.verifier.read(expected.cpu);
        if (actual)
          value = actual.value();
      } catch (...) {
        value.reset();
      }
      ok = ok && value && *value == expected.value;
      out.cpus.push_back({expected.cpu, expected.value, value});
    }
    out.verified = ok;
  } catch (...) {
    out.verified = false;
  }
  s.failed = s.failed || !out.verified;
  return out;
}
auto PilotHardwareControl::restore() noexcept -> bool {
  auto& s = *state_;
  if (!s.active)
    return s.attempted > 0U && s.records[s.attempted - 1U].restoration_verified;
  auto& r = s.records[s.attempted - 1U];
  r.restoration_attempted = true;
  bool ok = r.identity_verified && s.control;
  if (r.identity_verified && s.control) {
    ok = s.control->leave();
    try {
      const auto readback = s.control->restore_readback();
      r.restore_readbacks.assign(readback.begin(), readback.end());
    } catch (...) {
      ok = false;
    }
    // This final read is separate from the control's own verification. Continue
    // through all CPUs after any error; never manufacture a value for a failure.
    for (const auto& expected : s.prestate) {
      std::optional<std::uint64_t> value;
      try {
        const auto actual = s.verifier.read(expected.cpu);
        if (actual)
          value = actual.value();
      } catch (...) {
        value.reset(); // A failed observation stays unknown; later CPUs still run.
      }
      ok = ok && value && *value == expected.value;
      try {
        r.independent_restore_observations.push_back(
            {expected.cpu, expected.value, value});
      } catch (...) {
        ok = false;
      }
    }
  }
  r.restoration_verified = ok;
  s.active = false;
  if (ok)
    ++s.restored;
  else
    s.failed = true;
  return ok;
}
auto PilotHardwareControl::records() const noexcept
    -> std::span<const PilotPlotHardwareRecord> {
  return std::span(state_->records).first(state_->attempted);
}
auto PilotHardwareControl::failed() const noexcept -> bool { return state_->failed; }
auto PilotHardwareControl::complete() const noexcept -> bool {
  return !state_->failed && !state_->active && state_->restored == state_->plot_count;
}
auto PilotHardwareControl::declaration_sha256() const noexcept -> std::string_view {
  return state_->declaration;
}
auto PilotHardwareControl::exact_request_sha256() const noexcept -> std::string_view {
  return state_->request;
}
} // namespace cpu_prefetch::runner::stage18
