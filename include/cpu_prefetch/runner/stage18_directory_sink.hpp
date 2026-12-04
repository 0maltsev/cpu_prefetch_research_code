#ifndef CPU_PREFETCH_RUNNER_STAGE18_DIRECTORY_SINK_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_DIRECTORY_SINK_HPP
#include "cpu_prefetch/runner/stage17_fixed_action.hpp"
#include <atomic>
#include <memory>
#include <mutex>
#include <optional>
#include <thread>

namespace cpu_prefetch::runner::stage18 {
struct PilotDirectorySinkLimits final {
  std::uint64_t maximum_artifact_bytes, total_bytes, maximum_files, reserve_bytes,
      deadline_monotonic_ns;
};
// Cold publication only. Owns one pinned directory, never a persistent original
// reader/writer or mapping. No admission, archive, release, checkpoint or dispatch
// authority. The qualified caller binds the original pathname to this directory.
class PilotDirectorySink final : public stage17::ArtifactSink {
public:
  [[nodiscard]] static auto create(int directory_fd, PilotDirectorySinkLimits)
      -> protocol::Result<std::shared_ptr<PilotDirectorySink>>;
  // Cold capture callbacks run on a different owned thread. Calls remain
  // process-bound and serialized; competing calls never wait or change a writer.
  [[nodiscard]] static auto create_serialized(int directory_fd,
                                              PilotDirectorySinkLimits)
      -> protocol::Result<std::shared_ptr<PilotDirectorySink>>;
  ~PilotDirectorySink() noexcept override;
  auto publish(stage17::ArtifactPayload)
      -> protocol::Result<stage17::ArtifactBinding> override;
  [[nodiscard]] auto failed() const noexcept -> bool {
    return failed_.load(std::memory_order_relaxed);
  }

private:
  static auto create_impl(int, PilotDirectorySinkLimits, bool serialized)
      -> protocol::Result<std::shared_ptr<PilotDirectorySink>>;
  PilotDirectorySink(int, PilotDirectorySinkLimits, bool serialized);
  void guard();
  int directory_, pid_;
  std::thread::id thread_;
  std::uint64_t device_, inode_, used_{0U}, files_{0U};
  PilotDirectorySinkLimits limits_;
  const bool serialized_;
  std::recursive_mutex publication_;
  std::optional<std::uint64_t> last_;
  std::atomic_bool failed_{false};
  bool busy_{false};
};
} // namespace cpu_prefetch::runner::stage18
#endif
