#ifndef CPU_PREFETCH_RUNNER_STAGE18_PILOT_PUBLICATION_DETAIL_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_PILOT_PUBLICATION_DETAIL_HPP
#include "cpu_prefetch/runner/stage18_pilot_publication.hpp"
namespace cpu_prefetch::runner::stage18::detail {
// Internal typed serializer. The Stage18 entry performs all binding/work/quota
// preflights. No measurement, authority or validity is provided by this helper.
auto capture_payloads(stage17::ArtifactSink&, const std::string&,
                      const calibration::NativePilotPublicationView&)
    -> protocol::json::Value::Object;
struct PublicationJournal final {
  std::vector<stage17::ArtifactBinding> verified;
  std::size_t write_attempts{0U};
  bool unconfirmed_write_may_exist{false};
};
// Throws before any worker/hardware or publication. Uses the exact same binding
// checks as publication and reserves maximum raw capacity, node and control bytes.
void preflight_pilot_worker(const BoundPilotCapture&, const PilotPublicationBinding&,
                            PilotPublicationLimits);
auto publish_pilot_capture_tracked(stage17::ArtifactSink&, const BoundPilotCapture&,
                                   const PilotPublicationBinding&,
                                   const calibration::NativePilotPublicationView&,
                                   PilotPublicationLimits, PublicationJournal&)
    -> protocol::Result<std::vector<stage17::ArtifactBinding>>;
} // namespace cpu_prefetch::runner::stage18::detail
#endif
