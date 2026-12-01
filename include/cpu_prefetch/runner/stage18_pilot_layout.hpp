#ifndef CPU_PREFETCH_RUNNER_STAGE18_PILOT_LAYOUT_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_PILOT_LAYOUT_HPP
#include "cpu_prefetch/protocol/json.hpp"
#include "cpu_prefetch/runner/stage18_pilot_capture.hpp"
namespace cpu_prefetch::runner::stage18 {
// Cold requested metadata only. No live data, worker admission or authority.
[[nodiscard]] auto describe_pilot_layouts(protocol::json::Value::Object request)
    -> protocol::Result<protocol::json::Value::Object>;
enum class PilotFamilyProfile : std::uint8_t { full_qhcb8, exploratory_demo360 };
struct PilotFamilyShape final {
  std::size_t blocks, captures, sources, contexts, plots;
  std::uint64_t operational_cap_ns;
  bool primary_effective_count_is_stopping;
};
[[nodiscard]] constexpr auto pilot_family_shape(PilotFamilyProfile profile)
    -> PilotFamilyShape {
  if (profile == PilotFamilyProfile::exploratory_demo360)
    return {2U, 360U, 72U, 12U, 4U, 345'600'000'000'000U, false};
  return {8U, 1440U, 288U, 48U, 16U, 604'800'000'000'000U, true};
}
struct ExactPilotFamilyState;
class ExactPilotFamily final {
public:
  [[nodiscard]] static auto parse(protocol::json::Value::Object)
      -> protocol::Result<std::shared_ptr<const ExactPilotFamily>>;
  [[nodiscard]] auto profile() const -> PilotFamilyProfile;
  [[nodiscard]] auto shape() const -> PilotFamilyShape;
  [[nodiscard]] auto report() const -> const protocol::json::Value::Object&;
  [[nodiscard]] auto definition(std::size_t ordinal) const
      -> protocol::Result<std::shared_ptr<const PilotCaptureDefinition>>;

private:
  explicit ExactPilotFamily(std::shared_ptr<const ExactPilotFamilyState> state)
      : state_(std::move(state)) {}
  std::shared_ptr<const ExactPilotFamilyState> state_;
};
} // namespace cpu_prefetch::runner::stage18
#endif
