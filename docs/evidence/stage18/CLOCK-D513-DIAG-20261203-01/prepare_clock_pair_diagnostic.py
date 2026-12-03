"""Expose the unchanged collector's cross-core subconditions, without authority."""
from pathlib import Path
root=Path('/home/omaltsev/research/cpu_prefetch_research_code/build/stage18-clock-diagnostic-20261203')
source=(root/'diagnostic.cpp').read_text().split('\nint main() {')[0]
source=source.replace('std::array<std::string, 2> diagnostic_reports;',
    'std::array<std::string, 2> diagnostic_reports;\nstd::array<std::vector<std::uint64_t>, 2> diagnostic_window_starts;')
source=source.replace('  const auto producer_windows = producer_to_consumer.windows();',
    '  diagnostic_window_starts[0] = producer_to_consumer.starts;\n  diagnostic_window_starts[1] = consumer_to_producer.starts;\n  const auto producer_windows = producer_to_consumer.windows();')
source+='''
void direction_report(const cpu_prefetch::timing::CrossCoreDirectionEvidence& direction, std::size_t side) {
  const auto& starts = cpu_prefetch::qualification::diagnostic_window_starts[side];
  std::cout << "{\\"passes\\":" << direction.passes
            << ",\\"actual_window_span_ns\\":" << starts.back() - starts.front()
            << ",\\"span_passes\\":" << direction.window_span_passes
            << ",\\"interval_limits_pass\\":" << direction.interval_limits_pass
            << ",\\"midpoint_drift_passes\\":" << direction.midpoint_drift_passes
            << ",\\"midpoint_range_twice_picoseconds\\":" << direction.midpoint_range_twice_picoseconds
            << ",\\"causal_regressions\\":" << direction.causal_regressions
            << ",\\"windows\\":[";
  bool first = true;
  for (const auto& window : direction.windows) {
    if (!first) std::cout << ',';
    first = false;
    std::cout << "{\\"lower_ps\\":" << window.lower_picoseconds
              << ",\\"upper_ps\\":" << window.upper_picoseconds
              << ",\\"width_ps\\":" << window.width_picoseconds
              << ",\\"midpoint_twice_ps\\":" << window.midpoint_twice_picoseconds
              << ",\\"nonempty\\":" << window.interval_nonempty
              << ",\\"bounds_pass\\":" << window.bounds_pass
              << ",\\"width_pass\\":" << window.width_pass << '}';
  }
  std::cout << "]}";
}
int main() {
  using namespace cpu_prefetch::qualification;
  const auto result = run_clock_pair_qualification({0, 1}, kAcceptedClockPairQualificationCounts);
  std::cout << "{\\"diagnostic_only\\":true,\\"qualification_authority\\":false,\\"complete\\":" << result.complete
            << ",\\"per_core\\":[" << diagnostic_reports[0] << ',' << diagnostic_reports[1] << ']';
  if (result.cross_core) {
    std::cout << ",\\"forward\\":";
    direction_report(result.cross_core->producer_to_consumer, 0);
    std::cout << ",\\"reverse\\":";
    direction_report(result.cross_core->consumer_to_producer, 1);
  }
  std::cout << "}\\n";
  return result.complete ? 0 : 1;
}
'''
(root/'pair-diagnostic.cpp').write_text(source)
