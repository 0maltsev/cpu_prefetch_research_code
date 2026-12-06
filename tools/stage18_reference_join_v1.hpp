#ifndef CPU_PREFETCH_STAGE18_REFERENCE_JOIN_V1_HPP
#define CPU_PREFETCH_STAGE18_REFERENCE_JOIN_V1_HPP

#include <cstddef>
#include <cstdint>

// Borrowed immutable whole-row blocks, canonical run prefix and disjoint output.
// Only the final three fields are written. Geometry/reconciliation failure leaves
// both progress and output unchanged. Success may stop for input/output credit;
// caller advances the returned row counts and proves exact counts and both EOFs.
struct CpuPrefetchReferenceJoinBatchV1 final {
  const unsigned char* producer;
  std::size_t producer_bytes;
  const unsigned char* consumer;
  std::size_t consumer_bytes;
  const unsigned char* prefix;
  std::size_t prefix_bytes;
  unsigned char* output;
  std::size_t output_bytes;
  std::uint64_t first_offered;
  std::uint64_t first_accepted;
  std::uint64_t used_producer;
  std::uint64_t used_consumer;
  std::uint64_t written;
};

inline constexpr std::uint64_t kStage18ReferenceJoinMarkerV1 =
    UINT64_C(0x5331385245464a31);

extern "C" std::uint64_t cpu_prefetch_stage18_reference_join_marker_v1() noexcept;
extern "C" std::size_t
cpu_prefetch_stage18_reference_join_abi_v1(std::size_t field) noexcept;
extern "C" int
cpu_prefetch_stage18_reference_join_v1(CpuPrefetchReferenceJoinBatchV1*) noexcept;

#endif
