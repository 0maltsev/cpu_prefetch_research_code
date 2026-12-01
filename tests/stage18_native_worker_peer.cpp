#include "cpu_prefetch/foundation/repository_info.hpp"
#include "cpu_prefetch/runner/stage18_native_worker.hpp"
#include <iostream>
#include <stdexcept>

namespace {
namespace e = cpu_prefetch::runner::stage18;
class SoftwareOperations final : public e::PilotNativeWorkerOperations {
public:
  auto synthetic_test_only() const noexcept -> bool override { return true; }
  auto execute(e::PilotNativeSessionInput, const e::PilotNativeSessionChannels&,
               e::PilotEncodedCustodyBinding,
               cpu_prefetch::runner::stage17::ArtifactSink& sink)
      -> cpu_prefetch::protocol::Result<e::PilotNativeSessionResult> override {
    const std::string raw = "SOFTWARE_DISPATCH_ONLY_NO_CAPTURE";
    const auto bytes = std::as_bytes(std::span(raw));
    const auto record = sink.publish({"SOFTWARE_ONLY",
                                      "SOFTWARE_ONLY",
                                      "text/plain",
                                      "software-dispatch.txt",
                                      {bytes.begin(), bytes.end()}});
    if (!record)
      throw std::runtime_error("SOFTWARE dispatch marker failed");
    e::PilotNativeSessionResult result;
    result.session.stop = e::PilotSessionStop::not_started;
    return cpu_prefetch::protocol::Result<e::PilotNativeSessionResult>::success(result);
  }
};
} // namespace
auto main(int argc, char** argv) -> int {
  try {
    if (argc == 2 && std::string_view(argv[1]) == "--software-source-revision") {
      std::cout << cpu_prefetch::foundation::repository_info().source_revision << '\n';
      return 0;
    }
    SoftwareOperations operations;
    return e::run_pilot_native_worker(argc, argv, operations);
  } catch (const std::exception& e) {
    std::cerr << std::string_view(e.what()).substr(0U, 2048U) << '\n';
    return 2;
  }
}
