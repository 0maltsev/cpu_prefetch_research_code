#ifndef CPU_PREFETCH_RUNNER_STAGE18_NATIVE_WORKER_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_NATIVE_WORKER_HPP
#include "cpu_prefetch/runner/stage18_directory_sink.hpp"
#include "cpu_prefetch/runner/stage18_native_session.hpp"

namespace cpu_prefetch::runner::stage18 {
inline constexpr std::string_view kPilotNativeWorkerProfile =
    "STAGE18-QHCB8-ENCODED-NATIVE-WORKER-v1";
inline constexpr std::string_view kDemoNativeWorkerProfile =
    "STAGE18-DEMO360-ENCODED-NATIVE-WORKER-v1";
// Test-only implementations are linked into a different executable. Production
// constructs LinuxPilotNativeWorkerOperations directly; no runtime selector.
class PilotNativeWorkerOperations {
public:
  virtual ~PilotNativeWorkerOperations() = default;
  virtual auto synthetic_test_only() const noexcept -> bool = 0;
  virtual auto execute(PilotNativeSessionInput, const PilotNativeSessionChannels&,
                       PilotEncodedCustodyBinding, stage17::ArtifactSink&)
      -> protocol::Result<PilotNativeSessionResult> = 0;
};
class LinuxPilotNativeWorkerOperations final : public PilotNativeWorkerOperations {
public:
  auto synthetic_test_only() const noexcept -> bool override { return false; }
  auto execute(PilotNativeSessionInput, const PilotNativeSessionChannels&,
               PilotEncodedCustodyBinding, stage17::ArtifactSink&)
      -> protocol::Result<PilotNativeSessionResult> override;
};
// Qualified parent verifies the actual scoped admission before minting the sealed
// context and before sending the one-shot authenticated start grant. This worker
// binds actual self/boot/output/parent, original window and exact request/program.
// No shared mappings, hardware or capture run before that start grant.
auto run_pilot_native_worker(int argc, char** argv, PilotNativeWorkerOperations&)
    -> int;
} // namespace cpu_prefetch::runner::stage18
#endif
