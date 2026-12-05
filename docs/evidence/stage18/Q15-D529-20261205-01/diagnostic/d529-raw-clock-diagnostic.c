#define _GNU_SOURCE
#include <time.h>
#include <sched.h>
#include <sys/resource.h>
#include <stdio.h>
int main(void) {
 struct rusage b={0},a={0}; struct timespec x={0},y={0};
 clock_gettime(CLOCK_MONOTONIC,&x);
 getrusage(RUSAGE_THREAD,&b);
 clock_gettime(CLOCK_MONOTONIC_RAW,&y);
 getrusage(RUSAGE_THREAD,&a);
 long rawfault=a.ru_minflt-b.ru_minflt;
 getrusage(RUSAGE_THREAD,&b);int cpu=sched_getcpu();getrusage(RUSAGE_THREAD,&a);
 printf("SOFTWARE_ONLY raw_clock_minor=%ld cpu_minor=%ld raw_ns=%lld mono_ns=%lld cpu=%d\n",rawfault,a.ru_minflt-b.ru_minflt,(long long)y.tv_sec*1000000000+y.tv_nsec,(long long)x.tv_sec*1000000000+x.tv_nsec,cpu);
 return 0;
}
