#include "../tools/stage18_reconcile_native_v1.hpp"
#include <array>
#include <cstddef>
#include <cstdint>
#include <cstring>
#include <gtest/gtest.h>
#include <limits>

namespace {
using U = std::uint64_t;
void word(unsigned char* p, U value) {
  for (std::size_t i = 0U; i < 8U; ++i)
    p[i] = static_cast<unsigned char>((value >> (8U * i)) & 255U);
}
struct Fixture final {
  std::array<unsigned char, 8U> prefix{1U, 0U, 0U, 0U, 'G', 0U, 0U, 0U};
  std::array<unsigned char, 256U> producer{};
  std::array<unsigned char, 88U> consumer{};
  std::array<unsigned char, 400U> output{};
  std::array<U, 2U> schedule{6000U, 7000U}, order{1U, 0U}, payload{77U, 88U},
      latencies{};
  CpuPrefetchRawBatchV1 b{};
  Fixture() {
    constexpr std::array<U, 15U> p0{0U,      1U,      101000U, 1101U,   101000U,
                                    1102U,   102000U, 1103U,   103000U, 1104U,
                                    104000U, 1105U,   105000U, 0U,      15U};
    constexpr std::array<U, 15U> p1{1U,    0U,      102000U, 1105U,   105000U,
                                    1106U, 106000U, 1107U,   107000U, 0U,
                                    0U,    1109U,   109000U, 0U,      1U};
    constexpr std::array<U, 10U> q0{0U,      1U,    1105U,   105000U, 1106U,
                                    106000U, 1107U, 107000U, 1108U,   108000U};
    for (std::size_t row = 0U; row < 2U; ++row) {
      auto* out = producer.data() + row * 128U;
      std::memcpy(out, prefix.data(), 8U);
      for (std::size_t i = 0U; i < 15U; ++i)
        word(out + 8U + i * 8U, row ? p1[i] : p0[i]);
    }
    std::memcpy(consumer.data(), prefix.data(), 8U);
    for (std::size_t i = 0U; i < 10U; ++i)
      word(consumer.data() + 8U + i * 8U, q0[i]);
    b.join = {producer.data(),
              producer.size(),
              consumer.data(),
              consumer.size(),
              prefix.data(),
              prefix.size(),
              output.data(),
              output.size(),
              0U,
              0U,
              0U,
              0U,
              0U};
    b.schedule = schedule.data();
    b.schedule_count = 2U;
    b.order = order.data();
    b.payloads = payload.data();
    b.record_count = 2U;
    b.origin_ns = 1000U;
    b.start = 100000U;
    b.duration = 1000000000000U;
    b.drain = b.start + b.duration + 100000U;
    b.source_origin = 5000U;
    b.previous_producer = b.previous_consumer = b.previous_due = b.start;
    b.checksum = 3U;
    b.latencies = reinterpret_cast<unsigned char*>(latencies.data());
    b.latency_bytes = sizeof(latencies);
    b.measurement = 1U;
  }
};
TEST(Stage18RawNative, ExactIndependentGoldenAndFullObservationAreRetained) {
  Fixture f;
  ASSERT_EQ(cpu_prefetch_stage18_reconcile_v1(&f.b), 0);
  EXPECT_EQ(f.b.join.used_producer, 2U);
  EXPECT_EQ(f.b.join.used_consumer, 1U);
  EXPECT_EQ(f.b.join.written, 1U);
  EXPECT_EQ(f.b.full_count, 1U);
  EXPECT_EQ(f.b.checksum, UINT64_C(5262632151784887897));
  EXPECT_EQ(f.latencies[0], 7000U);
  EXPECT_EQ(f.b.previous_producer, 109000U);
  EXPECT_EQ(f.b.previous_consumer, 108000U);
  constexpr std::array<U, 24U> expected{
      0U,      0U,      1U,      0U,      0U,      101000U, 101000U, 102000U,
      103000U, 104000U, 105000U, 105000U, 106000U, 107000U, 108000U, 0U,
      1000U,   2000U,   3000U,   2000U,   2000U,   2000U,   1000U,   7000U};
  std::array<unsigned char, 200U> bytes{};
  std::memcpy(bytes.data(), f.prefix.data(), 8U);
  for (std::size_t i = 0U; i < expected.size(); ++i)
    word(bytes.data() + 8U + i * 8U, expected[i]);
  EXPECT_EQ(std::memcmp(bytes.data(), f.output.data(), bytes.size()), 0);
}
TEST(Stage18RawNative, EveryPrimaryObservationWordMutationRejects) {
  for (std::size_t row = 0U; row < 2U; ++row)
    for (std::size_t column = 0U; column < 15U; ++column) {
      Fixture f;
      f.producer[row * 128U + 8U + column * 8U] ^= 1U;
      EXPECT_NE(cpu_prefetch_stage18_reconcile_v1(&f.b), 0) << row << ":" << column;
    }
  for (std::size_t column = 0U; column < 10U; ++column) {
    Fixture f;
    f.consumer[8U + column * 8U] ^= 1U;
    EXPECT_NE(cpu_prefetch_stage18_reconcile_v1(&f.b), 0) << column;
  }
}
TEST(Stage18RawNative, GeometryOverflowAliasAndIndexBoundsRejectBeforeUnsafeAccess) {
  EXPECT_EQ(cpu_prefetch_stage18_reconcile_v1(nullptr), 1);
  for (unsigned int kind = 0U; kind < 9U; ++kind) {
    Fixture f;
    switch (kind) {
    case 0U:
      f.b.record_count = 0U;
      break;
    case 1U:
      f.b.record_count = 1U;
      break;
    case 2U:
      f.b.schedule = nullptr;
      break;
    case 3U:
      f.b.join.output = reinterpret_cast<unsigned char*>(&f.b);
      break;
    case 4U:
      f.b.latencies = f.producer.data();
      break;
    case 5U:
      f.b.schedule_count = std::numeric_limits<std::size_t>::max();
      break;
    case 6U:
      f.b.join.producer_bytes = std::numeric_limits<std::size_t>::max();
      break;
    case 7U:
      f.b.duration = std::numeric_limits<U>::max();
      break;
    case 8U:
      f.b.latency_bytes = 0U;
      break;
    default:
      break;
    }
    EXPECT_NE(cpu_prefetch_stage18_reconcile_v1(&f.b), 0) << kind;
  }
}
TEST(Stage18RawNative, SourceTranslationAndPayloadChecksumRemainSeparateChecks) {
  {
    Fixture f;
    ++f.schedule[0];
    EXPECT_NE(cpu_prefetch_stage18_reconcile_v1(&f.b), 0);
  }
  {
    Fixture f;
    f.order[0] = 0U;
    EXPECT_NE(cpu_prefetch_stage18_reconcile_v1(&f.b), 0);
  }
  Fixture a, b;
  b.payload[1] ^= 1U;
  ASSERT_EQ(cpu_prefetch_stage18_reconcile_v1(&a.b), 0);
  ASSERT_EQ(cpu_prefetch_stage18_reconcile_v1(&b.b), 0);
  EXPECT_NE(a.b.checksum,
            b.b.checksum); // Caller compares the final full-drain checksum.
}
TEST(Stage18RawNative, WarmupSuppliesNoNumericalLatencyAndMalformedStateStops) {
  Fixture f;
  f.b.measurement = 0U;
  f.latencies = {991U, 992U};
  ASSERT_EQ(cpu_prefetch_stage18_reconcile_v1(&f.b), 0);
  EXPECT_EQ(f.latencies[0], 991U);
  EXPECT_EQ(f.latencies[1], 992U);
  Fixture bad;
  bad.b.full_count = 1U;
  EXPECT_NE(cpu_prefetch_stage18_reconcile_v1(&bad.b), 0);
  EXPECT_EQ(cpu_prefetch_stage18_reconcile_marker_v1(), UINT64_C(0x5331385241575631));
  EXPECT_EQ(cpu_prefetch_stage18_reconcile_abi_v1(0U), sizeof(CpuPrefetchRawBatchV1));
}
} // namespace
