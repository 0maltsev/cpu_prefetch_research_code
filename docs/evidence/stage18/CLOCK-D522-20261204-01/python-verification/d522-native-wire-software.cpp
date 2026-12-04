#include "cpu_prefetch/qualification/q15_clock_pair_qualification.hpp"
#include <iostream>

int main() {
  namespace q = cpu_prefetch::qualification;
  namespace t = cpu_prefetch::timing;
  q::ClockPairQualificationResult r{};
  r.policy = t::CrossCoreQualificationPolicy::demo_tail_only;
  r.producer_pinned = r.consumer_pinned = true;
  const t::PerCoreQualificationEvidence e{
      {10000000, 0, 0, 1000, 12000000, 12000000, true, false, false},
      true, true, true, false};
  r.producer_per_core = r.consumer_per_core = e;
  t::CrossCoreDirectionEvidence d{};
  for (auto& w : d.windows) w = {-70000, 70000, 140000, 0, true, true, true};
  d.exchange_count_per_window = 100000;
  d.accepted_policy_sample_count = d.window_span_passes = d.interval_limits_pass =
      d.midpoint_drift_passes = d.limits_pass = d.passes = true;
  r.cross_core = r.strict_cross_core = t::CrossCorePairEvidence{d, d, true};
  r.producer_to_consumer_window_starts_nanoseconds = {0, 30000000000, 60000000000};
  r.consumer_to_producer_window_starts_nanoseconds = r.producer_to_consumer_window_starts_nanoseconds;
  r.complete = r.passes = true;
  r.strict_pair_passed = false;
  auto raw = q::serialize_clock_pair_raw("near", {0, 1}, r);
  if (!raw) return 1;
  std::cout << "{\"synthetic_fixture_only\":true,\"qualification_authority\":false,\"raw\":" << *raw << "}\n";
}
