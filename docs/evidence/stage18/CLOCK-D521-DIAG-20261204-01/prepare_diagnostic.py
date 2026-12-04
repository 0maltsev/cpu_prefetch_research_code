"""Instrument only outside current per-core sampling; no qualification issuer."""
import hashlib
import json
from pathlib import Path

root=Path('/home/omaltsev/research/cpu_prefetch_research_code')
out=root/'build/stage18-clock-d521-diagnostic'
out.mkdir(exist_ok=False)
path=root/'src/qualification/q15_clock_pair_qualification.cpp'
source=path.read_text()
source=source.replace('#include <charconv>','#include <charconv>\n#include <array>\n#include <iostream>\n#include <sstream>\n#include <sys/resource.h>')
source=source.replace('namespace detail {','std::array<std::string, 2> diagnostic_reports;\nnamespace detail {',1)
marker='  participant.preparation_complete();\n'
assert source.count(marker)==1
source=source.replace(marker,marker+'''  rusage usage_before{};
  rusage usage_after{};
  const int before_status = getrusage(RUSAGE_THREAD, &usage_before);
''',1)
marker='  participant.sampling_complete();\n'
assert source.count(marker)==1
source=source.replace(marker,'''  const int after_status = getrusage(RUSAGE_THREAD, &usage_after);
'''+marker+'''  std::ostringstream diagnostic;
  diagnostic << "{\\"cpu\\":" << cpu
             << ",\\"before_status\\":" << before_status
             << ",\\"after_status\\":" << after_status
             << ",\\"minor_faults\\":" << usage_after.ru_minflt - usage_before.ru_minflt
             << ",\\"major_faults\\":" << usage_after.ru_majflt - usage_before.ru_majflt
             << ",\\"voluntary_switches\\":" << usage_after.ru_nvcsw - usage_before.ru_nvcsw
             << ",\\"involuntary_switches\\":" << usage_after.ru_nivcsw - usage_before.ru_nivcsw
             << ",\\"sample_count\\":" << timestamps.size()
             << ",\\"sampling_span_picoseconds\\":" << timestamps.back() - timestamps.front()
             << ",\\"gaps\\":[";
  std::size_t above = 0;
  for (std::size_t i = 1; i < timestamps.size(); ++i) {
    const auto gap = timestamps[i] - timestamps[i-1];
    if (gap > 10'000'000) {
      if (above < 256) {
        if (above) diagnostic << ',';
        diagnostic << "{\\"index\\":" << i << ",\\"gap_picoseconds\\":" << gap
                   << ",\\"page_offset\\":" << (reinterpret_cast<std::uintptr_t>(timestamps.data()+i)%4096)
                   << ",\\"relative_picoseconds\\":" << timestamps[i] << '}';
      }
      ++above;
    }
  }
  diagnostic << "],\\"gaps_above_10us\\":" << above << '}';
  diagnostic_reports[cpu] = diagnostic.str();
''',1)
source+='''
int main() {
  using namespace cpu_prefetch::qualification;
  detail::ClockCapturePhases phases;
  const auto counts = kAcceptedClockPairQualificationCounts;
  std::optional<PerCoreCapture> p, c;
  std::thread producer([&] { p = capture_per_core(0, counts, phases); });
  std::thread consumer([&] { c = capture_per_core(1, counts, phases); });
  producer.join(); consumer.join();
  if (!p || !c || !p->evidence || !c->evidence || diagnostic_reports[0].empty() || diagnostic_reports[1].empty()) return 1;
  std::cout << "{\\"diagnostic_only\\":true,\\"qualification_authority\\":false,\\"samples\\":["
            << diagnostic_reports[0] << ',' << diagnostic_reports[1] << "],\\"p99999_picoseconds\\":["
            << p->evidence->sequence.p99999_delta_picoseconds << ','
            << c->evidence->sequence.p99999_delta_picoseconds << "]}\\n";
}
'''
(out/'diagnostic.cpp').write_text(source)
(out/'source.json').write_text(json.dumps(dict(original_source=str(path),original_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),diagnostic_sha256=hashlib.sha256(source.encode()).hexdigest(),scientific_execution_authority=False,full_clock_qualification=False),sort_keys=True,indent=2)+'\n')
print(out)
