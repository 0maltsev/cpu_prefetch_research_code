#ifndef CPU_PREFETCH_STAGE18_RECONCILE_NATIVE_V1_HPP
#define CPU_PREFETCH_STAGE18_RECONCILE_NATIVE_V1_HPP
#include "stage18_join_native_v1.hpp"
struct CpuPrefetchRawBatchV1 final {
  CpuPrefetchJoinBatchV1 join;
  const std::uint64_t* schedule;
  std::size_t schedule_count;
  const std::uint64_t* order;
  const std::uint64_t* payloads;
  std::size_t record_count;
  std::uint64_t origin_ns, start, duration, drain, source_origin;
  std::uint64_t previous_producer, previous_consumer, previous_due;
  std::uint64_t full_count, checksum;
  unsigned char* latencies;
  std::size_t latency_bytes;
  std::uint32_t measurement;
};
extern "C" auto cpu_prefetch_stage18_reconcile_marker_v1() noexcept -> std::uint64_t;
extern "C" auto cpu_prefetch_stage18_reconcile_abi_v1(std::size_t) noexcept
    -> std::size_t;
extern "C" auto cpu_prefetch_stage18_reconcile_v1(CpuPrefetchRawBatchV1*) noexcept
    -> int;
#endif
