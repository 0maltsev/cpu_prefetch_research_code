// SOFTWARE ONLY: actual clean Q15 pass/traversals, scripted placement and PMU.
// No hardware qualification, affinity/NUMA binding, MSR access, or PMU events.
#include "cpu_prefetch/platform/q15_runtime.hpp"
#include <array>
#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <optional>
#include <sys/syscall.h>
#include <time.h>
#include <unistd.h>

namespace p = cpu_prefetch::platform;
struct Mark { const char* name{}; unsigned long long before{}, after{}; int error{}; };
struct Trace {
  std::array<Mark, 16> marks{};
  std::array<p::Q15ThreadFaults, 2> faults{};
  unsigned used{}, fault_used{};
  int reset_result{}, enable_result{}, disable_result{};
};
alignas(4096) static std::array<Trace,4> traces;
// Raw syscall avoids first-touching the libc/vDSO clock_gettime path under study.
static auto mono() noexcept -> unsigned long long {
  timespec t{};
  if (::syscall(SYS_clock_gettime, CLOCK_MONOTONIC, &t) != 0) return 0;
  return static_cast<unsigned long long>(t.tv_sec)*1000000000ULL + t.tv_nsec;
}
static auto begin(Trace& t, const char* name) noexcept -> Mark& {
  auto& m=t.marks[t.used++]; m.name=name; m.before=mono(); return m;
}
static void end(Mark& m) noexcept { m.after=mono(); }
class SoftwarePlatform final : public p::Q15PlatformOperations {
public:
  p::LinuxQ15PlatformOperations linux_ops;
  Trace* trace{};
  bool preparing{true};
  auto bind_current_thread(std::uint32_t) -> p::BackendResult override {
    return {true,"SOFTWARE","synthetic affinity",std::nullopt};
  }
  auto singleton_affinity_matches(std::uint32_t) -> p::Result<bool> override {
    return p::Result<bool>::success(true);
  }
  auto current_cpu() -> p::Result<std::uint32_t> override {
    if(preparing) return p::Result<std::uint32_t>::success(0);
    auto& m=begin(*trace,"current_cpu"); auto r=linux_ops.current_cpu(); end(m); return r;
  }
  auto map_private_anonymous(std::size_t n) -> p::Result<std::byte*> override {
    return linux_ops.map_private_anonymous(n);
  }
  auto bind_memory(const p::Q15MemoryBindingRequest&) -> p::BackendResult override {
    return {true,"SOFTWARE","synthetic NUMA",std::nullopt};
  }
  auto disable_transparent_huge_pages(std::byte* a,std::size_t n) -> p::BackendResult override {
    return linux_ops.disable_transparent_huge_pages(a,n);
  }
  auto query_residency(std::byte*,std::size_t n,std::size_t page) -> p::Result<p::Q15ResidencySnapshot> override {
    return p::Result<p::Q15ResidencySnapshot>::success({std::vector<std::int32_t>(n/page,0)});
  }
  auto thread_faults() -> p::Result<p::Q15ThreadFaults> override {
    auto& m=begin(*trace,"thread_faults");
    auto r=linux_ops.thread_faults();
    end(m);
    if(r.has_value()) trace->faults[trace->fault_used++]=r.value();
    return r;
  }
  auto monotonic_raw_nanoseconds() -> p::Result<std::uint64_t> override {
    auto& m=begin(*trace,"clock_monotonic_raw");
    auto r=linux_ops.monotonic_raw_nanoseconds(); end(m); return r;
  }
  auto unmap(std::byte* a,std::size_t n) -> p::BackendResult override {
    return linux_ops.unmap(a,n);
  }
};
class SoftwarePerf final : public p::Q15PerfOperations {
public:
  p::LinuxQ15PerfOperations linux_ops;
  Trace* trace{};
  auto open_event(const p::Q15PerfEventRequest&) -> p::Result<int> override {
    return p::Result<int>::success(17); // No PMU open; never a real descriptor.
  }
  auto reset(int) noexcept -> bool override {
    auto& m=begin(*trace,"reset_invalid_fd"); errno=0;
    trace->reset_result=linux_ops.reset(-1); m.error=errno; end(m); return true;
  }
  auto enable(int) noexcept -> bool override {
    auto& m=begin(*trace,"enable_invalid_fd"); errno=0;
    trace->enable_result=linux_ops.enable(-1); m.error=errno; end(m); return true;
  }
  auto disable(int) noexcept -> bool override {
    auto& m=begin(*trace,"disable_invalid_fd"); errno=0;
    trace->disable_result=linux_ops.disable(-1); m.error=errno; end(m); return true;
  }
  auto read(int) -> p::Result<p::Q15CounterReading> override {
    return p::Result<p::Q15CounterReading>::success({7,1,1});
  }
  auto close(int) noexcept -> bool override { return true; }
};
int main(int argc,char** argv) {
  unsigned pairs=1, pages=2;
  for(int i=1;i<argc;i+=2) {
    if(i+1>=argc) { std::fprintf(stderr,"usage: %s [--pairs 1|2] [--pages 2|512]\n",argv[0]); return 2; }
    if(std::strcmp(argv[i],"--pairs")==0 && (std::strcmp(argv[i+1],"1")==0 || std::strcmp(argv[i+1],"2")==0)) pairs=std::strtoul(argv[i+1],nullptr,10);
    else if(std::strcmp(argv[i],"--pages")==0 && (std::strcmp(argv[i+1],"2")==0 || std::strcmp(argv[i+1],"512")==0)) pages=std::strtoul(argv[i+1],nullptr,10);
    else { std::fprintf(stderr,"unsupported argument\n"); return 2; }
  }
  if(::sysconf(_SC_PAGESIZE)!=4096) { std::fprintf(stderr,"requires 4096-byte SOFTWARE pages\n"); return 2; }
  // Force all trace backing pages resident before the first observed pass.
  auto* touch=reinterpret_cast<volatile unsigned char*>(traces.data());
  for(std::size_t i=0;i<sizeof(traces);++i) touch[i]=0;
  SoftwarePlatform platform;
  SoftwarePerf perf;
  // These binding values are SOFTWARE placeholders, never verified machine LLC/CPU/NUMA.
  auto prepared=p::Q15PreparedProbeMemory::create({0,0,pages*4096ULL/2,4096},platform);
  if(!prepared.has_value()) {
    for(const auto& e:prepared.errors()) std::fprintf(stderr,"preparation: %s\n",e.message.c_str());
    return 1;
  }
  auto memory=std::move(prepared.value());
  platform.preparing=false;
  std::array<std::optional<p::Q15ProbePassObservation>,4> observations;
  std::array<bool,4> failures{};
  for(unsigned i=0;i<2*pairs;++i) {
    platform.trace=&traces[i]; perf.trace=&traces[i];
    auto r=p::run_q15_probe_pass(i%2==0?p::Q15ProbeKind::regular_stream:p::Q15ProbeKind::pointer_dependent,*memory,perf,platform);
    if(r.has_value()) observations[i]=std::move(r.value());
    else { failures[i]=true; for(const auto& e:r.errors()) std::fprintf(stderr,"pass %u: %s\n",i,e.message.c_str()); }
  }
  // All output, map parsing, and symbol presentation follow every fault bracket.
  std::printf("SOFTWARE_ONLY no_PMU no_affinity_binding no_NUMA_binding no_MSR no_acceptance_authority\n");
  std::printf("clean_library_revision=a466e07cadcb6d97fff33632ff6d464d3aef08db pid=%ld pairs=%u pages=%u bytes=%zu buffer=[%p,%p) trace=[%p,%p)\n",static_cast<long>(::getpid()),pairs,pages,memory->byte_count(),static_cast<void*>(memory->address()),static_cast<void*>(memory->address()+memory->byte_count()),static_cast<void*>(traces.data()),static_cast<void*>(reinterpret_cast<unsigned char*>(traces.data())+sizeof(traces)));
  std::printf("placement_and_residency=synthetic preparation_cpu=synthetic0 pass_cpu=real pass_faults=real pass_CLOCK_RAW=real counter=scripted7_times1 ioctl_fd=-1 marker_clock=CLOCK_MONOTONIC_raw_syscall\n");
  std::printf("symbols run_q15_probe_pass=%p regular_counted_region=%p pointer_counted_region=%p\n",reinterpret_cast<void*>(&p::run_q15_probe_pass),reinterpret_cast<void*>(&p::cpu_prefetch_q15_regular_counted_region),reinterpret_cast<void*>(&p::cpu_prefetch_q15_pointer_counted_region));
  for(unsigned i=0;i<2*pairs;++i) {
    const auto& t=traces[i];
    std::printf("pass=%u kind=%s observation=%s\n",i,i%2==0?"regular_stream":"pointer_dependent",observations[i]?"returned":"error");
    if(observations[i]) {
      const auto& o=*observations[i];
      std::printf("pass=%u minor_delta=%llu major_delta=%llu raw_begin_ns=%llu raw_end_ns=%llu entry_cpu=%u exit_cpu=%u retention=%llu\n",i,static_cast<unsigned long long>(o.counted.minor_faults),static_cast<unsigned long long>(o.counted.major_faults),static_cast<unsigned long long>(o.diagnostic_begin_nanoseconds),static_cast<unsigned long long>(o.diagnostic_end_nanoseconds),o.entry_cpu,o.exit_cpu,static_cast<unsigned long long>(o.retention_value));
    }
    for(unsigned j=0;j<t.fault_used;++j) std::printf("pass=%u snapshot=%u minor=%llu major=%llu\n",i,j,static_cast<unsigned long long>(t.faults[j].minor_faults),static_cast<unsigned long long>(t.faults[j].major_faults));
    for(unsigned j=0;j<t.used;++j) {
      const auto& m=t.marks[j];
      std::printf("pass=%u mark=%u name=%s mono_before_ns=%llu mono_after_ns=%llu errno=%d\n",i,j,m.name,m.before,m.after,m.error);
    }
    std::printf("pass=%u actual_ioctl_results reset=%d enable=%d disable=%d scripted_return=true\n",i,t.reset_result,t.enable_result,t.disable_result);
  }
  std::puts("MAPS_BEGIN");
  if(FILE* maps=std::fopen("/proc/self/maps","r")) {
    std::array<char,4096> line{};
    while(std::fgets(line.data(),line.size(),maps)) std::fputs(line.data(),stdout);
    std::fclose(maps);
  }
  std::puts("MAPS_END");
  for(unsigned i=0;i<2*pairs;++i) if(failures[i]) return 1;
  return 0;
}
