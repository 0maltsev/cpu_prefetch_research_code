#ifndef CPU_PREFETCH_STAGE18_JOIN_NATIVE_V1_HPP
#define CPU_PREFETCH_STAGE18_JOIN_NATIVE_V1_HPP
#include <cstddef>
#include <cstdint>

struct CpuPrefetchJoinBatchV1 {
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

extern "C" std::size_t cpu_prefetch_stage18_join_abi_v1(std::size_t field) noexcept;
extern "C" int cpu_prefetch_stage18_join_v1(CpuPrefetchJoinBatchV1* batch) noexcept;

#endif
