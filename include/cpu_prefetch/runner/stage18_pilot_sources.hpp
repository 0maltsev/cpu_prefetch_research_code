#ifndef CPU_PREFETCH_RUNNER_STAGE18_PILOT_SOURCES_HPP
#define CPU_PREFETCH_RUNNER_STAGE18_PILOT_SOURCES_HPP
#include "cpu_prefetch/protocol/validation.hpp"
#include <array>
#include <cstdint>
#include <memory>
#include <span>
#include <string>
#include <vector>

namespace cpu_prefetch::runner::stage18 {
enum class PilotFamilyProfile : std::uint8_t { full_qhcb8, exploratory_demo360 };
struct PilotSourcePhase final {
  std::string artifact_id, canonical_sha256;
  std::uint64_t offered_count, origin_ticks, horizon_ticks;
  int descriptor;
};
struct PilotSourcePairPlan final {
  std::size_t block_ordinal, context_ordinal;
  std::array<PilotSourcePhase, 2U> phases;
  std::uint64_t maximum_vector_bytes, deadline_monotonic_ns;
  PilotFamilyProfile profile{PilotFamilyProfile::full_qhcb8};
};
struct LoadedPilotSourcePair final {
  std::array<std::vector<std::uint64_t>, 2U> deadlines;
};
// Cold structural/hash loading only. The parent separately authenticates D413
// provenance and owns the borrowed descriptors. No mappings, hardware or workers.
// Sharing the result avoids another full-vector copy through Result::success.
[[nodiscard]] auto load_pilot_source_pair(const PilotSourcePairPlan&,
                                          std::span<const int> reserved_descriptors)
    -> protocol::Result<std::shared_ptr<const LoadedPilotSourcePair>>;
} // namespace cpu_prefetch::runner::stage18
#endif
