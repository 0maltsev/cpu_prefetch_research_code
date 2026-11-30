#ifndef CPU_PREFETCH_RUNNER_STAGE18_PILOT_LAYOUT_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_PILOT_LAYOUT_HPP
#include "cpu_prefetch/protocol/json.hpp"
#include "cpu_prefetch/runner/stage18_pilot_capture.hpp"
namespace cpu_prefetch::runner::stage18 {
// Cold requested metadata only. No live data, worker admission or authority.
[[nodiscard]] auto describe_pilot_layouts(protocol::json::Value::Object request)
    -> protocol::Result<protocol::json::Value::Object>;
struct ExactPilotFamilyState;
class ExactPilotFamily final {
public:
  [[nodiscard]] static auto parse(protocol::json::Value::Object)
      -> protocol::Result<std::shared_ptr<const ExactPilotFamily>>;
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
