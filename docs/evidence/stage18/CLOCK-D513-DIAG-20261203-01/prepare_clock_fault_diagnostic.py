"""Build a fixed diagnostic translation unit from the current collector."""
from pathlib import Path
import hashlib
import json

root=Path('/home/omaltsev/research/cpu_prefetch_research_code')
output=root/'build/stage18-clock-diagnostic-20261203'
output.mkdir(exist_ok=True)
origin=root/'src/qualification/q15_clock_pair_qualification.cpp'
source=origin.read_text()
source=source.replace('#include <chrono>','#include <chrono>\n#include <sys/resource.h>\n#include <sstream>\n#include <iostream>\n#include <array>')
source=source.replace('namespace detail {','std::array<std::string, 2> diagnostic_reports;\nnamespace detail {',1)
marker='  participant.preparation_complete();\n'
assert source.count(marker)==1
source=source.replace(marker,marker+'''  rusage usage_before{};
  rusage usage_after{};
  const int usage_before_status = getrusage(RUSAGE_THREAD, &usage_before);
''',1)
marker='  participant.sampling_complete();\n'
assert source.count(marker)==1
source=source.replace(marker,'''  const int usage_after_status = getrusage(RUSAGE_THREAD, &usage_after);
'''+marker+'''  std::ostringstream diagnostic;
  diagnostic << "{\\"cpu\\":" << cpu
             << ",\\"diagnostic_only\\":true,\\"qualification_authority\\":false"
             << ",\\"rusage_before_status\\":" << usage_before_status
             << ",\\"rusage_after_status\\":" << usage_after_status
             << ",\\"minor_faults\\":" << usage_after.ru_minflt - usage_before.ru_minflt
             << ",\\"major_faults\\":" << usage_after.ru_majflt - usage_before.ru_majflt
             << ",\\"voluntary_switches\\":" << usage_after.ru_nvcsw - usage_before.ru_nvcsw
             << ",\\"involuntary_switches\\":" << usage_after.ru_nivcsw - usage_before.ru_nivcsw
             << ",\\"sampling_span_picoseconds\\":" << timestamps.back() - timestamps.front()
             << ",\\"first_large_gaps\\":[";
  std::size_t large_count = 0;
  for (std::size_t gap_index = 1; gap_index < timestamps.size(); ++gap_index) {
    const auto gap = timestamps[gap_index] - timestamps[gap_index - 1];
    if (gap > 10'000'000) {
      if (large_count < 32) {
        if (large_count != 0) diagnostic << ',';
        diagnostic << "{\\"index\\":" << gap_index << ",\\"gap_picoseconds\\":" << gap
                   << ",\\"page_offset\\":" << (reinterpret_cast<std::uintptr_t>(timestamps.data() + gap_index) % 4096)
                   << ",\\"relative_picoseconds\\":" << timestamps[gap_index] << '}';
      }
      ++large_count;
    }
  }
  diagnostic << "],\\"gaps_above_10us\\":" << large_count << '}';
  diagnostic_reports[cpu] = diagnostic.str();
''',1)
source+='''
int main() {
  using namespace cpu_prefetch::qualification;
  detail::ClockCapturePhases phases;
  auto counts = kAcceptedClockPairQualificationCounts;
  std::thread producer([&] { static_cast<void>(capture_per_core(0, counts, phases)); });
  std::thread consumer([&] { static_cast<void>(capture_per_core(1, counts, phases)); });
  producer.join();
  consumer.join();
  if (diagnostic_reports[0].empty() || diagnostic_reports[1].empty()) return 1;
  std::cout << "[" << diagnostic_reports[0] << "," << diagnostic_reports[1] << "]\\n";
}
'''
(output/'diagnostic.cpp').write_text(source)
(output/'source.json').write_text(json.dumps(dict(original_source=str(origin),original_sha256=hashlib.sha256(origin.read_bytes()).hexdigest(),diagnostic_sha256=hashlib.sha256(source.encode()).hexdigest(),scientific_execution_authority=False,full_clock_qualification=False),indent=2)+'\n')
