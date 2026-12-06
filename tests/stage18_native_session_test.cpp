#include "cpu_prefetch/runner/stage18_directory_sink.hpp"
#include "cpu_prefetch/runner/stage18_native_session.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"

#include <atomic>
#include <cerrno>
#include <charconv>
#include <cstdlib>
#include <cstring>
#include <dirent.h>
#include <fcntl.h>
#include <filesystem>
#include <fstream>
#include <functional>
#include <gtest/gtest.h>
#include <iostream>
#include <linux/memfd.h>
#include <map>
#include <mutex>
#include <poll.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <thread>
#include <unistd.h>

namespace {
namespace e = cpu_prefetch::runner::stage18;
namespace c = cpu_prefetch::calibration;
namespace p = cpu_prefetch::platform;
namespace protocol = cpu_prefetch::protocol;
namespace json = protocol::json;
using V = json::Value;
using O = V::Object;
using B = cpu_prefetch::runner::stage17::ArtifactBinding;
using SinkBase = cpu_prefetch::runner::stage17::ArtifactSink;
void need(bool ok, const char* why) {
  if (!ok)
    throw std::runtime_error(why);
}
auto number(std::uint64_t value) -> V {
  return V(
      json::Number{json::Number::Kind::unsigned_integer, std::to_string(value), value});
}
auto text(std::string_view value) -> V { return V(std::string(value)); }
auto object(const V& value) -> const O& {
  need(value.as_object() != nullptr, "SOFTWARE JSON object required");
  return *value.as_object();
}
auto canonical(const V& value) -> std::string {
  auto result = json::canonicalize(value);
  need(result.has_value(), "SOFTWARE encoding failed");
  return result.value();
}
auto digest(std::string_view raw) -> std::string {
  return cpu_prefetch::workload::sha256(std::as_bytes(std::span(raw))).hex();
}
auto fixture() -> const O& {
  static const auto saved = [] {
    const auto* path =
        std::getenv("CPU_PREFETCH_STAGE18_SOFTWARE_NATIVE_BACKEND_REQUEST");
    need(path != nullptr, "SOFTWARE native backend fixture required");
    std::ifstream input(path, std::ios::binary);
    constexpr auto bound = std::size_t{64U} * 1024U * 1024U;
    std::string raw(bound + 1U, '\0');
    input.read(raw.data(), static_cast<std::streamsize>(raw.size()));
    need(!input.bad(), "SOFTWARE fixture read failed");
    raw.resize(static_cast<std::size_t>(input.gcount()));
    need(!raw.empty() && raw.size() <= bound, "SOFTWARE fixture exceeds fixed bound");
    auto parsed = json::parse(raw);
    need(parsed.has_value(), "SOFTWARE fixture parse failed");
    return object(parsed.value());
  }();
  return saved;
}
auto family() -> std::shared_ptr<const e::ExactPilotFamily> {
  static const auto saved = [] {
    auto result = e::ExactPilotFamily::parse(object(fixture().at("request")));
    need(result.has_value(), "SOFTWARE exact family rejected");
    return result.value();
  }();
  return saved;
}
class Fd final {
public:
  explicit Fd(int value = -1) : value_(value) {}
  ~Fd() { reset(); }
  Fd(const Fd&) = delete;
  auto operator=(const Fd&) -> Fd& = delete;
  auto get() const noexcept -> int { return value_; }
  void reset(int value = -1) noexcept {
    if (value_ >= 0)
      static_cast<void>(::close(value_));
    value_ = value;
  }

private:
  int value_;
};
struct Pair final {
  Fd client, parent;
  Pair() {
    int pair[2]{};
    need(::socketpair(AF_UNIX, SOCK_SEQPACKET | SOCK_CLOEXEC, 0, pair) == 0,
         "SOFTWARE socketpair failed");
    client.reset(pair[0]);
    parent.reset(pair[1]);
  }
};
struct Script final {
  std::string mode;
  std::size_t workers{0U}, maps{0U}, unmaps{0U}, creates{0U}, plots{0U}, restores{0U},
      raw_reads{0U}, fail_raw_at{0U};
  std::atomic<std::size_t> released{0U};
  std::uint64_t window_end{0U};
  bool expire{false}, regress{false}, controller_publication{false};
  std::thread::id publication_owner, publication_controller;
};
auto active() -> Script*& {
  static Script* result = nullptr;
  return result;
}
struct Memory final {
  p::LinuxOwnerMemoryOperations native;
  auto base_page_bytes() noexcept { return native.base_page_bytes(); }
  auto map_private(std::size_t bytes) noexcept {
    ++active()->maps;
    if (active()->mode == "map_failure" && active()->maps == 3U)
      return p::LinuxMappingResult{nullptr, ENOMEM};
    return native.map_private(bytes);
  }
  auto bind_pages(std::span<std::byte>, std::uint32_t) noexcept -> p::LinuxCallResult {
    return {0, 0};
  }
  auto disable_huge_pages(std::span<std::byte> bytes) noexcept {
    return native.disable_huge_pages(bytes);
  }
  auto bind_current_thread(std::uint32_t) noexcept -> p::LinuxCallResult {
    return {0, 0};
  }
  auto observe_current_thread(std::uint32_t cpu) noexcept {
    return p::OwnerThreadObservation{{0, 0}, {cpu, 0}, {::gettid(), 0}, {0, 0}, 0, 0,
                                     1,      true};
  }
  auto lock_pages(std::span<std::byte>) noexcept -> p::LinuxCallResult {
    return {0, 0};
  }
  auto protect_read_only(std::span<std::byte> bytes) noexcept {
    return native.protect_read_only(bytes);
  }
  auto unlock_pages(std::span<std::byte>) noexcept -> p::LinuxCallResult {
    return {0, 0};
  }
  auto unmap(std::span<std::byte> bytes) noexcept {
    ++active()->unmaps;
    return native.unmap(bytes);
  }
};
class Recovery final {
public:
  static auto create(const e::ExactPilotFamily& family, const e::PilotSessionWindow&)
      -> protocol::Result<std::shared_ptr<Recovery>> {
    ++active()->creates;
    return protocol::Result<std::shared_ptr<Recovery>>::success(
        std::shared_ptr<Recovery>(new Recovery(family)));
  }
  auto begin_plot(std::size_t ordinal) noexcept -> bool {
    ++active()->plots;
    e::PilotPlotRecoveryRecord record;
    record.ordinal = ordinal;
    record.recovery_verified = record.application_verified =
        active()->mode != "plot_failure";
    recovery_.push_back(record);
    e::PilotPlotHardwareRecord hardware;
    hardware.ordinal = ordinal;
    hardware.requested_state = family_.definition(ordinal * 90U)
                                   .value()
                                   ->metadata_plan()
                                   .controls.hardware_state;
    hardware.entry_succeeded = record.application_verified;
    hardware_.push_back(hardware);
    return record.application_verified;
  }
  auto restore_plot() noexcept -> bool {
    ++active()->restores;
    const bool ok = active()->mode != "restore_failure";
    recovery_.back().restoration_attempted = true;
    recovery_.back().hardware_restored = ok;
    hardware_.back().restoration_attempted = true;
    hardware_.back().restoration_verified = ok;
    return ok;
  }
  auto records() const noexcept -> std::span<const e::PilotPlotRecoveryRecord> {
    return recovery_;
  }
  auto hardware_records() const noexcept
      -> std::span<const e::PilotPlotHardwareRecord> {
    return hardware_;
  }

private:
  explicit Recovery(const e::ExactPilotFamily& family) : family_(family) {
    recovery_.reserve(16U);
    hardware_.reserve(16U);
  }
  const e::ExactPilotFamily& family_;
  std::vector<e::PilotPlotRecoveryRecord> recovery_;
  std::vector<e::PilotPlotHardwareRecord> hardware_;
};
using Backend = e::NativePilotSessionOperations<Memory, Recovery>;
class Sink final : public SinkBase {
public:
  std::shared_ptr<e::PilotDirectorySink> disk;
  std::mutex mutex;
  std::map<std::string, std::string> files;
  std::function<void(const std::string&)> during;
  std::string fail_name;
  auto publish(cpu_prefetch::runner::stage17::ArtifactPayload payload)
      -> protocol::Result<B> override {
    const std::string raw(reinterpret_cast<const char*>(payload.bytes.data()),
                          payload.bytes.size());
    {
      const std::lock_guard guard(mutex);
      need(files.emplace(payload.file_name, raw).second,
           "SOFTWARE sink must never rewrite an original");
    }
    if (during)
      during(payload.file_name);
    if (payload.file_name == fail_name)
      throw std::runtime_error("SOFTWARE sink failed after writing original");
    // The test peer's scripted custody receipt is not a native output. Actual
    // custody lives in the parent's separate Store (verified by D449 tests).
    if (disk && payload.role != "STAGE18_PILOT_RELEASE" &&
        payload.role != "STAGE18_LIVE_RETENTION")
      return disk->publish(std::move(payload));
    return protocol::Result<B>::success({payload.role, payload.schema_identity,
                                         payload.media_type, payload.file_name,
                                         payload.bytes.size(), digest(raw)});
  }
  auto json_file(const std::string& name) -> O {
    const std::lock_guard guard(mutex);
    auto parsed = json::parse(files.at(name));
    need(parsed.has_value(), "SOFTWARE sink JSON invalid");
    return object(parsed.value());
  }
};
auto publish_json(SinkBase& sink, std::string name, std::string role,
                  std::string schema, O document) -> B {
  const auto raw = canonical(V(std::move(document)));
  const auto bytes = std::as_bytes(std::span(raw));
  auto result = sink.publish({std::move(role),
                              std::move(schema),
                              "application/json",
                              std::move(name),
                              {bytes.begin(), bytes.end()}});
  need(result.has_value(), "SOFTWARE artifact publication failed");
  return result.value();
}
auto input() -> e::PilotNativeSessionInput {
  timespec now{};
  need(::clock_gettime(CLOCK_MONOTONIC, &now) == 0, "SOFTWARE monotonic read failed");
  const auto start = static_cast<std::uint64_t>(now.tv_sec) * 1000000000U +
                     static_cast<std::uint64_t>(now.tv_nsec) - 1000000000U;
  const auto& report = family()->report();
  const auto declaration = *report.at("declaration_sha256").as_string();
  const auto exact = *report.at("native_request_sha256").as_string();
  constexpr std::uint64_t mib = std::uint64_t{1024U} * 1024U;
  e::PilotNativeSessionBudgets limits{64U * mib,
                                      2000000U,
                                      64U * mib,
                                      mib,
                                      std::uint64_t{256U} * 1024U * mib,
                                      16384U,
                                      mib,
                                      16U * mib,
                                      68U * mib,
                                      4U * mib,
                                      4096U,
                                      120000000000U,
                                      30000000000U,
                                      206000000000U,
                                      10000000000U,
                                      30000000000U,
                                      120000000000U,
                                      {64U * mib, 4U * mib, 4U * mib, 4U * mib}};
  const auto cap = family()->shape().operational_cap_ns;
  const auto runtime = family()->profile() == e::PilotFamilyProfile::exploratory_demo360
                           ? 150000000000000U
                           : 500000000000000U;
  return {family(),
          object(fixture().at("declaration")),
          {"SOFTWARE-D439", declaration, exact, std::string(64U, 'c'),
           std::string(64U, 'a'), start, start + cap},
          {"SOFTWARE-D439", declaration, exact, start, start + cap, runtime},
          "SOFTWARE-family",
          "REQUESTED-NOT-OBSERVED-BOOT",
          limits};
}
auto receive(int fd) -> std::string {
  pollfd wait{fd, POLLIN, 0};
  need(::poll(&wait, 1U, 30000) == 1, "SOFTWARE parent receive timed out");
  std::array<char, 16385U> bytes{};
  const auto count = ::recv(fd, bytes.data(), bytes.size(), MSG_TRUNC);
  need(count >= 0 && static_cast<std::size_t>(count) <= 16384U,
       "SOFTWARE packet receive failed");
  return {bytes.data(), static_cast<std::size_t>(count)};
}
void send(int fd, const O& value, std::span<const int> fds = {}) {
  auto raw = canonical(V(value));
  alignas(cmsghdr) std::array<unsigned char, CMSG_SPACE(2U * sizeof(int))> control{};
  iovec data{raw.data(), raw.size()};
  msghdr message{};
  message.msg_iov = &data;
  message.msg_iovlen = 1U;
  if (!fds.empty()) {
    message.msg_control = control.data();
    message.msg_controllen = CMSG_SPACE(fds.size_bytes());
    auto* header = CMSG_FIRSTHDR(&message);
    header->cmsg_level = SOL_SOCKET;
    header->cmsg_type = SCM_RIGHTS;
    header->cmsg_len = CMSG_LEN(fds.size_bytes());
    std::memcpy(CMSG_DATA(header), fds.data(), fds.size_bytes());
  }
  need(::sendmsg(fd, &message, MSG_NOSIGNAL) == static_cast<ssize_t>(raw.size()),
       "SOFTWARE send failed");
}
struct Source final {
  Fd fd;
  struct stat info{};
  explicit Source(const e::PilotCaptureSource& source) {
    std::array<unsigned char, 16U> bytes{};
    const std::array<std::uint64_t, 2U> values{source.origin_ticks + 101U,
                                               source.origin_ticks + 202U};
    for (std::size_t i = 0U; i < 2U; ++i)
      for (std::size_t j = 0U; j < 8U; ++j)
        bytes[i * 8U + j] =
            static_cast<unsigned char>((values[i] >> ((7U - j) * 8U)) & 255U);
    Fd writer(static_cast<int>(::syscall(SYS_memfd_create, "SOFTWARE-D439-source",
                                         MFD_CLOEXEC | MFD_ALLOW_SEALING)));
    need(writer.get() > 2 && ::write(writer.get(), bytes.data(), bytes.size()) ==
                                 static_cast<ssize_t>(bytes.size()),
         "SOFTWARE memfd failed");
    need(::fcntl(writer.get(), F_ADD_SEALS,
                 F_SEAL_WRITE | F_SEAL_GROW | F_SEAL_SHRINK | F_SEAL_SEAL) == 0,
         "SOFTWARE seals failed");
    fd.reset(::open(("/proc/self/fd/" + std::to_string(writer.get())).c_str(),
                    O_RDONLY | O_CLOEXEC));
    need(fd.get() > 2 && ::fstat(fd.get(), &info) == 0,
         "SOFTWARE readonly source failed");
  }
};
auto aliases(const struct stat& source) -> std::size_t {
  auto* directory = ::opendir("/proc/self/fd");
  need(directory != nullptr, "SOFTWARE FD table failed");
  std::size_t result = 0U;
  while (const auto* row = ::readdir(directory)) {
    if (row->d_name[0] == '.')
      continue;
    const std::string_view name(row->d_name);
    int descriptor{};
    const auto parsed =
        std::from_chars(name.data(), name.data() + name.size(), descriptor);
    if (parsed.ec != std::errc{} || parsed.ptr != name.data() + name.size())
      continue;
    struct stat value{};
    if (::fstat(descriptor, &value) == 0 && value.st_dev == source.st_dev &&
        value.st_ino == source.st_ino)
      ++result;
  }
  static_cast<void>(::closedir(directory));
  return result;
}
class NativeBackendSoftware : public ::testing::Test {
protected:
  Script script;
  Sink sink;
  Pair sources, checkpoints;
  std::shared_ptr<Backend> backend;
  bool encoded_session{false};
  std::string encoded_reply_fault;
  std::function<void()> pending_checkpoint_hook;
  void SetUp() override { active() = &script; }
  void TearDown() override {
    backend.reset();
    active() = nullptr;
  }
  auto create(e::PilotNativeSessionInput value)
      -> protocol::Result<std::shared_ptr<Backend>> {
    script.window_end = value.window.end_monotonic_ns;
    if (encoded_session)
      return Backend::create_encoded(std::move(value),
                                     {sources.client.get(),
                                      checkpoints.client.get(),
                                      static_cast<int>(::getpid()),
                                      {}},
                                     {std::string(64U, 'a'), std::string(64U, 'b')},
                                     sink);
    return Backend::create(std::move(value),
                           {sources.client.get(),
                            checkpoints.client.get(),
                            static_cast<int>(::getpid()),
                            {}},
                           sink);
  }
  void parent(const e::PilotNativeSessionInput& value, std::exception_ptr& error) {
    try {
      for (std::size_t ordinal = 0U; ordinal < value.family->shape().captures;
           ++ordinal) {
        const auto raw = receive(sources.parent.get());
        if (raw.empty())
          return;
        const auto parsed = json::parse(raw);
        need(parsed.has_value(), "SOFTWARE request malformed");
        const auto request = object(parsed.value());
        const auto& bind = object(request.at("binding"));
        EXPECT_EQ(bind.at("execution_ordinal"), number(ordinal));
        const auto& row = value.declaration.at("captures").as_array()->at(ordinal);
        EXPECT_EQ(bind.at("prospective_capture_sha256"), text(digest(canonical(row))));
        auto d = value.family->definition(ordinal).value();
        Source warmup(d->sources()[0U]), measurement(d->sources()[1U]);
        const std::array<Source*, 2U> originals{&warmup, &measurement};
        V::Array offered, loaded;
        for (std::size_t phase = 0U; phase < 2U; ++phase) {
          const auto& source = d->sources()[phase];
          const auto& st = originals[phase]->info;
          O metadata{{"phase", text(phase == 0U ? "warmup" : "measurement")},
                     {"source_ordinal", number(d->block_ordinal() * 36U +
                                               d->context_ordinal() * 2U + phase)},
                     {"artifact_id", text(source.artifact_id)},
                     {"canonical_sha256", text(source.canonical_sha256)},
                     {"offered_count", number(2U)},
                     {"origin_ticks", number(source.origin_ticks)},
                     {"horizon_ticks", number(source.horizon_ticks)},
                     {"device", number(st.st_dev)},
                     {"inode", number(st.st_ino)},
                     {"size_bytes", number(16U)},
                     {"offset_bytes", number(0U)}};
          offered.emplace_back(metadata);
          metadata.emplace("loaded_count", number(2U));
          metadata.emplace("first_deadline", number(source.origin_ticks + 101U));
          metadata.emplace("last_deadline", number(source.origin_ticks + 202U));
          metadata.emplace("descriptor_closed", V(true));
          loaded.emplace_back(metadata);
        }
        O offer{{"schema_version", text("cpu-prefetch-stage18-source-offer/1")},
                {"binding", request.at("binding")},
                {"maximum_vector_bytes", request.at("maximum_vector_bytes")},
                {"deadline_monotonic_ns", request.at("deadline_monotonic_ns")},
                {"block_ordinal", number(d->block_ordinal())},
                {"context_ordinal", number(d->context_ordinal())},
                {"sources", V(offered)},
                {"execution_authority", V(false)}};
        if (script.mode == "bad_source") {
          auto changed = object(offered[0U]);
          changed.at("canonical_sha256") = text(std::string(64U, '0'));
          offered[0U] = V(std::move(changed));
          offer.at("sources") = V(offered);
        }
        const std::array<int, 2U> rights{warmup.fd.get(), measurement.fd.get()};
        send(sources.parent.get(), offer, rights);
        const auto reply = receive(sources.parent.get());
        if (reply.empty())
          return;
        auto parsed_loaded = json::parse(reply);
        need(parsed_loaded.has_value(), "SOFTWARE loaded malformed");
        const auto summary = object(parsed_loaded.value());
        EXPECT_EQ(summary.at("sources"), V(loaded));
        EXPECT_EQ(aliases(warmup.info), 1U);
        EXPECT_EQ(aliases(measurement.info), 1U);
        warmup.fd.reset();
        measurement.fd.reset();
        script.released.store(ordinal + 1U);
        send(sources.parent.get(),
             {{"schema_version", text("cpu-prefetch-stage18-source-released/1")},
              {"binding", request.at("binding")},
              {"deadline_monotonic_ns", request.at("deadline_monotonic_ns")},
              {"transfer_sha256", text(digest(canonical(V(offer))))},
              {"source_pair_released", V(true)},
              {"execution_authority", V(false)}});
        const auto raw_checkpoint = receive(checkpoints.parent.get());
        if (raw_checkpoint.empty())
          return;
        auto parsed_checkpoint = json::parse(raw_checkpoint);
        need(parsed_checkpoint.has_value(), "SOFTWARE checkpoint request malformed");
        const auto cp = object(parsed_checkpoint.value());
        if (pending_checkpoint_hook)
          pending_checkpoint_hook();
        const auto gate = script.mode == "full_matrix" ||
                                  script.mode == "second_pre_entry" ||
                                  script.mode == "full"
                              ? "UNRESOLVED"
                              : "FAIL";
        const bool encoded_reply = encoded_session && encoded_reply_fault != "legacy";
        const auto digits = std::to_string(ordinal);
        const auto transaction = std::string(32U - digits.size(), '0') + digits;
        const auto kept = publish_json(
            sink,
            encoded_reply ? transaction + ".json"
                          : "s18-e" + digits + "-live-retention.json",
            encoded_reply ? "STAGE18_PILOT_RELEASE" : "STAGE18_LIVE_RETENTION",
            encoded_reply ? "cpu-prefetch-stage18-pilot-release-receipt/1"
                          : "cpu-prefetch-stage18-live-retention/1",
            {{"data_kind", text("SOFTWARE_RETENTION_ONLY")},
             {"ordinal", number(ordinal)},
             {"gate", text(gate)}});
        O ack{{"schema_version", text("cpu-prefetch-stage18-live-checkpoint-ack/1")},
              {"binding", cp.at("binding")},
              {"deadline_monotonic_ns", cp.at("deadline_monotonic_ns")},
              {"status", text("RETAINED_AND_ANALYZED")},
              {"receipt", V(O{{"file_name", text(kept.file_name)},
                              {"size_bytes", number(kept.size_bytes)},
                              {"sha256", text(kept.sha256)}})},
              {"analyzed_capture", cp.at("native_outcome")},
              {"primary_gate", text(gate)},
              {"execution_authority", V(false)},
              {"final_custody_verified", V(false)},
              {"raw_release_authority", V(false)}};
        if (encoded_reply) {
          ack.at("schema_version") = text("cpu-prefetch-stage18-live-checkpoint-ack/2");
          ack.at("status") = text("ENCODED_ANALYZED_AND_RELEASED");
          ack.emplace("transaction_id", text(transaction));
          ack.emplace("store_scope_sha256", text(std::string(64U, 'a')));
          ack.emplace("execution_admission_sha256", text(std::string(64U, 'b')));
          ack.emplace("working_copy_release_completed", V(true));
          ack.emplace("workspace_credit_committed", V(true));
          if (encoded_reply_fault == "store" || encoded_reply_fault == "admission")
            ack.at(encoded_reply_fault == "store" ? "store_scope_sha256"
                                                  : "execution_admission_sha256") =
                text(std::string(64U, 'c'));
          if (encoded_reply_fault == "credit")
            ack.at("workspace_credit_committed") = V(false);
        }
        send(checkpoints.parent.get(), ack);
      }
    } catch (...) {
      error = std::current_exception();
      static_cast<void>(::shutdown(sources.parent.get(), SHUT_RDWR));
      static_cast<void>(::shutdown(checkpoints.parent.get(), SHUT_RDWR));
    }
  }
  auto run() -> e::PilotNativeSessionResult {
    auto value = input();
    auto made = create(value);
    need(made.has_value(), made.errors().empty()
                               ? "SOFTWARE backend create failed"
                               : made.errors().front().message.c_str());
    backend = made.value();
    std::exception_ptr error;
    std::jthread peer([&] { parent(value, error); });
    auto result = backend->run();
    static_cast<void>(::shutdown(sources.parent.get(), SHUT_RDWR));
    static_cast<void>(::shutdown(checkpoints.parent.get(), SHUT_RDWR));
    peer.join();
    if (error)
      std::rethrow_exception(error);
    need(result.has_value(), "SOFTWARE backend did not retain result");
    return result.value();
  }
  auto ledger() -> O { return sink.json_file("s18-native-session-ledger.json"); }
  void released_all(const O& report) {
    const auto& rows = *report.at("contexts").as_array();
    ASSERT_EQ(rows.size(), family()->shape().contexts);
    for (const auto& value : rows)
      EXPECT_EQ(object(value).at("release_attempted"), V(true));
  }
};
} // namespace

extern "C" auto actual_clock(clockid_t, timespec*) noexcept
    -> int asm("__real_clock_gettime");
extern "C" auto software_clock(clockid_t, timespec*) noexcept
    -> int asm("__wrap_clock_gettime");
extern "C" auto software_clock(clockid_t id, timespec* value) noexcept -> int {
  auto* script = active();
  if (!script)
    return actual_clock(id, value);
  if (id == CLOCK_MONOTONIC_RAW && ++script->raw_reads == script->fail_raw_at) {
    errno = EIO;
    return -1;
  }
  if (id == CLOCK_MONOTONIC && (script->expire || script->regress)) {
    const auto ns = script->expire ? script->window_end + 1U : 1U;
    script->regress = false; // One bad read must latch despite subsequent recovery.
    value->tv_sec = static_cast<time_t>(ns / 1000000000U);
    value->tv_nsec = static_cast<long>(ns % 1000000000U);
    return 0;
  }
  return actual_clock(id, value);
}
auto software_worker(SinkBase&, const e::BoundPilotCapture&,
                     const e::PilotPublicationBinding&, e::PilotWorkerLimits)
    -> protocol::Result<e::PilotWorkerResult> asm(
        "__wrap__ZN12cpu_prefetch6runner7stage1823run_native_pilot_workerERNS0_"
        "7stage1712ArtifactSinkERKNS1_17BoundPilotCaptureERKNS1_"
        "23PilotPublicationBindingENS1_17PilotWorkerLimitsE");
auto software_worker(SinkBase& sink, const e::BoundPilotCapture& bound,
                     const e::PilotPublicationBinding& binding, e::PilotWorkerLimits)
    -> protocol::Result<e::PilotWorkerResult> {
  need(active() != nullptr, "SOFTWARE scripted worker required; no physical capture");
  auto& script = *active();
  const auto ordinal = script.workers++;
  EXPECT_GE(script.released.load(), ordinal + 1U);
  const auto plan = bound.plan();
  for (std::size_t i = 0U; i < 2U; ++i) {
    const auto& values = plan.capture.scheduled.deadlines[i];
    EXPECT_EQ(values.size(), 2U);
    EXPECT_EQ(values[0U], bound.definition().sources()[i].origin_ticks + 101U);
    EXPECT_EQ(values[1U], bound.definition().sources()[i].origin_ticks + 202U);
  }
  if (script.mode == "worker_throw")
    throw std::runtime_error("SOFTWARE worker threw before return");
  if (script.mode == "second_pre_entry" && ordinal == 0U)
    script.fail_raw_at = script.raw_reads + 2U;
  e::PilotWorkerResult result;
  result.native_final.emplace();
  result.native_final->stop = c::NativeCaptureStop::complete;
  result.native_final->publication_attempted =
      result.native_final->publication_succeeded = true;
  result.native_final->session.emplace();
  result.native_final->session->initial_queue_reset = true;
  auto& producer = result.native_final->session->session.lifecycle.phases[1U].producer;
  producer.attempted = producer.accepted = 2U;
  if (script.mode == "full") {
    producer.accepted = 1U;
    producer.full = 1U;
  }
  result.native_complete = true;
  result.callback_invocations = 1U;
  result.callback_succeeded = true;
  const auto publish_originals = [&] {
    if (!script.controller_publication) {
      for (std::size_t artifact = 0U; artifact < 6U; ++artifact)
        result.verified_capture_artifacts.push_back(publish_json(
            sink,
            "s18-e" + std::to_string(ordinal) + "-software-original-" +
                std::to_string(artifact) + ".json",
            "SOFTWARE_ORIGINAL", "SOFTWARE_ONLY/1", {{"constructed", V(true)}}));
      return;
    }
    const std::string prefix = "s18-e" + std::to_string(ordinal);
    const auto binary = [&](std::string suffix, std::string role, std::string schema) {
      const std::string raw("SOFTWARE\0COLD", 13U);
      const auto bytes = std::as_bytes(std::span(raw));
      auto published = sink.publish({std::move(role),
                                     std::move(schema),
                                     "application/octet-stream",
                                     prefix + std::move(suffix),
                                     {bytes.begin(), bytes.end()}});
      need(published.has_value(), "SOFTWARE controller publication rejected");
      result.verified_capture_artifacts.push_back(published.value());
    };
    for (const auto* phase : {"warmup", "measurement"})
      for (const auto* role : {"producer", "consumer"})
        binary(std::string("-") + phase + "-" + role + ".bin", "STAGE18_PRIMARY_RAW",
               "RAW-OBS-U64LE-LP-RUNID-v1");
    binary("-node-order.bin", "STAGE18_NODE_ORDER", "NODEORDER-U64LE-v1");
    result.verified_capture_artifacts.push_back(
        publish_json(sink, prefix + "-control.json", "STAGE18_CAPTURE_CONTROL",
                     std::string(e::kPilotControlSchema), {{"constructed", V(true)}}));
  };
  if (script.controller_publication) {
    script.publication_owner = std::this_thread::get_id();
    std::exception_ptr error;
    std::thread controller([&] {
      script.publication_controller = std::this_thread::get_id();
      try {
        publish_originals();
      } catch (...) {
        error = std::current_exception();
      }
    });
    controller.join();
    if (error)
      std::rethrow_exception(error);
  } else {
    publish_originals();
  }
  result.publication_write_attempts = 6U;
  result.checkpoint =
      publish_json(sink, "s18-e" + std::to_string(ordinal) + "-checkpoint.json",
                   "STAGE18_CAPTURE_CHECKPOINT", std::string(e::kPilotCheckpointSchema),
                   {{"data_kind", text("SOFTWARE_WORKER_RETURN")},
                    {"binding", V(binding.prospective_capture)}});
  result.checkpoint_write_attempted = result.checkpoint_deadline_met = true;
  if (script.mode == "expired")
    script.expire = true;
  if (script.mode == "regress")
    script.regress = true;
  return protocol::Result<e::PilotWorkerResult>::success(result);
}
auto forbidden_capture(const c::NativePilotCapturePlan&, c::NativePilotPublication)
    -> c::NativePilotCaptureResult
    asm("__wrap__ZN12cpu_prefetch11calibration24run_native_pilot_captureERKNS0_"
        "22NativePilotCapturePlanENS0_22NativePilotPublicationE");
auto forbidden_capture(const c::NativePilotCapturePlan&, c::NativePilotPublication)
    -> c::NativePilotCaptureResult {
  throw std::logic_error(
      "D439 SOFTWARE tests must never enter a native capture envelope");
}

namespace {
TEST_F(NativeBackendSoftware,
       RealSourceReleaseOwnedVectorsAndIndependentLowGateStopPrefix) {
  const auto result = run();
  EXPECT_EQ(result.session.stop, e::PilotSessionStop::measurement_gate_failed);
  EXPECT_EQ(result.session.attempted, 1U);
  EXPECT_EQ(result.session.analyzed, 1U);
  EXPECT_EQ(script.workers, 1U);
  EXPECT_EQ(script.restores, 1U);
  EXPECT_EQ(script.unmaps, 96U);
  auto final = ledger();
  released_all(final);
  EXPECT_EQ(final.at("host_binding_authenticated"), V(false));
  EXPECT_TRUE(final.at("observed_boot_id").is_null());
  EXPECT_EQ(final.at("native_process_exit_verified"), V(false));
  const auto capture = sink.json_file("s18-e0-native-record.json");
  EXPECT_EQ(object(capture.at("source_transfer")).at("parent_release_observed"),
            V(true));
  EXPECT_EQ(object(capture.at("outcome")).at("measurement_offered"), number(2U));
  EXPECT_EQ(object(capture.at("feedback")).at("primary_gate"), text("FAIL"));
  for (const auto& name : {"s18-e0-attempt.json", "s18-e0-native-record.json",
                           "s18-native-session-ledger.json"})
    std::cout << "STAGE18_NATIVE_PACKET " << sink.files.at(name) << '\n';
}
TEST_F(NativeBackendSoftware,
       FullScripted1440MatrixUsesFortyEightContextsAndSixteenPlots) {
  script.mode = "full_matrix";
  const auto result = run();
  EXPECT_EQ(result.session.stop, e::PilotSessionStop::complete);
  EXPECT_EQ(result.session.completed, 1440U);
  EXPECT_EQ(result.session.unresolved, 1440U);
  EXPECT_EQ(script.workers, 1440U);
  EXPECT_EQ(script.plots, 16U);
  EXPECT_EQ(script.restores, 16U);
  const auto final = ledger();
  EXPECT_EQ(final.at("capture_records").as_array()->size(), 1440U);
  for (const auto& row : *final.at("contexts").as_array())
    EXPECT_EQ(object(row).at("worker_calls"), number(30U));
  const auto before_maps = script.maps;
  EXPECT_FALSE(backend->run());
  EXPECT_EQ(script.maps, before_maps);
  EXPECT_EQ(script.workers, 1440U);
}
TEST_F(NativeBackendSoftware,
       SecondPreEntryFailureNeverCopiesPriorWorkerCheckpointOrCounts) {
  script.mode = "second_pre_entry";
  // Continue the first capture; no worker is entered for the second capture.
  const auto result = run();
  EXPECT_EQ(script.workers, 1U);
  EXPECT_EQ(result.session.attempted, 2U);
  const auto failed = sink.json_file("s18-e1-native-record.json");
  EXPECT_TRUE(failed.at("worker_result").is_null());
  EXPECT_TRUE(failed.at("checkpoint").is_null());
  EXPECT_TRUE(failed.at("outcome").is_null());
  EXPECT_EQ(object(failed.at("worker_interval")).at("execution_ordinal"), number(1U));
  EXPECT_EQ(object(failed.at("worker_interval")).at("worker_entered"), V(false));
  released_all(ledger());
}
TEST_F(NativeBackendSoftware, FailedSourceHasNoWorkerCheckpointOrInventedGate) {
  script.mode = "bad_source";
  const auto result = run();
  EXPECT_EQ(result.session.stop, e::PilotSessionStop::capture_failed);
  EXPECT_EQ(script.workers, 0U);
  const auto failed = sink.json_file("s18-e0-native-record.json");
  EXPECT_TRUE(failed.at("worker_result").is_null());
  EXPECT_TRUE(failed.at("checkpoint").is_null());
  EXPECT_TRUE(failed.at("feedback").is_null());
  EXPECT_EQ(failed.at("archive_attempted"), V(true));
  released_all(ledger());
}
TEST_F(NativeBackendSoftware,
       ThrownWorkerRetainsFailedIntervalAndStillCleansEveryContext) {
  script.mode = "worker_throw";
  const auto result = run();
  EXPECT_EQ(script.workers, 1U);
  EXPECT_EQ(result.session.analyzed, 0U);
  EXPECT_EQ(script.restores, 1U);
  const auto failed = sink.json_file("s18-e0-native-record.json");
  EXPECT_TRUE(failed.at("checkpoint").is_null());
  EXPECT_EQ(object(failed.at("worker_interval")).at("worker_entered"), V(true));
  released_all(ledger());
}
TEST_F(NativeBackendSoftware,
       ExpiredWindowStillAttemptsRestorationCleanupAndBoundedLedger) {
  script.mode = "expired";
  const auto result = run();
  EXPECT_FALSE(result.session.final_publication_succeeded);
  EXPECT_TRUE(result.ledger);
  EXPECT_EQ(script.restores, 1U);
  const auto final = ledger();
  EXPECT_EQ(final.at("original_window_expired"), V(true));
  released_all(final);
}
TEST_F(NativeBackendSoftware,
       TransientClockRegressionLatchesWithoutClaimingExpiration) {
  script.mode = "regress";
  const auto result = run();
  EXPECT_EQ(script.workers, 1U);
  EXPECT_EQ(result.session.analyzed, 0U);
  const auto final = ledger();
  EXPECT_EQ(final.at("monotonic_clock_failed"), V(true));
  EXPECT_TRUE(final.at("original_window_expired").is_null());
  EXPECT_EQ(object(final.at("clock_failure_observation")).at("regressed"), V(true));
  released_all(final);
}
TEST_F(NativeBackendSoftware, SlowRecordWriteWithholdsContinuationAndKeepsLateReceipt) {
  script.mode = "full_matrix";
  sink.during = [&](const std::string& name) {
    if (name == "s18-e0-native-record.json")
      script.expire = true;
  };
  const auto result = run();
  EXPECT_EQ(script.workers, 1U);
  EXPECT_EQ(result.session.completed, 0U);
  const auto final = ledger();
  const auto& records = *final.at("capture_records").as_array();
  ASSERT_EQ(records.size(), 1U);
  EXPECT_EQ(object(records[0U]).at("deadline_met"), V(false));
  EXPECT_FALSE(object(records[0U]).at("artifact").is_null());
}
TEST_F(NativeBackendSoftware,
       UncertainCaptureRecordWriteIsNotRetriedAndIsPreservedInLedger) {
  sink.fail_name = "s18-e0-native-record.json";
  const auto result = run();
  EXPECT_TRUE(result.unconfirmed_write_may_exist);
  EXPECT_TRUE(result.ledger);
  const auto final = ledger();
  EXPECT_EQ(final.at("capture_records").as_array()->size(), 0U);
  EXPECT_FALSE(final.at("pending_capture_record").is_null());
  EXPECT_EQ(final.at("unconfirmed_write_may_exist"), V(true));
  released_all(final);
}
TEST_F(NativeBackendSoftware, SinkReentryCannotFinishOrDispatchInsideAnotherCallback) {
  sink.during = [&](const std::string& name) {
    if (name == "s18-e0-attempt.json") {
      EXPECT_FALSE(backend->finish({}));
      EXPECT_FALSE(backend->mark_attempt(1U));
      EXPECT_FALSE(backend->release_contexts());
      EXPECT_THROW(
          static_cast<void>(backend->capture(0U, *family()->definition(0U).value())),
          std::invalid_argument);
    }
  };
  const auto result = run();
  EXPECT_TRUE(result.session.final_publication_succeeded);
  EXPECT_EQ(script.workers, 1U);
  released_all(ledger());
}
TEST_F(NativeBackendSoftware, PartialPreparationAndPartialPlotStillAttemptCleanup) {
  script.mode = "map_failure";
  const auto result = run();
  EXPECT_EQ(result.session.stop, e::PilotSessionStop::preparation_failed);
  EXPECT_EQ(script.workers, 0U);
  EXPECT_EQ(script.plots, 0U);
  released_all(ledger());
}
TEST_F(NativeBackendSoftware,
       BadBindingsBudgetsAndSocketAliasesRejectBeforeMapsOrRecovery) {
  for (unsigned mode = 0U; mode < 4U; ++mode) {
    auto value = input();
    if (mode == 0U)
      value.scope.source_bank_report_sha256.assign(64U, 'b');
    if (mode == 1U)
      value.budgets.maximum_vector_bytes = 47U;
    if (mode == 2U)
      value.budgets.worker_ns = 1U;
    if (mode == 3U)
      value.budgets.maximum_input_nodes = 1U;
    EXPECT_FALSE(create(std::move(value)));
  }
  auto value = input();
  EXPECT_FALSE(Backend::create(
      value,
      {sources.client.get(), sources.client.get(), static_cast<int>(::getpid()), {}},
      sink));
  EXPECT_EQ(script.maps, 0U);
  EXPECT_EQ(script.creates, 0U);
}
TEST_F(NativeBackendSoftware, DeepOwnedMetadataRejectsBeforeHashingOrResources) {
  auto value = input();
  V deep;
  for (unsigned i = 0U; i < 64U; ++i)
    deep = V(V::Array{std::move(deep)});
  value.declaration.emplace("deep", std::move(deep));
  auto rejected = create(std::move(value));
  ASSERT_FALSE(rejected);
  EXPECT_NE(rejected.errors().front().message.find("nesting"), std::string::npos);
  EXPECT_EQ(script.maps, 0U);
  EXPECT_EQ(script.creates, 0U);
}
TEST_F(NativeBackendSoftware, MissingDummyNodeEightBytesRejectsBeforeResources) {
  auto value = input();
  std::uint64_t required = 0U;
  for (std::size_t i = 0U; i < 1440U; ++i) {
    const auto d = value.family->definition(i).value();
    auto bytes = value.budgets.publication.encoded_control_bytes;
    for (const auto& phase : d->expected_layout().workers.phases)
      bytes += phase.raw.producer_bytes + phase.raw.consumer_bytes;
    bytes += c::mapped_pilot_data_layout(d->data_plan()).linked.order_count * 8U;
    required = std::max(required, bytes);
  }
  value.budgets.publication.total_output_bytes = required - 8U;
  EXPECT_FALSE(create(std::move(value)));
  EXPECT_EQ(script.maps, 0U);
  EXPECT_EQ(script.creates, 0U);
}
class ReboundMetadataSoftware : public NativeBackendSoftware,
                                public ::testing::WithParamInterface<unsigned> {};
TEST_P(ReboundMetadataSoftware, ContradictoryDeclarationRejectsBeforeAnyResources) {
  auto value = input();
  auto rows = *value.declaration.at("captures").as_array();
  auto row = object(rows[0U]);
  auto phases = *row.at("native_phase_windows").as_array();
  if (GetParam() == 0U) {
    phases[0U] = V();
  } else if (GetParam() == 1U) {
    auto phase = object(phases[0U]);
    phase.at("duration_ticks") = number(1U);
    phases[0U] = V(std::move(phase));
  } else if (GetParam() == 2U) {
    row.at("warmup_ns") = number(1U);
  } else {
    row.at("verified_hardware_state") = text("H0");
  }
  row.at("native_phase_windows") = V(std::move(phases));
  rows[0U] = V(std::move(row));
  value.declaration.at("captures") = V(std::move(rows));
  auto request = object(fixture().at("request"));
  auto ceiling = object(request.at("ceiling_request"));
  const auto hash = digest(canonical(V(value.declaration)));
  ceiling.at("declaration_sha256") = text(hash);
  request.at("ceiling_request") = V(std::move(ceiling));
  auto parsed = e::ExactPilotFamily::parse(std::move(request));
  ASSERT_TRUE(parsed);
  value.family = parsed.value();
  value.scope.declaration_sha256 = value.window.declaration_sha256 = hash;
  value.scope.exact_request_sha256 = value.window.exact_request_sha256 =
      *value.family->report().at("native_request_sha256").as_string();
  EXPECT_FALSE(create(std::move(value)));
  EXPECT_EQ(script.maps, 0U);
  EXPECT_EQ(script.creates, 0U);
}
INSTANTIATE_TEST_SUITE_P(All, ReboundMetadataSoftware, ::testing::Range(0U, 4U));
TEST_F(NativeBackendSoftware, EncodedSessionRecordsRequestedCustodyAndReleaseReceipt) {
  encoded_session = true;
  const auto result = run();
  EXPECT_EQ(result.session.stop, e::PilotSessionStop::measurement_gate_failed);
  EXPECT_EQ(result.session.analyzed, 1U);
  const auto final = ledger();
  EXPECT_EQ(final.at("schema_version"), text(e::kEncodedNativePilotLedgerSchema));
  const auto& binding = object(final.at("requested_encoded_custody"));
  EXPECT_EQ(binding.at("store_scope_sha256"), text(std::string(64U, 'a')));
  EXPECT_EQ(binding.at("execution_admission_sha256"), text(std::string(64U, 'b')));
  EXPECT_EQ(binding.at("admission_authenticated"), V(false));
  const auto capture = sink.json_file("s18-e0-native-record.json");
  EXPECT_EQ(object(object(capture.at("feedback")).at("receipt")).at("role"),
            text("STAGE18_PILOT_RELEASE"));
  if (result.ledger.has_value())
    EXPECT_EQ(result.ledger->schema_identity, e::kEncodedNativePilotLedgerSchema);
  else
    ADD_FAILURE() << "encoded ledger missing";
  released_all(final);
  std::cout << "STAGE18_NATIVE_PACKET "
            << sink.files.at("s18-native-session-ledger.json") << '\n';
}
TEST_F(NativeBackendSoftware,
       EncodedFullScriptedMatrixRetainsAll1440UnresolvedOutcomes) {
  encoded_session = true;
  script.mode = "full_matrix";
  const auto result = run();
  EXPECT_EQ(result.session.stop, e::PilotSessionStop::complete);
  EXPECT_EQ(result.session.completed, 1440U);
  EXPECT_EQ(result.session.unresolved, 1440U);
  EXPECT_EQ(script.workers, 1440U);
  EXPECT_EQ(script.plots, 16U);
  EXPECT_EQ(script.restores, 16U);
  EXPECT_EQ(ledger().at("capture_records").as_array()->size(), 1440U);
  EXPECT_FALSE(backend->run());
}
TEST_F(NativeBackendSoftware, EncodedFullStopsWithRetainedUnresolvedGate) {
  encoded_session = true;
  script.mode = "full";
  const auto result = run();
  EXPECT_EQ(result.session.stop, e::PilotSessionStop::measurement_gate_failed);
  EXPECT_EQ(result.session.analyzed, 1U);
  EXPECT_EQ(script.workers, 1U);
  const auto capture = sink.json_file("s18-e0-native-record.json");
  EXPECT_EQ(object(capture.at("feedback")).at("primary_gate"), text("UNRESOLVED"));
  EXPECT_EQ(object(capture.at("outcome")).at("measurement_full"), number(1U));
  released_all(ledger());
}
class EncodedSessionBadReplySoftware
    : public NativeBackendSoftware,
      public ::testing::WithParamInterface<std::string> {};
TEST_P(EncodedSessionBadReplySoftware,
       RefusesFallbackOrUnboundReleaseAndStillRestores) {
  encoded_session = true;
  encoded_reply_fault = GetParam();
  const auto result = run();
  EXPECT_EQ(result.session.stop, e::PilotSessionStop::archive_failed);
  EXPECT_EQ(result.session.analyzed, 0U);
  EXPECT_EQ(script.workers, 1U);
  EXPECT_EQ(script.restores, 1U);
  EXPECT_TRUE(sink.json_file("s18-e0-native-record.json").at("feedback").is_null());
  released_all(ledger());
}
INSTANTIATE_TEST_SUITE_P(Encoded, EncodedSessionBadReplySoftware,
                         ::testing::Values("legacy", "store", "admission", "credit"));
TEST_F(NativeBackendSoftware, MalformedEncodedBindingFailsBeforeAnyResourcesOrOutput) {
  struct stat source{};
  ASSERT_EQ(::fstat(sources.client.get(), &source), 0);
  const auto before = aliases(source);
  for (bool store : {true, false}) {
    EXPECT_FALSE(Backend::create_encoded(
        input(),
        {sources.client.get(),
         checkpoints.client.get(),
         static_cast<int>(::getpid()),
         {}},
        {store ? "bad" : std::string(64U, 'a'), store ? std::string(64U, 'b') : "bad"},
        sink));
  }
  EXPECT_EQ(aliases(source), before);
  EXPECT_EQ(script.maps, 0U);
  EXPECT_EQ(script.workers, 0U);
  EXPECT_TRUE(sink.files.empty());
}
TEST_F(NativeBackendSoftware, EncodedPrefixUsesDurableClosedNativeOutputs) {
  char pattern[] = "/tmp/stage18-d450-native-XXXXXX";
  const auto* made = ::mkdtemp(pattern);
  ASSERT_NE(made, nullptr);
  const std::filesystem::path root(made);
  struct Cleanup final {
    std::filesystem::path path;
    ~Cleanup() {
      std::error_code ignored;
      std::filesystem::remove_all(path, ignored);
    }
  } cleanup{root};
  Fd directory(::open(root.c_str(), O_RDONLY | O_DIRECTORY | O_CLOEXEC));
  ASSERT_GT(directory.get(), 2);
  auto owned = e::PilotDirectorySink::create(
      directory.get(), {8ULL * 1024U * 1024U, 64ULL * 1024U * 1024U, 32U, 0U,
                        input().window.end_monotonic_ns});
  ASSERT_TRUE(owned);
  sink.disk = std::move(owned.value());
  directory.reset();
  std::size_t checkpoints_seen = 0U;
  pending_checkpoint_hook = [&] {
    ++checkpoints_seen;
    for (const auto& entry : std::filesystem::directory_iterator(root)) {
      struct stat value{};
      need(::stat(entry.path().c_str(), &value) == 0,
           "SOFTWARE disk original vanished");
      EXPECT_EQ(aliases(value), 0U);
      EXPECT_EQ(value.st_mode & 0777U, 0400U);
    }
  };
  encoded_session = true;
  const auto result = run();
  EXPECT_EQ(result.session.analyzed, 1U);
  EXPECT_EQ(checkpoints_seen, 1U);
  std::size_t count = 0U;
  for (const auto& entry : std::filesystem::directory_iterator(root)) {
    struct stat value{};
    ASSERT_EQ(::stat(entry.path().c_str(), &value), 0);
    EXPECT_EQ(value.st_mode & 0777U, 0400U);
    EXPECT_EQ(aliases(value), 0U);
    std::ifstream bytes(entry.path(), std::ios::binary);
    const std::string raw((std::istreambuf_iterator<char>(bytes)),
                          std::istreambuf_iterator<char>());
    EXPECT_EQ(raw, sink.files.at(entry.path().filename().string()));
    ++count;
  }
  EXPECT_EQ(count + 1U, sink.files.size()); // Parent receipt is separate custody.
  EXPECT_FALSE(sink.disk->failed());
  sink.disk.reset();
}

class NativeDirectoryEncodedSoftware : public NativeBackendSoftware {
protected:
  std::filesystem::path root;
  void SetUp() override {
    NativeBackendSoftware::SetUp();
    char pattern[] = "/tmp/stage18-controller-publication-XXXXXX";
    const auto* made = ::mkdtemp(pattern);
    ASSERT_NE(made, nullptr);
    root = made;
    encoded_session = true;
    script.controller_publication = true;
  }
  void TearDown() override {
    NativeBackendSoftware::TearDown();
    sink.disk.reset();
    std::error_code ignored;
    std::filesystem::remove_all(root, ignored);
  }
  void create_disk(bool serialized) {
    Fd directory(::open(root.c_str(), O_RDONLY | O_DIRECTORY | O_CLOEXEC));
    ASSERT_GT(directory.get(), 2);
    const e::PilotDirectorySinkLimits limits{8ULL * 1024U * 1024U,
                                             64ULL * 1024U * 1024U, 32U, 0U,
                                             input().window.end_monotonic_ns};
    auto made = serialized
                    ? e::PilotDirectorySink::create_serialized(directory.get(), limits)
                    : e::PilotDirectorySink::create(directory.get(), limits);
    ASSERT_TRUE(made);
    sink.disk = made.value();
  }
};
TEST_F(NativeDirectoryEncodedSoftware,
       ControllerThreadPublishesSixOriginalsThenCheckpointAndLedger) {
  ASSERT_NO_FATAL_FAILURE(create_disk(true));
  const auto result = run();
  EXPECT_NE(script.publication_owner, script.publication_controller);
  EXPECT_EQ(result.session.attempted, 1U);
  EXPECT_EQ(result.session.analyzed, 1U);
  EXPECT_EQ(script.workers, 1U);
  EXPECT_FALSE(result.unconfirmed_write_may_exist);
  EXPECT_FALSE(sink.disk->failed());
  for (const auto* name : {"s18-e0-warmup-producer.bin", "s18-e0-warmup-consumer.bin",
                           "s18-e0-measurement-producer.bin",
                           "s18-e0-measurement-consumer.bin", "s18-e0-node-order.bin"})
    EXPECT_EQ(sink.files.at(name), std::string("SOFTWARE\0COLD", 13U));
  EXPECT_TRUE(sink.files.contains("s18-e0-control.json"));
  EXPECT_TRUE(sink.files.contains("s18-e0-checkpoint.json"));
  EXPECT_TRUE(sink.files.contains("s18-native-session-ledger.json"));
  const auto report = ledger();
  const auto& artifacts = *report.at("artifacts").as_array();
  EXPECT_EQ(artifacts.size(), 10U);
  std::size_t files = 0U;
  for (const auto& entry : std::filesystem::directory_iterator(root)) {
    struct stat value{};
    ASSERT_EQ(::stat(entry.path().c_str(), &value), 0);
    EXPECT_EQ(value.st_mode & 0777U, 0400U);
    EXPECT_EQ(aliases(value), 0U);
    std::ifstream input(entry.path(), std::ios::binary);
    const std::string raw{std::istreambuf_iterator<char>(input),
                          std::istreambuf_iterator<char>()};
    EXPECT_EQ(raw, sink.files.at(entry.path().filename().string()));
    ++files;
  }
  EXPECT_EQ(files, 10U);
  released_all(ledger());
}
TEST_F(NativeDirectoryEncodedSoftware,
       StrictFactoryRetainsForeignThreadFailureAndUnderlyingDiagnostic) {
  ASSERT_NO_FATAL_FAILURE(create_disk(false));
  const auto result = run();
  EXPECT_NE(script.publication_owner, script.publication_controller);
  EXPECT_EQ(result.session.attempted, 1U);
  EXPECT_EQ(result.session.analyzed, 0U);
  EXPECT_TRUE(result.unconfirmed_write_may_exist);
  EXPECT_FALSE(sink.disk->failed());
  EXPECT_FALSE(std::filesystem::exists(root / "s18-e0-warmup-producer.bin"));
  EXPECT_TRUE(std::filesystem::exists(root / "s18-native-session-ledger.json"));
  const auto report = canonical(V(ledger()));
  EXPECT_NE(report.find("publication owner PID/thread differs"), std::string::npos);
  EXPECT_NE(report.find("native sink receipt missing or different"), std::string::npos);
  released_all(ledger());
}
} // namespace

namespace {
class NativeDemoBackendSoftware : public NativeBackendSoftware {
  void SetUp() override {
    NativeBackendSoftware::SetUp();
    ASSERT_EQ(family()->profile(), e::PilotFamilyProfile::exploratory_demo360);
    encoded_session = true;
  }
};
TEST_F(NativeDemoBackendSoftware, All360UnresolvedCapturesHaveTwelveContextsFourPlots) {
  script.mode = "full_matrix";
  const auto result = run();
  EXPECT_EQ(result.session.stop, e::PilotSessionStop::complete);
  EXPECT_EQ(result.session.completed, 360U);
  EXPECT_EQ(result.session.unresolved, 360U);
  EXPECT_EQ(script.workers, 360U);
  EXPECT_EQ(script.plots, 4U);
  EXPECT_EQ(script.restores, 4U);
  const auto final = ledger();
  EXPECT_EQ(final.at("schema_version"), text(e::kEncodedNativeDemoLedgerSchema));
  EXPECT_EQ(final.at("capture_records").as_array()->size(), 360U);
  EXPECT_EQ(final.at("contexts").as_array()->size(), 12U);
  EXPECT_EQ(final.at("recovery").as_array()->size(), 4U);
  for (const auto& row : *final.at("contexts").as_array())
    EXPECT_EQ(object(row).at("worker_calls"), number(30U));
  released_all(final);
  EXPECT_FALSE(backend->run());
  std::cout << "STAGE18_NATIVE_PACKET "
            << sink.files.at("s18-native-session-ledger.json") << '\n';
}
TEST_F(NativeDemoBackendSoftware, ReportedLowFailRemainsFailAcrossCompleteMatrix) {
  const auto result = run();
  EXPECT_EQ(result.session.stop, e::PilotSessionStop::complete);
  EXPECT_EQ(result.session.completed, 360U);
  EXPECT_EQ(result.session.unresolved, 0U);
  EXPECT_EQ(script.workers, 360U);
  const auto row = sink.json_file("s18-e359-native-record.json");
  EXPECT_EQ(object(row.at("feedback")).at("primary_gate"), text("FAIL"));
  released_all(ledger());
}
TEST_F(NativeDemoBackendSoftware, FullStopsAfterOneRetainedCaptureAndRestores) {
  script.mode = "full";
  const auto result = run();
  EXPECT_EQ(result.session.stop, e::PilotSessionStop::measurement_gate_failed);
  EXPECT_EQ(result.session.attempted, 1U);
  EXPECT_EQ(result.session.retained, 1U);
  EXPECT_EQ(script.workers, 1U);
  EXPECT_EQ(script.restores, 1U);
  released_all(ledger());
}
TEST_F(NativeDemoBackendSoftware, SourceFailureNeverEntersWorker) {
  script.mode = "bad_source";
  const auto result = run();
  EXPECT_NE(result.session.stop, e::PilotSessionStop::complete);
  EXPECT_EQ(script.workers, 0U);
  EXPECT_EQ(script.restores, 1U);
  released_all(ledger());
}
TEST_F(NativeDemoBackendSoftware, WrongCustodyStopsBeforeNextCapture) {
  encoded_reply_fault = "store";
  const auto result = run();
  EXPECT_EQ(result.session.stop, e::PilotSessionStop::archive_failed);
  EXPECT_EQ(script.workers, 1U);
  EXPECT_EQ(script.restores, 1U);
}
TEST_F(NativeDemoBackendSoftware, LegacySessionFactoryCannotAdmitDemo) {
  encoded_session = false;
  EXPECT_FALSE(create(input()));
  EXPECT_EQ(script.maps, 0U);
  EXPECT_TRUE(sink.files.empty());
}
TEST_F(NativeDemoBackendSoftware, FullWindowCannotReplaceFourDayWindow) {
  auto value = input();
  value.window.end_monotonic_ns =
      value.window.start_monotonic_ns + e::kPilotOperationalCapNs;
  value.scope.window_end_monotonic_ns = value.window.end_monotonic_ns;
  EXPECT_FALSE(create(value));
  EXPECT_EQ(script.maps, 0U);
}
TEST_F(NativeDemoBackendSoftware, AggregateBudgetMustIncludeEveryCapture) {
  auto value = input();
  value.window.prospective_runtime_ns = 1000000000U;
  EXPECT_FALSE(create(value));
  EXPECT_EQ(script.maps, 0U);
}
} // namespace
