#ifndef CPU_PREFETCH_RUNNER_STAGE18_PILOT_PUBLICATION_DETAIL_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_PILOT_PUBLICATION_DETAIL_HPP
#include "cpu_prefetch/calibration/native_pilot_capture.hpp"
#include "cpu_prefetch/runner/stage17_fixed_action.hpp"
namespace cpu_prefetch::runner::stage18::detail {
// Internal typed serializer. The Stage18 entry performs all binding/work/quota
// preflights. No measurement, authority or validity is provided by this helper.
auto capture_payloads(stage17::ArtifactSink&, const std::string&,
                      const calibration::NativePilotPublicationView&)
    -> protocol::json::Value::Object;
} // namespace cpu_prefetch::runner::stage18::detail
#endif
