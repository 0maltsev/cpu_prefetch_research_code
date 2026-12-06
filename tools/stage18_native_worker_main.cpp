#include "cpu_prefetch/runner/stage18_native_worker.hpp"
#include <csignal>
#include <iostream>
#include <string_view>
#include <sys/prctl.h>
#include <unistd.h>

auto main(int argc, char** argv) -> int {
  try {
    const auto parent = ::getppid();
    if (parent <= 1 || ::prctl(PR_SET_PDEATHSIG, SIGKILL) != 0 || ::getppid() != parent)
      throw std::runtime_error("Stage18 worker parent unavailable");
    cpu_prefetch::runner::stage18::LinuxPilotNativeWorkerOperations operations;
    return cpu_prefetch::runner::stage18::run_pilot_native_worker(argc, argv,
                                                                  operations);
  } catch (const std::exception& e) {
    std::cerr << "Stage18 native worker rejected: "
              << std::string_view(e.what()).substr(0U, 2048U) << '\n';
    return 1;
  }
}
