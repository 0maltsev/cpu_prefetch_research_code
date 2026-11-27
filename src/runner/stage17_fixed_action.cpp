#include "cpu_prefetch/runner/stage17_fixed_action.hpp"

#include "cpu_prefetch/calibration/calibration.hpp"
#include "cpu_prefetch/foundation/repository_info.hpp"
#include "cpu_prefetch/platform/platform.hpp"
#include "cpu_prefetch/platform/q15_msr.hpp"
#include "cpu_prefetch/platform/q15_runtime.hpp"
#include "cpu_prefetch/queue/linked_spsc.hpp"
#include "cpu_prefetch/queue/ring_spsc.hpp"
#include "cpu_prefetch/reconciliation/reconciliation.hpp"
#include "cpu_prefetch/runner/runner.hpp"
#include "cpu_prefetch/runner/software_prefetch.hpp"
#include "cpu_prefetch/runner/stage17_archive_channel.hpp"
#include "cpu_prefetch/runner/stage17_discovery_action.hpp"
#include "cpu_prefetch/runner/stage17_discovery_publication.hpp"
#include "cpu_prefetch/runner/stage17_formal_checkpoint.hpp"
#include "cpu_prefetch/runner/stage17_formal_family.hpp"
#include "cpu_prefetch/runner/stage17_formal_ring_action.hpp"
#include "cpu_prefetch/runner/stage17_formal_ring_publication.hpp"
#include "cpu_prefetch/runner/stage17_formal_scheduled_action.hpp"
#include "cpu_prefetch/runner/stage17_formal_scheduled_publication.hpp"
#include "cpu_prefetch/runner/stage17_formal_service_action.hpp"
#include "cpu_prefetch/runner/stage17_formal_service_publication.hpp"
#include "cpu_prefetch/storage/artifacts.hpp"
#include "cpu_prefetch/storage/capture_backend.hpp"
#include "cpu_prefetch/timing/clock.hpp"
#include "cpu_prefetch/workload/packages.hpp"
#include "cpu_prefetch/workload/records.hpp"
#include "cpu_prefetch/workload/working_set.hpp"

#include <openssl/evp.h>

#include <algorithm>
#include <array>
#include <atomic>
#include <cerrno>
#include <charconv>
#include <chrono>
#include <condition_variable>
#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <ctime>
#include <fcntl.h>
#include <fstream>
#include <iomanip>
#include <limits>
#include <map>
#include <memory>
#include <mutex>
#include <optional>
#include <ranges>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <sys/socket.h>
#include <sys/stat.h>
#include <thread>
#include <tuple>
#include <unistd.h>
#include <utility>
#include <variant>
#include <vector>

namespace cpu_prefetch::runner::stage17 {
namespace {

using namespace std::string_view_literals;

using JsonArray = protocol::json::Value::Array;
using JsonObject = protocol::json::Value::Object;
using JsonValue = protocol::json::Value;

// Q16b's real, admitted matrix (5 packages x 2 hardware_states x 2
// placements x 3 working_set_classes x 59 repetitions = 3540 runs) must
// embed a complete, literal runner_admission ticket (~10-11KB, 21
// evidence entries) in every run -- package_capture/
// load_sealed_runner_ticket read it directly from each run's own
// object, with no shared/deduplicated reference, since the ticket's
// bytes are re-hashed and re-verified per run. That serializes to
// roughly 35-47MB, which the original 16MiB bound (calibrated around
// Q16a's single-package, 708-run scale) cannot admit. Confirmed via a
// real, live standv2-26 execution attempt: the worker exited 1 with
// "fixed dispatcher request read failed" after the Python-side
// request-file-size gate was separately raised past 16MiB, proving
// this compiled bound is an independent, second gate on the same real
// conflict. Raised to match kMaximumWorkerBytes's own existing bound.
//
// ADR-0166: STAGE17-BLINDED-PILOT's real request embeds the complete,
// real, admitted S17-EXT-008 pilot plan verbatim (180 cells x 3
// repetitions = 540 runs, each carrying its own full schedule_
// deadline_ticks/warmup_schedule_deadline_ticks arrays and a complete
// runner_admission ticket, per the same no-shared-reference contract
// noted above). That serializes to 68,835,354 bytes, past the 64MiB
// bound this file's own prior raise set. Confirmed via a real, live
// standv2-30 execute-action attempt: the worker exited 1 with "pilot
// sealed input read failed" (run_pilot_session_worker's own
// read_regular_fd(*request_fd) call, bound by this same constant).
// Raised again, with real headroom, rather than exactly to the new
// measured size, so a modest future plan variant does not repeat this.
constexpr std::size_t kMaximumRequestBytes =
    static_cast<std::size_t>(128U) * 1024U * 1024U;
constexpr std::size_t kMaximumWorkerBytes =
    static_cast<std::size_t>(64U) * 1024U * 1024U;
constexpr std::size_t kCacheLineBytes = 64U;
constexpr std::string_view kResultFileName = "stage17-action-result-v4.json";

[[nodiscard]] auto make_error(protocol::ErrorCategory category, std::string path,
                              std::string rule, std::string message)
    -> protocol::ValidationError {
  return {category, std::move(path), std::move(rule), std::move(message)};
}

template <typename T>
[[nodiscard]] auto failure(std::string path, std::string rule, std::string message)
    -> protocol::Result<T> {
  return protocol::Result<T>::failure(make_error(protocol::ErrorCategory::cross_field,
                                                 std::move(path), std::move(rule),
                                                 std::move(message)));
}

[[nodiscard]] auto uint_value(std::uint64_t value) -> JsonValue {
  return JsonValue(protocol::json::Number{
      protocol::json::Number::Kind::unsigned_integer, std::to_string(value), value});
}

[[nodiscard]] auto string_value(std::string_view value) -> JsonValue {
  return JsonValue(std::string(value));
}

[[nodiscard]] auto is_sha256_hex(std::string_view value) noexcept -> bool {
  return value.size() == 64U && std::ranges::all_of(value, [](const char item) {
           return (item >= '0' && item <= '9') || (item >= 'a' && item <= 'f');
         });
}

[[nodiscard]] auto member(const JsonObject& object, std::string_view name)
    -> const JsonValue* {
  const auto iterator = object.find(name);
  return iterator == object.end() ? nullptr : &iterator->second;
}

[[nodiscard]] auto string_member(const JsonObject& object, std::string_view name)
    -> const std::string* {
  const auto* value = member(object, name);
  return value == nullptr ? nullptr : value->as_string();
}

[[nodiscard]] auto bool_member(const JsonObject& object, std::string_view name) -> const
    bool* {
  const auto* value = member(object, name);
  return value == nullptr ? nullptr : value->as_bool();
}

[[nodiscard]] auto uint_member(const JsonObject& object, std::string_view name)
    -> std::optional<std::uint64_t> {
  const auto* value = member(object, name);
  if (value == nullptr) {
    return std::nullopt;
  }
  const auto* number = value->as_number();
  if (number == nullptr ||
      number->kind != protocol::json::Number::Kind::unsigned_integer) {
    return std::nullopt;
  }
  return std::get<std::uint64_t>(number->value);
}

[[nodiscard]] auto require_object(const JsonObject& object, std::string_view name)
    -> const JsonObject* {
  const auto* value = member(object, name);
  return value == nullptr ? nullptr : value->as_object();
}

[[nodiscard]] auto exact_fields(const JsonObject& object,
                                std::span<const std::string_view> expected) -> bool {
  if (object.size() != expected.size()) {
    return false;
  }
  return std::all_of(expected.begin(), expected.end(),
                     [&](std::string_view field) { return object.contains(field); });
}

[[nodiscard]] auto canonical(JsonObject object) -> protocol::Result<std::string> {
  return protocol::json::canonicalize(JsonValue(std::move(object)));
}

[[nodiscard]] auto sha256(std::span<const std::byte> bytes) -> std::string {
  std::array<unsigned char, 32U> digest{};
  unsigned int count = 0U;
  auto* context = EVP_MD_CTX_new();
  if (context == nullptr || EVP_DigestInit_ex(context, EVP_sha256(), nullptr) != 1 ||
      (!bytes.empty() && EVP_DigestUpdate(context, bytes.data(), bytes.size()) != 1) ||
      EVP_DigestFinal_ex(context, digest.data(), &count) != 1 ||
      count != digest.size()) {
    EVP_MD_CTX_free(context);
    throw std::runtime_error("SHA-256 failed");
  }
  EVP_MD_CTX_free(context);
  std::ostringstream output;
  output << std::hex << std::setfill('0');
  for (const auto value : digest) {
    output << std::setw(2) << static_cast<unsigned int>(value);
  }
  return output.str();
}

[[nodiscard]] auto sha256(std::string_view bytes) -> std::string {
  return sha256(std::span<const std::byte>(
      reinterpret_cast<const std::byte*>(bytes.data()), bytes.size()));
}

[[nodiscard]] auto utc_now() -> std::string {
  const auto now = std::chrono::system_clock::now();
  const auto seconds = std::chrono::time_point_cast<std::chrono::seconds>(now);
  const auto microseconds =
      std::chrono::duration_cast<std::chrono::microseconds>(now - seconds).count();
  const std::time_t raw = std::chrono::system_clock::to_time_t(seconds);
  std::tm value{};
  if (::gmtime_r(&raw, &value) == nullptr) {
    throw std::runtime_error("cannot convert system UTC");
  }
  std::ostringstream output;
  output << std::put_time(&value, "%Y-%m-%dT%H:%M:%S") << '.' << std::setw(6)
         << std::setfill('0') << microseconds << 'Z';
  return output.str();
}

[[nodiscard]] auto epoch_seconds_now() -> std::uint64_t {
  const auto value = std::chrono::duration_cast<std::chrono::seconds>(
                         std::chrono::system_clock::now().time_since_epoch())
                         .count();
  if (value <= 0) {
    throw std::runtime_error("system UTC is outside the supported epoch");
  }
  return static_cast<std::uint64_t>(value);
}

class PilotRunDeadline final {
public:
  explicit PilotRunDeadline(std::chrono::seconds duration)
      : worker_([this, duration] {
          std::unique_lock lock(mutex_);
          if (!condition_.wait_for(lock, duration, [this] { return complete_; })) {
            // The controller records the already durable per-run marker and a
            // typed session failure after the process family is reaped.  _exit
            // is async-signal-independent and cannot be mistaken for success.
            ::_exit(124);
          }
        }) {}

  PilotRunDeadline(const PilotRunDeadline&) = delete;
  auto operator=(const PilotRunDeadline&) -> PilotRunDeadline& = delete;

  ~PilotRunDeadline() {
    {
      std::lock_guard lock(mutex_);
      complete_ = true;
    }
    condition_.notify_all();
    worker_.join();
  }

private:
  std::mutex mutex_;
  std::condition_variable condition_;
  bool complete_{false};
  std::thread worker_;
};

[[nodiscard]] auto parse_fd(std::string_view value) -> std::optional<int> {
  int descriptor = -1;
  const auto [end, error] =
      std::from_chars(value.data(), value.data() + value.size(), descriptor, 10);
  if (error != std::errc{} || end != value.data() + value.size() || descriptor < 3) {
    return std::nullopt;
  }
  return descriptor;
}

[[nodiscard]] auto read_regular_fd(int descriptor,
                                   std::size_t maximum_bytes = kMaximumRequestBytes)
    -> protocol::Result<std::string> {
  struct stat metadata{};
  if (::fstat(descriptor, &metadata) != 0 || !S_ISREG(metadata.st_mode) ||
      metadata.st_size <= 0 ||
      static_cast<std::uintmax_t>(metadata.st_size) > maximum_bytes) {
    return failure<std::string>("$/request_fd", "S17-WORKER-REQUEST-FD",
                                "request fd is not a bounded regular file");
  }
  std::string bytes(static_cast<std::size_t>(metadata.st_size), '\0');
  std::size_t offset = 0U;
  while (offset < bytes.size()) {
    const auto count = ::pread(descriptor, bytes.data() + offset, bytes.size() - offset,
                               static_cast<off_t>(offset));
    if (count <= 0) {
      return failure<std::string>("$/request_fd", "S17-WORKER-REQUEST-READ",
                                  "request fd could not be read completely");
    }
    offset += static_cast<std::size_t>(count);
  }
  return protocol::Result<std::string>::success(bytes);
}

void validate_output_fd(int descriptor) {
  struct stat metadata{};
  if (::fstat(descriptor, &metadata) != 0 || !S_ISDIR(metadata.st_mode) ||
      metadata.st_uid != ::geteuid() || (metadata.st_mode & 0022) != 0) {
    throw std::runtime_error("output directory fd is unsafe");
  }
}

void write_exclusive(int directory_fd, std::string_view name,
                     std::span<const std::byte> bytes) {
  if (name.empty() || name == "." || name == ".." || name.find('/') != name.npos ||
      name.find('\0') != name.npos) {
    throw std::runtime_error("fixed output name is invalid");
  }
  const auto descriptor =
      ::openat(directory_fd, std::string(name).c_str(),
               O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC, 0600);
  if (descriptor < 0) {
    throw std::runtime_error("cannot create fixed output create-exclusively");
  }
  try {
    std::size_t offset = 0U;
    while (offset < bytes.size()) {
      const auto count =
          ::write(descriptor, bytes.data() + offset, bytes.size() - offset);
      if (count <= 0) {
        throw std::runtime_error("cannot write fixed output completely");
      }
      offset += static_cast<std::size_t>(count);
    }
    if (::fsync(descriptor) != 0) {
      throw std::runtime_error("cannot fsync fixed output");
    }
  } catch (...) {
    static_cast<void>(::close(descriptor));
    throw;
  }
  if (::close(descriptor) != 0 || ::fsync(directory_fd) != 0) {
    throw std::runtime_error("cannot durably publish fixed output");
  }
}

class DirectoryArtifactSink final : public ArtifactSink {
public:
  explicit DirectoryArtifactSink(int directory_fd) noexcept
      : directory_fd_(directory_fd) {}

  void configure_archive(FormalArchiveChannelContext channel, std::uint64_t timeout_ns,
                         std::uint64_t receipt_limit) {
    const auto valid = validate_formal_archive_channel(channel);
    if (!valid || timeout_ns == 0U || receipt_limit == 0U)
      throw std::runtime_error(
          "archive channel cannot be admitted before hardware access");
    channel_ = std::move(channel);
    archive_timeout_ns_ = timeout_ns;
    archive_receipt_limit_ = receipt_limit;
  }

  auto has_archive_checkpoint() const noexcept -> bool override {
    return channel_.has_value();
  }

  auto archive_checkpoint(const ArtifactBinding& checkpoint,
                          std::uint64_t deadline_monotonic_ns)
      -> protocol::Result<ArtifactBinding> override {
    try {
      if (!channel_)
        return ArtifactSink::archive_checkpoint(checkpoint, deadline_monotonic_ns);
      const auto now = std::chrono::duration_cast<std::chrono::nanoseconds>(
                           std::chrono::steady_clock::now().time_since_epoch())
                           .count();
      if (now < 0 || deadline_monotonic_ns <= static_cast<std::uint64_t>(now) ||
          deadline_monotonic_ns - static_cast<std::uint64_t>(now) > archive_timeout_ns_)
        throw std::runtime_error(
            "archive checkpoint deadline expired or exceeds its bound");
      auto acknowledgement = exchange_formal_archive_checkpoint(
          *channel_, checkpoint,
          FormalArchiveExchangeLimits{.ordinal = next_archive_ordinal_,
                                      .deadline_monotonic_ns = deadline_monotonic_ns});
      if (!acknowledgement)
        return acknowledgement;
      const auto& binding = acknowledgement.value();
      if (binding.size_bytes > archive_receipt_limit_ ||
          archive_receipt_limit_ > std::numeric_limits<std::size_t>::max())
        throw std::runtime_error("archive receipt exceeds its prospective bound");
      const int descriptor = ::openat(directory_fd_, binding.file_name.c_str(),
                                      O_RDONLY | O_NOFOLLOW | O_CLOEXEC);
      if (descriptor < 0)
        throw std::runtime_error("archive acknowledgement lacks its durable receipt");
      const auto receipt =
          read_regular_fd(descriptor, static_cast<std::size_t>(archive_receipt_limit_));
      const bool closed = ::close(descriptor) == 0;
      if (!receipt || !closed || receipt.value().size() != binding.size_bytes ||
          sha256(receipt.value()) != binding.sha256)
        throw std::runtime_error("archive acknowledgement receipt bytes differ");
      const auto completed = std::chrono::duration_cast<std::chrono::nanoseconds>(
                                 std::chrono::steady_clock::now().time_since_epoch())
                                 .count();
      if (completed < 0 ||
          static_cast<std::uint64_t>(completed) >= deadline_monotonic_ns)
        throw std::runtime_error("archive receipt verification exceeded its deadline");
      ++next_archive_ordinal_;
      return acknowledgement;
    } catch (const std::exception& exception) {
      return failure<ArtifactBinding>("$/formal/archive", "S17-ARCHIVE-ACKNOWLEDGEMENT",
                                      exception.what());
    }
  }

  [[nodiscard]] auto publish(ArtifactPayload artifact)
      -> protocol::Result<ArtifactBinding> override {
    try {
      const auto digest = sha256(artifact.bytes);
      const auto size = static_cast<std::uint64_t>(artifact.bytes.size());
      write_exclusive(directory_fd_, artifact.file_name, artifact.bytes);
      return protocol::Result<ArtifactBinding>::success(
          {std::move(artifact.role), std::move(artifact.schema_identity),
           std::move(artifact.media_type), std::move(artifact.file_name), size,
           digest});
    } catch (const std::exception& exception) {
      return failure<ArtifactBinding>("$/artifacts", "S17-ARTIFACT-PUBLISH",
                                      exception.what());
    }
  }

private:
  int directory_fd_;
  std::optional<FormalArchiveChannelContext> channel_;
  std::uint64_t archive_timeout_ns_{0U};
  std::uint64_t archive_receipt_limit_{0U};
  std::uint64_t next_archive_ordinal_{0U};
};

[[nodiscard]] auto
publish_all(ArtifactSink& sink, std::vector<ArtifactPayload> payloads,
            bool restoration_verified, bool quarantined, std::string terminal_state)
    -> protocol::Result<ActionOutcome> {
  std::vector<ArtifactBinding> artifacts;
  artifacts.reserve(payloads.size());
  for (auto& payload : payloads) {
    auto published = sink.publish(std::move(payload));
    if (!published) {
      return protocol::Result<ActionOutcome>::failure(published.errors());
    }
    artifacts.push_back(std::move(published.value()));
  }
  return protocol::Result<ActionOutcome>::success({std::move(artifacts),
                                                   restoration_verified, quarantined,
                                                   std::move(terminal_state)});
}

[[nodiscard]] auto bytes(std::string value) -> std::vector<std::byte> {
  std::vector<std::byte> result(value.size());
  std::memcpy(result.data(), value.data(), value.size());
  return result;
}

[[nodiscard]] auto artifact_reference(const ArtifactBinding& binding) -> JsonValue {
  return JsonValue(JsonObject{
      {"role", string_value(binding.role)},
      {"file_name", string_value(binding.file_name)},
      {"size_bytes", uint_value(binding.size_bytes)},
      {"sha256", string_value(binding.sha256)},
  });
}

[[nodiscard]] auto file_reference(const ArtifactBinding& binding) -> JsonValue {
  return JsonValue(JsonObject{
      {"file_name", string_value(binding.file_name)},
      {"size_bytes", uint_value(binding.size_bytes)},
      {"sha256", string_value(binding.sha256)},
  });
}

struct PilotFailureDetails final {
  std::string_view prefix;
  std::string_view attempt_id;
  std::string_view run_id;
  std::string_view attempt_sha256;
  std::string_view category;
  std::string_view stage;
  std::span<const ArtifactBinding> partial;
};

[[nodiscard]] auto publish_pilot_failure(ArtifactSink& sink,
                                         const PilotSessionAuthority& authority,
                                         const PilotFailureDetails& details) -> bool {
  JsonArray artifacts;
  for (const auto& item : details.partial) {
    artifacts.push_back(artifact_reference(item));
  }
  const auto document = canonical(JsonObject{
      {"schema_version", string_value("cpu-prefetch-stage17-pilot-run-failure/1")},
      {"session_id", string_value(authority.session_id)},
      {"attempt_id", string_value(details.attempt_id)},
      {"run_id", string_value(details.run_id)},
      {"attempt_sha256", string_value(details.attempt_sha256)},
      {"failure_category", string_value(details.category)},
      {"failure_stage", string_value(details.stage)},
      {"partial_artifacts", JsonValue(std::move(artifacts))},
      {"completed_at_utc", string_value(utc_now())},
      {"retry_allowed", JsonValue(false)},
      {"session_complete", JsonValue(false)},
      {"synthetic_test_only", JsonValue(authority.synthetic_test_only)},
      {"phase18_authority", JsonValue(false)},
  });
  if (!document) {
    return false;
  }
  auto published = sink.publish(
      {"STAGE17_PILOT_RUN_FAILURE", "cpu-prefetch-stage17-pilot-run-failure/1",
       "application/json", std::string(details.prefix) + "failure-v1.json",
       bytes(document.value())});
  return published.has_value();
}

[[nodiscard]] auto hex_u64(std::uint64_t value) -> std::string {
  std::ostringstream output;
  output << std::hex << std::setw(16) << std::setfill('0') << value;
  return output.str();
}

struct Q15PhaseSession final {
  platform::LinuxQ15PlatformOperations platform;
  platform::LinuxQ15PerfOperations perf;
  std::unique_ptr<platform::Q15PreparedProbeMemory> memory;
  std::array<platform::HardwarePrefetchMsrValue, 3U> prestate{};
  std::optional<platform::Q15ProbePassObservation> h0_regular;
  std::optional<platform::Q15ProbePassObservation> h0_pointer;
  std::string session_id;
  // Real CPU identity Q15-R resolved via read_x86_family_model(); Q15-W
  // reuses it (rather than re-reading CPUID or hardcoding one model) so
  // both halves of the same session agree on which registered mapping's
  // control_cpus applies, matching ADR-0172/0173's per-model registry.
  platform::CpuFamilyModel identity{};
};

[[nodiscard]] auto probe_observation(const platform::Q15ProbePassObservation& value,
                                     const platform::Q15PreparedProbeMemory& memory)
    -> JsonValue {
  const auto integrity =
      value.integrity.content_unchanged() &&
      (value.kind == platform::Q15ProbeKind::regular_stream ||
       value.integrity.passes_pointer_cycle(value.integrity.counted_load_count));
  return JsonValue(JsonObject{
      {"counter_value", uint_value(value.counted.counter.all_pf_count)},
      {"minor_faults", uint_value(value.counted.minor_faults)},
      {"major_faults", uint_value(value.counted.major_faults)},
      {"cpu_verified", JsonValue(value.cpu_passes(memory.cpu()))},
      {"residency_verified",
       JsonValue(value.residency_passes(memory.numa_node(), memory.page_count()))},
      {"integrity_verified", JsonValue(integrity)},
  });
}

[[nodiscard]] auto assessed_probe(const platform::Q15ProbePassObservation& h0,
                                  const platform::Q15ProbePassObservation& h1,
                                  std::size_t line_count) -> JsonValue {
  const auto assessment = platform::evaluate_q15_probe_pair(
      h0.kind, h0.counted, h1.counted, h1.integrity, line_count);
  return JsonValue(JsonObject{
      {"counter_value", uint_value(h1.counted.counter.all_pf_count)},
      {"accepted", JsonValue(assessment.accepted)},
      {"integrity_verified", JsonValue(assessment.integrity_passed)},
  });
}

[[nodiscard]] auto load_q15_phase_session(const JsonObject& input)
    -> protocol::Result<std::shared_ptr<Q15PhaseSession>> {
  constexpr std::array fields{"authorization_sha256"sv, "qualification_id"sv,
                              "attempt_id"sv, "session_id"sv,
                              "probe_platform_binding"sv};
  const auto* binding = require_object(input, "probe_platform_binding");
  constexpr std::array binding_fields{"cpu"sv, "numa_node"sv,
                                      "verified_local_llc_bytes"sv,
                                      "verified_base_page_bytes"sv};
  const auto cpu = binding == nullptr ? std::optional<std::uint64_t>{}
                                      : uint_member(*binding, "cpu");
  const auto node = binding == nullptr ? std::optional<std::uint64_t>{}
                                       : uint_member(*binding, "numa_node");
  const auto llc = binding == nullptr
                       ? std::optional<std::uint64_t>{}
                       : uint_member(*binding, "verified_local_llc_bytes");
  const auto page = binding == nullptr
                        ? std::optional<std::uint64_t>{}
                        : uint_member(*binding, "verified_base_page_bytes");
  if (!exact_fields(input, fields) || binding == nullptr ||
      !exact_fields(*binding, binding_fields) || !cpu || !node || !llc || !page ||
      *cpu > std::numeric_limits<std::uint32_t>::max() ||
      *node > std::numeric_limits<std::uint32_t>::max() || *llc == 0U || *page == 0U ||
      string_member(input, "authorization_sha256") == nullptr ||
      string_member(input, "qualification_id") == nullptr ||
      string_member(input, "attempt_id") == nullptr ||
      string_member(input, "session_id") == nullptr) {
    return failure<std::shared_ptr<Q15PhaseSession>>(
        "$/action_inputs", "S17-Q15R-INPUT",
        "Q15-R requires its exact fixed session and platform binding");
  }
  const auto identity = platform::read_x86_family_model();
  const auto mapping = identity
                           ? platform::find_hardware_prefetch_mapping(identity.value())
                           : std::nullopt;
  std::fprintf(stderr,
               "S17-Q15R-CPU-DIAG identity_present=%d family=%u model=0x%02x "
               "mapping_registered=%d cpu_set_accepted=%d\n",
               identity ? 1 : 0, identity ? identity.value().family : 0U,
               identity ? identity.value().model : 0U, mapping.has_value() ? 1 : 0,
               (mapping.has_value() && mapping->control_cpus.has_value()) ? 1 : 0);
  if (!identity || !mapping) {
    return failure<std::shared_ptr<Q15PhaseSession>>(
        "$/action_inputs", "S17-Q15R-CPU",
        "Q15-R requires a registered CPU mapping (06_55H or 06_3EH)");
  }
  if (!mapping->control_cpus.has_value()) {
    return failure<std::shared_ptr<Q15PhaseSession>>(
        "$/action_inputs", "S17-Q15R-CPU-SET",
        "Q15-R for mapping " + std::string(mapping->mapping_id) +
            " has no accepted CPU set yet; a separate pair-identity ADR for "
            "this stand (the same kind ADR-0043 provided for 06_55H) is "
            "required first");
  }
  auto session = std::make_shared<Q15PhaseSession>();
  session->identity = identity.value();
  platform::SystemPosixFileOperations files;
  platform::LinuxHardwarePrefetchMsrBackend reader(
      files, platform::FixedMsrAccess::read_only, mapping->control_cpus.value());
  for (std::size_t index = 0U; index < session->prestate.size(); ++index) {
    const auto selected_cpu = mapping->control_cpus.value()[index];
    const auto value = reader.read(selected_cpu);
    if (!value) {
      return failure<std::shared_ptr<Q15PhaseSession>>(
          "$/action_inputs", "S17-Q15R-MSR-READ", "fixed MSR prestate read failed");
    }
    session->prestate[index] = {selected_cpu, value.value()};
  }
  auto memory = platform::Q15PreparedProbeMemory::create(
      {static_cast<std::uint32_t>(*cpu), static_cast<std::uint32_t>(*node), *llc,
       *page},
      session->platform);
  if (!memory) {
    return failure<std::shared_ptr<Q15PhaseSession>>(
        "$/action_inputs/probe_platform_binding", "S17-Q15R-MEMORY",
        "private same-buffer mapping preparation failed");
  }
  session->memory = std::move(memory.value());
  session->session_id = *string_member(input, "session_id");
  auto regular =
      platform::run_q15_probe_pass(platform::Q15ProbeKind::regular_stream,
                                   *session->memory, session->perf, session->platform);
  if (!regular) {
    return failure<std::shared_ptr<Q15PhaseSession>>(
        "$/action_inputs/probe_platform_binding", "S17-Q15R-REGULAR-PROBE",
        "real H0 regular-stream probe failed");
  }
  auto pointer =
      platform::run_q15_probe_pass(platform::Q15ProbeKind::pointer_dependent,
                                   *session->memory, session->perf, session->platform);
  if (!pointer) {
    return failure<std::shared_ptr<Q15PhaseSession>>(
        "$/action_inputs/probe_platform_binding", "S17-Q15R-POINTER-PROBE",
        "real H0 pointer-stream probe failed");
  }
  session->h0_regular = std::move(regular.value());
  session->h0_pointer = std::move(pointer.value());
  return protocol::Result<std::shared_ptr<Q15PhaseSession>>::success(session);
}

[[nodiscard]] auto publish_q15_r(const JsonObject& input, Q15PhaseSession& session,
                                 ArtifactSink& sink)
    -> protocol::Result<ActionOutcome> {
  if (!session.h0_regular || !session.h0_pointer) {
    return failure<ActionOutcome>(
        "$/action_inputs/probe_platform_binding", "S17-Q15R-PROBE-MISSING",
        "Q15-R requires both completed H0 probe observations");
  }
  // Reuse the exact mapping load_q15_phase_session already resolved and
  // sealed into this session, so the emitted cpu_family/cpu_model/
  // mapping_id honestly reflect which registered model this real run
  // actually executed on, not a hardcoded literal.
  const auto mapping = platform::find_hardware_prefetch_mapping(session.identity);
  if (!mapping || !mapping->control_cpus.has_value()) {
    return failure<ActionOutcome>("$/action_inputs", "S17-Q15R-CPU",
                                  "Q15-R session has no accepted CPU mapping");
  }
  const auto& regular_observation = session.h0_regular.value();
  const auto& pointer_observation = session.h0_pointer.value();
  const auto evidence = validate_q15_r_probe_evidence(
      regular_observation, pointer_observation, session.memory->cpu(),
      session.memory->numa_node(), session.memory->page_count(),
      session.memory->line_count());
  if (!evidence) {
    return protocol::Result<ActionOutcome>::failure(evidence.errors());
  }
  JsonArray values;
  for (const auto& value : session.prestate) {
    values.emplace_back(
        JsonObject{{"cpu", uint_value(value.cpu)},
                   {"complete_value_hex", string_value(hex_u64(value.value))}});
  }
  queue::RingSpscQueue ring({64U}, {kCacheLineBytes});
  lifecycle::TerminationControl termination({kCacheLineBytes});
  const auto atomics = ring.atomic_lock_free_evidence();
  const auto layout = ring.layout_evidence();
  const auto termination_evidence = termination.evidence();
  auto document = canonical(JsonObject{
      {"schema_version", string_value("cpu-prefetch-stage17-q15-r-output/3")},
      {"qualification_id", string_value(*string_member(input, "qualification_id"))},
      {"authorization_sha256",
       string_value(*string_member(input, "authorization_sha256"))},
      {"attempt_id", string_value(*string_member(input, "attempt_id"))},
      {"session_id", string_value(session.session_id)},
      {"cpu_family", uint_value(session.identity.family)},
      {"cpu_model", uint_value(session.identity.model)},
      {"mapping_id", string_value(mapping->mapping_id)},
      {"prestate", JsonValue(std::move(values))},
      {"buffer_size_bytes", uint_value(session.memory->byte_count())},
      {"buffer_content_sha256", string_value(session.memory->prepared_sha256().hex())},
      {"regular_probe", probe_observation(regular_observation, *session.memory)},
      {"pointer_probe", probe_observation(pointer_observation, *session.memory)},
      {"pointer_atomic_lock_free",
       JsonValue(atomics.always_lock_free && atomics.runtime_lock_free)},
      {"queue_layout_passed",
       JsonValue(layout.bases_aligned && layout.ownership_lines_separated)},
      {"termination_atomic_lock_free",
       JsonValue(termination_evidence.always_lock_free &&
                 termination_evidence.runtime_lock_free)},
      {"read_only", JsonValue(true)},
      {"complete", JsonValue(true)},
  });
  if (!document) {
    return protocol::Result<ActionOutcome>::failure(document.errors());
  }
  auto atomic_layout_raw = canonical(JsonObject{
      {"schema_version",
       string_value("cpu-prefetch-stage17-q15-r-atomic-layout-raw/1")},
      {"session_id", string_value(session.session_id)},
      {"qualification_id", string_value(*string_member(input, "qualification_id"))},
      {"pointer_atomic_width_bytes", uint_value(atomics.atomic_pointer_width_bytes)},
      {"pointer_atomic_alignment_bytes",
       uint_value(atomics.atomic_pointer_alignment_bytes)},
      {"termination_atomic_width_bytes",
       uint_value(termination_evidence.atomic_width_bytes)},
      {"termination_atomic_alignment_bytes",
       uint_value(termination_evidence.atomic_alignment_bytes)},
      {"cache_line_bytes", uint_value(layout.requested_cache_line_bytes)},
      {"pointer_atomic_runtime_lock_free",
       JsonValue(atomics.always_lock_free && atomics.runtime_lock_free)},
      {"termination_atomic_runtime_lock_free",
       JsonValue(termination_evidence.always_lock_free &&
                 termination_evidence.runtime_lock_free)},
      {"queue_layout_passed",
       JsonValue(layout.bases_aligned && layout.ownership_lines_separated)},
      {"ownership_lines_separated", JsonValue(layout.ownership_lines_separated)},
      {"termination_dedicated_line",
       JsonValue(termination_evidence.dedicated_cache_line)},
  });
  if (!atomic_layout_raw) {
    return protocol::Result<ActionOutcome>::failure(atomic_layout_raw.errors());
  }
  // PRFCHW support is a CPU-model-wide microarchitectural fact, not per-core;
  // Q15-R has no real producer/consumer thread pair (a single probe CPU), so
  // one observation on that CPU honestly stands for both schema fields below.
  const auto prefetch_capability =
      X86CurrentCpuSoftwarePrefetchCapabilityBackend{}.observe();
  // ADR-0175: reuse the exact mapping already sealed into this session (the
  // same pattern already used for the hardware-prefetch mapping two lines
  // below), so a real run on a PRFCHW-free CPU honestly records its own
  // registered mapping id instead of a hardcoded literal naming the other
  // mapping.
  const auto software_mapping = find_software_prefetch_mapping(session.identity);
  if (!software_mapping) {
    return failure<ActionOutcome>(
        "$/action_inputs", "S17-Q15R-SOFTWARE-PREFETCH-CPU",
        "Q15-R session has no accepted software-prefetch mapping");
  }
  auto software_prefetch_raw = canonical(JsonObject{
      {"schema_version",
       string_value("cpu-prefetch-stage17-q15-r-software-prefetch-raw/2")},
      {"session_id", string_value(session.session_id)},
      {"qualification_id", string_value(*string_member(input, "qualification_id"))},
      {"mapping_id", string_value(std::string(software_mapping->mapping_id))},
      {"observed_cpu", uint_value(session.memory->cpu())},
      {"producer_maximum_extended_leaf",
       uint_value(prefetch_capability.maximum_extended_leaf)},
      {"producer_extended_leaf_ecx", uint_value(prefetch_capability.extended_leaf_ecx)},
      {"producer_prfchw_supported", JsonValue(prefetch_capability.prfchw_supported)},
      {"consumer_maximum_extended_leaf",
       uint_value(prefetch_capability.maximum_extended_leaf)},
      {"consumer_extended_leaf_ecx", uint_value(prefetch_capability.extended_leaf_ecx)},
      {"consumer_prfchw_supported", JsonValue(prefetch_capability.prfchw_supported)},
  });
  if (!software_prefetch_raw) {
    return protocol::Result<ActionOutcome>::failure(software_prefetch_raw.errors());
  }
  // Both entries below are already required to pass observation_passes above,
  // which enforces singleton_affinity and entry_cpu == exit_cpu == the one
  // prepared CPU for each probe: on any published session, the OS affinity
  // mask was restricted to exactly that CPU before either probe ran and was
  // never changed again, so migration across all four samples is structurally
  // zero, not merely unobserved between them.
  const auto migration_sample = [](std::string_view probe, std::string_view point,
                                   std::uint32_t cpu) {
    return JsonValue(JsonObject{{"probe", string_value(std::string(probe))},
                                {"point", string_value(std::string(point))},
                                {"cpu", uint_value(cpu)}});
  };
  JsonArray migration_samples;
  migration_samples.push_back(
      migration_sample("regular_stream", "entry", regular_observation.entry_cpu));
  migration_samples.push_back(
      migration_sample("regular_stream", "exit", regular_observation.exit_cpu));
  migration_samples.push_back(
      migration_sample("pointer_dependent", "entry", pointer_observation.entry_cpu));
  migration_samples.push_back(
      migration_sample("pointer_dependent", "exit", pointer_observation.exit_cpu));
  auto cpu_migration_raw = canonical(JsonObject{
      {"schema_version",
       string_value("cpu-prefetch-stage17-q15-r-cpu-migration-raw/1")},
      {"session_id", string_value(session.session_id)},
      {"qualification_id", string_value(*string_member(input, "qualification_id"))},
      {"expected_cpu", uint_value(session.memory->cpu())},
      {"samples", JsonValue(std::move(migration_samples))},
      {"singleton_affinity",
       JsonValue(JsonObject{
           {"regular_stream", JsonValue(regular_observation.singleton_affinity)},
           {"pointer_dependent", JsonValue(pointer_observation.singleton_affinity)},
       })},
  });
  if (!cpu_migration_raw) {
    return protocol::Result<ActionOutcome>::failure(cpu_migration_raw.errors());
  }
  // ADR-0149: Q15-R's regular_stream and pointer_dependent probes share one
  // physical buffer but are two distinct temporal measurement windows, so
  // both are reported as their own honestly-named region rather than
  // collapsed into one. unavailable/wrong-node counts are summed across the
  // before/during/after snapshots of each region (not deduplicated by page
  // index): observation_passes above already requires every snapshot of
  // both probes to individually pass Q15ResidencySnapshot::passes, so a
  // published session always has zero here regardless of counting choice.
  const auto residency_region = [](std::string_view name, std::uint32_t expected_node,
                                   const platform::Q15ResidencySnapshot& before,
                                   const platform::Q15ResidencySnapshot& during,
                                   const platform::Q15ResidencySnapshot& after) {
    const auto count_unavailable = [](const platform::Q15ResidencySnapshot& snap) {
      return static_cast<std::uint64_t>(
          std::count_if(snap.page_nodes.begin(), snap.page_nodes.end(),
                        [](std::int32_t node) { return node < 0; }));
    };
    const auto count_wrong_node =
        [expected_node](const platform::Q15ResidencySnapshot& snap) {
          return static_cast<std::uint64_t>(std::count_if(
              snap.page_nodes.begin(), snap.page_nodes.end(),
              [expected_node](std::int32_t node) {
                return node >= 0 && static_cast<std::uint32_t>(node) != expected_node;
              }));
        };
    std::uint64_t migrated = 0U;
    for (std::size_t index = 0U;
         index < before.page_nodes.size() && index < after.page_nodes.size(); ++index) {
      if (before.page_nodes[index] != after.page_nodes[index]) {
        ++migrated;
      }
    }
    return JsonValue(JsonObject{
        {"region", string_value(std::string(name))},
        {"expected_node", uint_value(expected_node)},
        {"before_page_count", uint_value(before.page_nodes.size())},
        {"during_page_count", uint_value(during.page_nodes.size())},
        {"after_page_count", uint_value(after.page_nodes.size())},
        {"unavailable_page_count",
         uint_value(count_unavailable(before) + count_unavailable(during) +
                    count_unavailable(after))},
        {"wrong_node_page_count",
         uint_value(count_wrong_node(before) + count_wrong_node(during) +
                    count_wrong_node(after))},
        {"migrated_page_count", uint_value(migrated)},
    });
  };
  JsonArray residency_regions;
  residency_regions.push_back(residency_region(
      "regular_stream_probe_buffer", session.memory->numa_node(),
      regular_observation.before_residency, regular_observation.during_residency,
      regular_observation.after_residency));
  residency_regions.push_back(residency_region(
      "pointer_dependent_probe_buffer", session.memory->numa_node(),
      pointer_observation.before_residency, pointer_observation.during_residency,
      pointer_observation.after_residency));
  auto address_residency_raw = canonical(JsonObject{
      {"schema_version",
       string_value("cpu-prefetch-stage17-q15-r-address-residency-raw/1")},
      {"session_id", string_value(session.session_id)},
      {"qualification_id", string_value(*string_member(input, "qualification_id"))},
      {"mechanism_id",
       string_value(std::string("LINUX_MOVE_PAGES_PER_PAGE_NUMA_NODE_QUERY"))},
      {"regions", JsonValue(std::move(residency_regions))},
  });
  if (!address_residency_raw) {
    return protocol::Result<ActionOutcome>::failure(address_residency_raw.errors());
  }
  return publish_all(
      sink,
      {{"Q15_R_READ_ONLY_PRESTATE", "cpu-prefetch-stage17-q15-r-output/3",
        "application/json", "q15-r-output-v3.json", bytes(document.value())},
       {"Q15_R_ATOMIC_LAYOUT_RAW", "cpu-prefetch-stage17-q15-r-atomic-layout-raw/1",
        "application/json", "q15-r-atomic-layout-raw-v1.json",
        bytes(atomic_layout_raw.value())},
       {"Q15_R_ADDRESS_RESIDENCY_RAW",
        "cpu-prefetch-stage17-q15-r-address-residency-raw/1", "application/json",
        "q15-r-address-residency-raw-v1.json", bytes(address_residency_raw.value())},
       {"Q15_R_SOFTWARE_PREFETCH_RAW",
        "cpu-prefetch-stage17-q15-r-software-prefetch-raw/2", "application/json",
        "q15-r-software-prefetch-raw-v1.json", bytes(software_prefetch_raw.value())},
       {"Q15_R_CPU_MIGRATION_RAW", "cpu-prefetch-stage17-q15-r-cpu-migration-raw/1",
        "application/json", "q15-r-cpu-migration-raw-v1.json",
        bytes(cpu_migration_raw.value())}},
      false, false, "Q15_R_READ_ONLY_COMPLETE");
}

[[nodiscard]] auto parse_prestate(const JsonObject& input,
                                  std::span<const std::uint32_t> expected_cpus)
    -> protocol::Result<std::array<platform::HardwarePrefetchMsrValue, 3U>> {
  const auto* value = member(input, "prestate");
  const auto* array = value == nullptr ? nullptr : value->as_array();
  if (array == nullptr || array->size() != 3U || expected_cpus.size() != 3U) {
    return failure<std::array<platform::HardwarePrefetchMsrValue, 3U>>(
        "$/action_inputs/prestate", "S17-Q15W-PRESTATE",
        "Q15-W requires three complete prestate values");
  }
  std::array<platform::HardwarePrefetchMsrValue, 3U> result{};
  for (std::size_t index = 0U; index < result.size(); ++index) {
    const auto* object = (*array)[index].as_object();
    if (object == nullptr || uint_member(*object, "cpu") != expected_cpus[index]) {
      return failure<std::array<platform::HardwarePrefetchMsrValue, 3U>>(
          "$/action_inputs/prestate", "S17-Q15W-PRESTATE-CPU",
          "Q15-W prestate CPU order drifted");
    }
    const auto* text = string_member(*object, "complete_value_hex");
    std::uint64_t parsed = 0U;
    if (text == nullptr || text->size() != 16U) {
      return failure<std::array<platform::HardwarePrefetchMsrValue, 3U>>(
          "$/action_inputs/prestate", "S17-Q15W-PRESTATE-HEX",
          "Q15-W complete prestate must use fixed-width lowercase hex");
    }
    const auto [end, error] =
        std::from_chars(text->data(), text->data() + text->size(), parsed, 16);
    if (error != std::errc{} || end != text->data() + text->size()) {
      return failure<std::array<platform::HardwarePrefetchMsrValue, 3U>>(
          "$/action_inputs/prestate", "S17-Q15W-PRESTATE-HEX",
          "Q15-W complete prestate is malformed");
    }
    result[index] = {expected_cpus[index], parsed};
  }
  return protocol::Result<std::array<platform::HardwarePrefetchMsrValue, 3U>>::success(
      result);
}

struct ResolvedHardwareMapping final {
  platform::CpuFamilyModel identity;
  std::string_view mapping_id;
  std::span<const std::uint32_t> control_cpus;
};

[[nodiscard]] auto mapping_from_hardware(const JsonObject& input)
    -> std::optional<ResolvedHardwareMapping> {
  const auto* mapping_id = string_member(input, "mapping_id");
  for (const auto& mapping : platform::kHardwarePrefetchMappings) {
    if (mapping_id != nullptr && mapping.mapping_id == *mapping_id &&
        mapping.control_cpus.has_value()) {
      return ResolvedHardwareMapping{{mapping.family, mapping.model},
                                     mapping.mapping_id,
                                     mapping.control_cpus.value()};
    }
  }
  return std::nullopt;
}

[[nodiscard]] auto parse_mapped_prestate(const JsonObject& input)
    -> protocol::Result<std::array<platform::HardwarePrefetchMsrValue, 3U>> {
  const auto mapping = mapping_from_hardware(input);
  if (mapping) {
    return parse_prestate(input, mapping->control_cpus);
  }
  return failure<std::array<platform::HardwarePrefetchMsrValue, 3U>>(
      "$/action_inputs/hardware_control/mapping_id", "S17-HARDWARE-MAPPING",
      "hardware prestate requires a registered mapping with assigned CPUs");
}

[[nodiscard]] auto require_hardware_mapping(const JsonObject& input)
    -> ResolvedHardwareMapping {
  const auto mapping = mapping_from_hardware(input);
  if (!mapping) {
    throw std::invalid_argument("hardware mapping is not registered");
  }
  return mapping.value();
}

class PilotWholePlotControl final {
public:
  PilotWholePlotControl(std::array<platform::HardwarePrefetchMsrValue, 3U> prestate,
                        const JsonObject& hardware)
      : mapping_(require_hardware_mapping(hardware)),
        writer_(writer_files_, platform::FixedMsrAccess::read_write,
                mapping_.control_cpus),
        verifier_(verifier_files_, platform::FixedMsrAccess::read_only,
                  mapping_.control_cpus),
        control_(mapping_.identity, prestate,
                 {.writer = writer_, .verifier = verifier_}) {}

  [[nodiscard]] auto enter(std::string_view state) -> bool {
    if (state != "H0" && state != "H1") {
      return false;
    }
    const auto observed = platform::read_x86_family_model();
    return observed &&
           control_.enter(observed.value(), state == "H0"
                                                ? protocol::RequestedHardwareState::h0
                                                : protocol::RequestedHardwareState::h1);
  }

  [[nodiscard]] auto leave() noexcept -> bool { return control_.leave(); }
  [[nodiscard]] auto mapping_id() const noexcept -> std::string_view {
    return mapping_.mapping_id;
  }
  [[nodiscard]] auto apply_readback() const noexcept
      -> std::span<const platform::HardwarePrefetchMsrValue> {
    return control_.apply_readback();
  }
  [[nodiscard]] auto restore_readback() const noexcept
      -> std::span<const platform::HardwarePrefetchMsrValue> {
    return control_.restore_readback();
  }

private:
  ResolvedHardwareMapping mapping_;
  platform::SystemPosixFileOperations writer_files_;
  platform::SystemPosixFileOperations verifier_files_;
  platform::LinuxHardwarePrefetchMsrBackend writer_;
  platform::LinuxHardwarePrefetchMsrBackend verifier_;
  platform::HardwarePrefetchWholePlotControl control_;
};

[[nodiscard]] auto publish_calibration_hardware_evidence(
    ArtifactSink& sink, FixedAction action, std::string_view plan_sha,
    std::string_view q15_w_result_sha, std::size_t run_count,
    const PilotWholePlotControl& control) -> protocol::Result<ArtifactBinding> {
  JsonArray apply;
  for (const auto& value : control.apply_readback()) {
    apply.emplace_back(JsonObject{
        {"cpu", uint_value(value.cpu)},
        {"complete_value_hex", string_value(hex_u64(value.value))},
    });
  }
  JsonArray restore;
  for (const auto& value : control.restore_readback()) {
    restore.emplace_back(JsonObject{
        {"cpu", uint_value(value.cpu)},
        {"complete_value_hex", string_value(hex_u64(value.value))},
    });
  }
  const auto action_id = std::string(to_string(action));
  auto document = canonical(JsonObject{
      {"schema_version",
       string_value("cpu-prefetch-stage17-calibration-hardware-state/2")},
      {"action_id", string_value(action_id)},
      {"plan_sha256", string_value(plan_sha)},
      {"mapping_id", string_value(control.mapping_id())},
      {"q15_w_result_sha256", string_value(q15_w_result_sha)},
      {"whole_plot_order",
       JsonValue(JsonArray{string_value("H0"), string_value("H1")})},
      {"apply_readback", JsonValue(std::move(apply))},
      {"restore_readback", JsonValue(std::move(restore))},
      {"run_count", uint_value(run_count)},
      {"restoration_verified", JsonValue(true)},
      {"phase18_authority", JsonValue(false)},
  });
  if (!document) {
    return protocol::Result<ArtifactBinding>::failure(document.errors());
  }
  return sink.publish({
      "STAGE17_CALIBRATION_HARDWARE_STATE",
      "cpu-prefetch-stage17-calibration-hardware-state/2",
      "application/json",
      std::string("stage17-") + action_id + "-hardware-state-v2.json",
      bytes(document.value()),
  });
}

// Diagnostic-only knob (ADR-0150) for testing whether the small, real,
// nonzero h1_all_pf_count residual observed after the MSR H1 write is an
// artifact of the narrow window between that write and the start of the
// counted region, rather than a hard hardware floor. Absent or unparsable
// (the default) returns zero and leaves every prior code path byte-for-byte
// unchanged. A fixed file path, not an environment variable: the worker
// subprocess is launched with FIXED_ENVIRONMENT (LANG/LC_ALL/PATH/TZ only,
// see stage17_fixed_action_executor_v2.py), a deliberate hermetic boundary
// this diagnostic must not weaken, but filesystem access is unaffected.
[[nodiscard]] auto q15_w_h1_transition_delay_nanoseconds() noexcept -> std::uint64_t {
  std::ifstream stream("/tmp/cpu-prefetch-q15w-h1-delay-nanoseconds");
  if (!stream.is_open()) {
    return 0U;
  }
  std::uint64_t parsed = 0U;
  stream >> parsed;
  if (stream.fail()) {
    return 0U;
  }
  return parsed;
}

// Tight busy-wait on the platform's own monotonic clock -- deliberately not
// a sleep syscall, so the thread never gives up the CPU or risks migration,
// and deliberately touches no probe memory, so it cannot itself perturb
// residency or the counted traversal it precedes. Best-effort: a clock-read
// failure ends the wait early rather than failing the whole transaction,
// since this delay is diagnostic instrumentation, not a correctness gate.
auto spin_wait_nanoseconds(platform::Q15PlatformOperations& platform,
                           std::uint64_t nanoseconds) noexcept -> void {
  if (nanoseconds == 0U) {
    return;
  }
  const auto start = platform.monotonic_raw_nanoseconds();
  const auto* start_value = start.value_if();
  if (start_value == nullptr) {
    return;
  }
  for (;;) {
    const auto now = platform.monotonic_raw_nanoseconds();
    const auto* now_value = now.value_if();
    if (now_value == nullptr || *now_value - *start_value >= nanoseconds) {
      return;
    }
  }
}

[[nodiscard]] auto q15_w(const JsonObject& input, Q15PhaseSession& session,
                         ArtifactSink& sink) -> protocol::Result<ActionOutcome> {
  constexpr std::array fields{"authorization_sha256"sv, "q15_r_attempt_sha256"sv,
                              "q15_r_result_sha256"sv, "session_id"sv, "prestate"sv};
  // Reuse the exact mapping Q15-R already resolved and sealed into this
  // session, rather than re-reading CPUID or hardcoding one model -- Q15-R
  // already fail-closed on an unregistered/unassigned mapping, so this is
  // provably re-resolvable here.
  const auto mapping = platform::find_hardware_prefetch_mapping(session.identity);
  if (!mapping || !mapping->control_cpus.has_value()) {
    return failure<ActionOutcome>("$/action_inputs", "S17-Q15W-CPU",
                                  "Q15-W session has no accepted CPU mapping");
  }
  const auto prestate = parse_prestate(input, mapping->control_cpus.value());
  const auto* authorization = string_member(input, "authorization_sha256");
  const auto* q15_r_attempt = string_member(input, "q15_r_attempt_sha256");
  const auto* q15_r_result = string_member(input, "q15_r_result_sha256");
  const auto* session_id = string_member(input, "session_id");
  if (!exact_fields(input, fields) || !prestate || authorization == nullptr ||
      q15_r_attempt == nullptr || q15_r_result == nullptr || session_id == nullptr ||
      *session_id != session.session_id || prestate.value() != session.prestate ||
      session.memory == nullptr || !session.h0_regular || !session.h0_pointer ||
      workload::sha256(session.memory->bytes()) != session.memory->prepared_sha256()) {
    return failure<ActionOutcome>("$/action_inputs", "S17-Q15W-INPUT",
                                  "Q15-W requires the exact live Q15-R session");
  }
  platform::SystemPosixFileOperations live_files;
  platform::LinuxHardwarePrefetchMsrBackend live_reader(
      live_files, platform::FixedMsrAccess::read_only, mapping->control_cpus.value());
  for (const auto& expected : session.prestate) {
    const auto observed = live_reader.read(expected.cpu);
    if (!observed || observed.value() != expected.value) {
      return failure<ActionOutcome>(
          "$/action_inputs/prestate", "S17-Q15W-LIVE-PRESTATE",
          "live complete MSR prestate differs from sealed Q15-R evidence");
    }
  }
  const auto plan = platform::make_hardware_prefetch_plan(
      session.identity, protocol::RequestedHardwareState::h1, prestate.value());
  if (!plan) {
    return failure<ActionOutcome>("$/action_inputs/prestate", "S17-Q15W-PLAN",
                                  "Q15-W fixed plan is invalid");
  }
  platform::SystemPosixFileOperations writer_files;
  platform::SystemPosixFileOperations verifier_files;
  platform::LinuxHardwarePrefetchMsrBackend writer(writer_files,
                                                   platform::FixedMsrAccess::read_write,
                                                   mapping->control_cpus.value());
  platform::LinuxHardwarePrefetchMsrBackend verifier(
      verifier_files, platform::FixedMsrAccess::read_only,
      mapping->control_cpus.value());
  std::vector<platform::HardwarePrefetchMsrValue> written;
  std::vector<platform::HardwarePrefetchMsrValue> apply_readback;
  std::vector<platform::HardwarePrefetchMsrValue> restore_readback;
  bool apply_verified = true;
  for (const auto& requested : plan.value().requested) {
    const auto applied = writer.write(requested.cpu, requested.value);
    if (!applied.succeeded) {
      apply_verified = false;
      break;
    }
    written.push_back(requested);
    const auto observed = verifier.read(requested.cpu);
    if (!observed || observed.value() != requested.value) {
      apply_verified = false;
      break;
    }
    apply_readback.push_back({requested.cpu, observed.value()});
  }
  const auto h1_transition_delay_nanoseconds = q15_w_h1_transition_delay_nanoseconds();
  std::optional<platform::Q15ProbePassObservation> h1_regular;
  std::optional<platform::Q15ProbePassObservation> h1_pointer;
  if (apply_verified) {
    spin_wait_nanoseconds(session.platform, h1_transition_delay_nanoseconds);
    auto regular =
        platform::run_q15_probe_pass(platform::Q15ProbeKind::regular_stream,
                                     *session.memory, session.perf, session.platform);
    if (regular) {
      h1_regular = std::move(regular.value());
      auto pointer =
          platform::run_q15_probe_pass(platform::Q15ProbeKind::pointer_dependent,
                                       *session.memory, session.perf, session.platform);
      if (pointer) {
        h1_pointer = std::move(pointer.value());
      }
    }
  }
  bool restoration_verified = true;
  for (auto position = written.rbegin(); position != written.rend(); ++position) {
    const auto prior =
        std::ranges::find_if(session.prestate, [position](const auto& value) {
          return value.cpu == position->cpu;
        });
    if (prior == session.prestate.end()) {
      restoration_verified = false;
      continue;
    }
    const auto restored = writer.write(prior->cpu, prior->value);
    const auto observed = verifier.read(prior->cpu);
    if (!restored.succeeded || !observed || observed.value() != prior->value) {
      restoration_verified = false;
      continue;
    }
    restore_readback.push_back({prior->cpu, observed.value()});
  }
  restoration_verified =
      restoration_verified && restore_readback.size() == session.prestate.size();
  const bool regular_accepted =
      h1_regular.has_value() &&
      platform::evaluate_q15_probe_pair(
          platform::Q15ProbeKind::regular_stream, session.h0_regular->counted,
          h1_regular->counted, h1_regular->integrity, session.memory->line_count())
          .accepted;
  const bool pointer_accepted =
      h1_pointer.has_value() &&
      platform::evaluate_q15_probe_pair(
          platform::Q15ProbeKind::pointer_dependent, session.h0_pointer->counted,
          h1_pointer->counted, h1_pointer->integrity, session.memory->line_count())
          .accepted;
  JsonArray apply;
  JsonArray restore;
  for (const auto& value : apply_readback) {
    apply.emplace_back(
        JsonObject{{"cpu", uint_value(value.cpu)},
                   {"complete_value_hex", string_value(hex_u64(value.value))}});
  }
  for (const auto& value : restore_readback) {
    restore.emplace_back(
        JsonObject{{"cpu", uint_value(value.cpu)},
                   {"complete_value_hex", string_value(hex_u64(value.value))}});
  }
  auto document = canonical(JsonObject{
      {"schema_version", string_value("cpu-prefetch-stage17-q15-w-output/3")},
      {"authorization_sha256", string_value(*authorization)},
      {"q15_r_attempt_sha256", string_value(*q15_r_attempt)},
      {"q15_r_result_sha256", string_value(*q15_r_result)},
      {"session_id", string_value(*session_id)},
      {"live_prestate_matches", JsonValue(true)},
      {"apply_readback", JsonValue(std::move(apply))},
      {"regular_probe",
       h1_regular ? assessed_probe(*session.h0_regular, *h1_regular,
                                   session.memory->line_count())
                  : JsonValue(JsonObject{{"counter_value", uint_value(0U)},
                                         {"accepted", JsonValue(false)},
                                         {"integrity_verified", JsonValue(false)}})},
      {"pointer_probe",
       h1_pointer ? assessed_probe(*session.h0_pointer, *h1_pointer,
                                   session.memory->line_count())
                  : JsonValue(JsonObject{{"counter_value", uint_value(0U)},
                                         {"accepted", JsonValue(false)},
                                         {"integrity_verified", JsonValue(false)}})},
      {"restore_readback", JsonValue(std::move(restore))},
      {"restoration_verified", JsonValue(restoration_verified)},
      {"quarantine_operation",
       JsonValue(JsonObject{{"performed", JsonValue(false)},
                            {"reason", string_value("RESTORATION_VERIFIED")}})},
      {"complete", JsonValue(apply_verified && regular_accepted && pointer_accepted &&
                             restoration_verified)},
  });
  if (!document) {
    return protocol::Result<ActionOutcome>::failure(document.errors());
  }
  const bool complete =
      apply_verified && regular_accepted && pointer_accepted && restoration_verified;
  if (!complete) {
    const auto count_or_absent = [](const auto& observation) -> std::string {
      return observation ? std::to_string(observation->counted.counter.all_pf_count)
                         : std::string("ABSENT");
    };
    const std::string diagnostic =
        "Q15-W failed closed after restoration attempt:"
        " apply_verified=" +
        std::string(apply_verified ? "true" : "false") + " restoration_verified=" +
        std::string(restoration_verified ? "true" : "false") +
        " regular_accepted=" + std::string(regular_accepted ? "true" : "false") +
        " pointer_accepted=" + std::string(pointer_accepted ? "true" : "false") +
        " h0_regular_all_pf_count=" +
        std::to_string(session.h0_regular->counted.counter.all_pf_count) +
        " h1_regular_all_pf_count=" + count_or_absent(h1_regular) +
        " h0_pointer_all_pf_count=" +
        std::to_string(session.h0_pointer->counted.counter.all_pf_count) +
        " h1_pointer_all_pf_count=" + count_or_absent(h1_pointer) +
        " h1_transition_delay_nanoseconds=" +
        std::to_string(h1_transition_delay_nanoseconds);
    return failure<ActionOutcome>("$/action_inputs", "S17-Q15W-TRANSACTION",
                                  diagnostic);
  }
  return publish_all(
      sink,
      {{"Q15_W_TRANSACTION", "cpu-prefetch-stage17-q15-w-output/3", "application/json",
        "q15-w-output-v3.json", bytes(document.value())}},
      true, false, "Q15_W_RESTORED_COMPLETE");
}

class PicosecondClock final {
public:
  PicosecondClock() : clock_(make_clock()) {}

  [[nodiscard]] auto read() noexcept -> timing::ClockReadResult {
    return clock_.read();
  }

  [[nodiscard]] auto read_ticks() noexcept -> lifecycle::TickRead {
    const auto reading = read();
    return {reading.status == timing::ClockReadStatus::ok,
            reading.status == timing::ClockReadStatus::ok
                ? reading.sample.relative_picoseconds
                : 0U};
  }

private:
  [[nodiscard]] static auto make_clock() -> timing::MonotonicRawClock {
    const auto origin = timing::MonotonicRawClock::capture_origin();
    if (origin.status != timing::ClockReadStatus::ok) {
      throw std::runtime_error("CLOCK_MONOTONIC_RAW origin failed");
    }
    return timing::MonotonicRawClock(timing::ClockOrigin{origin.absolute_nanoseconds});
  }

  timing::MonotonicRawClock clock_;
};

[[nodiscard]] auto load_sealed_runner_ticket(const JsonObject& input)
    -> protocol::Result<AdmissionTicket> {
  const auto* admission_object = require_object(input, "runner_admission");
  const auto* admission_sha = string_member(input, "runner_admission_sha256");
  const auto* evidence_sha = string_member(input, "runner_evidence_set_sha256");
  if (admission_object == nullptr || admission_sha == nullptr ||
      evidence_sha == nullptr) {
    return failure<AdmissionTicket>("$/action_inputs/runner_admission",
                                    "S17-RUN-ADMISSION",
                                    "sealed runner admission is absent");
  }
  const auto admission_document =
      protocol::json::canonicalize(JsonValue(*admission_object));
  const auto* evidence_value = member(*admission_object, "evidence");
  const auto evidence_document =
      evidence_value == nullptr
          ? protocol::Result<std::string>::failure(
                make_error(protocol::ErrorCategory::missing_field,
                           "$/action_inputs/runner_admission/evidence",
                           "S17-RUN-EVIDENCE-SET", "runner evidence family is absent"))
          : protocol::json::canonicalize(*evidence_value);
  if (!admission_document || !evidence_document ||
      sha256(admission_document.value()) != *admission_sha ||
      sha256(evidence_document.value()) != *evidence_sha) {
    return failure<AdmissionTicket>("$/action_inputs/runner_admission",
                                    "S17-RUN-ADMISSION-HASH",
                                    "sealed runner admission/evidence bytes drifted");
  }
  const auto admission = load_admission(admission_document.value());
  if (!admission) {
    return protocol::Result<AdmissionTicket>::failure(admission.errors());
  }
  const int self_fd = ::open("/proc/self/exe", O_RDONLY | O_CLOEXEC);
  const auto self = self_fd >= 0
                        ? read_regular_fd(self_fd, kMaximumWorkerBytes)
                        : failure<std::string>("$/runner_admission", "S17-RUN-SELF",
                                               "fixed worker identity is unavailable");
  if (self_fd >= 0) {
    static_cast<void>(::close(self_fd));
  }
  if (!self || sha256(self.value()) != admission.value().binary_sha256) {
    return failure<AdmissionTicket>(
        "$/runner_admission/binary_sha256", "S17-RUN-BINARY",
        "runner admission does not bind the executing worker");
  }
  const auto repository = foundation::repository_info();
  const AdmissionTrustAnchor trust{
      std::string(repository.source_revision), admission.value().binary_sha256,
      admission.value().stand_id, admission.value().binding_id,
      repository.source_dirty};
  return admit_runner_from_sealed_controller(
      admission.value(), trust,
      {std::string(*admission_sha), std::string(*evidence_sha)});
}

[[nodiscard]] auto current_software_prefetch_mapping_id() -> std::string_view {
  const auto identity = platform::read_x86_family_model();
  const auto* observed_identity = identity.value_if();
  if (observed_identity == nullptr) {
    return {};
  }
  const auto mapping = find_software_prefetch_mapping(*observed_identity);
  return mapping ? mapping->mapping_id : std::string_view{};
}

[[nodiscard]] auto q16a_capture(const JsonObject& input, const std::string& prefix)
    -> protocol::Result<std::vector<ArtifactPayload>> {
  constexpr std::array fields{"capacity"sv,
                              "sample_count"sv,
                              "calibration_plan_sha256"sv,
                              "seed_id"sv,
                              "seed_hex"sv,
                              "cache_line_bytes"sv,
                              "base_page_bytes"sv,
                              "runner_admission"sv,
                              "runner_admission_sha256"sv,
                              "runner_evidence_set_sha256"sv,
                              "context_ordinal"sv,
                              "repetition_ordinal"sv,
                              "hardware_state"sv,
                              "placement"sv,
                              "working_set_class"sv};
  const auto capacity = uint_member(input, "capacity");
  const auto samples = uint_member(input, "sample_count");
  const auto* plan_sha = string_member(input, "calibration_plan_sha256");
  const auto* seed_id = string_member(input, "seed_id");
  const auto* seed_hex = string_member(input, "seed_hex");
  const auto cache_line = uint_member(input, "cache_line_bytes");
  const auto base_page = uint_member(input, "base_page_bytes");
  const auto context = uint_member(input, "context_ordinal");
  const auto repetition = uint_member(input, "repetition_ordinal");
  const auto* hardware_state = string_member(input, "hardware_state");
  const auto* placement = string_member(input, "placement");
  const auto* working_set = string_member(input, "working_set_class");
  if (!exact_fields(input, fields) || !capacity || !samples || *capacity < 8U ||
      *samples == 0U || seed_id == nullptr || seed_hex == nullptr ||
      seed_hex->size() != 64U || !cache_line || !base_page || *cache_line == 0U ||
      *base_page == 0U || *capacity > std::numeric_limits<std::size_t>::max() ||
      *samples > std::numeric_limits<std::size_t>::max() || plan_sha == nullptr ||
      !context || *context >= 12U || !repetition || hardware_state == nullptr ||
      (*hardware_state != "H0" && *hardware_state != "H1") || placement == nullptr ||
      (*placement != "NEAR" && *placement != "FAR") || working_set == nullptr ||
      (*working_set != "L2_RESIDENT" && *working_set != "LLC_RESIDENT" &&
       *working_set != "BEYOND_LLC")) {
    return failure<std::vector<ArtifactPayload>>("$/action_inputs", "S17-Q16A-INPUT",
                                                 "Q16a fixed plan input is invalid");
  }
  const auto ticket = load_sealed_runner_ticket(input);
  if (!ticket || ticket.value().package() != protocol::QueuePackage::r0) {
    return ticket ? failure<std::vector<ArtifactPayload>>(
                        "$/action_inputs/runner_admission/package", "S17-Q16A-TICKET",
                        "Q16a requires the admitted R0 ring-off ticket")
                  : protocol::Result<std::vector<ArtifactPayload>>::failure(
                        ticket.errors());
  }
  workload::EventArena arena({static_cast<std::size_t>(*capacity),
                              static_cast<std::size_t>(*cache_line),
                              static_cast<std::size_t>(*base_page),
                              workload::MasterSeed::from_hex(*seed_hex), *seed_id});
  queue::RingSpscQueue ring({static_cast<std::size_t>(*capacity)},
                            {static_cast<std::size_t>(*cache_line)});
  calibration::RingDemandTrace trace(static_cast<std::size_t>(*samples));
  PicosecondClock clock;
  std::atomic<std::uint64_t> phase{0U};
  std::atomic<bool> failed{false};
  LinuxCurrentThreadBindingBackend binding;
  X86CurrentCpuSoftwarePrefetchCapabilityBackend capability;
  const auto count = static_cast<std::size_t>(*samples);
  std::thread producer([&] {
    if (!binding.bind_and_verify(ticket.value().workers().producer_cpu).passes() ||
        !capability.observe().passes_for_mapping(
            current_software_prefetch_mapping_id())) {
      failed.store(true, std::memory_order_release);
      return;
    }
    for (std::size_t index = 0U; index < count; ++index) {
      while (phase.load(std::memory_order_acquire) != index * 2U &&
             !failed.load(std::memory_order_acquire)) {
        X86PauseRelax{}.relax();
      }
      const auto selection = arena.select(workload::LogicalSequence{index});
      const auto pointer = queue::EventPointer::from(selection.record);
      if (!pointer ||
          calibration::capture_producer_ring_demand(clock, ring, *pointer, trace)
                  .outcome != calibration::RingAttemptOutcome::advanced) {
        failed.store(true, std::memory_order_release);
        return;
      }
      phase.fetch_add(1U, std::memory_order_release);
    }
  });
  std::thread consumer([&] {
    if (!binding.bind_and_verify(ticket.value().workers().consumer_cpu).passes() ||
        !capability.observe().passes_for_mapping(
            current_software_prefetch_mapping_id())) {
      failed.store(true, std::memory_order_release);
      return;
    }
    for (std::size_t index = 0U; index < count; ++index) {
      while (phase.load(std::memory_order_acquire) != index * 2U + 1U &&
             !failed.load(std::memory_order_acquire)) {
        X86PauseRelax{}.relax();
      }
      if (failed.load(std::memory_order_acquire) ||
          calibration::capture_consumer_ring_demand(clock, ring, trace).outcome !=
              calibration::RingAttemptOutcome::advanced) {
        failed.store(true, std::memory_order_release);
        return;
      }
      phase.fetch_add(1U, std::memory_order_release);
    }
  });
  producer.join();
  consumer.join();
  if (failed.load(std::memory_order_acquire) ||
      phase.load(std::memory_order_acquire) != *samples * 2U) {
    return failure<std::vector<ArtifactPayload>>(
        "$/action_inputs", "S17-Q16A-CAPTURE",
        "Q16a affined ring-demand capture failed");
  }
  const auto& series = trace.series();
  const auto tick_array = [](const auto& ticks) {
    JsonArray values;
    values.reserve(ticks.size());
    for (const auto tick : ticks) {
      values.emplace_back(uint_value(tick));
    }
    return JsonValue(std::move(values));
  };
  auto document = canonical(JsonObject{
      {"schema_version", string_value("cpu-prefetch-stage17-q16a-output/3")},
      {"calibration_plan_sha256", string_value(*plan_sha)},
      {"seed_id", string_value(*seed_id)},
      {"context_ordinal", uint_value(*context)},
      {"repetition_ordinal", uint_value(*repetition)},
      {"hardware_state", string_value(*string_member(input, "hardware_state"))},
      {"placement", string_value(*string_member(input, "placement"))},
      {"working_set_class", string_value(*string_member(input, "working_set_class"))},
      {"sample_count", uint_value(*samples)},
      {"producer_demand_count", uint_value(series.producer_demand_ticks.size())},
      {"consumer_demand_count", uint_value(series.consumer_demand_ticks.size())},
      {"producer_issue_count", uint_value(series.producer_issue_ticks.size())},
      {"consumer_issue_count", uint_value(series.consumer_issue_ticks.size())},
      {"producer_full_count", uint_value(series.producer_full_count)},
      {"consumer_empty_count", uint_value(series.consumer_empty_count)},
      {"ring_off", JsonValue(true)},
      {"confirmatory_outcomes_accessed", JsonValue(false)},
      {"complete", JsonValue(true)},
  });
  if (!document) {
    return protocol::Result<std::vector<ArtifactPayload>>::failure(document.errors());
  }
  auto trace_document = canonical(JsonObject{
      {"schema_version", string_value("cpu-prefetch-stage17-q16a-trace/3")},
      {"calibration_plan_sha256", string_value(*plan_sha)},
      {"seed_id", string_value(*seed_id)},
      {"context_ordinal", uint_value(*context)},
      {"repetition_ordinal", uint_value(*repetition)},
      {"hardware_state", string_value(*string_member(input, "hardware_state"))},
      {"placement", string_value(*string_member(input, "placement"))},
      {"working_set_class", string_value(*string_member(input, "working_set_class"))},
      {"producer_demand_ticks", tick_array(series.producer_demand_ticks)},
      {"consumer_demand_ticks", tick_array(series.consumer_demand_ticks)},
      {"producer_issue_ticks", tick_array(series.producer_issue_ticks)},
      {"consumer_issue_ticks", tick_array(series.consumer_issue_ticks)},
      {"producer_full_count", uint_value(series.producer_full_count)},
      {"consumer_empty_count", uint_value(series.consumer_empty_count)},
      {"ring_off", JsonValue(true)},
      {"confirmatory_outcomes_accessed", JsonValue(false)},
  });
  if (!trace_document) {
    return protocol::Result<std::vector<ArtifactPayload>>::failure(
        trace_document.errors());
  }
  return protocol::Result<std::vector<ArtifactPayload>>::success(
      {{"Q16A_RING_DISTANCE_CAPTURE", "cpu-prefetch-stage17-q16a-output/3",
        "application/json", prefix + "output-v3.json", bytes(document.value())},
       {"Q16A_RING_DEMAND_TRACE", "cpu-prefetch-stage17-q16a-trace/3",
        "application/json", prefix + "trace-v3.json", bytes(trace_document.value())}});
}

[[nodiscard]] auto q16a_plan(const JsonObject& input, ArtifactSink& sink)
    -> protocol::Result<ActionOutcome> {
  constexpr std::array fields{"plan_sha256"sv, "hardware_control"sv, "captures"sv};
  constexpr std::array hardware_fields{"mapping_id"sv, "q15_w_result_sha256"sv,
                                       "prestate"sv};
  const auto* plan_sha = string_member(input, "plan_sha256");
  const auto* hardware_control = require_object(input, "hardware_control");
  const auto hardware_prestate =
      hardware_control == nullptr
          ? failure<std::array<platform::HardwarePrefetchMsrValue, 3U>>(
                "$/action_inputs/hardware_control", "S17-Q16A-HARDWARE",
                "Q16a hardware-control binding is absent")
          : parse_mapped_prestate(*hardware_control);
  const auto* captures_value = member(input, "captures");
  const auto* captures =
      captures_value == nullptr ? nullptr : captures_value->as_array();
  if (!exact_fields(input, fields) || plan_sha == nullptr || captures == nullptr ||
      captures->empty() || hardware_control == nullptr ||
      !exact_fields(*hardware_control, hardware_fields) || !hardware_prestate ||
      string_member(*hardware_control, "mapping_id") == nullptr ||
      !platform::is_accepted_hardware_prefetch_mapping_id(
          *string_member(*hardware_control, "mapping_id")) ||
      string_member(*hardware_control, "q15_w_result_sha256") == nullptr) {
    return failure<ActionOutcome>("$/action_inputs", "S17-Q16A-PLAN-FAMILY",
                                  "Q16a requires one frozen capture family");
  }
  const std::set<std::string> states{"H0", "H1"};
  const std::set<std::string> placements{"NEAR", "FAR"};
  const std::set<std::string> working_sets{"L2_RESIDENT", "LLC_RESIDENT", "BEYOND_LLC"};
  std::map<std::string, std::size_t> per_context;
  std::set<std::string> run_ids;
  std::vector<ArtifactBinding> bindings;
  bindings.reserve(captures->size() * 2U + 1U);
  PilotWholePlotControl whole_plot_control(hardware_prestate.value(),
                                           *hardware_control);
  std::string active_state;
  std::set<std::string> completed_states;
  for (std::size_t index = 0U; index < captures->size(); ++index) {
    const auto* capture = (*captures)[index].as_object();
    const auto* state =
        capture == nullptr ? nullptr : string_member(*capture, "hardware_state");
    const auto* placement =
        capture == nullptr ? nullptr : string_member(*capture, "placement");
    const auto* working_set =
        capture == nullptr ? nullptr : string_member(*capture, "working_set_class");
    const auto* run_id =
        capture == nullptr ? nullptr : string_member(*capture, "seed_id");
    const auto context = capture == nullptr ? std::optional<std::uint64_t>{}
                                            : uint_member(*capture, "context_ordinal");
    const auto repetition = capture == nullptr
                                ? std::optional<std::uint64_t>{}
                                : uint_member(*capture, "repetition_ordinal");
    if (capture == nullptr || state == nullptr || !states.contains(*state) ||
        placement == nullptr || !placements.contains(*placement) ||
        working_set == nullptr || !working_sets.contains(*working_set) ||
        run_id == nullptr || !run_ids.insert(*run_id).second || !context ||
        *context >= 12U || !repetition ||
        string_member(*capture, "calibration_plan_sha256") == nullptr ||
        *string_member(*capture, "calibration_plan_sha256") != *plan_sha) {
      return failure<ActionOutcome>("$/action_inputs/captures",
                                    "S17-Q16A-CAPTURE-FAMILY",
                                    "Q16a capture context/lineage is invalid");
    }
    if (active_state != *state) {
      if (!active_state.empty()) {
        if (!whole_plot_control.leave()) {
          return failure<ActionOutcome>(
              "$/action_inputs/hardware_control", "S17-Q16A-RESTORE",
              "Q16a prior hardware whole plot could not be restored");
        }
        completed_states.insert(active_state);
      }
      if (completed_states.contains(*state) || !whole_plot_control.enter(*state)) {
        return failure<ActionOutcome>("$/action_inputs/hardware_control",
                                      "S17-Q16A-HARDWARE-ENTER",
                                      "Q16a hardware whole-plot order/readback failed");
      }
      active_state = *state;
    }
    const auto key = *state + "/" + *placement + "/" + *working_set;
    ++per_context[key];
    auto payloads = q16a_capture(*capture, [&] {
      std::ostringstream stream;
      stream << "q16a-c" << std::setw(2) << std::setfill('0') << *context << "-r"
             << std::setw(3) << *repetition << '-';
      return stream.str();
    }());
    if (!payloads) {
      return protocol::Result<ActionOutcome>::failure(payloads.errors());
    }
    for (auto& payload : payloads.value()) {
      auto published = sink.publish(std::move(payload));
      if (!published) {
        return protocol::Result<ActionOutcome>::failure(published.errors());
      }
      bindings.push_back(std::move(published.value()));
    }
  }
  if (per_context.size() != 12U ||
      std::any_of(per_context.begin(), per_context.end(),
                  [](const auto& item) { return item.second < 59U; })) {
    return failure<ActionOutcome>("$/action_inputs/captures", "S17-Q16A-MATRIX",
                                  "Q16a six-context/two-state matrix is incomplete");
  }
  if (!whole_plot_control.leave()) {
    return failure<ActionOutcome>(
        "$/action_inputs/hardware_control", "S17-Q16A-FINAL-RESTORE",
        "Q16a final hardware whole plot could not be restored");
  }
  auto hardware = publish_calibration_hardware_evidence(
      sink, FixedAction::q16a, *plan_sha,
      *string_member(*hardware_control, "q15_w_result_sha256"), captures->size(),
      whole_plot_control);
  if (!hardware) {
    return protocol::Result<ActionOutcome>::failure(hardware.errors());
  }
  bindings.push_back(std::move(hardware.value()));
  return protocol::Result<ActionOutcome>::success(
      {std::move(bindings), true, false, "Q16A_CAPTURE_COMPLETE"});
}

class DiscoveryBudgetedSink final : public ArtifactSink {
public:
  struct Limits final {
    std::uint64_t total;
    std::uint64_t metadata;
  };
  DiscoveryBudgetedSink(ArtifactSink& sink, Limits limits)
      : sink_(sink), remaining_(limits.total), metadata_remaining_(limits.metadata) {}
  DiscoveryBudgetedSink(DiscoveryBudgetedSink& sink, Limits limits)
      : sink_(sink), remaining_(limits.total), metadata_remaining_(limits.metadata),
        parent_budget_(&sink) {}
  // A broker has already published and the directory sink verified these exact
  // bytes. Charge their metadata before the next capture can begin.
  auto account_existing(const ArtifactBinding& binding) -> bool {
    const bool metadata = binding.media_type == "application/json";
    if (binding.size_bytes > remaining_ ||
        (metadata && binding.size_bytes > metadata_remaining_) ||
        (parent_budget_ != nullptr && !parent_budget_->account_existing(binding)))
      return false;
    remaining_ -= binding.size_bytes;
    if (metadata)
      metadata_remaining_ -= binding.size_bytes;
    return true;
  }
  auto publish(ArtifactPayload artifact) -> protocol::Result<ArtifactBinding> override {
    const auto size = artifact.bytes.size();
    const bool metadata = artifact.media_type == "application/json";
    if (size > remaining_ || (metadata && size > metadata_remaining_)) {
      return failure<ArtifactBinding>("$/discovery/budget",
                                      "S17-DISCOVERY-OUTPUT-BUDGET",
                                      "artifact exceeds prospective output budget");
    }
    auto result = sink_.publish(std::move(artifact));
    if (result) {
      remaining_ -= size;
      if (metadata) {
        metadata_remaining_ -= size;
      }
    }
    return result;
  }

private:
  ArtifactSink& sink_;
  std::uint64_t remaining_;
  std::uint64_t metadata_remaining_;
  DiscoveryBudgetedSink* parent_budget_{nullptr};
};

struct DiscoveryPublicationContext final {
  ArtifactSink& sink;
  std::size_t ordinal;
  std::vector<ArtifactBinding> artifacts;
  bool counts_sufficient{false};
  static auto publish(void* opaque,
                      const calibration::NativeDiscoveryPublicationView& view) noexcept
      -> bool {
    auto& context = *static_cast<DiscoveryPublicationContext*>(opaque);
    try {
      if (view.producer[1U] != nullptr && view.consumer[1U] != nullptr) {
        const auto producer =
            view.producer[1U]->trace.worker_series(calibration::RingWorker::producer);
        const auto consumer =
            view.consumer[1U]->trace.worker_series(calibration::RingWorker::consumer);
        context.counts_sufficient = producer.demand_ticks.size() >= 100'000U &&
                                    producer.issue_ticks.size() >= 100'000U &&
                                    consumer.demand_ticks.size() >= 100'000U &&
                                    consumer.issue_ticks.size() >= 100'000U;
      }
      auto result = publish_discovery_capture(context.sink, context.ordinal, view);
      if (!result) {
        return false;
      }
      context.artifacts = std::move(result.value());
      return true;
    } catch (...) {
      return false;
    }
  }
};

[[nodiscard]] auto discovery_action(const JsonObject& inputs, ArtifactSink& sink)
    -> protocol::Result<ActionOutcome> {
  const auto* plan = require_object(inputs, "plan");
  const auto* hardware = require_object(inputs, "hardware_control");
  const auto* captures_value = plan == nullptr ? nullptr : member(*plan, "captures");
  const auto* captures =
      captures_value == nullptr ? nullptr : captures_value->as_array();
  const auto* native_value = member(inputs, "native_captures");
  const auto* native = native_value == nullptr ? nullptr : native_value->as_array();
  const auto repository = foundation::repository_info();
  const auto design = plan == nullptr ? std::nullopt : native_discovery_design(*plan);
  if (plan == nullptr || hardware == nullptr || captures == nullptr ||
      captures->size() != 36U || native == nullptr || native->size() != 36U ||
      string_member(*plan, "source_revision") == nullptr ||
      *string_member(*plan, "source_revision") != repository.source_revision ||
      repository.source_dirty || bool_member(*plan, "clean_source") == nullptr ||
      !*bool_member(*plan, "clean_source") || !design.has_value()) {
    return failure<ActionOutcome>(
        "$/discovery", "S17-DISCOVERY-PLAN",
        "discovery requires a clean source-bound 36-capture plan");
  }
  const auto prestate = parse_mapped_prestate(*hardware);
  const auto mapping = mapping_from_hardware(*hardware);
  const auto plan_bytes = canonical(*plan);
  const auto* study_budget = require_object(*plan, "budget");
  const auto study_metadata = study_budget == nullptr
                                  ? std::nullopt
                                  : uint_member(*study_budget, "metadata_output_bytes");
  if (!prestate || !mapping || !plan_bytes || !study_metadata ||
      *study_metadata == 0U) {
    return failure<ActionOutcome>(
        "$/discovery", "S17-DISCOVERY-PRESTATE",
        "discovery mapping, prestate or metadata budget is absent");
  }
  std::vector<calibration::NativeDiscoveryCapturePlan> parsed;
  parsed.reserve(36U);
  std::array<std::uint64_t, 36U> watchdogs{};
  std::array<std::uint64_t, 36U> output_budgets{};
  std::array<std::uint64_t, 36U> metadata_budgets{};
  for (std::size_t index = 0U; index < 36U; ++index) {
    const auto* capture = (*captures)[index].as_object();
    const auto* specification = (*native)[index].as_object();
    const auto* resources = specification == nullptr
                                ? nullptr
                                : require_object(*specification, "resources");
    const auto* monitoring = specification == nullptr
                                 ? nullptr
                                 : require_object(*specification, "monitoring");
    const auto* budget =
        capture == nullptr ? nullptr : require_object(*capture, "budget");
    const auto watchdog =
        budget == nullptr ? std::nullopt : uint_member(*budget, "watchdog_ns");
    const auto output =
        budget == nullptr ? std::nullopt : uint_member(*budget, "max_output_bytes");
    const auto metadata = budget == nullptr
                              ? std::nullopt
                              : uint_member(*budget, "metadata_output_bytes");
    if (capture == nullptr || resources == nullptr || monitoring == nullptr ||
        uint_member(*capture, "ordinal") != index ||
        uint_member(*specification, "ordinal") != index || !watchdog ||
        *watchdog == 0U ||
        *watchdog >
            static_cast<std::uint64_t>(std::numeric_limits<std::int64_t>::max()) /
                1'000'000'000U * 1'000'000'000U ||
        !output || *output == 0U || !metadata || *metadata == 0U) {
      return failure<ActionOutcome>("$/discovery/native_captures",
                                    "S17-DISCOVERY-NATIVE-INPUTS",
                                    "native capture or finite budget is absent");
    }
    auto native_plan = parse_native_discovery_capture(*capture, *resources, *monitoring,
                                                      prestate.value(), *design);
    if (!native_plan) {
      return protocol::Result<ActionOutcome>::failure(native_plan.errors());
    }
    if (native_plan.value().hardware_identity != mapping->identity) {
      return failure<ActionOutcome>(
          "$/discovery/hardware", "S17-DISCOVERY-HARDWARE-IDENTITY",
          "native readback identity differs from whole-plot mapping");
    }
    parsed.push_back(std::move(native_plan.value()));
    watchdogs[index] = *watchdog;
    output_budgets[index] = *output;
    metadata_budgets[index] = *metadata;
  }
  const auto plan_sha = sha256(plan_bytes.value());
  PilotWholePlotControl control(prestate.value(), *hardware);
  JsonArray retained;
  JsonArray final_native_results;
  JsonArray whole_plots;
  std::vector<ArtifactBinding> bindings;
  std::string active_state;
  bool mandatory_failed = false;
  bool restoration_verified = true;
  const auto values = [](std::span<const platform::HardwarePrefetchMsrValue> observed) {
    JsonArray result;
    for (const auto& value : observed) {
      result.emplace_back(
          JsonObject{{"cpu", uint_value(value.cpu)},
                     {"complete_value_hex", string_value(hex_u64(value.value))}});
    }
    return JsonValue(std::move(result));
  };
  const auto leave = [&] {
    const bool restored = control.leave();
    restoration_verified = restoration_verified && restored;
    whole_plots.emplace_back(
        JsonObject{{"state", string_value(active_state)},
                   {"apply_readback", values(control.apply_readback())},
                   {"restore_readback", values(control.restore_readback())},
                   {"restoration_verified", JsonValue(restored)}});
    active_state.clear();
    return restored;
  };
  for (std::size_t index = 0U; index < parsed.size(); ++index) {
    const auto state = index < 18U ? "H0"sv : "H1"sv;
    if (active_state != state) {
      if (!active_state.empty() && !leave()) {
        mandatory_failed = true;
        break;
      }
      active_state = state;
      if (!control.enter(state)) {
        mandatory_failed = true;
        break;
      }
    }
    DiscoveryBudgetedSink bounded(
        sink, {.total = output_budgets[index], .metadata = metadata_budgets[index]});
    DiscoveryPublicationContext publication{bounded, index, {}, false};
    const auto deadline = watchdogs[index] / 1'000'000'000U +
                          (watchdogs[index] % 1'000'000'000U != 0U ? 1U : 0U);
    calibration::NativeDiscoveryCaptureResult result;
    try {
      PilotRunDeadline watchdog{std::chrono::seconds(deadline)};
      result = calibration::run_native_discovery_capture(
          parsed[index], {&publication, &DiscoveryPublicationContext::publish});
    } catch (...) {
      result.stop = calibration::NativeDiscoveryCaptureStop::exception;
    }
    final_native_results.push_back(discovery_capture_result_json(result));
    JsonArray capture_artifacts;
    for (const auto& binding : publication.artifacts) {
      capture_artifacts.push_back(file_reference(binding));
      bindings.push_back(binding);
    }
    const bool capacity_limited =
        result.stop == calibration::NativeDiscoveryCaptureStop::trace_capacity;
    const bool complete =
        (result.stop == calibration::NativeDiscoveryCaptureStop::complete ||
         capacity_limited) &&
        result.publication_succeeded && publication.artifacts.size() == 7U;
    if (!complete) {
      mandatory_failed = true;
      break;
    }
    retained.emplace_back(JsonObject{
        {"ordinal", uint_value(index)},
        {"warmup_run_id", string_value(parsed[index].discovery.run_ids[0U].value())},
        {"measurement_run_id",
         string_value(parsed[index].discovery.run_ids[1U].value())},
        {"artifacts", JsonValue(std::move(capture_artifacts))},
        {"native_stop", string_value(capacity_limited ? "trace_capacity" : "complete")},
        {"native_validity",
         string_value(!capacity_limited && publication.counts_sufficient
                          ? "VALID"
                          : "INSUFFICIENT")},
        {"failure_reasons", JsonValue(JsonArray{})}});
  }
  if (!active_state.empty() && !leave()) {
    mandatory_failed = true;
  }
  DiscoveryBudgetedSink metadata_sink(
      sink, {.total = *study_metadata, .metadata = *study_metadata});
  const auto hardware_bytes = canonical(JsonObject{
      {"schema_version", string_value("cpu-prefetch-stage17-discovery-hardware/1")},
      {"plan_sha256", string_value(plan_sha)},
      {"mapping_id", string_value(control.mapping_id())},
      {"whole_plots", JsonValue(std::move(whole_plots))},
      {"native_results_after_cleanup", JsonValue(std::move(final_native_results))},
      {"restoration_verified", JsonValue(restoration_verified)},
      {"mandatory_failure", JsonValue(mandatory_failed)},
      {"phase18_authority", JsonValue(false)}});
  if (!hardware_bytes) {
    return protocol::Result<ActionOutcome>::failure(hardware_bytes.errors());
  }
  auto hardware_binding = metadata_sink.publish(
      {"DISCOVERY_HARDWARE_STATE", "cpu-prefetch-stage17-discovery-hardware/1",
       "application/json", "studyhardware.json", bytes(hardware_bytes.value())});
  if (!hardware_binding) {
    return protocol::Result<ActionOutcome>::failure(hardware_binding.errors());
  }
  bindings.push_back(hardware_binding.value());
  if (mandatory_failed || !restoration_verified || retained.size() != 36U) {
    return failure<ActionOutcome>("$/discovery", "S17-DISCOVERY-MANDATORY-FAILURE",
                                  "discovery stopped; retained evidence is incomplete "
                                  "and cannot select a duration");
  }
  const auto report = canonical(
      JsonObject{{"schema_version",
                  string_value("cpu-prefetch-stage17-discovery-retention-report/1")},
                 {"plan_sha256", string_value(plan_sha)},
                 {"captures", JsonValue(std::move(retained))},
                 {"hardware_state", file_reference(hardware_binding.value())},
                 {"diagnostic_only", JsonValue(true)},
                 {"scientific_validity", string_value("NOT_ASSESSED")},
                 {"eligible_for_duration_selection", JsonValue(false)},
                 {"formal_runs_contributed", uint_value(0U)},
                 {"execution_authority", JsonValue(false)}});
  if (!report) {
    return protocol::Result<ActionOutcome>::failure(report.errors());
  }
  auto report_binding = metadata_sink.publish(
      {"DISCOVERY_RETENTION_REPORT",
       "cpu-prefetch-stage17-discovery-retention-report/1", "application/json",
       "retention-report.json", bytes(report.value())});
  if (!report_binding) {
    return protocol::Result<ActionOutcome>::failure(report_binding.errors());
  }
  bindings.push_back(std::move(report_binding.value()));
  return protocol::Result<ActionOutcome>::success(
      {std::move(bindings), true, false, "DIAGNOSTIC_ARTIFACTS_RETAINED_UNASSESSED"});
}

template <typename View, typename Publish> struct FormalPublicationContext final {
  ArtifactSink& sink;
  std::size_t ordinal;
  const JsonObject& capture;
  Publish& writer;
  std::vector<ArtifactBinding> artifacts;
  static auto publish(void* opaque, const View& view) noexcept -> bool {
    auto& self = *static_cast<FormalPublicationContext*>(opaque);
    try {
      FormalPublicationTrackingSink tracked(self.sink, self.artifacts);
      auto output = self.writer(tracked, self.ordinal, self.capture, view);
      if (!output)
        return false;
      return true;
    } catch (...) {
      return false;
    }
  }
};

template <typename Plan, typename Result, typename View, typename Parse, typename Run,
          typename Encode, typename Publish, typename Controls>
[[nodiscard]] auto
formal_family_action(FixedAction action, const JsonObject& inputs, ArtifactSink& sink,
                     std::size_t artifacts_per_capture, Parse parse, Run run,
                     Encode encode, Publish publish, Controls controls)
    -> protocol::Result<ActionOutcome> {
  constexpr std::array fields{"plan"sv, "hardware_control"sv,
                              "prerequisite_bindings"sv};
  constexpr std::array hardware_fields{"mapping_id"sv, "q15_w_result_sha256"sv,
                                       "prestate"sv};
  const auto* plan = require_object(inputs, "plan");
  const auto* hardware = require_object(inputs, "hardware_control");
  const auto* prerequisites = require_object(inputs, "prerequisite_bindings");
  const auto repository = foundation::repository_info();
  if (!exact_fields(inputs, fields) || plan == nullptr || hardware == nullptr ||
      prerequisites == nullptr || repository.source_dirty ||
      !exact_fields(*hardware, hardware_fields)) {
    return failure<ActionOutcome>("$/formal", "S17-FORMAL-INPUTS",
                                  "formal inputs require a clean source-bound family");
  }
  const auto family = validate_formal_family(action, *plan, repository.source_revision);
  const auto prestate = parse_mapped_prestate(*hardware);
  const auto mapping = mapping_from_hardware(*hardware);
  const auto plan_bytes = canonical(*plan);
  if (!family || !prestate || !mapping || !plan_bytes) {
    return failure<ActionOutcome>(
        "$/formal", "S17-FORMAL-PREFLIGHT",
        "formal family/prestate validation failed before hardware access");
  }
  if (family.value().storage && !sink.has_archive_checkpoint()) {
    return failure<ActionOutcome>("$/formal/archive", "S17-ARCHIVE-BROKER-ABSENT",
                                  "archival family requires a qualified checkpoint "
                                  "broker before hardware access");
  }
  const auto& captures = *member(*plan, "captures")->as_array();
  std::vector<Plan> parsed;
  parsed.reserve(captures.size());
  for (const auto& entry : captures) {
    const auto& item = *entry.as_object();
    const auto* capture = require_object(item, "capture");
    const auto* resources = require_object(item, "resources");
    const auto* monitoring = require_object(item, "monitoring");
    auto native = parse(*capture, *resources, *monitoring, prestate.value());
    if (!native)
      return protocol::Result<ActionOutcome>::failure(native.errors());
    if (controls(native.value()).hardware_identity != mapping->identity) {
      return failure<ActionOutcome>("$/formal", "S17-FORMAL-HARDWARE-IDENTITY",
                                    "formal native and whole-plot identities differ");
    }
    parsed.push_back(std::move(native.value()));
  }
  // No hardware state is entered until the whole prospective family and every
  // native layout have passed. Execution order is the declared H0/H1 whole plots.
  PilotWholePlotControl control(prestate.value(), *hardware);
  DiscoveryBudgetedSink family_sink(sink,
                                    {.total = family.value().max_output_bytes,
                                     .metadata = family.value().max_output_bytes});
  std::vector<ArtifactBinding> bindings;
  JsonArray retained;
  JsonArray final_results;
  JsonArray whole_plots;
  std::string active_state;
  bool mandatory_failure = false;
  bool restoration_verified = true;
  const auto values = [](std::span<const platform::HardwarePrefetchMsrValue> observed) {
    JsonArray result;
    for (const auto& value : observed)
      result.emplace_back(
          JsonObject{{"cpu", uint_value(value.cpu)},
                     {"complete_value_hex", string_value(hex_u64(value.value))}});
    return JsonValue(std::move(result));
  };
  const auto leave = [&] {
    const bool restored = control.leave();
    restoration_verified = restoration_verified && restored;
    whole_plots.emplace_back(
        JsonObject{{"state", string_value(active_state)},
                   {"apply_readback", values(control.apply_readback())},
                   {"restore_readback", values(control.restore_readback())},
                   {"restoration_verified", JsonValue(restored)}});
    active_state.clear();
    return restored;
  };
  for (std::size_t ordinal = 0U; ordinal < parsed.size(); ++ordinal) {
    const auto& capture = *require_object(*captures[ordinal].as_object(), "capture");
    const auto& state = *string_member(capture, "hardware_state");
    if (state != active_state) {
      if (!active_state.empty() && !leave()) {
        mandatory_failure = true;
        break;
      }
      active_state = state;
      if (!control.enter(state)) {
        mandatory_failure = true;
        break;
      }
    }
    const auto& budget = family.value().captures[ordinal];
    DiscoveryBudgetedSink bounded(
        family_sink,
        {.total = budget.max_output_bytes, .metadata = budget.metadata_output_bytes});
    FormalPublicationContext<View, Publish> publication{
        bounded, ordinal, capture, publish, {}};
    Result result;
    try {
      const auto seconds = budget.watchdog_ns / 1'000'000'000U +
                           (budget.watchdog_ns % 1'000'000'000U != 0U ? 1U : 0U);
      PilotRunDeadline watchdog{std::chrono::seconds(seconds)};
      result = run(parsed[ordinal], &publication,
                   &FormalPublicationContext<View, Publish>::publish);
    } catch (...) {
      result.stop = calibration::NativeCaptureStop::exception;
    }
    const auto final_native = encode(result);
    final_results.push_back(final_native);
    JsonArray artifacts;
    for (const auto& binding : publication.artifacts) {
      artifacts.push_back(file_reference(binding));
      bindings.push_back(binding);
    }
    const bool complete = result.stop == calibration::NativeCaptureStop::complete &&
                          result.publication_succeeded &&
                          publication.artifacts.size() == artifacts_per_capture;
    JsonObject capture_receipt{{"ordinal", uint_value(ordinal)},
                               {"artifacts", JsonValue(std::move(artifacts))},
                               {"native_complete", JsonValue(complete)}};
    if (family.value().storage) {
      // The native call has returned after joining workers and releasing its
      // mappings. Durably publish those final facts before entering any codec.
      // The broker separately checks live quiescence and archival byte custody.
      const auto& storage = *family.value().storage;
      capture_receipt.emplace("checkpoint", JsonValue());
      capture_receipt.emplace("archive_custody", JsonValue());
      try {
        // A kernel timer keeps the parked native process single-threaded while
        // bounding blocked publication and reads. The controller owns reaping
        // and hardware recovery after any expiration.
        const auto start = std::chrono::duration_cast<std::chrono::nanoseconds>(
                               std::chrono::steady_clock::now().time_since_epoch())
                               .count();
        if (start < 0 ||
            storage.per_capture_archive_ns > std::numeric_limits<std::uint64_t>::max() -
                                                 static_cast<std::uint64_t>(start))
          throw std::runtime_error("archive interval deadline overflows");
        const auto archive_deadline =
            static_cast<std::uint64_t>(start) + storage.per_capture_archive_ns;
        FormalArchiveDeadline archive_watchdog{
            FormalArchiveAbsoluteDeadline{.monotonic_ns = archive_deadline}};
        DiscoveryBudgetedSink checkpoint_sink(
            bounded,
            {.total = storage.checkpoint_bytes, .metadata = storage.checkpoint_bytes});
        auto checkpoint = publish_formal_checkpoint(
            checkpoint_sink, action, sha256(plan_bytes.value()), capture, final_native,
            publication.artifacts, complete);
        if (!checkpoint) {
          mandatory_failure = true;
        } else {
          bindings.push_back(checkpoint.value());
          capture_receipt.at("checkpoint") = file_reference(checkpoint.value());
          auto custody = sink.archive_checkpoint(checkpoint.value(), archive_deadline);
          if (!custody) {
            mandatory_failure = true;
          } else {
            bindings.push_back(custody.value());
            capture_receipt.at("archive_custody") = file_reference(custody.value());
            if (!bounded.account_existing(custody.value()))
              mandatory_failure = true;
          }
        }
      } catch (...) {
        mandatory_failure = true;
      }
    }
    retained.emplace_back(std::move(capture_receipt));
    if (!complete || mandatory_failure) {
      mandatory_failure = true;
      break;
    }
  }
  if (!active_state.empty() && !leave())
    mandatory_failure = true;
  DiscoveryBudgetedSink metadata(family_sink,
                                 {.total = family.value().metadata_output_bytes,
                                  .metadata = family.value().metadata_output_bytes});
  const auto document = canonical(
      JsonObject{{"schema_version",
                  string_value(family.value().storage
                                   ? "cpu-prefetch-stage17-formal-retention-report/2"
                                   : "cpu-prefetch-stage17-formal-retention-report/1")},
                 {"action_id", string_value(to_string(action))},
                 {"plan_sha256", string_value(sha256(plan_bytes.value()))},
                 {"mapping_id", string_value(control.mapping_id())},
                 {"whole_plots", JsonValue(std::move(whole_plots))},
                 {"native_results_after_cleanup", JsonValue(std::move(final_results))},
                 {"captures", JsonValue(std::move(retained))},
                 {"restoration_verified", JsonValue(restoration_verified)},
                 {"mandatory_failure", JsonValue(mandatory_failure)},
                 {"scientific_validity", string_value("NOT_ASSESSED")},
                 {"execution_authority", JsonValue(false)},
                 {"phase18_authority", JsonValue(false)}});
  if (!document)
    return protocol::Result<ActionOutcome>::failure(document.errors());
  auto report = metadata.publish(
      {"FORMAL_CALIBRATION_RETENTION_REPORT",
       family.value().storage ? "cpu-prefetch-stage17-formal-retention-report/2"
                              : "cpu-prefetch-stage17-formal-retention-report/1",
       "application/json", "formal-retention-report.json", bytes(document.value())});
  if (!report)
    return protocol::Result<ActionOutcome>::failure(report.errors());
  bindings.push_back(std::move(report.value()));
  if (mandatory_failure || !restoration_verified) {
    return failure<ActionOutcome>("$/formal", "S17-FORMAL-MANDATORY-FAILURE",
                                  "formal family stopped; partial raw/control and "
                                  "final cleanup evidence retained");
  }
  return protocol::Result<ActionOutcome>::success(
      {std::move(bindings), true, false, "FORMAL_ARTIFACTS_RETAINED_UNASSESSED"});
}

struct RunCapture final {
  lifecycle::MeasurementExecutionReport report;
  lifecycle::MeasurementExecutionReport warmup_report;
  std::uint64_t checksum;
  std::vector<std::byte> producer_bytes;
  std::vector<std::byte> consumer_bytes;
  workload::Sha256Digest event_records_pre;
  workload::Sha256Digest event_records_post;
  workload::Sha256Digest ordered_index;
  workload::Sha256Digest address_delta;
  std::vector<std::uint64_t> expected_record_indices;
  bool warmup_reset_verified;
  AffinedPreparationEvidence affinity;
  platform::Q15ResidencySnapshot residency_before;
  platform::Q15ResidencySnapshot residency_during;
  platform::Q15ResidencySnapshot residency_after;
  std::uint32_t expected_numa_node;
};

struct PlatformEventMemoryConfig final {
  std::size_t byte_count;
  std::uint32_t node;
};

class PlatformEventMemory final {
public:
  explicit PlatformEventMemory(PlatformEventMemoryConfig config)
      : byte_count_(config.byte_count), node_(config.node) {
    auto mapped = operations_.map_private_anonymous(byte_count_);
    if (!mapped) {
      throw std::runtime_error("event mapping failed");
    }
    address_ = mapped.value();
    if (!operations_.bind_memory({address_, byte_count_, node_}).succeeded ||
        !operations_.disable_transparent_huge_pages(address_, byte_count_).succeeded) {
      static_cast<void>(operations_.unmap(address_, byte_count_));
      address_ = nullptr;
      throw std::runtime_error("event mapping NUMA/page policy failed");
    }
  }

  ~PlatformEventMemory() {
    if (address_ != nullptr) {
      static_cast<void>(operations_.unmap(address_, byte_count_));
    }
  }

  PlatformEventMemory(const PlatformEventMemory&) = delete;
  auto operator=(const PlatformEventMemory&) -> PlatformEventMemory& = delete;

  [[nodiscard]] auto bytes() const noexcept -> std::span<std::byte> {
    return {address_, byte_count_};
  }
  [[nodiscard]] auto operations() noexcept -> platform::LinuxQ15PlatformOperations& {
    return operations_;
  }
  [[nodiscard]] auto node() const noexcept -> std::uint32_t { return node_; }

private:
  platform::LinuxQ15PlatformOperations operations_;
  std::byte* address_{nullptr};
  std::size_t byte_count_{0U};
  std::uint32_t node_{0U};
};

struct PilotPersistentContextConfig final {
  std::size_t capacity;
  std::size_t cache_line_bytes;
  std::size_t base_page_bytes;
  std::uint32_t node;
  std::string seed_hex;
  std::string seed_id;
};

class PilotPersistentContext final {
public:
  explicit PilotPersistentContext(PilotPersistentContextConfig config)
      : capacity_(config.capacity), cache_line_bytes_(config.cache_line_bytes),
        base_page_bytes_(config.base_page_bytes), node_(config.node),
        seed_hex_(std::move(config.seed_hex)), seed_id_(std::move(config.seed_id)),
        memory_({capacity_ * cache_line_bytes_, node_}),
        arena_({capacity_, cache_line_bytes_, base_page_bytes_,
                workload::MasterSeed::from_hex(seed_hex_), seed_id_},
               memory_.bytes()),
        ring_({capacity_}, {cache_line_bytes_}),
        order_({capacity_, cache_line_bytes_, cache_line_bytes_, base_page_bytes_},
               workload::MasterSeed::from_hex(seed_hex_), seed_id_),
        linked_({capacity_}, {cache_line_bytes_}, {base_page_bytes_}, order_.order()) {}

  PilotPersistentContext(const PilotPersistentContext&) = delete;
  auto operator=(const PilotPersistentContext&) -> PilotPersistentContext& = delete;

  [[nodiscard]] auto matches(std::size_t capacity, std::size_t cache_line_bytes,
                             std::size_t base_page_bytes, std::uint32_t node,
                             std::string_view seed_hex,
                             std::string_view seed_id) const noexcept -> bool {
    return capacity_ == capacity && cache_line_bytes_ == cache_line_bytes &&
           base_page_bytes_ == base_page_bytes && node_ == node &&
           seed_hex_ == seed_hex && seed_id_ == seed_id;
  }
  [[nodiscard]] auto arena() noexcept -> workload::EventArena& { return arena_; }
  [[nodiscard]] auto ring() noexcept -> queue::RingSpscQueue& { return ring_; }
  [[nodiscard]] auto linked() noexcept -> queue::LinkedSpscQueue& { return linked_; }
  [[nodiscard]] auto operations() noexcept -> platform::LinuxQ15PlatformOperations& {
    return memory_.operations();
  }

private:
  std::size_t capacity_;
  std::size_t cache_line_bytes_;
  std::size_t base_page_bytes_;
  std::uint32_t node_;
  std::string seed_hex_;
  std::string seed_id_;
  PlatformEventMemory memory_;
  workload::EventArena arena_;
  queue::RingSpscQueue ring_;
  workload::NodeOrderPlan order_;
  queue::LinkedSpscQueue linked_;
};

using PilotPersistentContexts =
    std::map<std::string, std::unique_ptr<PilotPersistentContext>>;

class PilotObservationPreparation final {
public:
  PilotObservationPreparation(CurrentThreadBindingBackend& binding_backend,
                              CurrentCpuSoftwarePrefetchCapabilityBackend& capability,
                              WorkerPair workers,
                              storage::ProducerObservationStream& producer,
                              storage::ConsumerObservationStream& consumer,
                              platform::Q15PlatformOperations& platform,
                              const workload::EventArena& arena,
                              std::uint32_t expected_node)
      : affined_(binding_backend, capability, workers, producer, consumer,
                 current_software_prefetch_mapping_id()),
        platform_(platform), arena_(arena), expected_node_(expected_node) {}

  [[nodiscard]] auto prepare_producer() noexcept -> bool {
    return affined_.prepare_producer();
  }
  [[nodiscard]] auto prepare_consumer() noexcept -> bool {
    return affined_.prepare_consumer();
  }
  [[nodiscard]] auto observe_during_measurement() -> bool {
    auto observed =
        platform_.query_residency(const_cast<std::byte*>(arena_.storage_address()),
                                  arena_.allocated_bytes(), arena_.base_page_bytes());
    if (!observed ||
        !observed.value().passes(expected_node_,
                                 arena_.allocated_bytes() / arena_.base_page_bytes())) {
      return false;
    }
    during_ = std::move(observed.value());
    return true;
  }
  [[nodiscard]] auto evidence() const noexcept -> AffinedPreparationEvidence {
    return affined_.evidence();
  }
  [[nodiscard]] auto during() const -> const platform::Q15ResidencySnapshot& {
    return during_;
  }

private:
  AffinedObservationPreparation affined_;
  platform::Q15PlatformOperations& platform_;
  const workload::EventArena& arena_;
  std::uint32_t expected_node_;
  platform::Q15ResidencySnapshot during_;
};

struct CaptureGeometry final {
  std::span<const std::uint64_t> deadlines;
  std::uint64_t origin_ticks;
  std::uint64_t horizon_ticks;
  std::uint64_t duration_ticks;
  std::uint64_t maximum_attempts;
  std::size_t cache_line_bytes;
};

[[nodiscard]] auto uint_array_member(const JsonObject& object, std::string_view name)
    -> std::optional<std::vector<std::uint64_t>> {
  const auto* value = member(object, name);
  const auto* array = value == nullptr ? nullptr : value->as_array();
  if (array == nullptr) {
    return std::nullopt;
  }
  std::vector<std::uint64_t> result;
  result.reserve(array->size());
  for (const auto& item : *array) {
    const auto* number = item.as_number();
    if (number == nullptr ||
        number->kind != protocol::json::Number::Kind::unsigned_integer) {
      return std::nullopt;
    }
    result.push_back(std::get<std::uint64_t>(number->value));
  }
  return result;
}

[[nodiscard]] auto copy_bytes(std::span<const std::byte> source)
    -> std::vector<std::byte> {
  return {source.begin(), source.end()};
}

template <protocol::QueuePackage PackageKind, typename Package>
[[nodiscard]] auto capture_ticketed_run(const AdmissionTicket& ticket, Package& package,
                                        const workload::EventArena& arena,
                                        const protocol::RunId& run_id,
                                        const CaptureGeometry& geometry,
                                        platform::Q15PlatformOperations& platform_ops,
                                        std::uint32_t expected_node)
    -> protocol::Result<RunCapture> {
  try {
    storage::ProducerObservationStream producer(run_id, geometry.deadlines.size());
    storage::ConsumerObservationStream consumer(run_id, geometry.deadlines.size());
    workload::ConsumerState consumer_state{0U};
    PicosecondClock clock;
    storage::CapturingObservationBackend backend(clock, arena, package, consumer_state,
                                                 producer, consumer);
    lifecycle::TerminationControl termination({geometry.cache_line_bytes});
    LinuxCurrentThreadBindingBackend binding;
    X86CurrentCpuSoftwarePrefetchCapabilityBackend prefetch_capability;
    const auto before =
        platform_ops.query_residency(const_cast<std::byte*>(arena.storage_address()),
                                     arena.allocated_bytes(), arena.base_page_bytes());
    if (!before || !before.value().passes(expected_node, arena.allocated_bytes() /
                                                             arena.base_page_bytes())) {
      return failure<RunCapture>("$/action_inputs", "S17-RUN-RESIDENCY-BEFORE",
                                 "producer-home page residency failed before run");
    }
    PilotObservationPreparation preparation(binding, prefetch_capability,
                                            ticket.workers(), producer, consumer,
                                            platform_ops, arena, expected_node);
    const auto report = execute_static_prepared_measurement<PackageKind>(
        ticket, {geometry.deadlines, geometry.origin_ticks, geometry.horizon_ticks},
        clock, backend, termination, preparation);
    if (report.failure_phase != lifecycle::ExecutionFailurePhase::none ||
        report.failure_reason != lifecycle::ExecutionFailureReason::none ||
        !report.producer_completed || !report.consumer_drained ||
        report.accepted != report.consumed || !preparation.evidence().passes()) {
      producer.seal_incomplete();
      consumer.seal_incomplete();
      return failure<RunCapture>("$/action_inputs", "S17-RUN-LIFECYCLE",
                                 "ticketed lifecycle did not complete validly");
    }
    if (!producer.seal_complete() || !consumer.seal_complete()) {
      return failure<RunCapture>("$/action_inputs", "S17-RUN-SEAL",
                                 "raw observation streams could not be sealed");
    }
    const auto producer_snapshot = producer.snapshot();
    const auto consumer_snapshot = consumer.snapshot();
    const auto after =
        platform_ops.query_residency(const_cast<std::byte*>(arena.storage_address()),
                                     arena.allocated_bytes(), arena.base_page_bytes());
    if (!after || !after.value().passes(expected_node, arena.allocated_bytes() /
                                                           arena.base_page_bytes())) {
      return failure<RunCapture>("$/action_inputs", "S17-RUN-RESIDENCY-AFTER",
                                 "producer-home page residency failed after run");
    }
    std::vector<std::uint64_t> expected;
    expected.reserve(geometry.deadlines.size());
    for (std::uint64_t sequence = 0U; sequence < geometry.deadlines.size();
         ++sequence) {
      expected.push_back(arena.select({sequence}).record_index.value);
    }
    return protocol::Result<RunCapture>::success(
        {report,
         lifecycle::detail::failure_report(lifecycle::ExecutionFailurePhase::none,
                                           lifecycle::ExecutionFailureReason::none, 0U),
         consumer_state.value, copy_bytes(producer_snapshot.bytes),
         copy_bytes(consumer_snapshot.bytes), arena.prepared_content_checksum(),
         arena.content_checksum(), arena.ordered_index_checksum(),
         arena.address_delta_checksum(), std::move(expected), false,
         preparation.evidence(), before.value(), preparation.during(), after.value(),
         expected_node});
  } catch (const std::exception&) {
    return failure<RunCapture>("$/action_inputs", "S17-RUN-EXECUTION",
                               "ticketed fixed run execution failed");
  }
}

template <protocol::QueuePackage PackageKind, typename Package>
[[nodiscard]] auto capture_ticketed_service_rate(
    const AdmissionTicket& ticket, Package& package, const workload::EventArena& arena,
    const protocol::RunId& run_id, const CaptureGeometry& geometry,
    platform::Q15PlatformOperations& platform_ops, std::uint32_t expected_node)
    -> protocol::Result<RunCapture> {
  try {
    storage::ProducerObservationStream producer(run_id, geometry.maximum_attempts);
    storage::ConsumerObservationStream consumer(run_id, geometry.maximum_attempts);
    workload::ConsumerState checksum{0U};
    PicosecondClock clock;
    storage::CapturingObservationBackend backend(clock, arena, package, checksum,
                                                 producer, consumer);
    lifecycle::TerminationControl termination({geometry.cache_line_bytes});
    LinuxCurrentThreadBindingBackend binding;
    X86CurrentCpuSoftwarePrefetchCapabilityBackend prefetch_capability;
    const auto before =
        platform_ops.query_residency(const_cast<std::byte*>(arena.storage_address()),
                                     arena.allocated_bytes(), arena.base_page_bytes());
    if (!before || !before.value().passes(expected_node, arena.allocated_bytes() /
                                                             arena.base_page_bytes())) {
      return failure<RunCapture>("$/action_inputs", "S17-RUN-RESIDENCY-BEFORE",
                                 "producer-home page residency failed before run");
    }
    PilotObservationPreparation preparation(binding, prefetch_capability,
                                            ticket.workers(), producer, consumer,
                                            platform_ops, arena, expected_node);
    lifecycle::WorkerStartBarrier barrier;
    std::atomic<bool> cancellation{false};
    std::atomic<bool> producer_failed{false};
    lifecycle::MeasurementExecutionReport report;
    std::thread producer_thread([&] {
      if (!preparation.prepare_producer() ||
          barrier.arrive(lifecycle::WorkerRole::producer) !=
              lifecycle::StartBarrierStatus::ready ||
          barrier.worker_wait(ticket.execution_limits().worker_start_poll_limit, [] {
            X86PauseRelax{}.relax();
          }) != lifecycle::StartBarrierStatus::released) {
        producer_failed.store(true, std::memory_order_release);
        cancellation.store(true, std::memory_order_release);
        termination.publish_arrivals_finished();
        return;
      }
      const auto origin = barrier.measurement_origin();
      std::uint64_t logical_sequence = 0U;
      std::uint64_t accepted_ordinal = 0U;
      while (!cancellation.load(std::memory_order_acquire)) {
        const auto reading = clock.read_ticks();
        if (!reading.ok || reading.ticks < origin ||
            geometry.duration_ticks >
                std::numeric_limits<std::uint64_t>::max() - origin) {
          producer_failed.store(true, std::memory_order_release);
          break;
        }
        if (reading.ticks - origin >= geometry.duration_ticks) {
          report.producer_completed = true;
          break;
        }
        if (logical_sequence >= geometry.maximum_attempts) {
          producer_failed.store(true, std::memory_order_release);
          break;
        }
        const auto attempt = backend.try_producer_attempt(
            {logical_sequence, reading.ticks - origin, accepted_ordinal});
        ++report.attempted;
        if (attempt.status != lifecycle::AttemptStatus::complete) {
          producer_failed.store(true, std::memory_order_release);
          break;
        }
        if (attempt.outcome == queue::EnqueueResult::accepted) {
          ++report.accepted;
          ++accepted_ordinal;
        } else {
          ++report.full;
        }
        ++logical_sequence;
      }
      termination.publish_arrivals_finished();
      report.arrivals_finished_published = true;
    });
    std::thread consumer_thread([&] {
      if (!preparation.prepare_consumer() ||
          barrier.arrive(lifecycle::WorkerRole::consumer) !=
              lifecycle::StartBarrierStatus::ready ||
          barrier.worker_wait(ticket.execution_limits().worker_start_poll_limit, [] {
            X86PauseRelax{}.relax();
          }) != lifecycle::StartBarrierStatus::released) {
        cancellation.store(true, std::memory_order_release);
        return;
      }
      while (true) {
        const auto polled = backend.try_consumer_poll(report.consumed);
        if (polled.status == lifecycle::ConsumerPollStatus::item) {
          ++report.consumed;
          continue;
        }
        if (polled.status == lifecycle::ConsumerPollStatus::failure) {
          cancellation.store(true, std::memory_order_release);
          break;
        }
        if (termination.arrivals_finished()) {
          // Observing arrivals_finished() only guarantees no further
          // enqueues will ever occur; it does not retroactively validate
          // the "empty" poll immediately above, which may have raced
          // ahead of the producer's very last enqueue. Poll once more,
          // now that arrivals_finished is known true, before concluding
          // drained -- the release/acquire pair on arrivals_finished
          // establishes happens-before back through the producer's last
          // enqueue, so this poll is guaranteed to observe it.
          const auto final_poll = backend.try_consumer_poll(report.consumed);
          if (final_poll.status == lifecycle::ConsumerPollStatus::item) {
            ++report.consumed;
            continue;
          }
          if (final_poll.status == lifecycle::ConsumerPollStatus::failure) {
            cancellation.store(true, std::memory_order_release);
            break;
          }
          report.consumer_drained = true;
          break;
        }
        X86PauseRelax{}.relax();
      }
    });
    const auto barrier_status =
        barrier.controller_wait(ticket.execution_limits().controller_start_poll_limit,
                                [] { X86PauseRelax{}.relax(); });
    const auto origin = clock.read_ticks();
    if (barrier_status != lifecycle::StartBarrierStatus::ready || !origin.ok ||
        barrier.release_with_measurement_origin(origin.ticks) !=
            lifecycle::StartBarrierStatus::released) {
      cancellation.store(true, std::memory_order_release);
      barrier.cancel();
    } else {
      report.measurement_origin_ticks = origin.ticks;
      if (!preparation.observe_during_measurement()) {
        cancellation.store(true, std::memory_order_release);
      }
    }
    producer_thread.join();
    consumer_thread.join();
    if (cancellation.load(std::memory_order_acquire) ||
        producer_failed.load(std::memory_order_acquire) || !report.producer_completed ||
        !report.consumer_drained || report.accepted != report.consumed ||
        !preparation.evidence().passes()) {
      producer.seal_incomplete();
      consumer.seal_incomplete();
      return failure<RunCapture>(
          "$/action_inputs", "S17-Q16B-LIFECYCLE",
          "fixed-duration continuous-ready capture did not complete validly");
    }
    if (!producer.seal_complete() || !consumer.seal_complete()) {
      return failure<RunCapture>("$/action_inputs", "S17-Q16B-SEAL",
                                 "service-rate streams could not be sealed");
    }
    const auto producer_snapshot = producer.snapshot();
    const auto consumer_snapshot = consumer.snapshot();
    const auto after =
        platform_ops.query_residency(const_cast<std::byte*>(arena.storage_address()),
                                     arena.allocated_bytes(), arena.base_page_bytes());
    if (!after || !after.value().passes(expected_node, arena.allocated_bytes() /
                                                           arena.base_page_bytes())) {
      return failure<RunCapture>("$/action_inputs", "S17-RUN-RESIDENCY-AFTER",
                                 "producer-home page residency failed after run");
    }
    std::vector<std::uint64_t> expected;
    expected.reserve(static_cast<std::size_t>(report.attempted));
    for (std::uint64_t sequence = 0U; sequence < report.attempted; ++sequence) {
      expected.push_back(arena.select({sequence}).record_index.value);
    }
    return protocol::Result<RunCapture>::success(
        {report,
         lifecycle::detail::failure_report(lifecycle::ExecutionFailurePhase::none,
                                           lifecycle::ExecutionFailureReason::none, 0U),
         checksum.value, copy_bytes(producer_snapshot.bytes),
         copy_bytes(consumer_snapshot.bytes), arena.prepared_content_checksum(),
         arena.content_checksum(), arena.ordered_index_checksum(),
         arena.address_delta_checksum(), std::move(expected), false,
         preparation.evidence(), before.value(), preparation.during(), after.value(),
         expected_node});
  } catch (const std::exception& exception) {
    std::fprintf(stderr, "S17-Q16B-EXECUTION: %s\n", exception.what());
    std::fflush(stderr);
    return failure<RunCapture>("$/action_inputs", "S17-Q16B-EXECUTION",
                               "service-rate fixed action failed");
  }
}

template <protocol::QueuePackage PackageKind, typename Package>
[[nodiscard]] auto capture_by_mode(FixedAction action, const AdmissionTicket& ticket,
                                   Package& package, const workload::EventArena& arena,
                                   const protocol::RunId& run_id,
                                   const CaptureGeometry& geometry,
                                   platform::Q15PlatformOperations& platform_ops,
                                   std::uint32_t expected_node)
    -> protocol::Result<RunCapture> {
  if (action == FixedAction::q16b) {
    return capture_ticketed_service_rate<PackageKind>(
        ticket, package, arena, run_id, geometry, platform_ops, expected_node);
  }
  return capture_ticketed_run<PackageKind>(ticket, package, arena, run_id, geometry,
                                           platform_ops, expected_node);
}

template <protocol::QueuePackage PackageKind, typename Queue, typename Package>
[[nodiscard]] auto capture_pilot_after_warmup(
    const AdmissionTicket& ticket, Queue& queue, Package& package,
    const workload::EventArena& arena, const protocol::RunId& warmup_run_id,
    const CaptureGeometry& warmup_geometry, const protocol::RunId& run_id,
    const CaptureGeometry& measurement_geometry,
    platform::Q15PlatformOperations& platform_ops, std::uint32_t expected_node)
    -> protocol::Result<RunCapture> {
  auto warmup =
      capture_ticketed_run<PackageKind>(ticket, package, arena, warmup_run_id,
                                        warmup_geometry, platform_ops, expected_node);
  if (!warmup || !queue.reset_quiescent() ||
      arena.content_checksum() != arena.prepared_content_checksum()) {
    return failure<RunCapture>("$/action_inputs/warmup", "S17-PILOT-WARMUP-RESET",
                               "warm-up did not drain and reset in place");
  }
  auto measurement = capture_ticketed_run<PackageKind>(ticket, package, arena, run_id,
                                                       measurement_geometry,
                                                       platform_ops, expected_node);
  if (!measurement) {
    return measurement;
  }
  measurement.value().warmup_report = warmup.value().report;
  measurement.value().warmup_reset_verified = true;
  return measurement;
}

[[nodiscard]] auto
package_capture(FixedAction action, const JsonObject& input,
                PilotPersistentContexts* persistent_contexts = nullptr)
    -> protocol::Result<RunCapture> {
  constexpr std::array q16b_fields{"capacity"sv,
                                   "offered_count"sv,
                                   "package"sv,
                                   "d2_cache_lines"sv,
                                   "plan_sha256"sv,
                                   "schedule_sha256"sv,
                                   "run_id"sv,
                                   "seed_id"sv,
                                   "seed_hex"sv,
                                   "cache_line_bytes"sv,
                                   "base_page_bytes"sv,
                                   "runner_admission"sv,
                                   "runner_admission_sha256"sv,
                                   "runner_evidence_set_sha256"sv,
                                   "schedule_deadline_ticks"sv,
                                   "schedule_origin_ticks"sv,
                                   "schedule_horizon_ticks"sv,
                                   "duration_ticks"sv,
                                   "shared_memory_node"sv,
                                   "cell_ordinal"sv,
                                   "repetition_ordinal"sv,
                                   "hardware_state"sv,
                                   "placement"sv,
                                   "working_set_class"sv,
                                   "q16a_result_sha256"sv};
  constexpr std::array q16c_fields{"capacity"sv,
                                   "offered_count"sv,
                                   "package"sv,
                                   "d2_cache_lines"sv,
                                   "plan_sha256"sv,
                                   "schedule_sha256"sv,
                                   "run_id"sv,
                                   "seed_id"sv,
                                   "seed_hex"sv,
                                   "cache_line_bytes"sv,
                                   "base_page_bytes"sv,
                                   "runner_admission"sv,
                                   "runner_admission_sha256"sv,
                                   "runner_evidence_set_sha256"sv,
                                   "schedule_deadline_ticks"sv,
                                   "schedule_origin_ticks"sv,
                                   "schedule_horizon_ticks"sv,
                                   "duration_ticks"sv,
                                   "shared_memory_node"sv,
                                   "cell_ordinal"sv,
                                   "repetition_ordinal"sv,
                                   "hardware_state"sv,
                                   "placement"sv,
                                   "working_set_class"sv,
                                   "load_level"sv,
                                   "q16a_result_sha256"sv,
                                   "q16b_result_sha256"sv};
  constexpr std::array pilot_fields{
      "cell_ordinal"sv,
      "repetition_ordinal"sv,
      "execution_ordinal"sv,
      "hardware_state"sv,
      "placement"sv,
      "working_set_class"sv,
      "load_level"sv,
      "capacity"sv,
      "offered_count"sv,
      "package"sv,
      "d2_cache_lines"sv,
      "plan_sha256"sv,
      "schedule_sha256"sv,
      "schedule_algorithm"sv,
      "schedule_algorithm_version"sv,
      "schedule_namespace_id"sv,
      "schedule_parent_namespace_id"sv,
      "run_id"sv,
      "seed_id"sv,
      "seed_hex"sv,
      "nominal_rate"sv,
      "cache_line_bytes"sv,
      "base_page_bytes"sv,
      "producer_cpu"sv,
      "consumer_cpu"sv,
      "recovery_boundary_id"sv,
      "temporal_block_ordinal"sv,
      "runner_admission"sv,
      "runner_admission_sha256"sv,
      "runner_evidence_set_sha256"sv,
      "schedule_deadline_ticks"sv,
      "schedule_origin_ticks"sv,
      "schedule_horizon_ticks"sv,
      "duration_ticks"sv,
      "warmup_run_id"sv,
      "warmup_schedule_sha256"sv,
      "warmup_seed_id"sv,
      "warmup_schedule_namespace_id"sv,
      "warmup_schedule_parent_namespace_id"sv,
      "warmup_regime"sv,
      "warmup_freeze_ref"sv,
      "warmup_duration_ticks"sv,
      "warmup_schedule_deadline_ticks"sv,
      "warmup_schedule_origin_ticks"sv,
      "warmup_schedule_horizon_ticks"sv,
      "shared_memory_node"sv,
  };
  const auto capacity = uint_member(input, "capacity");
  const auto events = uint_member(input, "offered_count");
  const auto* package_name = string_member(input, "package");
  const auto distance = uint_member(input, "d2_cache_lines");
  const auto* seed_id = string_member(input, "seed_id");
  const auto* seed_hex = string_member(input, "seed_hex");
  const auto cache_line = uint_member(input, "cache_line_bytes");
  const auto base_page = uint_member(input, "base_page_bytes");
  const auto* admission_object = require_object(input, "runner_admission");
  const auto* admission_sha = string_member(input, "runner_admission_sha256");
  const auto* evidence_sha = string_member(input, "runner_evidence_set_sha256");
  const auto deadlines = uint_array_member(input, "schedule_deadline_ticks");
  const auto schedule_origin = uint_member(input, "schedule_origin_ticks");
  const auto schedule_horizon = uint_member(input, "schedule_horizon_ticks");
  const auto duration = uint_member(input, "duration_ticks");
  const auto shared_node = uint_member(input, "shared_memory_node");
  const bool is_pilot = action == FixedAction::blinded_pilot;
  const auto warmup_deadlines =
      is_pilot ? uint_array_member(input, "warmup_schedule_deadline_ticks")
               : std::optional<std::vector<std::uint64_t>>{};
  const auto warmup_origin = uint_member(input, "warmup_schedule_origin_ticks");
  const auto warmup_horizon = uint_member(input, "warmup_schedule_horizon_ticks");
  const auto* warmup_run_id = string_member(input, "warmup_run_id");
  const auto* warmup_schedule_sha = string_member(input, "warmup_schedule_sha256");
  const auto* warmup_seed_id = string_member(input, "warmup_seed_id");
  const bool exact_input = is_pilot ? exact_fields(input, pilot_fields)
                           : action == FixedAction::q16b
                               ? exact_fields(input, q16b_fields)
                               : exact_fields(input, q16c_fields);
  if (!exact_input || !capacity || !events || !distance || !shared_node ||
      package_name == nullptr || seed_id == nullptr || seed_hex == nullptr ||
      seed_hex->size() != 64U || !cache_line || !base_page || *cache_line == 0U ||
      *base_page == 0U || *capacity < 8U || *events == 0U ||
      *shared_node > std::numeric_limits<std::uint32_t>::max() ||
      *capacity > std::numeric_limits<std::size_t>::max() ||
      admission_object == nullptr || admission_sha == nullptr ||
      evidence_sha == nullptr || deadlines == std::nullopt || !schedule_origin ||
      !schedule_horizon || !duration || *duration == 0U ||
      ((action == FixedAction::q16b && !deadlines->empty()) ||
       (action != FixedAction::q16b && deadlines->size() != *events)) ||
      (action != FixedAction::q16b && *schedule_horizon == 0U) ||
      (is_pilot && (!warmup_deadlines || warmup_deadlines->empty() || !warmup_origin ||
                    !warmup_horizon || *warmup_horizon == 0U ||
                    warmup_run_id == nullptr || warmup_schedule_sha == nullptr ||
                    warmup_seed_id == nullptr || *warmup_seed_id == *seed_id ||
                    *warmup_run_id == *string_member(input, "run_id") ||
                    warmup_deadlines->back() >= *warmup_horizon))) {
    return failure<RunCapture>("$/action_inputs", "S17-RUN-INPUT",
                               "fixed run geometry is invalid");
  }
  const auto ticket = load_sealed_runner_ticket(input);
  if (!ticket) {
    return protocol::Result<RunCapture>::failure(ticket.errors());
  }
  LinuxCurrentThreadBindingBackend owner_binding;
  if (!owner_binding.bind_and_verify(ticket.value().workers().producer_cpu).passes()) {
    return failure<RunCapture>("$/action_inputs", "S17-RUN-PRODUCER-FIRST-TOUCH",
                               "producer affinity was not verified before allocation");
  }
  const auto parsed_run_id =
      protocol::RunId::parse(*string_member(input, "run_id"), "$/action_inputs/run_id");
  if (!parsed_run_id) {
    return protocol::Result<RunCapture>::failure(parsed_run_id.errors());
  }
  const auto parsed_warmup_run_id =
      is_pilot ? protocol::RunId::parse(*warmup_run_id, "$/action_inputs/warmup_run_id")
               : protocol::Result<protocol::RunId>::success(parsed_run_id.value());
  if (!parsed_warmup_run_id) {
    return protocol::Result<RunCapture>::failure(parsed_warmup_run_id.errors());
  }
  const auto admitted_package_name = [&]() -> std::string_view {
    switch (ticket.value().package()) {
    case protocol::QueuePackage::r0:
      return "R0";
    case protocol::QueuePackage::r1:
      return "R1";
    case protocol::QueuePackage::r2:
      return "R2";
    case protocol::QueuePackage::l0:
      return "L0";
    case protocol::QueuePackage::l1:
      return "L1";
    case protocol::QueuePackage::nblfq_mpsc:
    case protocol::QueuePackage::not_applicable:
      return "";
    }
    return "";
  }();
  if (*package_name != admitted_package_name) {
    return failure<RunCapture>("$/action_inputs/package", "S17-RUN-TICKET",
                               "package differs from the admitted ticket");
  }
  if (is_pilot) {
    const auto* placement = string_member(input, "placement");
    const auto expected_placement =
        ticket.value().placement() == protocol::Placement::near ? "NEAR"sv : "FAR"sv;
    if (placement == nullptr || *placement != expected_placement) {
      return failure<RunCapture>(
          "$/action_inputs/placement", "S17-RUN-PLACEMENT-TICKET",
          "pilot placement differs from the admitted worker pair");
    }
  }
  try {
    const auto size = static_cast<std::size_t>(*capacity);
    if (size > std::numeric_limits<std::size_t>::max() /
                   static_cast<std::size_t>(*cache_line)) {
      return failure<RunCapture>("$/action_inputs/capacity", "S17-RUN-ARENA-SIZE",
                                 "event arena byte count overflows size_t");
    }
    std::unique_ptr<PlatformEventMemory> run_memory;
    std::unique_ptr<workload::EventArena> run_arena;
    PilotPersistentContext* persistent = nullptr;
    if (is_pilot) {
      if (persistent_contexts == nullptr) {
        return failure<RunCapture>("$/action_inputs", "S17-PILOT-PERSISTENCE",
                                   "pilot persistent context registry is absent");
      }
      const auto* placement = string_member(input, "placement");
      const auto* working_set = string_member(input, "working_set_class");
      const auto* load = string_member(input, "load_level");
      const auto repetition = uint_member(input, "repetition_ordinal");
      if (placement == nullptr || working_set == nullptr || load == nullptr ||
          !repetition) {
        return failure<RunCapture>("$/action_inputs", "S17-PILOT-PERSISTENCE-KEY",
                                   "pilot persistent context key is incomplete");
      }
      const auto key = *placement + "/" + *working_set + "/" + *load + "/" +
                       std::to_string(*repetition);
      auto [entry, inserted] = persistent_contexts->try_emplace(key, nullptr);
      if (inserted) {
        entry->second =
            std::make_unique<PilotPersistentContext>(PilotPersistentContextConfig{
                size, static_cast<std::size_t>(*cache_line),
                static_cast<std::size_t>(*base_page),
                static_cast<std::uint32_t>(*shared_node), *seed_hex, *seed_id});
      }
      persistent = entry->second.get();
      if (persistent == nullptr ||
          !persistent->matches(size, static_cast<std::size_t>(*cache_line),
                               static_cast<std::size_t>(*base_page),
                               static_cast<std::uint32_t>(*shared_node), *seed_hex,
                               *seed_id)) {
        return failure<RunCapture>(
            "$/action_inputs", "S17-PILOT-PERSISTENCE-DRIFT",
            "paired pilot treatments do not share one frozen arena mapping");
      }
    } else {
      run_memory = std::make_unique<PlatformEventMemory>(
          PlatformEventMemoryConfig{size * static_cast<std::size_t>(*cache_line),
                                    static_cast<std::uint32_t>(*shared_node)});
      run_arena = std::make_unique<workload::EventArena>(
          workload::EventArenaConfig{size, static_cast<std::size_t>(*cache_line),
                                     static_cast<std::size_t>(*base_page),
                                     workload::MasterSeed::from_hex(*seed_hex),
                                     *seed_id},
          run_memory->bytes());
    }
    auto& arena = persistent != nullptr ? persistent->arena() : *run_arena;
    auto& event_operations =
        persistent != nullptr ? persistent->operations() : run_memory->operations();
    // ADR-0175: resolve this run's own real software-prefetch mapping instead
    // of unconditionally constructing the original, PRFCHW-requiring emitter
    // -- R0/L0 never take an emitter at all, so this is only consulted below
    // for R1/R2/L1.
    const auto cpu_identity = platform::read_x86_family_model();
    const auto software_mapping =
        cpu_identity ? runner::find_software_prefetch_mapping(cpu_identity.value())
                     : std::nullopt;
    if (*package_name == "R1" || *package_name == "R2" || *package_name == "L1") {
      if (!software_mapping) {
        return failure<RunCapture>(
            "$/action_inputs", "S17-RUN-SOFTWARE-PREFETCH-CPU",
            "run session has no accepted software-prefetch mapping");
      }
    }
    using EmitterVariant = std::variant<runner::X86RetainingPrefetchEmitter,
                                        runner::X86PrefetchT0OnlyEmitter>;
    const EmitterVariant emitter_variant =
        (software_mapping &&
         software_mapping->mapping_id == runner::kSoftwarePrefetchMappingIdT0Only)
            ? EmitterVariant{runner::X86PrefetchT0OnlyEmitter{}}
            : EmitterVariant{runner::X86RetainingPrefetchEmitter{}};
    if (*package_name == "R0") {
      std::unique_ptr<queue::RingSpscQueue> run_queue;
      if (persistent == nullptr) {
        run_queue = std::make_unique<queue::RingSpscQueue>(
            queue::QueueCapacity{size},
            queue::CacheLineBytes{static_cast<std::size_t>(*cache_line)});
      }
      auto& queue = persistent != nullptr ? persistent->ring() : *run_queue;
      workload::R0Package package(queue);
      if (is_pilot) {
        if (!queue.reset_quiescent()) {
          return failure<RunCapture>("$/action_inputs", "S17-PILOT-RING-RESET",
                                     "persistent ring did not reset before warm-up");
        }
        return capture_pilot_after_warmup<protocol::QueuePackage::r0>(
            ticket.value(), queue, package, arena, parsed_warmup_run_id.value(),
            {*warmup_deadlines, *warmup_origin, *warmup_horizon, *warmup_horizon,
             warmup_deadlines->size(), static_cast<std::size_t>(*cache_line)},
            parsed_run_id.value(),
            {*deadlines, *schedule_origin, *schedule_horizon, *duration, *events,
             static_cast<std::size_t>(*cache_line)},
            event_operations, static_cast<std::uint32_t>(*shared_node));
      }
      return capture_by_mode<protocol::QueuePackage::r0>(
          action, ticket.value(), package, arena, parsed_run_id.value(),
          {*deadlines, *schedule_origin, *schedule_horizon, *duration, *events,
           static_cast<std::size_t>(*cache_line)},
          event_operations, static_cast<std::uint32_t>(*shared_node));
    }
    if (*package_name == "R1") {
      std::unique_ptr<queue::RingSpscQueue> run_queue;
      if (persistent == nullptr) {
        run_queue = std::make_unique<queue::RingSpscQueue>(
            queue::QueueCapacity{size},
            queue::CacheLineBytes{static_cast<std::size_t>(*cache_line)});
      }
      auto& queue = persistent != nullptr ? persistent->ring() : *run_queue;
      const auto one_line_distance = workload::ring_one_line_distance(
          {size, static_cast<std::size_t>(*cache_line), sizeof(void*)});
      // ADR-0175: visited once per real emitter type, so the compiler
      // genuinely instantiates R1Package<X86RetainingPrefetchEmitter> and
      // R1Package<X86PrefetchT0OnlyEmitter> as two separate, real code
      // paths -- exactly what tools/runner_combined_codegen_probe.cpp
      // disassembles, never a third, unverified configuration.
      return std::visit(
          [&](auto& emitter) -> protocol::Result<RunCapture> {
            workload::R1Package package(queue, emitter, one_line_distance);
            if (is_pilot) {
              if (!queue.reset_quiescent()) {
                return failure<RunCapture>(
                    "$/action_inputs", "S17-PILOT-RING-RESET",
                    "persistent ring did not reset before warm-up");
              }
              return capture_pilot_after_warmup<protocol::QueuePackage::r1>(
                  ticket.value(), queue, package, arena, parsed_warmup_run_id.value(),
                  {*warmup_deadlines, *warmup_origin, *warmup_horizon, *warmup_horizon,
                   warmup_deadlines->size(), static_cast<std::size_t>(*cache_line)},
                  parsed_run_id.value(),
                  {*deadlines, *schedule_origin, *schedule_horizon, *duration, *events,
                   static_cast<std::size_t>(*cache_line)},
                  event_operations, static_cast<std::uint32_t>(*shared_node));
            }
            return capture_by_mode<protocol::QueuePackage::r1>(
                action, ticket.value(), package, arena, parsed_run_id.value(),
                {*deadlines, *schedule_origin, *schedule_horizon, *duration, *events,
                 static_cast<std::size_t>(*cache_line)},
                event_operations, static_cast<std::uint32_t>(*shared_node));
          },
          emitter_variant);
    }
    if (*package_name == "R2") {
      std::unique_ptr<queue::RingSpscQueue> run_queue;
      if (persistent == nullptr) {
        run_queue = std::make_unique<queue::RingSpscQueue>(
            queue::QueueCapacity{size},
            queue::CacheLineBytes{static_cast<std::size_t>(*cache_line)});
      }
      auto& queue = persistent != nullptr ? persistent->ring() : *run_queue;
      const auto calibrated = workload::resolve_calibrated_ring_distance(
          {size, static_cast<std::size_t>(*cache_line), sizeof(void*)},
          static_cast<std::size_t>(*distance), "admitted-q16a-freeze");
      // ADR-0175: see the R1 branch's own comment above.
      return std::visit(
          [&](auto& emitter) -> protocol::Result<RunCapture> {
            workload::R2Package package(queue, emitter, calibrated);
            if (is_pilot) {
              if (!queue.reset_quiescent()) {
                return failure<RunCapture>(
                    "$/action_inputs", "S17-PILOT-RING-RESET",
                    "persistent ring did not reset before warm-up");
              }
              return capture_pilot_after_warmup<protocol::QueuePackage::r2>(
                  ticket.value(), queue, package, arena, parsed_warmup_run_id.value(),
                  {*warmup_deadlines, *warmup_origin, *warmup_horizon, *warmup_horizon,
                   warmup_deadlines->size(), static_cast<std::size_t>(*cache_line)},
                  parsed_run_id.value(),
                  {*deadlines, *schedule_origin, *schedule_horizon, *duration, *events,
                   static_cast<std::size_t>(*cache_line)},
                  event_operations, static_cast<std::uint32_t>(*shared_node));
            }
            return capture_by_mode<protocol::QueuePackage::r2>(
                action, ticket.value(), package, arena, parsed_run_id.value(),
                {*deadlines, *schedule_origin, *schedule_horizon, *duration, *events,
                 static_cast<std::size_t>(*cache_line)},
                event_operations, static_cast<std::uint32_t>(*shared_node));
          },
          emitter_variant);
    }
    std::unique_ptr<workload::NodeOrderPlan> run_order;
    std::unique_ptr<queue::LinkedSpscQueue> run_queue;
    if (persistent == nullptr) {
      run_order = std::make_unique<workload::NodeOrderPlan>(
          workload::NodeOrderConfig{size, static_cast<std::size_t>(*cache_line),
                                    static_cast<std::size_t>(*cache_line),
                                    static_cast<std::size_t>(*base_page)},
          workload::MasterSeed::from_hex(*seed_hex), *seed_id);
      run_queue = std::make_unique<queue::LinkedSpscQueue>(
          queue::QueueCapacity{size},
          queue::CacheLineBytes{static_cast<std::size_t>(*cache_line)},
          queue::ArenaAlignmentBytes{static_cast<std::size_t>(*base_page)},
          run_order->order());
    }
    auto& linked_queue = persistent != nullptr ? persistent->linked() : *run_queue;
    if (*package_name == "L0") {
      workload::L0Package package(linked_queue);
      if (is_pilot) {
        if (!linked_queue.reset_quiescent()) {
          return failure<RunCapture>(
              "$/action_inputs", "S17-PILOT-LINKED-RESET",
              "persistent linked queue did not reset before warm-up");
        }
        return capture_pilot_after_warmup<protocol::QueuePackage::l0>(
            ticket.value(), linked_queue, package, arena, parsed_warmup_run_id.value(),
            {*warmup_deadlines, *warmup_origin, *warmup_horizon, *warmup_horizon,
             warmup_deadlines->size(), static_cast<std::size_t>(*cache_line)},
            parsed_run_id.value(),
            {*deadlines, *schedule_origin, *schedule_horizon, *duration, *events,
             static_cast<std::size_t>(*cache_line)},
            event_operations, static_cast<std::uint32_t>(*shared_node));
      }
      return capture_by_mode<protocol::QueuePackage::l0>(
          action, ticket.value(), package, arena, parsed_run_id.value(),
          {*deadlines, *schedule_origin, *schedule_horizon, *duration, *events,
           static_cast<std::size_t>(*cache_line)},
          event_operations, static_cast<std::uint32_t>(*shared_node));
    }
    if (*package_name == "L1") {
      // ADR-0175: see the R1 branch's own comment above.
      return std::visit(
          [&](auto& emitter) -> protocol::Result<RunCapture> {
            workload::L1Package package(linked_queue, emitter);
            if (is_pilot) {
              if (!linked_queue.reset_quiescent()) {
                return failure<RunCapture>(
                    "$/action_inputs", "S17-PILOT-LINKED-RESET",
                    "persistent linked queue did not reset before warm-up");
              }
              return capture_pilot_after_warmup<protocol::QueuePackage::l1>(
                  ticket.value(), linked_queue, package, arena,
                  parsed_warmup_run_id.value(),
                  {*warmup_deadlines, *warmup_origin, *warmup_horizon, *warmup_horizon,
                   warmup_deadlines->size(), static_cast<std::size_t>(*cache_line)},
                  parsed_run_id.value(),
                  {*deadlines, *schedule_origin, *schedule_horizon, *duration, *events,
                   static_cast<std::size_t>(*cache_line)},
                  event_operations, static_cast<std::uint32_t>(*shared_node));
            }
            return capture_by_mode<protocol::QueuePackage::l1>(
                action, ticket.value(), package, arena, parsed_run_id.value(),
                {*deadlines, *schedule_origin, *schedule_horizon, *duration, *events,
                 static_cast<std::size_t>(*cache_line)},
                event_operations, static_cast<std::uint32_t>(*shared_node));
          },
          emitter_variant);
    }
  } catch (const std::exception&) {
    return failure<RunCapture>("$/action_inputs", "S17-RUN-EXECUTION",
                               "fixed package execution failed");
  }
  return failure<RunCapture>("$/action_inputs/package", "S17-RUN-PACKAGE",
                             "fixed package is not one of the five Stage A packages");
}

[[nodiscard]] auto page_nodes(const platform::Q15ResidencySnapshot& snapshot)
    -> JsonArray {
  JsonArray result;
  result.reserve(snapshot.page_nodes.size());
  for (const auto node : snapshot.page_nodes) {
    if (node < 0) {
      throw std::runtime_error("negative page residency result");
    }
    result.push_back(uint_value(static_cast<std::uint64_t>(node)));
  }
  return result;
}

[[nodiscard]] auto run_artifacts(FixedAction action, const JsonObject& input,
                                 RunCapture capture, const std::string& prefix)
    -> protocol::Result<std::vector<ArtifactPayload>> {
  const auto* run_id_text = string_member(input, "run_id");
  const auto* plan = string_member(input, "plan_sha256");
  const auto* schedule = string_member(input, "schedule_sha256");
  const auto* seed_id = string_member(input, "seed_id");
  const auto* admission = string_member(input, "runner_admission_sha256");
  const auto planned_attempt_capacity = uint_member(input, "offered_count");
  const auto* package = string_member(input, "package");
  const auto cell_ordinal = uint_member(input, "cell_ordinal");
  const auto repetition_ordinal = uint_member(input, "repetition_ordinal");
  const auto* hardware_state = string_member(input, "hardware_state");
  const auto* placement = string_member(input, "placement");
  const auto* working_set_class = string_member(input, "working_set_class");
  const auto* load_level = string_member(input, "load_level");
  const bool requires_factor_binding = action != FixedAction::q16a;
  const bool requires_load =
      action == FixedAction::blinded_pilot || action == FixedAction::q16c;
  if (run_id_text == nullptr || plan == nullptr || schedule == nullptr ||
      seed_id == nullptr || admission == nullptr || !planned_attempt_capacity ||
      package == nullptr || prefix.empty() || prefix.find('/') != prefix.npos ||
      (requires_factor_binding &&
       (!cell_ordinal || !repetition_ordinal || hardware_state == nullptr ||
        placement == nullptr || working_set_class == nullptr)) ||
      (requires_load && load_level == nullptr)) {
    return failure<std::vector<ArtifactPayload>>(
        "$/action_inputs", "S17-RUN-LINEAGE",
        "fixed run lineage or generated output prefix is incomplete");
  }
  const auto run_id = protocol::RunId::parse(*run_id_text, "$/action_inputs/run_id");
  if (!run_id) {
    return protocol::Result<std::vector<ArtifactPayload>>::failure(run_id.errors());
  }
  const auto accepted = capture.report.accepted;
  const auto full = capture.report.full;
  const auto consumed = capture.report.consumed;
  if (accepted != consumed || capture.report.attempted != accepted + full ||
      capture.expected_record_indices.size() != capture.report.attempted) {
    return failure<std::vector<ArtifactPayload>>(
        "$/action_inputs", "S17-RUN-COUNT",
        "fixed run count equations or immutable record mapping failed");
  }

  const auto producer_sha = sha256(capture.producer_bytes);
  const auto consumer_sha = sha256(capture.consumer_bytes);
  const std::string integrity_id = prefix + "PHASE-INTEGRITY";
  auto integrity = storage::make_phase_integrity_document({integrity_id,
                                                           *run_id_text,
                                                           {capture.checksum},
                                                           capture.event_records_pre,
                                                           capture.event_records_post,
                                                           capture.ordered_index,
                                                           capture.address_delta});
  if (!integrity) {
    return protocol::Result<std::vector<ArtifactPayload>>::failure(integrity.errors());
  }
  const auto producer_file = prefix + "producer-raw-v1.bin";
  const auto consumer_file = prefix + "consumer-raw-v1.bin";
  const auto producer_id = prefix + "PRODUCER-RAW";
  const auto consumer_id = prefix + "CONSUMER-RAW";
  auto producer_envelope = storage::make_external_raw_envelope(
      {producer_id,
       *run_id_text,
       protocol::StreamKind::producer,
       producer_file,
       capture.report.attempted,
       static_cast<std::uint64_t>(capture.producer_bytes.size()),
       producer_sha,
       {integrity_id, integrity.value().sha256},
       {}});
  auto consumer_envelope = storage::make_external_raw_envelope(
      {consumer_id,
       *run_id_text,
       protocol::StreamKind::consumer,
       consumer_file,
       consumed,
       static_cast<std::uint64_t>(capture.consumer_bytes.size()),
       consumer_sha,
       {integrity_id, integrity.value().sha256},
       {}});
  if (!producer_envelope || !consumer_envelope) {
    return protocol::Result<std::vector<ArtifactPayload>>::failure(
        !producer_envelope ? producer_envelope.errors() : consumer_envelope.errors());
  }
  auto decoded_producer = storage::decode_external_raw(
      producer_envelope.value().envelope, capture.producer_bytes);
  auto decoded_consumer = storage::decode_external_raw(
      consumer_envelope.value().envelope, capture.consumer_bytes);
  if (!decoded_producer || !decoded_consumer) {
    return protocol::Result<std::vector<ArtifactPayload>>::failure(
        !decoded_producer ? decoded_producer.errors() : decoded_consumer.errors());
  }
  std::vector<protocol::ProducerRecord> producer_rows;
  for (const auto& row : std::get<std::vector<storage::DecodedProducerRow>>(
           decoded_producer.value().rows)) {
    producer_rows.push_back(
        timing::make_producer_record(run_id.value(), row.observation));
  }
  std::vector<protocol::ConsumerRecord> consumer_rows;
  for (const auto& row : std::get<std::vector<storage::DecodedConsumerRow>>(
           decoded_consumer.value().rows)) {
    consumer_rows.push_back(
        timing::make_consumer_record(run_id.value(), row.observation));
  }
  auto joined = reconciliation::reconcile(run_id.value(), producer_rows, consumer_rows,
                                          capture.expected_record_indices);
  if (joined.status != protocol::JoinStatus::passed || !joined.issues.empty()) {
    return failure<std::vector<ArtifactPayload>>(
        "$/action_inputs", "S17-RUN-RECONCILIATION",
        "exact accepted-ordinal reconciliation failed");
  }
  auto joined_bytes =
      storage::encode_joined_rows_for_format_test(run_id.value(), joined.joined_rows);
  const auto joined_sha = sha256(joined_bytes);
  const auto joined_file = prefix + "joined-raw-v1.bin";
  const auto joined_id = prefix + "JOINED-DERIVED";
  auto joined_envelope = storage::make_external_raw_envelope(
      {joined_id,
       *run_id_text,
       protocol::StreamKind::joined_derived,
       joined_file,
       joined.accepted_rows,
       static_cast<std::uint64_t>(joined_bytes.size()),
       joined_sha,
       {integrity_id, integrity.value().sha256},
       {{producer_id, producer_sha}, {consumer_id, consumer_sha}}});
  if (!joined_envelope) {
    return protocol::Result<std::vector<ArtifactPayload>>::failure(
        joined_envelope.errors());
  }
  auto summary = canonical(JsonObject{
      {"schema_version",
       string_value(action == FixedAction::q16b ? "cpu-prefetch-stage17-q16b-output/3"
                    : action == FixedAction::q16c
                        ? "cpu-prefetch-stage17-q16c-output/3"
                        : "cpu-prefetch-stage17-blinded-pilot-run/3")},
      {"run_id", string_value(*run_id_text)},
      {"plan_sha256", string_value(*plan)},
      {"schedule_sha256", string_value(*schedule)},
      {"seed_id", string_value(*seed_id)},
      {"runner_admission_sha256", string_value(*admission)},
      {"package", string_value(*package)},
      {"cell_ordinal",
       requires_factor_binding ? uint_value(*cell_ordinal) : JsonValue(nullptr)},
      {"repetition_ordinal",
       requires_factor_binding ? uint_value(*repetition_ordinal) : JsonValue(nullptr)},
      {"hardware_state",
       requires_factor_binding ? string_value(*hardware_state) : JsonValue(nullptr)},
      {"placement",
       requires_factor_binding ? string_value(*placement) : JsonValue(nullptr)},
      {"working_set_class",
       requires_factor_binding ? string_value(*working_set_class) : JsonValue(nullptr)},
      {"load_level", requires_load ? string_value(*load_level) : JsonValue(nullptr)},
      {"planned_attempt_capacity", uint_value(*planned_attempt_capacity)},
      {"offered_count", uint_value(capture.report.attempted)},
      {"accepted_count", uint_value(accepted)},
      {"full_count", uint_value(full)},
      {"consumed_count", uint_value(consumed)},
      {"final_consumer_checksum", uint_value(capture.checksum)},
      {"zero_loss", JsonValue(full == 0U)},
      {"join_status", string_value("PASSED")},
      {"warmup_reset_verified", JsonValue(action != FixedAction::blinded_pilot ||
                                          capture.warmup_reset_verified)},
      {"treatment_blind", JsonValue(true)},
      {"confirmatory_outcomes_accessed", JsonValue(false)},
      {"complete", JsonValue(true)},
  });
  auto join_audit = canonical(JsonObject{
      {"schema_version", string_value("cpu-prefetch-stage17-join-audit/3")},
      {"run_id", string_value(*run_id_text)},
      {"producer_raw_sha256", string_value(producer_sha)},
      {"consumer_raw_sha256", string_value(consumer_sha)},
      {"joined_raw_sha256", string_value(joined_sha)},
      {"producer_rows", uint_value(joined.producer_rows)},
      {"accepted_rows", uint_value(joined.accepted_rows)},
      {"full_rows", uint_value(joined.full_rows)},
      {"consumer_rows", uint_value(joined.consumer_rows)},
      {"join_status", string_value("PASSED")},
      {"record_index_is_event_identity", JsonValue(false)},
  });
  auto pages = canonical(JsonObject{
      {"schema_version", string_value("cpu-prefetch-stage17-page-residency/3")},
      {"run_id", string_value(*run_id_text)},
      {"expected_numa_node", uint_value(capture.expected_numa_node)},
      {"before_page_nodes", JsonValue(page_nodes(capture.residency_before))},
      {"during_page_nodes", JsonValue(page_nodes(capture.residency_during))},
      {"after_page_nodes", JsonValue(page_nodes(capture.residency_after))},
      {"producer_cpu", uint_value(capture.affinity.producer_binding.actual_cpu)},
      {"consumer_cpu", uint_value(capture.affinity.consumer_binding.actual_cpu)},
      {"producer_migrated", JsonValue(false)},
      {"consumer_migrated", JsonValue(false)},
      {"verified", JsonValue(capture.affinity.passes())},
  });
  if (!summary || !join_audit || !pages) {
    return protocol::Result<std::vector<ArtifactPayload>>::failure(
        !summary ? summary.errors()
                 : (!join_audit ? join_audit.errors() : pages.errors()));
  }
  std::vector<ArtifactPayload> artifacts;
  artifacts.reserve(10U);
  artifacts.push_back({"PRODUCER_RAW_OBSERVATIONS", std::string(storage::kRawFormatId),
                       "application/octet-stream", producer_file,
                       std::move(capture.producer_bytes)});
  artifacts.push_back({"CONSUMER_RAW_OBSERVATIONS", std::string(storage::kRawFormatId),
                       "application/octet-stream", consumer_file,
                       std::move(capture.consumer_bytes)});
  artifacts.push_back({"PHASE_INTEGRITY", std::string(storage::kPhaseIntegritySchema),
                       "application/json", prefix + "phase-integrity-v2.json",
                       bytes(integrity.value().bytes)});
  artifacts.push_back({"PRODUCER_RAW_ENVELOPE", std::string(protocol::kProtocolVersion),
                       "application/json", prefix + "producer-envelope-v1.json",
                       bytes(producer_envelope.value().document.bytes)});
  artifacts.push_back({"CONSUMER_RAW_ENVELOPE", std::string(protocol::kProtocolVersion),
                       "application/json", prefix + "consumer-envelope-v1.json",
                       bytes(consumer_envelope.value().document.bytes)});
  artifacts.push_back({"JOINED_RAW_OBSERVATIONS", std::string(storage::kRawFormatId),
                       "application/octet-stream", joined_file,
                       std::move(joined_bytes)});
  artifacts.push_back({"JOINED_RAW_ENVELOPE", std::string(protocol::kProtocolVersion),
                       "application/json", prefix + "joined-envelope-v1.json",
                       bytes(joined_envelope.value().document.bytes)});
  artifacts.push_back({"JOIN_AUDIT", "cpu-prefetch-stage17-join-audit/3",
                       "application/json", prefix + "join-audit-v3.json",
                       bytes(join_audit.value())});
  artifacts.push_back({"PAGE_RESIDENCY_PROVENANCE",
                       "cpu-prefetch-stage17-page-residency/3", "application/json",
                       prefix + "page-residency-v3.json", bytes(pages.value())});
  artifacts.push_back(
      {action == FixedAction::q16b   ? "Q16B_SERVICE_RATE_CAPTURE"
       : action == FixedAction::q16c ? "Q16C_ZERO_LOSS_FEASIBILITY_CAPTURE"
                                     : "STAGE17_BLINDED_PILOT_RUN",
       action == FixedAction::q16b   ? "cpu-prefetch-stage17-q16b-output/3"
       : action == FixedAction::q16c ? "cpu-prefetch-stage17-q16c-output/3"
                                     : "cpu-prefetch-stage17-blinded-pilot-run/3",
       "application/json", prefix + "run-summary-v3.json", bytes(summary.value())});
  return protocol::Result<std::vector<ArtifactPayload>>::success(artifacts);
}

[[nodiscard]] auto q16_or_pilot(FixedAction action, const JsonObject& input,
                                ArtifactSink& sink) -> protocol::Result<ActionOutcome> {
  if (action == FixedAction::blinded_pilot) {
    constexpr std::array input_fields{"plan_sha256"sv, "pilot_plan"sv};
    constexpr std::array plan_fields{
        "schema_version"sv,
        "plan_id"sv,
        "plan_core_sha256"sv,
        "protocol_version"sv,
        "stand_id"sv,
        "repetitions_per_cell"sv,
        "whole_plot_order"sv,
        "hardware_control"sv,
        "cells"sv,
        "treatment_blind"sv,
        "confirmatory_outcomes_accessed"sv,
        "synthetic_test_only"sv,
        "phase18_authority"sv,
    };
    constexpr std::array cell_fields{
        "cell_ordinal"sv,      "package"sv,    "hardware_state"sv, "placement"sv,
        "working_set_class"sv, "load_level"sv, "runs"sv,
    };
    const auto* plan_sha = string_member(input, "plan_sha256");
    const auto* plan = require_object(input, "pilot_plan");
    const auto* hardware_control =
        plan == nullptr ? nullptr : require_object(*plan, "hardware_control");
    const auto hardware_prestate =
        hardware_control == nullptr
            ? failure<std::array<platform::HardwarePrefetchMsrValue, 3U>>(
                  "$/action_inputs/pilot_plan/hardware_control", "S17-PILOT-HARDWARE",
                  "pilot hardware control is absent")
            : parse_mapped_prestate(*hardware_control);
    if (!exact_fields(input, input_fields) || plan_sha == nullptr || plan == nullptr ||
        !exact_fields(*plan, plan_fields) ||
        string_member(*plan, "schema_version") == nullptr ||
        *string_member(*plan, "schema_version") !=
            "cpu-prefetch-stage17-pilot-plan/3" ||
        string_member(*plan, "protocol_version") == nullptr ||
        *string_member(*plan, "protocol_version") != protocol::kProtocolVersion ||
        string_member(*plan, "plan_id") == nullptr ||
        string_member(*plan, "plan_core_sha256") == nullptr ||
        !is_sha256_hex(*string_member(*plan, "plan_core_sha256")) ||
        string_member(*plan, "stand_id") == nullptr || hardware_control == nullptr ||
        !hardware_prestate ||
        string_member(*hardware_control, "mapping_id") == nullptr ||
        !platform::is_accepted_hardware_prefetch_mapping_id(
            *string_member(*hardware_control, "mapping_id")) ||
        string_member(*hardware_control, "q15_w_result_sha256") == nullptr ||
        bool_member(*plan, "synthetic_test_only") == nullptr ||
        *bool_member(*plan, "synthetic_test_only") ||
        bool_member(*plan, "treatment_blind") == nullptr ||
        !*bool_member(*plan, "treatment_blind") ||
        bool_member(*plan, "confirmatory_outcomes_accessed") == nullptr ||
        *bool_member(*plan, "confirmatory_outcomes_accessed") ||
        bool_member(*plan, "phase18_authority") == nullptr ||
        *bool_member(*plan, "phase18_authority")) {
      return failure<ActionOutcome>("$/action_inputs/pilot_plan", "S17-PILOT-PLAN",
                                    "pilot requires the closed frozen plan family");
    }
    const auto canonical_plan = canonical(*plan);
    if (!canonical_plan || sha256(canonical_plan.value()) != *plan_sha) {
      return failure<ActionOutcome>("$/action_inputs/plan_sha256",
                                    "S17-PILOT-PLAN-HASH",
                                    "pilot plan canonical bytes/hash drifted");
    }
    const auto repetitions = uint_member(*plan, "repetitions_per_cell");
    const auto* cells_value = member(*plan, "cells");
    const auto* cells = cells_value == nullptr ? nullptr : cells_value->as_array();
    const auto* whole_value = member(*plan, "whole_plot_order");
    const auto* whole = whole_value == nullptr ? nullptr : whole_value->as_array();
    if (!repetitions || *repetitions == 0U || cells == nullptr ||
        cells->size() != 180U || whole == nullptr || whole->size() != 2U ||
        (*whole)[0].as_string() == nullptr || (*whole)[1].as_string() == nullptr ||
        *(*whole)[0].as_string() == *(*whole)[1].as_string() ||
        !((*(*whole)[0].as_string() == "H0" && *(*whole)[1].as_string() == "H1") ||
          (*(*whole)[0].as_string() == "H1" && *(*whole)[1].as_string() == "H0"))) {
      return failure<ActionOutcome>("$/action_inputs/pilot_plan", "S17-PILOT-MATRIX",
                                    "pilot requires two complete 90-cell whole plots");
    }
    const std::set<std::string> packages{"R0", "R1", "R2", "L0", "L1"};
    const std::set<std::string> placements{"NEAR", "FAR"};
    const std::set<std::string> working_sets{"L2_RESIDENT", "LLC_RESIDENT",
                                             "BEYOND_LLC"};
    const std::set<std::string> loads{"L025", "L050", "L075"};
    std::set<std::uint64_t> ordinals;
    std::set<std::string> combinations;
    std::set<std::string> run_ids;
    std::vector<ArtifactBinding> bindings;
    bindings.reserve(static_cast<std::size_t>(*repetitions) * 1800U + 1U);
    PilotPersistentContexts persistent_contexts;
    std::uint64_t execution_ordinal = 0U;
    PilotWholePlotControl whole_plot_control(hardware_prestate.value(),
                                             *hardware_control);
    std::string active_whole_plot;
    for (const auto& cell_value : *cells) {
      const auto* cell = cell_value.as_object();
      const auto cell_ordinal = cell == nullptr ? std::optional<std::uint64_t>{}
                                                : uint_member(*cell, "cell_ordinal");
      const auto* package = cell == nullptr ? nullptr : string_member(*cell, "package");
      const auto* hardware =
          cell == nullptr ? nullptr : string_member(*cell, "hardware_state");
      const auto* placement =
          cell == nullptr ? nullptr : string_member(*cell, "placement");
      const auto* working_set =
          cell == nullptr ? nullptr : string_member(*cell, "working_set_class");
      const auto* load = cell == nullptr ? nullptr : string_member(*cell, "load_level");
      const auto* runs_value = cell == nullptr ? nullptr : member(*cell, "runs");
      const auto* runs = runs_value == nullptr ? nullptr : runs_value->as_array();
      const auto expected_whole =
          *(*whole)[execution_ordinal < 90U ? 0U : 1U].as_string();
      if (active_whole_plot != expected_whole) {
        if (!active_whole_plot.empty() && !whole_plot_control.leave()) {
          return failure<ActionOutcome>(
              "$/action_inputs/pilot_plan/hardware_control",
              "S17-PILOT-HARDWARE-RESTORE",
              "prior whole-plot hardware state could not be restored");
        }
        if (!whole_plot_control.enter(expected_whole)) {
          return failure<ActionOutcome>(
              "$/action_inputs/pilot_plan/hardware_control", "S17-PILOT-HARDWARE-ENTER",
              "whole-plot hardware state live-read/apply/readback failed");
        }
        active_whole_plot = expected_whole;
      }
      if (cell == nullptr || !exact_fields(*cell, cell_fields) || !cell_ordinal ||
          *cell_ordinal >= 180U || !ordinals.insert(*cell_ordinal).second ||
          package == nullptr || !packages.contains(*package) || hardware == nullptr ||
          *hardware != expected_whole || placement == nullptr ||
          !placements.contains(*placement) || working_set == nullptr ||
          !working_sets.contains(*working_set) || load == nullptr ||
          !loads.contains(*load) || runs == nullptr || runs->size() != *repetitions) {
        return failure<ActionOutcome>("$/action_inputs/pilot_plan/cells",
                                      "S17-PILOT-CELL",
                                      "pilot cell/whole-plot/repetition shape drifted");
      }
      const auto combination = *package + "/" + *hardware + "/" + *placement + "/" +
                               *working_set + "/" + *load;
      if (!combinations.insert(combination).second) {
        return failure<ActionOutcome>("$/action_inputs/pilot_plan/cells",
                                      "S17-PILOT-DUPLICATE-CELL",
                                      "pilot factorial combination is duplicated");
      }
      for (std::uint64_t repetition = 0U; repetition < *repetitions; ++repetition) {
        const auto* run = (*runs)[static_cast<std::size_t>(repetition)].as_object();
        const auto* run_id = run == nullptr ? nullptr : string_member(*run, "run_id");
        if (run == nullptr || run_id == nullptr || !run_ids.insert(*run_id).second ||
            string_member(*run, "package") == nullptr ||
            *string_member(*run, "package") != *package ||
            uint_member(*run, "cell_ordinal") != *cell_ordinal ||
            uint_member(*run, "repetition_ordinal") != repetition ||
            string_member(*run, "hardware_state") == nullptr ||
            *string_member(*run, "hardware_state") != *hardware ||
            string_member(*run, "placement") == nullptr ||
            *string_member(*run, "placement") != *placement ||
            string_member(*run, "working_set_class") == nullptr ||
            *string_member(*run, "working_set_class") != *working_set ||
            string_member(*run, "load_level") == nullptr ||
            *string_member(*run, "load_level") != *load ||
            member(*run, "plan_sha256") != nullptr) {
          return failure<ActionOutcome>(
              "$/action_inputs/pilot_plan/cells/runs", "S17-PILOT-RUN",
              "pilot run identity/package or closed shape drifted");
        }
        auto materialized_run = *run;
        materialized_run.emplace("plan_sha256", string_value(*plan_sha));
        auto capture = package_capture(FixedAction::blinded_pilot, materialized_run,
                                       &persistent_contexts);
        if (!capture) {
          return protocol::Result<ActionOutcome>::failure(capture.errors());
        }
        std::ostringstream prefix;
        prefix << "pilot-c" << std::setw(3) << std::setfill('0') << *cell_ordinal
               << "-r" << std::setw(3) << repetition << '-';
        auto payloads = run_artifacts(FixedAction::blinded_pilot, materialized_run,
                                      std::move(capture.value()), prefix.str());
        if (!payloads) {
          return protocol::Result<ActionOutcome>::failure(payloads.errors());
        }
        for (auto& payload : payloads.value()) {
          auto published = sink.publish(std::move(payload));
          if (!published) {
            return protocol::Result<ActionOutcome>::failure(published.errors());
          }
          bindings.push_back(std::move(published.value()));
        }
      }
      ++execution_ordinal;
    }
    if (!whole_plot_control.leave()) {
      return failure<ActionOutcome>(
          "$/action_inputs/pilot_plan/hardware_control",
          "S17-PILOT-HARDWARE-FINAL-RESTORE",
          "final whole-plot hardware state restoration/readback failed");
    }
    if (ordinals.size() != 180U || combinations.size() != 180U ||
        run_ids.size() != static_cast<std::size_t>(*repetitions) * 180U) {
      return failure<ActionOutcome>("$/action_inputs/pilot_plan", "S17-PILOT-COMPLETE",
                                    "pilot Cartesian product is incomplete");
    }
    JsonArray apply_readback;
    for (const auto& value : whole_plot_control.apply_readback()) {
      apply_readback.emplace_back(JsonObject{
          {"cpu", uint_value(value.cpu)},
          {"complete_value_hex", string_value(hex_u64(value.value))},
      });
    }
    JsonArray restore_readback;
    for (const auto& value : whole_plot_control.restore_readback()) {
      restore_readback.emplace_back(JsonObject{
          {"cpu", uint_value(value.cpu)},
          {"complete_value_hex", string_value(hex_u64(value.value))},
      });
    }
    auto hardware_evidence = canonical(JsonObject{
        {"schema_version", string_value("cpu-prefetch-stage17-pilot-hardware-state/1")},
        {"mapping_id", string_value(whole_plot_control.mapping_id())},
        {"q15_w_result_sha256",
         string_value(*string_member(*hardware_control, "q15_w_result_sha256"))},
        {"whole_plot_order", JsonValue(*whole)},
        {"apply_readback", JsonValue(std::move(apply_readback))},
        {"restore_readback", JsonValue(std::move(restore_readback))},
        {"cell_count", uint_value(180U)},
        {"restoration_verified", JsonValue(true)},
        {"phase18_authority", JsonValue(false)},
    });
    if (!hardware_evidence) {
      return protocol::Result<ActionOutcome>::failure(hardware_evidence.errors());
    }
    auto hardware_binding = sink.publish(
        {"STAGE17_PILOT_HARDWARE_STATE", "cpu-prefetch-stage17-pilot-hardware-state/1",
         "application/json", "stage17-pilot-hardware-state-v1.json",
         bytes(hardware_evidence.value())});
    if (!hardware_binding) {
      return protocol::Result<ActionOutcome>::failure(hardware_binding.errors());
    }
    bindings.push_back(std::move(hardware_binding.value()));
    JsonArray artifact_index;
    artifact_index.reserve(bindings.size());
    for (const auto& item : bindings) {
      artifact_index.emplace_back(JsonObject{
          {"role", string_value(item.role)},
          {"schema_identity", string_value(item.schema_identity)},
          {"file_name", string_value(item.file_name)},
          {"size_bytes", uint_value(item.size_bytes)},
          {"sha256", string_value(item.sha256)},
      });
    }
    auto manifest = canonical(JsonObject{
        {"schema_version",
         string_value("cpu-prefetch-stage17-sealed-pilot-artifact-manifest/3")},
        {"plan_id", string_value(*string_member(*plan, "plan_id"))},
        {"plan_sha256", string_value(*plan_sha)},
        {"cell_count", uint_value(180U)},
        {"repetitions_per_cell", uint_value(*repetitions)},
        {"run_count", uint_value(run_ids.size())},
        {"artifact_count", uint_value(bindings.size())},
        {"artifacts", JsonValue(std::move(artifact_index))},
        {"treatment_blind", JsonValue(true)},
        {"confirmatory_outcomes_accessed", JsonValue(false)},
        {"sealed", JsonValue(true)},
        {"phase18_authority", JsonValue(false)},
    });
    if (!manifest) {
      return protocol::Result<ActionOutcome>::failure(manifest.errors());
    }
    auto manifest_binding = sink.publish(
        {"SEALED_PILOT_ARTIFACT_MANIFEST",
         "cpu-prefetch-stage17-sealed-pilot-artifact-manifest/3", "application/json",
         "stage17-sealed-pilot-manifest-v3.json", bytes(manifest.value())});
    if (!manifest_binding) {
      return protocol::Result<ActionOutcome>::failure(manifest_binding.errors());
    }
    bindings.push_back(std::move(manifest_binding.value()));
    return protocol::Result<ActionOutcome>::success(
        {std::move(bindings), true, false, "PILOT_COMPLETE_SEALED"});
  }
  constexpr std::array q16b_plan_fields{"plan_sha256"sv, "q16a_result_sha256"sv,
                                        "hardware_control"sv, "runs"sv};
  constexpr std::array q16c_plan_fields{"plan_sha256"sv, "q16a_result_sha256"sv,
                                        "q16b_result_sha256"sv, "hardware_control"sv,
                                        "runs"sv};
  constexpr std::array hardware_fields{"mapping_id"sv, "q15_w_result_sha256"sv,
                                       "prestate"sv};
  const auto* parent_plan = string_member(input, "plan_sha256");
  const auto* q16a_result = string_member(input, "q16a_result_sha256");
  const auto* q16b_result = string_member(input, "q16b_result_sha256");
  const auto* hardware_control = require_object(input, "hardware_control");
  const auto hardware_prestate =
      hardware_control == nullptr
          ? failure<std::array<platform::HardwarePrefetchMsrValue, 3U>>(
                "$/action_inputs/hardware_control", "S17-Q16-HARDWARE",
                "Q16 hardware-control binding is absent")
          : parse_mapped_prestate(*hardware_control);
  const auto* runs_value = member(input, "runs");
  const auto* runs = runs_value == nullptr ? nullptr : runs_value->as_array();
  const bool exact_plan = action == FixedAction::q16b
                              ? exact_fields(input, q16b_plan_fields)
                              : exact_fields(input, q16c_plan_fields);
  if (!exact_plan || parent_plan == nullptr || q16a_result == nullptr ||
      (action == FixedAction::q16c && q16b_result == nullptr) || runs == nullptr ||
      runs->empty() || hardware_control == nullptr ||
      !exact_fields(*hardware_control, hardware_fields) || !hardware_prestate ||
      string_member(*hardware_control, "mapping_id") == nullptr ||
      !platform::is_accepted_hardware_prefetch_mapping_id(
          *string_member(*hardware_control, "mapping_id")) ||
      string_member(*hardware_control, "q15_w_result_sha256") == nullptr) {
    return failure<ActionOutcome>("$/action_inputs", "S17-Q16-PLAN-FAMILY",
                                  "Q16 action requires one exact frozen run family");
  }
  const std::set<std::string> packages{"R0", "R1", "R2", "L0", "L1"};
  const std::set<std::string> states{"H0", "H1"};
  const std::set<std::string> placements{"NEAR", "FAR"};
  const std::set<std::string> working_sets{"L2_RESIDENT", "LLC_RESIDENT", "BEYOND_LLC"};
  const std::set<std::string> loads{"L025", "L050", "L075"};
  std::map<std::string, std::size_t> per_cell;
  std::set<std::string> run_ids;
  std::vector<ArtifactBinding> bindings;
  bindings.reserve(runs->size() * 10U + 1U);
  PilotWholePlotControl whole_plot_control(hardware_prestate.value(),
                                           *hardware_control);
  std::string active_state;
  std::set<std::string> completed_states;
  for (std::size_t index = 0U; index < runs->size(); ++index) {
    const auto* run = (*runs)[index].as_object();
    const auto* package = run == nullptr ? nullptr : string_member(*run, "package");
    const auto* state =
        run == nullptr ? nullptr : string_member(*run, "hardware_state");
    const auto* placement = run == nullptr ? nullptr : string_member(*run, "placement");
    const auto* working_set =
        run == nullptr ? nullptr : string_member(*run, "working_set_class");
    const auto* load = run == nullptr ? nullptr : string_member(*run, "load_level");
    const auto* run_id = run == nullptr ? nullptr : string_member(*run, "run_id");
    const auto ordinal = run == nullptr ? std::optional<std::uint64_t>{}
                                        : uint_member(*run, "cell_ordinal");
    const auto repetition = run == nullptr ? std::optional<std::uint64_t>{}
                                           : uint_member(*run, "repetition_ordinal");
    if (run == nullptr || package == nullptr || !packages.contains(*package) ||
        state == nullptr || !states.contains(*state) || placement == nullptr ||
        !placements.contains(*placement) || working_set == nullptr ||
        !working_sets.contains(*working_set) || run_id == nullptr ||
        !run_ids.insert(*run_id).second || !ordinal || !repetition ||
        string_member(*run, "plan_sha256") == nullptr ||
        *string_member(*run, "plan_sha256") != *parent_plan ||
        string_member(*run, "q16a_result_sha256") == nullptr ||
        *string_member(*run, "q16a_result_sha256") != *q16a_result ||
        (action == FixedAction::q16c &&
         (load == nullptr || !loads.contains(*load) ||
          string_member(*run, "q16b_result_sha256") == nullptr ||
          *string_member(*run, "q16b_result_sha256") != *q16b_result))) {
      return failure<ActionOutcome>("$/action_inputs/runs", "S17-Q16-RUN-FAMILY",
                                    "Q16 run context/lineage is invalid");
    }
    if (active_state != *state) {
      if (!active_state.empty()) {
        if (!whole_plot_control.leave()) {
          return failure<ActionOutcome>(
              "$/action_inputs/hardware_control", "S17-Q16-RESTORE",
              "Q16 prior hardware whole plot could not be restored");
        }
        completed_states.insert(active_state);
      }
      if (completed_states.contains(*state) || !whole_plot_control.enter(*state)) {
        return failure<ActionOutcome>("$/action_inputs/hardware_control",
                                      "S17-Q16-HARDWARE-ENTER",
                                      "Q16 hardware whole-plot order/readback failed");
      }
      active_state = *state;
    }
    const auto key = *package + "/" + *state + "/" + *placement + "/" + *working_set +
                     (action == FixedAction::q16c ? "/" + *load : std::string{});
    ++per_cell[key];
    auto capture = package_capture(action, *run);
    if (!capture) {
      return protocol::Result<ActionOutcome>::failure(capture.errors());
    }
    std::ostringstream prefix;
    prefix << (action == FixedAction::q16b ? "q16b-r" : "q16c-r") << std::setw(5)
           << std::setfill('0') << index << '-';
    auto artifacts =
        run_artifacts(action, *run, std::move(capture.value()), prefix.str());
    if (!artifacts) {
      return protocol::Result<ActionOutcome>::failure(artifacts.errors());
    }
    for (auto& payload : artifacts.value()) {
      auto published = sink.publish(std::move(payload));
      if (!published) {
        return protocol::Result<ActionOutcome>::failure(published.errors());
      }
      bindings.push_back(std::move(published.value()));
    }
  }
  const std::size_t expected_cells = action == FixedAction::q16b ? 60U : 180U;
  const std::size_t minimum_runs = action == FixedAction::q16b ? 59U : 1U;
  if (per_cell.size() != expected_cells ||
      std::any_of(per_cell.begin(), per_cell.end(), [minimum_runs](const auto& item) {
        return item.second < minimum_runs;
      })) {
    return failure<ActionOutcome>("$/action_inputs/runs", "S17-Q16-MATRIX",
                                  "Q16 frozen matrix is incomplete");
  }
  if (!whole_plot_control.leave()) {
    return failure<ActionOutcome>(
        "$/action_inputs/hardware_control", "S17-Q16-FINAL-RESTORE",
        "Q16 final hardware whole plot could not be restored");
  }
  auto hardware = publish_calibration_hardware_evidence(
      sink, action, *parent_plan,
      *string_member(*hardware_control, "q15_w_result_sha256"), runs->size(),
      whole_plot_control);
  if (!hardware) {
    return protocol::Result<ActionOutcome>::failure(hardware.errors());
  }
  bindings.push_back(std::move(hardware.value()));
  return protocol::Result<ActionOutcome>::success(
      {std::move(bindings), true, false, "CALIBRATION_CAPTURE_COMPLETE"});
}

struct PilotRunEntry final {
  JsonObject run;
  std::uint64_t cell_ordinal;
  std::uint64_t repetition_ordinal;
  std::uint64_t execution_ordinal;
  std::string hardware_state;
};

[[nodiscard]] auto pilot_session_v4(const JsonObject& input, ArtifactSink& sink,
                                    const PilotSessionAuthority& authority)
    -> protocol::Result<ActionOutcome> {
  constexpr std::array input_fields{"plan_sha256"sv, "pilot_plan"sv};
  const auto* plan_sha = string_member(input, "plan_sha256");
  const auto* plan = require_object(input, "pilot_plan");
  if (!exact_fields(input, input_fields) || plan_sha == nullptr || plan == nullptr ||
      string_member(*plan, "schema_version") == nullptr ||
      *string_member(*plan, "schema_version") != "cpu-prefetch-stage17-pilot-plan/4" ||
      string_member(*plan, "protocol_version") == nullptr ||
      *string_member(*plan, "protocol_version") != protocol::kProtocolVersion ||
      string_member(*plan, "stand_id") == nullptr ||
      *string_member(*plan, "stand_id") != authority.stand_id ||
      string_member(*plan, "plan_id") == nullptr ||
      bool_member(*plan, "treatment_blind") == nullptr ||
      !*bool_member(*plan, "treatment_blind") ||
      bool_member(*plan, "confirmatory_outcomes_accessed") == nullptr ||
      *bool_member(*plan, "confirmatory_outcomes_accessed") ||
      bool_member(*plan, "synthetic_test_only") == nullptr ||
      *bool_member(*plan, "synthetic_test_only") != authority.synthetic_test_only ||
      bool_member(*plan, "phase18_authority") == nullptr ||
      *bool_member(*plan, "phase18_authority") ||
      uint_member(*plan, "per_run_deadline_seconds") !=
          authority.per_run_deadline_seconds) {
    return failure<ActionOutcome>("$/action_inputs/pilot_plan", "S17-PILOT-V4-PLAN",
                                  "durable pilot requires the admitted v4 plan");
  }
  const auto canonical_plan = canonical(*plan);
  if (!canonical_plan || sha256(canonical_plan.value()) != *plan_sha) {
    return failure<ActionOutcome>("$/action_inputs/plan_sha256",
                                  "S17-PILOT-V4-PLAN-HASH",
                                  "pilot plan bytes/hash drifted");
  }
  const auto repetitions = uint_member(*plan, "repetitions_per_cell");
  const auto* cells_value = member(*plan, "cells");
  const auto* cells = cells_value == nullptr ? nullptr : cells_value->as_array();
  const auto* orders_value = member(*plan, "whole_plot_orders");
  const auto* orders = orders_value == nullptr ? nullptr : orders_value->as_array();
  const auto* hardware = require_object(*plan, "hardware_control");
  const auto prestate =
      hardware == nullptr ? failure<std::array<platform::HardwarePrefetchMsrValue, 3U>>(
                                "$/pilot_plan/hardware_control",
                                "S17-PILOT-V4-HARDWARE", "hardware binding absent")
                          : parse_mapped_prestate(*hardware);
  const auto* recovery = require_object(*plan, "recovery");
  const auto recovery_ticks = recovery == nullptr
                                  ? std::optional<std::uint64_t>{}
                                  : uint_member(*recovery, "duration_ticks");
  if (!repetitions || *repetitions == 0U || cells == nullptr || cells->size() != 180U ||
      orders == nullptr || orders->size() != *repetitions || hardware == nullptr ||
      !prestate || recovery == nullptr || !recovery_ticks || *recovery_ticks == 0U ||
      string_member(*hardware, "mapping_id") == nullptr ||
      !platform::is_accepted_hardware_prefetch_mapping_id(
          *string_member(*hardware, "mapping_id")) ||
      string_member(*hardware, "q15_w_result_sha256") == nullptr) {
    return failure<ActionOutcome>("$/action_inputs/pilot_plan", "S17-PILOT-V4-SHAPE",
                                  "pilot matrix/control shape is incomplete");
  }

  const std::set<std::string> packages{"R0", "R1", "R2", "L0", "L1"};
  const std::set<std::string> placements{"NEAR", "FAR"};
  const std::set<std::string> working_sets{"L2_RESIDENT", "LLC_RESIDENT", "BEYOND_LLC"};
  const std::set<std::string> loads{"L025", "L050", "L075"};
  std::set<std::string> factors;
  std::set<std::string> run_ids;
  std::vector<std::set<std::uint64_t>> execution_ordinals(
      static_cast<std::size_t>(*repetitions));
  std::vector<PilotRunEntry> run_order;
  run_order.reserve(static_cast<std::size_t>(*repetitions) * 180U);
  for (const auto& cell_value : *cells) {
    const auto* cell = cell_value.as_object();
    const auto cell_ordinal = cell == nullptr ? std::optional<std::uint64_t>{}
                                              : uint_member(*cell, "cell_ordinal");
    const auto* package = cell == nullptr ? nullptr : string_member(*cell, "package");
    const auto* state =
        cell == nullptr ? nullptr : string_member(*cell, "hardware_state");
    const auto* placement =
        cell == nullptr ? nullptr : string_member(*cell, "placement");
    const auto* working =
        cell == nullptr ? nullptr : string_member(*cell, "working_set_class");
    const auto* load = cell == nullptr ? nullptr : string_member(*cell, "load_level");
    const auto* runs_value = cell == nullptr ? nullptr : member(*cell, "runs");
    const auto* runs = runs_value == nullptr ? nullptr : runs_value->as_array();
    if (!cell_ordinal || *cell_ordinal >= 180U || package == nullptr ||
        !packages.contains(*package) || state == nullptr ||
        (*state != "H0" && *state != "H1") || placement == nullptr ||
        !placements.contains(*placement) || working == nullptr ||
        !working_sets.contains(*working) || load == nullptr || !loads.contains(*load) ||
        runs == nullptr || runs->size() != *repetitions ||
        !factors
             .insert(*package + "/" + *state + "/" + *placement + "/" + *working + "/" +
                     *load)
             .second) {
      return failure<ActionOutcome>("$/action_inputs/pilot_plan/cells",
                                    "S17-PILOT-V4-CELL",
                                    "pilot cell product is invalid or duplicated");
    }
    for (std::size_t repetition = 0U; repetition < runs->size(); ++repetition) {
      const auto* run = (*runs)[repetition].as_object();
      const auto* run_id = run == nullptr ? nullptr : string_member(*run, "run_id");
      const auto run_repetition = run == nullptr
                                      ? std::optional<std::uint64_t>{}
                                      : uint_member(*run, "repetition_ordinal");
      const auto execution = run == nullptr ? std::optional<std::uint64_t>{}
                                            : uint_member(*run, "execution_ordinal");
      if (run == nullptr || run_id == nullptr || !run_ids.insert(*run_id).second ||
          run_repetition != repetition || !execution || *execution >= 180U ||
          !execution_ordinals[repetition].insert(*execution).second ||
          uint_member(*run, "cell_ordinal") != *cell_ordinal ||
          string_member(*run, "package") == nullptr ||
          *string_member(*run, "package") != *package ||
          string_member(*run, "hardware_state") == nullptr ||
          *string_member(*run, "hardware_state") != *state ||
          string_member(*run, "placement") == nullptr ||
          *string_member(*run, "placement") != *placement ||
          string_member(*run, "working_set_class") == nullptr ||
          *string_member(*run, "working_set_class") != *working ||
          string_member(*run, "load_level") == nullptr ||
          *string_member(*run, "load_level") != *load ||
          member(*run, "plan_sha256") != nullptr) {
        return failure<ActionOutcome>("$/action_inputs/pilot_plan/cells/runs",
                                      "S17-PILOT-V4-RUN",
                                      "pilot run identity/order/factors drifted");
      }
      run_order.push_back({*run, *cell_ordinal, *run_repetition, *execution, *state});
    }
  }
  if (factors.size() != 180U || run_order.size() != 180U * *repetitions ||
      std::ranges::any_of(execution_ordinals,
                          [](const auto& values) { return values.size() != 180U; })) {
    return failure<ActionOutcome>("$/action_inputs/pilot_plan", "S17-PILOT-V4-MATRIX",
                                  "pilot repeated Cartesian matrix is incomplete");
  }
  std::ranges::sort(run_order, [](const auto& left, const auto& right) {
    return std::tie(left.repetition_ordinal, left.execution_ordinal) <
           std::tie(right.repetition_ordinal, right.execution_ordinal);
  });
  for (const auto& entry : run_order) {
    const auto* order =
        (*orders)[static_cast<std::size_t>(entry.repetition_ordinal)].as_array();
    const auto* first =
        order == nullptr || order->size() != 2U ? nullptr : (*order)[0].as_string();
    const auto* second =
        order == nullptr || order->size() != 2U ? nullptr : (*order)[1].as_string();
    const auto* expected = entry.execution_ordinal < 90U ? first : second;
    if (first == nullptr || second == nullptr || *first == *second ||
        (*first != "H0" && *first != "H1") || (*second != "H0" && *second != "H1") ||
        expected == nullptr || entry.hardware_state != *expected) {
      return failure<ActionOutcome>("$/action_inputs/pilot_plan/whole_plot_orders",
                                    "S17-PILOT-V4-WHOLE-PLOT",
                                    "temporal block hardware order drifted");
    }
  }

  std::vector<ArtifactBinding> bindings;
  bindings.reserve(run_order.size() * 12U + 3U);
  std::vector<std::string> attempt_hashes;
  std::vector<std::string> completion_hashes;
  attempt_hashes.reserve(run_order.size());
  completion_hashes.reserve(run_order.size());
  PilotPersistentContexts persistent_contexts;
  PilotWholePlotControl hardware_control(prestate.value(), *hardware);
  std::string active_state;
  const auto session_started_at = utc_now();
  for (std::size_t index = 0U; index < run_order.size(); ++index) {
    auto& entry = run_order[index];
    const auto* run_id = string_member(entry.run, "run_id");
    const auto now = epoch_seconds_now();
    if (now < authority.issued_at_epoch_seconds ||
        now >= authority.expires_at_epoch_seconds) {
      return failure<ActionOutcome>("$/authority", "S17-PILOT-RUN-AUTHORITY",
                                    "run authority is future or expired before marker");
    }
    std::ostringstream prefix_builder;
    prefix_builder << "pilot-b" << std::setw(3) << std::setfill('0')
                   << entry.repetition_ordinal << "-e" << std::setw(3)
                   << entry.execution_ordinal << '-';
    const auto prefix = prefix_builder.str();
    const auto attempt_id = authority.session_id + ":" + *run_id + ":attempt-1";
    const auto run_started_at = utc_now();
    const auto run_started = std::chrono::steady_clock::now();
    const auto attempt = canonical(JsonObject{
        {"schema_version", string_value("cpu-prefetch-stage17-pilot-run-attempt/1")},
        {"session_id", string_value(authority.session_id)},
        {"attempt_id", string_value(attempt_id)},
        {"run_id", string_value(*run_id)},
        {"plan_sha256", string_value(*plan_sha)},
        {"authorization_sha256", string_value(authority.authorization_sha256)},
        {"cell_ordinal", uint_value(entry.cell_ordinal)},
        {"repetition_ordinal", uint_value(entry.repetition_ordinal)},
        {"execution_ordinal", uint_value(entry.execution_ordinal)},
        {"started_at_utc", string_value(run_started_at)},
        {"deadline_seconds", uint_value(authority.per_run_deadline_seconds)},
        {"one_attempt", JsonValue(true)},
        {"retry_allowed", JsonValue(false)},
        {"marker_durable", JsonValue(true)},
        {"synthetic_test_only", JsonValue(authority.synthetic_test_only)},
        {"phase18_authority", JsonValue(false)},
    });
    if (!attempt) {
      return protocol::Result<ActionOutcome>::failure(attempt.errors());
    }
    auto attempt_binding = sink.publish(
        {"STAGE17_PILOT_RUN_ATTEMPT", "cpu-prefetch-stage17-pilot-run-attempt/1",
         "application/json", prefix + "attempt-v1.json", bytes(attempt.value())});
    if (!attempt_binding) {
      return protocol::Result<ActionOutcome>::failure(attempt_binding.errors());
    }
    const auto attempt_sha = attempt_binding.value().sha256;
    attempt_hashes.push_back(attempt_sha);
    bindings.push_back(std::move(attempt_binding.value()));
    if (active_state != entry.hardware_state) {
      if ((!active_state.empty() && !hardware_control.leave()) ||
          !hardware_control.enter(entry.hardware_state)) {
        static_cast<void>(publish_pilot_failure(sink, authority,
                                                {prefix,
                                                 attempt_id,
                                                 *run_id,
                                                 attempt_sha,
                                                 "PLATFORM_STATE",
                                                 "HARDWARE_ENTER",
                                                 {}}));
        return failure<ActionOutcome>(
            "$/pilot_plan/hardware_control", "S17-PILOT-RUN-HARDWARE",
            "whole-plot state transition failed after marker");
      }
      active_state = entry.hardware_state;
    }
    PilotRunDeadline deadline(std::chrono::seconds(authority.per_run_deadline_seconds));
    auto materialized = entry.run;
    materialized.emplace("plan_sha256", string_value(*plan_sha));
    auto capture =
        package_capture(FixedAction::blinded_pilot, materialized, &persistent_contexts);
    if (!capture) {
      static_cast<void>(publish_pilot_failure(sink, authority,
                                              {prefix,
                                               attempt_id,
                                               *run_id,
                                               attempt_sha,
                                               "RUN_INVALID",
                                               "MEASUREMENT",
                                               {}}));
      return protocol::Result<ActionOutcome>::failure(capture.errors());
    }
    auto payloads = run_artifacts(FixedAction::blinded_pilot, materialized,
                                  std::move(capture.value()), prefix);
    if (!payloads) {
      static_cast<void>(publish_pilot_failure(sink, authority,
                                              {prefix,
                                               attempt_id,
                                               *run_id,
                                               attempt_sha,
                                               "ARTIFACT_INVALID",
                                               "ARTIFACT_RETENTION",
                                               {}}));
      return protocol::Result<ActionOutcome>::failure(payloads.errors());
    }
    std::vector<ArtifactBinding> run_bindings;
    run_bindings.reserve(payloads.value().size());
    for (auto& payload : payloads.value()) {
      auto published = sink.publish(std::move(payload));
      if (!published) {
        static_cast<void>(publish_pilot_failure(sink, authority,
                                                {prefix, attempt_id, *run_id,
                                                 attempt_sha, "ARTIFACT_RETENTION",
                                                 "ARTIFACT_RETENTION", run_bindings}));
        return protocol::Result<ActionOutcome>::failure(published.errors());
      }
      run_bindings.push_back(published.value());
      bindings.push_back(std::move(published.value()));
    }
    JsonArray run_artifact_index;
    for (const auto& item : run_bindings) {
      run_artifact_index.push_back(artifact_reference(item));
    }
    const auto duration = std::chrono::duration_cast<std::chrono::nanoseconds>(
                              std::chrono::steady_clock::now() - run_started)
                              .count();
    const auto completion = canonical(JsonObject{
        {"schema_version", string_value("cpu-prefetch-stage17-pilot-run-completion/1")},
        {"session_id", string_value(authority.session_id)},
        {"attempt_id", string_value(attempt_id)},
        {"run_id", string_value(*run_id)},
        {"attempt_sha256", string_value(attempt_sha)},
        {"artifact_bindings", JsonValue(std::move(run_artifact_index))},
        {"completed_at_utc", string_value(utc_now())},
        {"duration_ns", uint_value(static_cast<std::uint64_t>(duration))},
        {"terminal_state", string_value("RUN_COMPLETED")},
        {"restoration_boundary_pending", JsonValue(true)},
        {"synthetic_test_only", JsonValue(authority.synthetic_test_only)},
        {"phase18_authority", JsonValue(false)},
    });
    if (!completion) {
      return protocol::Result<ActionOutcome>::failure(completion.errors());
    }
    auto completion_binding = sink.publish(
        {"STAGE17_PILOT_RUN_COMPLETION", "cpu-prefetch-stage17-pilot-run-completion/1",
         "application/json", prefix + "completion-v1.json", bytes(completion.value())});
    if (!completion_binding) {
      static_cast<void>(publish_pilot_failure(sink, authority,
                                              {prefix, attempt_id, *run_id, attempt_sha,
                                               "ARTIFACT_RETENTION",
                                               "ARTIFACT_RETENTION", run_bindings}));
      return protocol::Result<ActionOutcome>::failure(completion_binding.errors());
    }
    completion_hashes.push_back(completion_binding.value().sha256);
    bindings.push_back(std::move(completion_binding.value()));
    if (entry.execution_ordinal == 179U && index + 1U < run_order.size()) {
      if (!hardware_control.leave()) {
        return failure<ActionOutcome>("$/pilot_plan/hardware_control",
                                      "S17-PILOT-RECOVERY-RESTORE",
                                      "temporal-block restoration failed");
      }
      active_state.clear();
      const auto recovery_ns = (*recovery_ticks + 999U) / 1000U;
      if (recovery_ns >
          static_cast<std::uint64_t>(std::chrono::nanoseconds::max().count())) {
        return failure<ActionOutcome>("$/pilot_plan/recovery/duration_ticks",
                                      "S17-PILOT-RECOVERY-RANGE",
                                      "recovery duration exceeds monotonic range");
      }
      std::this_thread::sleep_for(std::chrono::nanoseconds(recovery_ns));
    }
  }
  if (!active_state.empty() && !hardware_control.leave()) {
    return failure<ActionOutcome>("$/pilot_plan/hardware_control",
                                  "S17-PILOT-FINAL-RESTORE",
                                  "final hardware restoration failed");
  }
  JsonArray apply_readback;
  for (const auto& value : hardware_control.apply_readback()) {
    apply_readback.emplace_back(
        JsonObject{{"cpu", uint_value(value.cpu)},
                   {"complete_value_hex", string_value(hex_u64(value.value))}});
  }
  JsonArray restore_readback;
  for (const auto& value : hardware_control.restore_readback()) {
    restore_readback.emplace_back(
        JsonObject{{"cpu", uint_value(value.cpu)},
                   {"complete_value_hex", string_value(hex_u64(value.value))}});
  }
  auto hardware_document = canonical(JsonObject{
      {"schema_version", string_value("cpu-prefetch-stage17-pilot-hardware-state/2")},
      {"mapping_id", string_value(hardware_control.mapping_id())},
      {"q15_w_result_sha256",
       string_value(*string_member(*hardware, "q15_w_result_sha256"))},
      {"whole_plot_orders", JsonValue(*orders)},
      {"apply_readback", JsonValue(std::move(apply_readback))},
      {"restore_readback", JsonValue(std::move(restore_readback))},
      {"cell_count", uint_value(180U)},
      {"run_count", uint_value(run_order.size())},
      {"restoration_verified", JsonValue(true)},
      {"phase18_authority", JsonValue(false)},
  });
  if (!hardware_document) {
    return protocol::Result<ActionOutcome>::failure(hardware_document.errors());
  }
  auto hardware_binding = sink.publish(
      {"STAGE17_PILOT_HARDWARE_STATE", "cpu-prefetch-stage17-pilot-hardware-state/2",
       "application/json", "stage17-pilot-hardware-state-v2.json",
       bytes(hardware_document.value())});
  if (!hardware_binding) {
    return protocol::Result<ActionOutcome>::failure(hardware_binding.errors());
  }
  bindings.push_back(hardware_binding.value());
  JsonArray artifact_index;
  for (const auto& item : bindings) {
    artifact_index.emplace_back(JsonObject{
        {"role", string_value(item.role)},
        {"schema_identity", string_value(item.schema_identity)},
        {"file_name", string_value(item.file_name)},
        {"size_bytes", uint_value(item.size_bytes)},
        {"sha256", string_value(item.sha256)},
    });
  }
  JsonArray attempt_index;
  JsonArray completion_index;
  for (const auto& value : attempt_hashes) {
    attempt_index.push_back(string_value(value));
  }
  for (const auto& value : completion_hashes) {
    completion_index.push_back(string_value(value));
  }
  auto manifest = canonical(JsonObject{
      {"schema_version",
       string_value("cpu-prefetch-stage17-sealed-pilot-artifact-manifest/4")},
      {"session_id", string_value(authority.session_id)},
      {"authorization_sha256", string_value(authority.authorization_sha256)},
      {"plan_id", string_value(*string_member(*plan, "plan_id"))},
      {"plan_sha256", string_value(*plan_sha)},
      {"cell_count", uint_value(180U)},
      {"repetitions_per_cell", uint_value(*repetitions)},
      {"run_count", uint_value(run_order.size())},
      {"artifact_count", uint_value(bindings.size())},
      {"artifacts", JsonValue(std::move(artifact_index))},
      {"run_attempt_sha256s", JsonValue(attempt_index)},
      {"run_completion_sha256s", JsonValue(completion_index)},
      {"treatment_blind", JsonValue(true)},
      {"confirmatory_outcomes_accessed", JsonValue(false)},
      {"sealed", JsonValue(true)},
      {"synthetic_test_only", JsonValue(authority.synthetic_test_only)},
      {"phase18_authority", JsonValue(false)},
  });
  if (!manifest) {
    return protocol::Result<ActionOutcome>::failure(manifest.errors());
  }
  auto manifest_binding = sink.publish(
      {"SEALED_PILOT_ARTIFACT_MANIFEST",
       "cpu-prefetch-stage17-sealed-pilot-artifact-manifest/4", "application/json",
       "stage17-sealed-pilot-manifest-v4.json", bytes(manifest.value())});
  if (!manifest_binding) {
    return protocol::Result<ActionOutcome>::failure(manifest_binding.errors());
  }
  bindings.push_back(manifest_binding.value());
  auto session = canonical(JsonObject{
      {"schema_version",
       string_value("cpu-prefetch-stage17-pilot-session-completion/1")},
      {"session_id", string_value(authority.session_id)},
      {"authorization_id", string_value(authority.authorization_id)},
      {"authorization_sha256", string_value(authority.authorization_sha256)},
      {"request_sha256", string_value(authority.request_sha256)},
      {"plan_id", string_value(*string_member(*plan, "plan_id"))},
      {"plan_sha256", string_value(*plan_sha)},
      {"stand_id", string_value(authority.stand_id)},
      {"run_count", uint_value(run_order.size())},
      {"run_attempt_sha256s", JsonValue(std::move(attempt_index))},
      {"run_completion_sha256s", JsonValue(std::move(completion_index))},
      {"sealed_manifest", file_reference(manifest_binding.value())},
      {"hardware_state", file_reference(hardware_binding.value())},
      {"started_at_utc", string_value(session_started_at)},
      {"completed_at_utc", string_value(utc_now())},
      {"terminal_state", string_value("PILOT_SESSION_COMPLETE_SEALED")},
      {"all_runs_complete", JsonValue(true)},
      {"restoration_verified", JsonValue(true)},
      {"quarantined", JsonValue(false)},
      {"synthetic_test_only", JsonValue(authority.synthetic_test_only)},
      {"phase18_authority", JsonValue(false)},
  });
  if (!session) {
    return protocol::Result<ActionOutcome>::failure(session.errors());
  }
  auto session_binding = sink.publish(
      {"STAGE17_PILOT_SESSION_COMPLETION",
       "cpu-prefetch-stage17-pilot-session-completion/1", "application/json",
       "stage17-pilot-session-completion-v1.json", bytes(session.value())});
  if (!session_binding) {
    return protocol::Result<ActionOutcome>::failure(session_binding.errors());
  }
  bindings.push_back(std::move(session_binding.value()));
  return protocol::Result<ActionOutcome>::success(
      {std::move(bindings), true, false, "PILOT_SESSION_COMPLETE_SEALED"});
}

[[nodiscard]] auto validate_request(const JsonObject& request, FixedAction action,
                                    bool synthetic_backend,
                                    bool formal_successor = false)
    -> protocol::Result<const JsonObject*> {
  constexpr std::array fields{
      "schema_version"sv,
      "request_id"sv,
      "session_id"sv,
      "action_id"sv,
      "stand_id"sv,
      "authorization_id"sv,
      "attempt_id"sv,
      "runtime_binding"sv,
      "release_binding"sv,
      "evidence_root_binding"sv,
      "predecessor_resolutions"sv,
      "action_inputs"sv,
      "synthetic_test_only"sv,
      "phase18_authority"sv,
  };
  if (!exact_fields(request, fields) ||
      string_member(request, "schema_version") == nullptr ||
      *string_member(request, "schema_version") !=
          (formal_successor ? "cpu-prefetch-stage17-fixed-action-request/6"
           : action == FixedAction::q16a_duration_discovery
               ? "cpu-prefetch-stage17-fixed-action-request/5"
               : kFixedActionRequestSchema) ||
      string_member(request, "action_id") == nullptr ||
      *string_member(request, "action_id") != to_string(action) ||
      string_member(request, "request_id") == nullptr ||
      string_member(request, "session_id") == nullptr ||
      string_member(request, "stand_id") == nullptr ||
      string_member(request, "authorization_id") == nullptr ||
      string_member(request, "attempt_id") == nullptr ||
      require_object(request, "runtime_binding") == nullptr ||
      require_object(request, "release_binding") == nullptr ||
      require_object(request, "evidence_root_binding") == nullptr ||
      member(request, "predecessor_resolutions") == nullptr ||
      member(request, "predecessor_resolutions")->as_array() == nullptr ||
      bool_member(request, "synthetic_test_only") == nullptr ||
      *bool_member(request, "synthetic_test_only") != synthetic_backend ||
      bool_member(request, "phase18_authority") == nullptr ||
      *bool_member(request, "phase18_authority")) {
    return failure<const JsonObject*>("$", "S17-WORKER-REQUEST",
                                      "fixed action request contract drifted");
  }
  const auto* runtime = require_object(request, "runtime_binding");
  const auto runtime_size = uint_member(*runtime, "size_bytes");
  if (string_member(*runtime, "role") == nullptr ||
      *string_member(*runtime, "role") != kFixedActionWorkerRole ||
      string_member(*runtime, "profile") == nullptr ||
      *string_member(*runtime, "profile") != kFixedActionRuntimeProfile ||
      string_member(*runtime, "sha256") == nullptr || !runtime_size) {
    return failure<const JsonObject*>("$/runtime_binding", "S17-WORKER-RUNTIME",
                                      "runtime role/profile binding drifted");
  }
  const int self_fd = ::open("/proc/self/exe", O_RDONLY | O_CLOEXEC);
  struct stat metadata{};
  const auto actual =
      self_fd >= 0 ? read_regular_fd(self_fd, kMaximumWorkerBytes)
                   : failure<std::string>("$/runtime_binding", "S17-WORKER-SELF-OPEN",
                                          "executed worker could not be opened");
  if (self_fd >= 0) {
    static_cast<void>(::fstat(self_fd, &metadata));
    static_cast<void>(::close(self_fd));
  }
  const auto actual_sha256 = actual ? sha256(actual.value()) : std::string{};
  if (!actual || !S_ISREG(metadata.st_mode) ||
      actual_sha256 != *string_member(*runtime, "sha256") ||
      static_cast<std::uint64_t>(metadata.st_size) != *runtime_size) {
    return failure<const JsonObject*>(
        "$/runtime_binding", "S17-WORKER-SELF",
        "executed worker bytes differ from admission: actual=" + actual_sha256 +
            ", expected=" + *string_member(*runtime, "sha256"));
  }
  return protocol::Result<const JsonObject*>::success(
      require_object(request, "action_inputs"));
}

[[nodiscard]] auto validate_context(const JsonObject& context,
                                    const JsonObject& request,
                                    std::string_view request_bytes, FixedAction action)
    -> bool {
  constexpr std::array context_fields{"schema_version"sv,
                                      "authorization_id"sv,
                                      "authorization_sha256"sv,
                                      "request_id"sv,
                                      "request_sha256"sv,
                                      "session_id"sv,
                                      "attempt_id"sv,
                                      "action_id"sv,
                                      "fixed_action_definition_sha256"sv,
                                      "runtime_sha256"sv,
                                      "release_sha256"sv,
                                      "predecessor_sha256s"sv,
                                      "issued_at_epoch_seconds"sv,
                                      "expires_at_epoch_seconds"sv,
                                      "per_run_deadline_seconds"sv,
                                      "synthetic_test_only"sv,
                                      "phase18_authority"sv};
  const bool diagnostic = action == FixedAction::q16a_duration_discovery;
  const bool formal_successor = string_member(request, "schema_version") != nullptr &&
                                *string_member(request, "schema_version") ==
                                    "cpu-prefetch-stage17-fixed-action-request/6";
  const auto* formal_inputs = require_object(request, "action_inputs");
  const auto* formal_plan =
      formal_inputs == nullptr ? nullptr : require_object(*formal_inputs, "plan");
  const bool source_successor =
      formal_successor && action == FixedAction::q16c && formal_plan != nullptr &&
      string_member(*formal_plan, "schema_version") != nullptr &&
      (*string_member(*formal_plan, "schema_version") ==
           "cpu-prefetch-stage17-formal-scheduled-plan/3" ||
       *string_member(*formal_plan, "schema_version") ==
           "cpu-prefetch-stage17-formal-scheduled-plan/4");
  if (formal_successor) {
    const auto* runtime = require_object(request, "runtime_binding");
    const auto* release = require_object(request, "release_binding");
    const auto* synthetic = bool_member(context, "synthetic_test_only");
    const auto* requested_synthetic = bool_member(request, "synthetic_test_only");
    const auto* runtime_hash =
        runtime == nullptr ? nullptr : string_member(*runtime, "sha256");
    const auto* release_hash =
        release == nullptr ? nullptr : string_member(*release, "worker_sha256");
    const auto* context_runtime = string_member(context, "runtime_sha256");
    const auto* context_release = string_member(context, "release_sha256");
    if (synthetic == nullptr || requested_synthetic == nullptr ||
        *synthetic != *requested_synthetic || runtime_hash == nullptr ||
        release_hash == nullptr || context_runtime == nullptr ||
        context_release == nullptr || *context_runtime != *runtime_hash ||
        *context_release != *release_hash)
      return false;
  }
  auto base_context = context;
  if (source_successor) {
    if (require_object(context, "schedule_source_context") == nullptr)
      return false;
    base_context.erase("schedule_source_context");
  }
  if (diagnostic || formal_successor) {
    base_context.erase("session_deadline_seconds");
  }
  bool deadline_matches = uint_member(context, "per_run_deadline_seconds") == 180U;
  if (formal_successor) {
    deadline_matches = false;
    const auto* inputs = require_object(request, "action_inputs");
    const auto* plan = inputs == nullptr ? nullptr : require_object(*inputs, "plan");
    const auto* source =
        plan == nullptr ? nullptr : string_member(*plan, "source_revision");
    if (plan != nullptr && source != nullptr) {
      const auto family = validate_formal_family(action, *plan, *source);
      if (family) {
        if (family.value().storage) {
          const auto* channel = require_object(context, "archive_channel");
          constexpr std::array fields{"descriptor"sv, "controller_pid"sv,
                                      "program_scope_sha256"sv};
          if (channel == nullptr || !exact_fields(*channel, fields))
            return false;
          const auto descriptor = uint_member(*channel, "descriptor");
          const auto controller = uint_member(*channel, "controller_pid");
          const auto* scope = string_member(*channel, "program_scope_sha256");
          if (!descriptor || *descriptor <= 2U ||
              *descriptor >
                  static_cast<std::uint64_t>(std::numeric_limits<int>::max()) ||
              !controller || *controller != static_cast<std::uint64_t>(::getppid()) ||
              scope == nullptr ||
              *scope != family.value().storage->program_scope_sha256)
            return false;
          base_context.erase("archive_channel");
        }
        std::uint64_t maximum_ns = 0U;
        for (const auto& capture : family.value().captures)
          maximum_ns = std::max(maximum_ns, capture.watchdog_ns);
        const auto seconds = [](std::uint64_t ns) {
          return ns / 1'000'000'000U + (ns % 1'000'000'000U != 0U ? 1U : 0U);
        };
        deadline_matches =
            uint_member(context, "per_run_deadline_seconds") == seconds(maximum_ns) &&
            uint_member(context, "session_deadline_seconds") ==
                seconds(family.value().watchdog_ns);
      }
    }
  }
  if (diagnostic) {
    deadline_matches = false;
    const auto* inputs = require_object(request, "action_inputs");
    const auto* plan = inputs == nullptr ? nullptr : require_object(*inputs, "plan");
    const auto* budget = plan == nullptr ? nullptr : require_object(*plan, "budget");
    const auto* captures_value = plan == nullptr ? nullptr : member(*plan, "captures");
    const auto* captures =
        captures_value == nullptr ? nullptr : captures_value->as_array();
    const auto session_ns =
        budget == nullptr ? std::nullopt : uint_member(*budget, "watchdog_ns");
    std::uint64_t maximum_ns = 0U;
    bool valid = session_ns.has_value() && *session_ns > 0U && captures != nullptr &&
                 captures->size() == 36U && plan != nullptr &&
                 native_discovery_design(*plan).has_value();
    if (valid) {
      for (const auto& capture : *captures) {
        const auto* object = capture.as_object();
        const auto* run_budget =
            object == nullptr ? nullptr : require_object(*object, "budget");
        const auto ns = run_budget == nullptr ? std::nullopt
                                              : uint_member(*run_budget, "watchdog_ns");
        if (!ns.has_value() || *ns == 0U) {
          valid = false;
          break;
        }
        maximum_ns = std::max(maximum_ns, *ns);
      }
    }
    const auto seconds = [](std::uint64_t ns) noexcept {
      return ns / 1'000'000'000U + (ns % 1'000'000'000U != 0U ? 1U : 0U);
    };
    if (valid && session_ns.has_value()) {
      deadline_matches =
          uint_member(context, "per_run_deadline_seconds") == seconds(maximum_ns) &&
          uint_member(context, "session_deadline_seconds") == seconds(*session_ns);
    }
  }
  return exact_fields(base_context, context_fields) &&
         string_member(context, "schema_version") != nullptr &&
         *string_member(context, "schema_version") ==
             (source_successor   ? "cpu-prefetch-stage17-fixed-action-context/7"
              : formal_successor ? "cpu-prefetch-stage17-fixed-action-context/6"
              : diagnostic       ? "cpu-prefetch-stage17-fixed-action-context/5"
                                 : kFixedActionContextSchema) &&
         string_member(context, "authorization_id") != nullptr &&
         string_member(context, "authorization_sha256") != nullptr &&
         string_member(context, "request_id") != nullptr &&
         string_member(context, "request_sha256") != nullptr &&
         string_member(context, "session_id") != nullptr &&
         string_member(context, "attempt_id") != nullptr &&
         string_member(context, "action_id") != nullptr &&
         string_member(context, "fixed_action_definition_sha256") != nullptr &&
         string_member(context, "runtime_sha256") != nullptr &&
         string_member(context, "release_sha256") != nullptr &&
         member(context, "predecessor_sha256s") != nullptr &&
         member(context, "predecessor_sha256s")->as_array() != nullptr &&
         uint_member(context, "issued_at_epoch_seconds").has_value() &&
         uint_member(context, "expires_at_epoch_seconds").has_value() &&
         deadline_matches && bool_member(context, "synthetic_test_only") != nullptr &&
         bool_member(context, "phase18_authority") != nullptr &&
         !*bool_member(context, "phase18_authority") &&
         *string_member(context, "authorization_id") ==
             *string_member(request, "authorization_id") &&
         *string_member(context, "request_id") ==
             *string_member(request, "request_id") &&
         *string_member(context, "session_id") ==
             *string_member(request, "session_id") &&
         *string_member(context, "request_sha256") == sha256(request_bytes) &&
         *string_member(context, "attempt_id") ==
             *string_member(request, "attempt_id") &&
         *string_member(context, "action_id") == to_string(action);
}

[[nodiscard]] auto emit_action_result(
    int output_fd, std::string_view result_name, const JsonObject& request,
    std::string_view request_bytes, const JsonObject& context, FixedAction action,
    const ActionOutcome& outcome, bool synthetic_test_only, std::string_view started_at,
    std::chrono::steady_clock::time_point started) -> std::string {
  JsonArray artifact_bindings;
  for (const auto& artifact : outcome.artifacts) {
    artifact_bindings.emplace_back(JsonObject{
        {"role", string_value(artifact.role)},
        {"schema_identity", string_value(artifact.schema_identity)},
        {"media_type", string_value(artifact.media_type)},
        {"file_name", string_value(artifact.file_name)},
        {"size_bytes", uint_value(artifact.size_bytes)},
        {"sha256", string_value(artifact.sha256)},
    });
  }
  const auto* runtime = require_object(request, "runtime_binding");
  const auto* release = require_object(request, "release_binding");
  const auto duration = std::chrono::duration_cast<std::chrono::nanoseconds>(
                            std::chrono::steady_clock::now() - started)
                            .count();
  JsonObject result{
      {"schema_version",
       string_value(*string_member(request, "schema_version") ==
                            "cpu-prefetch-stage17-fixed-action-request/6"
                        ? "cpu-prefetch-stage17-phase-action-result/6"
                    : action == FixedAction::q16a_duration_discovery
                        ? "cpu-prefetch-stage17-phase-action-result/5"
                        : kFixedActionResultSchema)},
      {"result_id", string_value(*string_member(request, "attempt_id") + ":result")},
      {"request_id", string_value(*string_member(request, "request_id"))},
      {"request_sha256", string_value(sha256(request_bytes))},
      {"action_id", string_value(to_string(action))},
      {"stand_id", string_value(*string_member(request, "stand_id"))},
      {"authorization_id", string_value(*string_member(request, "authorization_id"))},
      {"authorization_sha256",
       string_value(*string_member(context, "authorization_sha256"))},
      {"attempt_id", string_value(*string_member(request, "attempt_id"))},
      {"runtime_binding", JsonValue(*runtime)},
      {"release_binding", JsonValue(*release)},
      {"predecessor_resolutions",
       JsonValue(*member(request, "predecessor_resolutions")->as_array())},
      {"artifacts", JsonValue(std::move(artifact_bindings))},
      {"started_at_utc", string_value(started_at)},
      {"completed_at_utc", string_value(utc_now())},
      {"duration_ns", uint_value(static_cast<std::uint64_t>(duration))},
      {"terminal_state", string_value(outcome.terminal_state)},
      {"restoration_verified", JsonValue(outcome.restoration_verified)},
      {"quarantined", JsonValue(outcome.quarantined)},
      {"synthetic_test_only", JsonValue(synthetic_test_only)},
      {"phase18_authority", JsonValue(false)},
  };
  const auto encoded = canonical(std::move(result));
  if (!encoded) {
    throw std::runtime_error("fixed action result serialization failed");
  }
  write_exclusive(output_fd, result_name, bytes(encoded.value()));
  return sha256(encoded.value());
}

[[nodiscard]] auto receive_packet(int descriptor) -> std::string {
  std::array<unsigned char, 4U> length_bytes{};
  std::size_t length_offset = 0U;
  while (length_offset != length_bytes.size()) {
    const auto count = ::read(descriptor, length_bytes.data() + length_offset,
                              length_bytes.size() - length_offset);
    if (count < 0 && errno == EINTR) {
      continue;
    }
    if (count <= 0) {
      throw std::runtime_error("Q15 session control frame is absent");
    }
    length_offset += static_cast<std::size_t>(count);
  }
  const auto length = (static_cast<std::size_t>(length_bytes[0]) << 24U) |
                      (static_cast<std::size_t>(length_bytes[1]) << 16U) |
                      (static_cast<std::size_t>(length_bytes[2]) << 8U) |
                      static_cast<std::size_t>(length_bytes[3]);
  if (length == 0U || length > kMaximumRequestBytes) {
    throw std::runtime_error("Q15 session control packet is absent or oversized");
  }
  std::string buffer(length, '\0');
  std::size_t offset = 0U;
  while (offset != length) {
    const auto count = ::read(descriptor, buffer.data() + offset, length - offset);
    if (count < 0 && errno == EINTR) {
      continue;
    }
    if (count <= 0) {
      throw std::runtime_error("Q15 session control frame was truncated");
    }
    offset += static_cast<std::size_t>(count);
  }
  return buffer;
}

} // namespace

auto validate_q15_r_probe_evidence(const platform::Q15ProbePassObservation& regular,
                                   const platform::Q15ProbePassObservation& pointer,
                                   std::uint32_t expected_cpu,
                                   std::uint32_t expected_node,
                                   std::size_t expected_pages, std::size_t line_count)
    -> protocol::Result<bool> {
  const auto passes = [&](const auto& observation) {
    return observation.counted.minor_faults == 0U &&
           observation.counted.major_faults == 0U &&
           observation.cpu_passes(expected_cpu) &&
           observation.residency_passes(expected_node, expected_pages) &&
           observation.integrity.content_unchanged() &&
           (observation.kind == platform::Q15ProbeKind::regular_stream ||
            observation.integrity.passes_pointer_cycle(line_count));
  };
  if (passes(regular) && passes(pointer)) {
    return protocol::Result<bool>::success(true);
  }
  std::ostringstream details;
  details << "H0 probe evidence rejected; expected_cpu=" << expected_cpu
          << " expected_node=" << expected_node << " expected_pages=" << expected_pages;
  const auto describe = [&](std::string_view name, const auto& observation) {
    details << "; " << name << " minor_faults=" << observation.counted.minor_faults
            << " major_faults=" << observation.counted.major_faults
            << " singleton_affinity=" << observation.singleton_affinity
            << " entry_cpu=" << observation.entry_cpu
            << " exit_cpu=" << observation.exit_cpu << " residency_passed="
            << observation.residency_passes(expected_node, expected_pages)
            << " content_unchanged=" << observation.integrity.content_unchanged()
            << " pointer_cycle_passed="
            << observation.integrity.passes_pointer_cycle(line_count);
  };
  describe("regular_stream", regular);
  describe("pointer_dependent", pointer);
  return failure<bool>("$/action_inputs/probe_platform_binding",
                       "S17-Q15R-PROBE-EVIDENCE", details.str());
}

auto self_executable_sha256() -> protocol::Result<std::string> {
  const int descriptor = ::open("/proc/self/exe", O_RDONLY | O_CLOEXEC);
  if (descriptor < 0) {
    return failure<std::string>("$/runtime", "S17-RUNTIME-SELF-OPEN",
                                "cannot open mapped executable identity");
  }
  std::vector<std::byte> payload;
  std::array<std::byte, static_cast<std::size_t>(64U) * 1024U> buffer{};
  for (;;) {
    const auto count = ::read(descriptor, buffer.data(), buffer.size());
    if (count < 0 && errno == EINTR) {
      continue;
    }
    if (count < 0) {
      static_cast<void>(::close(descriptor));
      return failure<std::string>("$/runtime", "S17-RUNTIME-SELF-READ",
                                  "mapped executable read failed");
    }
    if (count == 0) {
      break;
    }
    if (payload.size() + static_cast<std::size_t>(count) > kMaximumWorkerBytes) {
      static_cast<void>(::close(descriptor));
      return failure<std::string>("$/runtime", "S17-RUNTIME-SELF-SIZE",
                                  "mapped executable exceeds fixed bound");
    }
    payload.insert(payload.end(), buffer.begin(),
                   buffer.begin() + static_cast<std::ptrdiff_t>(count));
  }
  static_cast<void>(::close(descriptor));
  if (payload.empty()) {
    return failure<std::string>("$/runtime", "S17-RUNTIME-SELF-EMPTY",
                                "mapped executable is empty");
  }
  return protocol::Result<std::string>::success(sha256(payload));
}

auto to_string(FixedAction action) noexcept -> std::string_view {
  switch (action) {
  case FixedAction::q15_r:
    return "Q15-R";
  case FixedAction::q15_w:
    return "Q15-W";
  case FixedAction::q16a:
    return "Q16a";
  case FixedAction::q16b:
    return "Q16b";
  case FixedAction::q16c:
    return "Q16c";
  case FixedAction::blinded_pilot:
    return "STAGE17-BLINDED-PILOT";
  case FixedAction::q16a_duration_discovery:
    return "Q16A-DURATION-DISCOVERY";
  }
  return "UNKNOWN";
}

auto parse_fixed_action(std::string_view value) -> protocol::Result<FixedAction> {
  for (const auto action :
       {FixedAction::q15_r, FixedAction::q15_w, FixedAction::q16a, FixedAction::q16b,
        FixedAction::q16c, FixedAction::blinded_pilot,
        FixedAction::q16a_duration_discovery}) {
    if (to_string(action) == value) {
      return protocol::Result<FixedAction>::success(action);
    }
  }
  return failure<FixedAction>("$/action_id", "S17-WORKER-ACTION",
                              "unknown fixed Stage 17 action");
}

auto LinuxFixedActionOperations::execute(
    FixedAction action, const protocol::json::Value::Object& action_inputs,
    ArtifactSink& sink) -> protocol::Result<ActionOutcome> {
  switch (action) {
  case FixedAction::q15_r:
  case FixedAction::q15_w:
    return failure<ActionOutcome>(
        "$/action_id", "S17-Q15-PHASE-SESSION-REQUIRED",
        "Q15-R/Q15-W are accepted only through the phase-spanning same-buffer "
        "session entrypoint");
  case FixedAction::q16a:
    return q16a_plan(action_inputs, sink);
  case FixedAction::q16a_duration_discovery:
    return discovery_action(action_inputs, sink);
  case FixedAction::q16b:
  case FixedAction::q16c:
    return q16_or_pilot(action, action_inputs, sink);
  case FixedAction::blinded_pilot:
    return failure<ActionOutcome>(
        "$/action_id", "S17-PILOT-SESSION-REQUIRED",
        "the blinded pilot is accepted only through its durable-session entrypoint");
  }
  return failure<ActionOutcome>("$/action_id", "S17-WORKER-DISPATCH",
                                "fixed action dispatcher is incomplete");
}

auto FixedActionOperations::execute_formal_family(FixedAction,
                                                  const protocol::json::Value::Object&,
                                                  ArtifactSink&)
    -> protocol::Result<ActionOutcome> {
  return failure<ActionOutcome>(
      "$/action_id", "S17-FORMAL-FAMILY-UNIMPLEMENTED",
      "this backend has no versioned formal family implementation");
}

auto FixedActionOperations::execute_formal_family_with_sources(
    FixedAction, const JsonObject&, ArtifactSink&, const FormalScheduleSourceContext&)
    -> protocol::Result<ActionOutcome> {
  return failure<ActionOutcome>(
      "$/formal/source_context", "S17-FORMAL-SOURCES-UNIMPLEMENTED",
      "this backend has no sealed-source family implementation");
}

auto LinuxFixedActionOperations::execute_formal_family_with_sources(
    FixedAction action, const JsonObject& inputs, ArtifactSink& sink,
    const FormalScheduleSourceContext& sources) -> protocol::Result<ActionOutcome> {
  if (action != FixedAction::q16c)
    return failure<ActionOutcome>("$/formal/source_context",
                                  "S17-FORMAL-SOURCES-ACTION",
                                  "sealed schedules are Q16c-only");
  return formal_family_action<ParsedNativeFormalScheduledCapture,
                              calibration::NativeFormalScheduledCaptureResult,
                              calibration::NativeFormalScheduledPublicationView>(
      action, inputs, sink, 8U,
      [&sources](const auto& capture, const auto& resources, const auto& monitoring,
                 auto prestate) {
        return parse_native_formal_scheduled_capture_from_sources(
            capture, resources, monitoring, prestate, sources);
      },
      [](const auto& parsed, void* context, auto callback) {
        return calibration::run_native_formal_scheduled_capture(parsed.plan(),
                                                                {context, callback});
      },
      formal_scheduled_capture_result_json, publish_formal_scheduled_capture,
      [](const auto& parsed) { return parsed.plan().controls; });
}

auto LinuxFixedActionOperations::execute_formal_family(FixedAction action,
                                                       const JsonObject& inputs,
                                                       ArtifactSink& sink)
    -> protocol::Result<ActionOutcome> {
  switch (action) {
  case FixedAction::q16a:
    return formal_family_action<calibration::NativeFormalRingCapturePlan,
                                calibration::NativeFormalRingCaptureResult,
                                calibration::NativeFormalRingPublicationView>(
        action, inputs, sink, 9U, parse_native_formal_ring_capture,
        [](const auto& plan, void* context, auto callback) {
          return calibration::run_native_formal_ring_capture(plan, {context, callback});
        },
        formal_ring_capture_result_json,
        [](ArtifactSink& output, std::size_t ordinal, const JsonObject& capture,
           const auto& view) {
          return publish_formal_ring_capture(
              output, ordinal, *uint_member(capture, "minimum_observations_per_series"),
              view);
        },
        [](const auto& plan) -> const auto& { return plan.controls; });
  case FixedAction::q16b:
    return formal_family_action<calibration::NativeFormalServiceCapturePlan,
                                calibration::NativeFormalServiceCaptureResult,
                                calibration::NativeFormalServicePublicationView>(
        action, inputs, sink, 6U, parse_native_formal_service_capture,
        [](const auto& plan, void* context, auto callback) {
          return calibration::run_native_formal_service_capture(plan,
                                                                {context, callback});
        },
        formal_service_capture_result_json,
        [](ArtifactSink& output, std::size_t ordinal, const JsonObject&,
           const auto& view) {
          return publish_formal_service_capture(output, ordinal, view);
        },
        [](const auto& plan) -> const auto& { return plan.controls; });
  case FixedAction::q16c:
    return formal_family_action<ParsedNativeFormalScheduledCapture,
                                calibration::NativeFormalScheduledCaptureResult,
                                calibration::NativeFormalScheduledPublicationView>(
        action, inputs, sink, 8U, parse_native_formal_scheduled_capture,
        [](const auto& parsed, void* context, auto callback) {
          const auto plan = parsed.plan();
          return calibration::run_native_formal_scheduled_capture(plan,
                                                                  {context, callback});
        },
        formal_scheduled_capture_result_json, publish_formal_scheduled_capture,
        [](const auto& parsed) { return parsed.plan().controls; });
  default:
    return failure<ActionOutcome>(
        "$/action_id", "S17-FORMAL-FAMILY-ACTION",
        "versioned formal execution accepts only Q16a/Q16b/Q16c");
  }
}

auto FixedActionOperations::execute_pilot_session(const protocol::json::Value::Object&,
                                                  ArtifactSink&,
                                                  const PilotSessionAuthority&)
    -> protocol::Result<ActionOutcome> {
  return failure<ActionOutcome>("$/action_id", "S17-PILOT-SESSION-UNIMPLEMENTED",
                                "this fixed-action backend has no pilot session");
}

auto LinuxFixedActionOperations::execute_pilot_session(
    const protocol::json::Value::Object& action_inputs, ArtifactSink& sink,
    const PilotSessionAuthority& authority) -> protocol::Result<ActionOutcome> {
  return pilot_session_v4(action_inputs, sink, authority);
}

auto run_fixed_action_worker(int argc, char** argv, FixedActionOperations& operations)
    -> int {
  if (argc != 10 ||
      (std::string_view(argv[1]) != "--execute-fixed-stage17-action-v4" &&
       std::string_view(argv[1]) != "--execute-fixed-stage17-action-v5" &&
       std::string_view(argv[1]) != "--execute-fixed-stage17-action-v6") ||
      std::string_view(argv[3]) != "--request-fd" ||
      std::string_view(argv[5]) != "--context-fd" ||
      std::string_view(argv[7]) != "--output-dir-fd" ||
      std::string_view(argv[9]) != "--fixed-dispatch-end") {
    throw std::runtime_error("fixed dispatcher argv contract rejected");
  }
  const auto action = parse_fixed_action(argv[2]);
  const auto request_fd = parse_fd(argv[4]);
  const auto context_fd = parse_fd(argv[6]);
  const auto output_fd = parse_fd(argv[8]);
  if (!action || !request_fd || !context_fd || !output_fd) {
    throw std::runtime_error("fixed dispatcher action/fd contract rejected");
  }
  const bool formal_successor =
      std::string_view(argv[1]) == "--execute-fixed-stage17-action-v6";
  if (formal_successor && action.value() != FixedAction::q16a &&
      action.value() != FixedAction::q16b && action.value() != FixedAction::q16c)
    throw std::runtime_error("formal successor accepts only Q16a/Q16b/Q16c");
  if ((action.value() == FixedAction::q16a_duration_discovery) !=
      (std::string_view(argv[1]) == "--execute-fixed-stage17-action-v5")) {
    throw std::runtime_error("diagnostic/formal worker entrypoint mismatch");
  }
  validate_output_fd(*output_fd);
  const auto started_at = utc_now();
  const auto started = std::chrono::steady_clock::now();
  const auto request_bytes = read_regular_fd(*request_fd);
  if (!request_bytes) {
    throw std::runtime_error("fixed dispatcher request read failed");
  }
  const auto parsed = protocol::json::parse(request_bytes.value());
  if (!parsed || parsed.value().as_object() == nullptr) {
    throw std::runtime_error("fixed dispatcher request JSON rejected");
  }
  const auto& request = *parsed.value().as_object();
  const auto inputs = validate_request(
      request, action.value(), operations.synthetic_test_only(), formal_successor);
  if (!inputs || inputs.value() == nullptr) {
    throw std::runtime_error("fixed dispatcher request semantics rejected");
  }
  const auto context_bytes = read_regular_fd(*context_fd);
  if (!context_bytes) {
    throw std::runtime_error("fixed dispatcher context read failed");
  }
  const auto parsed_context = protocol::json::parse(context_bytes.value());
  const auto* context = parsed_context && parsed_context.value().as_object() != nullptr
                            ? parsed_context.value().as_object()
                            : nullptr;
  if (context == nullptr ||
      !validate_context(*context, request, request_bytes.value(), action.value())) {
    throw std::runtime_error("fixed dispatcher authority context rejected");
  }
  if (action.value() == FixedAction::q16a_duration_discovery || formal_successor) {
    const auto issued = uint_member(*context, "issued_at_epoch_seconds");
    const auto expires = uint_member(*context, "expires_at_epoch_seconds");
    const auto now = epoch_seconds_now();
    if (!issued.has_value() || !expires.has_value() || now < *issued ||
        now >= *expires) {
      throw std::runtime_error("fixed dispatcher authority context is not current");
    }
  }
  DirectoryArtifactSink sink(*output_fd);
  std::optional<int> archive_descriptor;
  if (formal_successor && member(*context, "archive_channel") != nullptr) {
    const auto* channel = require_object(*context, "archive_channel");
    const auto* plan = require_object(*inputs.value(), "plan");
    const auto* storage = plan == nullptr ? nullptr : require_object(*plan, "storage");
    if (channel == nullptr || storage == nullptr)
      throw std::runtime_error("archive channel has no prospective storage plan");
    const auto descriptor = uint_member(*channel, "descriptor");
    const auto controller = uint_member(*channel, "controller_pid");
    const auto duration = uint_member(*storage, "per_capture_archive_ns");
    const auto receipt_limit = uint_member(*storage, "checkpoint_bytes");
    const auto* scope = string_member(*channel, "program_scope_sha256");
    if (!descriptor || !controller || !duration || !receipt_limit || scope == nullptr ||
        *descriptor > static_cast<std::uint64_t>(std::numeric_limits<int>::max()) ||
        *controller > static_cast<std::uint64_t>(std::numeric_limits<int>::max()) ||
        static_cast<int>(*descriptor) == *request_fd ||
        static_cast<int>(*descriptor) == *context_fd ||
        static_cast<int>(*descriptor) == *output_fd)
      throw std::runtime_error(
          "archive channel descriptor/limits are invalid or aliased");
    archive_descriptor = static_cast<int>(*descriptor);
    sink.configure_archive({static_cast<int>(*descriptor),
                            static_cast<int>(*controller),
                            sha256(request_bytes.value()), *scope},
                           *duration, *receipt_limit);
  }
  std::optional<PreparedFormalScheduleSources> schedule_sources;
  if (const auto* source_context =
          require_object(*context, "schedule_source_context")) {
    const auto* plan = require_object(*inputs.value(), "plan");
    if (!formal_successor || action.value() != FixedAction::q16c || plan == nullptr)
      throw std::runtime_error("sealed source context is outside Q16c");
    std::vector<int> reserved{*request_fd, *context_fd, *output_fd};
    if (archive_descriptor.has_value())
      reserved.push_back(*archive_descriptor);
    auto prepared_sources =
        parse_formal_schedule_source_context(*plan, *source_context, reserved);
    if (!prepared_sources)
      throw std::runtime_error("sealed source context rejected: " +
                               prepared_sources.errors().front().message);
    schedule_sources.emplace(std::move(prepared_sources.value()));
  }
  const auto outcome =
      schedule_sources
          ? operations.execute_formal_family_with_sources(
                action.value(), *inputs.value(), sink, schedule_sources->context())
      : formal_successor
          ? operations.execute_formal_family(action.value(), *inputs.value(), sink)
          : operations.execute(action.value(), *inputs.value(), sink);
  if (!outcome) {
    throw std::runtime_error(
        "fixed action operation failed closed: " + outcome.errors().front().rule_id +
        ": " + outcome.errors().front().message);
  }
  static_cast<void>(emit_action_result(
      *output_fd,
      formal_successor ? "stage17-action-result-v6.json"
      : action.value() == FixedAction::q16a_duration_discovery
          ? "stage17-action-result-v5.json"
          : kResultFileName,
      request, request_bytes.value(), *context, action.value(), outcome.value(),
      operations.synthetic_test_only(), started_at, started));
  return 0;
}

auto run_pilot_session_worker(int argc, char** argv, FixedActionOperations& operations)
    -> int {
  if (argc != 9 || std::string_view(argv[1]) != "--execute-stage17-pilot-session-v1" ||
      std::string_view(argv[2]) != "--request-fd" ||
      std::string_view(argv[4]) != "--context-fd" ||
      std::string_view(argv[6]) != "--output-dir-fd" ||
      std::string_view(argv[8]) != "--fixed-dispatch-end") {
    throw std::runtime_error("pilot durable-session argv contract rejected");
  }
  const auto request_fd = parse_fd(argv[3]);
  const auto context_fd = parse_fd(argv[5]);
  const auto output_fd = parse_fd(argv[7]);
  if (!request_fd || !context_fd || !output_fd) {
    throw std::runtime_error("pilot durable-session fd contract rejected");
  }
  validate_output_fd(*output_fd);
  const auto request_bytes = read_regular_fd(*request_fd);
  const auto context_bytes = read_regular_fd(*context_fd);
  if (!request_bytes || !context_bytes) {
    throw std::runtime_error("pilot sealed input read failed");
  }
  const auto parsed_request = protocol::json::parse(request_bytes.value());
  const auto parsed_context = protocol::json::parse(context_bytes.value());
  const auto* request = parsed_request && parsed_request.value().as_object() != nullptr
                            ? parsed_request.value().as_object()
                            : nullptr;
  const auto* context = parsed_context && parsed_context.value().as_object() != nullptr
                            ? parsed_context.value().as_object()
                            : nullptr;
  if (request == nullptr || context == nullptr ||
      !validate_context(*context, *request, request_bytes.value(),
                        FixedAction::blinded_pilot)) {
    throw std::runtime_error("pilot authority context rejected");
  }
  const auto action_inputs = validate_request(*request, FixedAction::blinded_pilot,
                                              operations.synthetic_test_only());
  const auto issued = uint_member(*context, "issued_at_epoch_seconds");
  const auto expires = uint_member(*context, "expires_at_epoch_seconds");
  const auto deadline = uint_member(*context, "per_run_deadline_seconds");
  if (!action_inputs || !issued || !expires || !deadline || *issued >= *expires ||
      *deadline != 180U) {
    throw std::runtime_error("pilot request/session authority rejected");
  }
  const auto actual_now = epoch_seconds_now();
  if (actual_now < *issued || actual_now >= *expires) {
    throw std::runtime_error("pilot authority is future or expired before session");
  }
  const PilotSessionAuthority authority{
      *string_member(*request, "session_id"),
      *string_member(*context, "authorization_id"),
      *string_member(*context, "authorization_sha256"),
      sha256(request_bytes.value()),
      *string_member(*request, "stand_id"),
      *issued,
      *expires,
      *deadline,
      operations.synthetic_test_only(),
  };
  DirectoryArtifactSink sink(*output_fd);
  const auto started_at = utc_now();
  const auto started = std::chrono::steady_clock::now();
  const auto outcome =
      operations.execute_pilot_session(*action_inputs.value(), sink, authority);
  if (!outcome) {
    throw std::runtime_error(
        "pilot session failed closed: " + outcome.errors().front().rule_id + ": " +
        outcome.errors().front().message);
  }
  static_cast<void>(
      emit_action_result(*output_fd, kResultFileName, *request, request_bytes.value(),
                         *context, FixedAction::blinded_pilot, outcome.value(),
                         operations.synthetic_test_only(), started_at, started));
  return 0;
}

auto run_q15_phase_session_worker(int argc, char** argv) -> int {
  if (argc != 11 || std::string_view(argv[1]) != "--execute-stage17-q15-session-v1" ||
      std::string_view(argv[2]) != "--q15-r-request-fd" ||
      std::string_view(argv[4]) != "--q15-r-context-fd" ||
      std::string_view(argv[6]) != "--q15-w-control-fd" ||
      std::string_view(argv[8]) != "--output-dir-fd" ||
      std::string_view(argv[10]) != "--fixed-dispatch-end") {
    throw std::runtime_error("Q15 phase-session argv contract rejected");
  }
  const auto q15_r_request_fd = parse_fd(argv[3]);
  const auto q15_r_context_fd = parse_fd(argv[5]);
  const auto control_fd = parse_fd(argv[7]);
  const auto output_fd = parse_fd(argv[9]);
  if (!q15_r_request_fd || !q15_r_context_fd || !control_fd || !output_fd) {
    throw std::runtime_error("Q15 phase-session fd contract rejected");
  }
  validate_output_fd(*output_fd);
  const auto q15_r_started_at = utc_now();
  const auto q15_r_started = std::chrono::steady_clock::now();
  const auto q15_r_request_bytes = read_regular_fd(*q15_r_request_fd);
  const auto q15_r_context_bytes = read_regular_fd(*q15_r_context_fd);
  if (!q15_r_request_bytes || !q15_r_context_bytes) {
    throw std::runtime_error("Q15-R sealed input read failed");
  }
  const auto parsed_request = protocol::json::parse(q15_r_request_bytes.value());
  const auto parsed_context = protocol::json::parse(q15_r_context_bytes.value());
  const auto* q15_r_request =
      parsed_request && parsed_request.value().as_object() != nullptr
          ? parsed_request.value().as_object()
          : nullptr;
  const auto* q15_r_context =
      parsed_context && parsed_context.value().as_object() != nullptr
          ? parsed_context.value().as_object()
          : nullptr;
  if (q15_r_request == nullptr || q15_r_context == nullptr ||
      !validate_context(*q15_r_context, *q15_r_request, q15_r_request_bytes.value(),
                        FixedAction::q15_r)) {
    throw std::runtime_error("Q15-R authority context rejected");
  }
  const auto q15_r_inputs = validate_request(*q15_r_request, FixedAction::q15_r, false);
  if (!q15_r_inputs) {
    throw std::runtime_error("Q15-R request semantics rejected");
  }
  auto q15_r_bound_inputs = *q15_r_inputs.value();
  q15_r_bound_inputs.insert_or_assign(
      "authorization_sha256",
      string_value(*string_member(*q15_r_context, "authorization_sha256")));
  auto session = load_q15_phase_session(q15_r_bound_inputs);
  if (!session) {
    throw std::runtime_error("Q15-R same-buffer session preparation failed: " +
                             session.errors().front().rule_id);
  }
  DirectoryArtifactSink sink(*output_fd);
  const auto q15_r_outcome = publish_q15_r(q15_r_bound_inputs, *session.value(), sink);
  if (!q15_r_outcome) {
    throw std::runtime_error(
        "Q15-R evidence publication failed: " + q15_r_outcome.errors().front().rule_id +
        ": " + q15_r_outcome.errors().front().message);
  }
  const auto q15_r_result_sha = emit_action_result(
      *output_fd, "stage17-q15-r-result-v4.json", *q15_r_request,
      q15_r_request_bytes.value(), *q15_r_context, FixedAction::q15_r,
      q15_r_outcome.value(), false, q15_r_started_at, q15_r_started);
  const auto waiting = canonical(JsonObject{
      {"schema_version", string_value("cpu-prefetch-stage17-q15-session-waiting/1")},
      {"session_id", string_value(session.value()->session_id)},
      {"q15_r_request_sha256", string_value(sha256(q15_r_request_bytes.value()))},
      {"q15_r_result_sha256", string_value(q15_r_result_sha)},
      {"state", string_value("H0_SEALED_WAITING_FOR_Q15_W")},
      {"same_buffer_retained", JsonValue(true)},
      {"phase18_authority", JsonValue(false)},
  });
  if (!waiting) {
    throw std::runtime_error("Q15 waiting record serialization failed");
  }
  write_exclusive(*output_fd, "stage17-q15-session-waiting-v1.json",
                  bytes(waiting.value()));

  const auto q15_w_request_bytes = receive_packet(*control_fd);
  const auto q15_w_context_bytes = receive_packet(*control_fd);
  const auto q15_w_started_at = utc_now();
  const auto q15_w_started = std::chrono::steady_clock::now();
  const auto parsed_q15_w_request = protocol::json::parse(q15_w_request_bytes);
  const auto parsed_q15_w_context = protocol::json::parse(q15_w_context_bytes);
  const auto* q15_w_request =
      parsed_q15_w_request && parsed_q15_w_request.value().as_object() != nullptr
          ? parsed_q15_w_request.value().as_object()
          : nullptr;
  const auto* q15_w_context =
      parsed_q15_w_context && parsed_q15_w_context.value().as_object() != nullptr
          ? parsed_q15_w_context.value().as_object()
          : nullptr;
  if (q15_w_request == nullptr || q15_w_context == nullptr ||
      !validate_context(*q15_w_context, *q15_w_request, q15_w_request_bytes,
                        FixedAction::q15_w)) {
    throw std::runtime_error("Q15-W authority context rejected");
  }
  const auto q15_w_inputs = validate_request(*q15_w_request, FixedAction::q15_w, false);
  if (!q15_w_inputs ||
      string_member(*q15_w_inputs.value(), "q15_r_result_sha256") == nullptr ||
      *string_member(*q15_w_inputs.value(), "q15_r_result_sha256") !=
          q15_r_result_sha) {
    throw std::runtime_error("Q15-W sealed Q15-R lineage rejected");
  }
  auto q15_w_bound_inputs = *q15_w_inputs.value();
  q15_w_bound_inputs.insert_or_assign(
      "authorization_sha256",
      string_value(*string_member(*q15_w_context, "authorization_sha256")));
  const auto q15_w_outcome = q15_w(q15_w_bound_inputs, *session.value(), sink);
  if (!q15_w_outcome) {
    throw std::runtime_error(
        "Q15-W transaction failed closed: " + q15_w_outcome.errors().front().rule_id +
        ": " + q15_w_outcome.errors().front().message);
  }
  static_cast<void>(emit_action_result(
      *output_fd, "stage17-q15-w-result-v4.json", *q15_w_request, q15_w_request_bytes,
      *q15_w_context, FixedAction::q15_w, q15_w_outcome.value(), false,
      q15_w_started_at, q15_w_started));
  return 0;
}

auto run_test_q15_phase_session_worker(int argc, char** argv,
                                       FixedActionOperations& operations) -> int {
  if (!operations.synthetic_test_only() || argc != 11 ||
      std::string_view(argv[1]) != "--execute-stage17-q15-session-v1" ||
      std::string_view(argv[2]) != "--q15-r-request-fd" ||
      std::string_view(argv[4]) != "--q15-r-context-fd" ||
      std::string_view(argv[6]) != "--q15-w-control-fd" ||
      std::string_view(argv[8]) != "--output-dir-fd" ||
      std::string_view(argv[10]) != "--fixed-dispatch-end") {
    throw std::runtime_error("test Q15 phase-session argv contract rejected");
  }
  const auto request_fd = parse_fd(argv[3]);
  const auto context_fd = parse_fd(argv[5]);
  const auto control_fd = parse_fd(argv[7]);
  const auto output_fd = parse_fd(argv[9]);
  if (!request_fd || !context_fd || !control_fd || !output_fd) {
    throw std::runtime_error("test Q15 phase-session fd contract rejected");
  }
  validate_output_fd(*output_fd);
  const auto q15r_request_bytes = read_regular_fd(*request_fd);
  const auto q15r_context_bytes = read_regular_fd(*context_fd);
  if (!q15r_request_bytes || !q15r_context_bytes) {
    throw std::runtime_error("test Q15-R sealed input read failed");
  }
  const auto q15r_parsed = protocol::json::parse(q15r_request_bytes.value());
  const auto q15r_context_parsed = protocol::json::parse(q15r_context_bytes.value());
  const auto* q15r_request = q15r_parsed && q15r_parsed.value().as_object() != nullptr
                                 ? q15r_parsed.value().as_object()
                                 : nullptr;
  const auto* q15r_context =
      q15r_context_parsed && q15r_context_parsed.value().as_object() != nullptr
          ? q15r_context_parsed.value().as_object()
          : nullptr;
  if (q15r_request == nullptr || q15r_context == nullptr ||
      !validate_context(*q15r_context, *q15r_request, q15r_request_bytes.value(),
                        FixedAction::q15_r)) {
    throw std::runtime_error("test Q15-R authority context rejected");
  }
  const auto q15r_inputs = validate_request(*q15r_request, FixedAction::q15_r, true);
  if (!q15r_inputs) {
    throw std::runtime_error("test Q15-R request semantics rejected");
  }
  DirectoryArtifactSink sink(*output_fd);
  const auto q15r_started_at = utc_now();
  const auto q15r_started = std::chrono::steady_clock::now();
  auto q15r_bound_inputs = *q15r_inputs.value();
  q15r_bound_inputs.insert_or_assign(
      "authorization_sha256",
      string_value(*string_member(*q15r_context, "authorization_sha256")));
  const auto q15r_outcome =
      operations.execute(FixedAction::q15_r, q15r_bound_inputs, sink);
  if (!q15r_outcome) {
    throw std::runtime_error("test Q15-R operation failed closed");
  }
  const auto q15r_result_sha =
      emit_action_result(*output_fd, "stage17-q15-r-result-v4.json", *q15r_request,
                         q15r_request_bytes.value(), *q15r_context, FixedAction::q15_r,
                         q15r_outcome.value(), true, q15r_started_at, q15r_started);
  const auto* session_id = string_member(q15r_bound_inputs, "session_id");
  if (session_id == nullptr) {
    throw std::runtime_error("test Q15-R session identity is absent");
  }
  const auto waiting = canonical(JsonObject{
      {"schema_version", string_value("cpu-prefetch-stage17-q15-session-waiting/1")},
      {"session_id", string_value(*session_id)},
      {"q15_r_request_sha256", string_value(sha256(q15r_request_bytes.value()))},
      {"q15_r_result_sha256", string_value(q15r_result_sha)},
      {"state", string_value("H0_SEALED_WAITING_FOR_Q15_W")},
      {"same_buffer_retained", JsonValue(true)},
      {"phase18_authority", JsonValue(false)},
  });
  if (!waiting) {
    throw std::runtime_error("test Q15 waiting serialization failed");
  }
  write_exclusive(*output_fd, "stage17-q15-session-waiting-v1.json",
                  bytes(waiting.value()));
  const auto q15w_request_bytes = receive_packet(*control_fd);
  const auto q15w_context_bytes = receive_packet(*control_fd);
  const auto q15w_parsed = protocol::json::parse(q15w_request_bytes);
  const auto q15w_context_parsed = protocol::json::parse(q15w_context_bytes);
  const auto* q15w_request = q15w_parsed && q15w_parsed.value().as_object() != nullptr
                                 ? q15w_parsed.value().as_object()
                                 : nullptr;
  const auto* q15w_context =
      q15w_context_parsed && q15w_context_parsed.value().as_object() != nullptr
          ? q15w_context_parsed.value().as_object()
          : nullptr;
  if (q15w_request == nullptr || q15w_context == nullptr ||
      !validate_context(*q15w_context, *q15w_request, q15w_request_bytes,
                        FixedAction::q15_w)) {
    throw std::runtime_error("test Q15-W authority context rejected");
  }
  const auto q15w_inputs = validate_request(*q15w_request, FixedAction::q15_w, true);
  if (!q15w_inputs ||
      string_member(*q15w_inputs.value(), "q15_r_result_sha256") == nullptr ||
      *string_member(*q15w_inputs.value(), "q15_r_result_sha256") != q15r_result_sha) {
    throw std::runtime_error("test Q15-W exact Q15-R lineage rejected");
  }
  const auto q15w_started_at = utc_now();
  const auto q15w_started = std::chrono::steady_clock::now();
  auto q15w_bound_inputs = *q15w_inputs.value();
  q15w_bound_inputs.insert_or_assign(
      "authorization_sha256",
      string_value(*string_member(*q15w_context, "authorization_sha256")));
  const auto q15w_outcome =
      operations.execute(FixedAction::q15_w, q15w_bound_inputs, sink);
  if (!q15w_outcome) {
    throw std::runtime_error("test Q15-W operation failed closed");
  }
  static_cast<void>(emit_action_result(*output_fd, "stage17-q15-w-result-v4.json",
                                       *q15w_request, q15w_request_bytes, *q15w_context,
                                       FixedAction::q15_w, q15w_outcome.value(), true,
                                       q15w_started_at, q15w_started));
  return 0;
}

} // namespace cpu_prefetch::runner::stage17
