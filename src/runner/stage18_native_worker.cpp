#include "cpu_prefetch/runner/stage18_native_worker.hpp"
#include "cpu_prefetch/foundation/repository_info.hpp"
#include "cpu_prefetch/runner/stage17_s180_worker.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include "stage17_formal_input_detail.hpp"
#include <array>
#include <charconv>
#include <cstring>
#include <fcntl.h>
#include <fstream>
#include <iostream>
#include <limits>
#include <poll.h>
#include <set>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/un.h>
#include <unistd.h>

namespace cpu_prefetch::runner::stage18 {
namespace {
namespace in = stage17::formal_input_detail;
using V = protocol::json::Value;
using O = V::Object;
constexpr std::size_t maximum_request = std::size_t{64U} * 1024U * 1024U;
constexpr std::size_t maximum_context = std::size_t{1U} * 1024U * 1024U;
constexpr std::uint64_t maximum_entry = 65536U;
constexpr std::string_view policy_sha =
    "a58c6f837dc7a7410e295e12a5e87d86ba1d1f0bec29fec482a49a5254599082";
constexpr std::string_view governance_sha =
    "3a7fe1193dadd253033fd6f7596878d41e605b358aa62d0fdb21b2d9ba80fa01";
void need(bool value, const char* message) {
  if (!value)
    throw std::invalid_argument(message);
}
auto text(std::string_view value) -> V { return V(std::string(value)); }
auto number(std::uint64_t n) -> V {
  return V(protocol::json::Number{protocol::json::Number::Kind::unsigned_integer,
                                  std::to_string(n), n});
}
auto canonical(const O& value) -> std::string {
  auto raw = protocol::json::canonicalize(V(value));
  need(raw.has_value(), "Stage18 worker canonical metadata invalid");
  return raw.value();
}
auto digest(std::string_view raw) -> std::string {
  return workload::sha256(std::as_bytes(std::span(raw))).hex();
}
auto hash(const O& value, std::string_view name) -> const std::string& {
  const auto& s = in::text(value, name);
  need(protocol::Sha256::parse(s, "$stage18/worker").has_value(),
       "Stage18 worker hash malformed");
  return s;
}
void boolean(const O& value, std::string_view name, bool expected) {
  const auto* b = in::member(value, name).as_bool();
  need(b && *b == expected, "Stage18 worker boolean scope differs");
}
auto descriptor(std::uint64_t value) -> int {
  need(value > 2U &&
           value <= static_cast<std::uint64_t>(std::numeric_limits<int>::max()),
       "Stage18 inherited FD out of range");
  return static_cast<int>(value);
}
auto argument(const char* raw) -> int {
  const std::string_view text(raw);
  std::uint64_t value{};
  const auto [end, error] =
      std::from_chars(text.data(), text.data() + text.size(), value);
  need(error == std::errc{} && end == text.data() + text.size(),
       "Stage18 inherited FD argument malformed");
  return descriptor(value);
}
auto clock_read(clockid_t id) -> std::uint64_t {
  timespec t{};
  need(::clock_gettime(id, &t) == 0 && t.tv_sec >= 0 && t.tv_nsec >= 0 &&
           t.tv_nsec < 1000000000,
       "Stage18 worker clock unavailable");
  const auto sec = static_cast<std::uint64_t>(t.tv_sec),
             ns = static_cast<std::uint64_t>(t.tv_nsec);
  need(sec <= (std::numeric_limits<std::uint64_t>::max() - ns) / 1000000000U,
       "Stage18 worker clock overflow");
  return sec * 1000000000U + ns;
}
auto sealed(int fd, std::size_t maximum) -> std::string {
  struct stat before{}, after{};
  const int flags = ::fcntl(fd, F_GETFL), seals = ::fcntl(fd, F_GET_SEALS);
  constexpr auto required = F_SEAL_WRITE | F_SEAL_GROW | F_SEAL_SHRINK | F_SEAL_SEAL;
  need(::fstat(fd, &before) == 0 && S_ISREG(before.st_mode) && before.st_size > 0 &&
           static_cast<std::uintmax_t>(before.st_size) <= maximum && flags >= 0 &&
           (flags & O_ACCMODE) == O_RDONLY && seals >= 0 &&
           (seals & required) == required,
       "Stage18 sealed read-only bounded input required");
  std::string raw(static_cast<std::size_t>(before.st_size), '\0');
  std::size_t offset = 0U;
  while (offset < raw.size()) {
    const auto n = ::pread(fd, raw.data() + offset, raw.size() - offset,
                           static_cast<off_t>(offset));
    need(n > 0, "Stage18 sealed input short read");
    offset += static_cast<std::size_t>(n);
  }
  need(::fstat(fd, &after) == 0 && before.st_dev == after.st_dev &&
           before.st_ino == after.st_ino && before.st_size == after.st_size &&
           before.st_mtim.tv_sec == after.st_mtim.tv_sec &&
           before.st_mtim.tv_nsec == after.st_mtim.tv_nsec,
       "Stage18 sealed input identity changed");
  return raw;
}
auto parse(std::string_view raw) -> O {
  bool quoted = false, escaped = false;
  std::size_t depth = 0U, nodes = 0U;
  for (const char c : raw) {
    if (quoted) {
      if (escaped)
        escaped = false;
      else if (c == '\\')
        escaped = true;
      else if (c == '"')
        quoted = false;
    } else if (c == '"')
      quoted = true;
    else if (c == '{' || c == '[') {
      need(++depth <= 32U, "Stage18 worker nesting bound exceeded");
      ++nodes;
    } else if (c == '}' || c == ']') {
      need(depth > 0U, "Stage18 worker nesting malformed");
      --depth;
    } else if (c == ',' || c == ':')
      ++nodes;
    need(nodes <= 2000000U, "Stage18 worker metadata node bound exceeded");
  }
  auto value = protocol::json::parse(raw);
  need(value.has_value() && value.value().as_object(),
       "Stage18 worker object required");
  O result = *value.value().as_object();
  need(canonical(result) == raw, "Stage18 worker canonical input required");
  return result;
}
auto boot() -> std::string {
  std::ifstream f("/proc/sys/kernel/random/boot_id");
  std::array<char, 64U> bytes{};
  f.getline(bytes.data(), static_cast<std::streamsize>(bytes.size()));
  need(f.good() && std::strlen(bytes.data()) == 36U,
       "Stage18 actual boot identity unavailable");
  return bytes.data();
}
auto scope(const O& value) -> PilotCheckpointScope {
  in::fields(value, {"session_id", "declaration_sha256", "exact_request_sha256",
                     "program_scope_sha256", "source_bank_report_sha256",
                     "window_start_monotonic_ns", "window_end_monotonic_ns"});
  return {in::text(value, "session_id"),
          hash(value, "declaration_sha256"),
          hash(value, "exact_request_sha256"),
          hash(value, "program_scope_sha256"),
          hash(value, "source_bank_report_sha256"),
          in::number(value, "window_start_monotonic_ns"),
          in::number(value, "window_end_monotonic_ns")};
}
auto budgets(const O& v) -> PilotNativeSessionBudgets {
  in::fields(v, {"maximum_input_bytes", "maximum_input_nodes",
                 "maximum_shared_mapping_bytes", "maximum_vector_bytes",
                 "total_output_bytes", "attempt_bytes", "capture_record_bytes",
                 "ledger_bytes", "worker_output_bytes", "checkpoint_bytes",
                 "feedback_receipt_bytes", "setup_ns", "source_loading_ns", "worker_ns",
                 "checkpoint_ns", "feedback_ns", "finalization_ns", "publication"});
  const auto& p = in::object(v, "publication");
  in::fields(p, {"total_output_bytes", "encoded_control_bytes", "input_items",
                 "input_text_bytes"});
  return {in::number(v, "maximum_input_bytes"),
          in::number(v, "maximum_input_nodes"),
          in::number(v, "maximum_shared_mapping_bytes"),
          in::number(v, "maximum_vector_bytes"),
          in::number(v, "total_output_bytes"),
          in::number(v, "attempt_bytes"),
          in::number(v, "capture_record_bytes"),
          in::number(v, "ledger_bytes"),
          in::number(v, "worker_output_bytes"),
          in::number(v, "checkpoint_bytes"),
          in::number(v, "feedback_receipt_bytes"),
          in::number(v, "setup_ns"),
          in::number(v, "source_loading_ns"),
          in::number(v, "worker_ns"),
          in::number(v, "checkpoint_ns"),
          in::number(v, "feedback_ns"),
          in::number(v, "finalization_ns"),
          {in::number(p, "total_output_bytes"), in::number(p, "encoded_control_bytes"),
           in::number(p, "input_items"), in::number(p, "input_text_bytes")}};
}
void grant(int fd, int parent, const std::string& program, std::uint64_t deadline) {
  sockaddr_un address{};
  socklen_t address_size = sizeof(address);
  need(::getsockname(fd, reinterpret_cast<sockaddr*>(&address), &address_size) == 0 &&
           address.sun_family == AF_UNIX,
       "Stage18 start gate must be local Unix socket");
  int type{};
  socklen_t n = sizeof(type);
  ucred peer{};
  need(::getsockopt(fd, SOL_SOCKET, SO_TYPE, &type, &n) == 0 && type == SOCK_SEQPACKET,
       "Stage18 start gate must be seqpacket");
  n = sizeof(peer);
  need(::getsockopt(fd, SOL_SOCKET, SO_PEERCRED, &peer, &n) == 0 &&
           peer.pid == parent && peer.uid == ::geteuid() && peer.gid == ::getegid(),
       "Stage18 start peer differs");
  const int enabled = 1;
  need(::setsockopt(fd, SOL_SOCKET, SO_PASSCRED, &enabled, sizeof(enabled)) == 0,
       "Stage18 start credentials unavailable");
  const auto current = clock_read(CLOCK_MONOTONIC);
  need(current < deadline, "Stage18 startup deadline expired");
  const auto ms = (deadline - current) / 1000000U +
                  ((deadline - current) % 1000000U != 0U ? 1U : 0U);
  pollfd wait{fd, POLLIN, 0};
  need(::poll(&wait, 1U,
              static_cast<int>(std::min<std::uint64_t>(
                  ms, static_cast<std::uint64_t>(std::numeric_limits<int>::max())))) ==
               1 &&
           (wait.revents & POLLIN) != 0 &&
           (wait.revents & (POLLERR | POLLHUP | POLLNVAL)) == 0,
       "Stage18 start gate unavailable");
  std::array<char, kPilotCheckpointPacketBytes> bytes{};
  alignas(cmsghdr) std::array<unsigned char, 256U> ancillary{};
  iovec vec{bytes.data(), bytes.size()};
  msghdr msg{};
  msg.msg_iov = &vec;
  msg.msg_iovlen = 1U;
  msg.msg_control = ancillary.data();
  msg.msg_controllen = ancillary.size();
  const auto count = ::recvmsg(fd, &msg, MSG_DONTWAIT | MSG_CMSG_CLOEXEC);
  std::size_t creds = 0U;
  bool extra = false;
  for (auto* c = CMSG_FIRSTHDR(&msg); c; c = CMSG_NXTHDR(&msg, c)) {
    if (c->cmsg_level == SOL_SOCKET && c->cmsg_type == SCM_CREDENTIALS &&
        c->cmsg_len == CMSG_LEN(sizeof(ucred))) {
      ++creds;
      const auto* p = reinterpret_cast<const ucred*>(CMSG_DATA(c));
      extra =
          extra || p->pid != parent || p->uid != ::geteuid() || p->gid != ::getegid();
    } else {
      extra = true;
      if (c->cmsg_level == SOL_SOCKET && c->cmsg_type == SCM_RIGHTS &&
          c->cmsg_len >= CMSG_LEN(0U))
        for (std::size_t i = 0U; i < (c->cmsg_len - CMSG_LEN(0U)) / sizeof(int); ++i)
          static_cast<void>(::close(reinterpret_cast<const int*>(CMSG_DATA(c))[i]));
    }
  }
  need(count > 0 && !extra && creds == 1U &&
           (msg.msg_flags & (MSG_TRUNC | MSG_CTRUNC)) == 0,
       "Stage18 start grant credentials/truncation differ");
  const auto g = parse({bytes.data(), static_cast<std::size_t>(count)});
  in::fields(g, {"schema_version", "program_scope_sha256", "native_pid",
                 "deadline_monotonic_ns", "execution_admitted"});
  need(in::text(g, "schema_version") == "cpu-prefetch-stage18-native-start-grant/1" &&
           hash(g, "program_scope_sha256") == program &&
           in::number(g, "native_pid") == static_cast<std::uint64_t>(::getpid()) &&
           in::number(g, "deadline_monotonic_ns") == deadline,
       "Stage18 start grant binding differs");
  boolean(g, "execution_admitted", true);
  const auto received = clock_read(CLOCK_MONOTONIC);
  need(received >= current && received < deadline,
       "Stage18 start grant late/regressed");
}
} // namespace

auto LinuxPilotNativeWorkerOperations::execute(
    PilotNativeSessionInput input, const PilotNativeSessionChannels& channels,
    PilotEncodedCustodyBinding binding, stage17::ArtifactSink& sink)
    -> protocol::Result<PilotNativeSessionResult> {
  return run_encoded_native_pilot_session(std::move(input), channels,
                                          std::move(binding), sink);
}
auto run_pilot_native_worker(int argc, char** argv,
                             PilotNativeWorkerOperations& operations) -> int {
  need(argc == 9, "Stage18 fixed worker argument count differs");
  const bool demo = std::string_view(argv[1]) == "--execute-stage18-demo360-v1";
  const auto profile = demo ? kDemoNativeWorkerProfile : kPilotNativeWorkerProfile;
  const auto expected_policy =
      demo ? std::string_view(
                 "7e221cd4b3c588eac0bbfbef3040ca30b4ae1f38b3c313b3a7156b4c5dae0f4f")
           : policy_sha;
  const auto expected_governance =
      demo ? std::string_view(
                 "e207aeea5826bab47edacd5168edd5195a7a5c3fe858d28445ef0956659212e7")
           : governance_sha;
  need((demo || std::string_view(argv[1]) == "--execute-stage18-qhcb8-v1") &&
           std::string_view(argv[2]) == "--request-fd" &&
           std::string_view(argv[4]) == "--context-fd" &&
           std::string_view(argv[6]) == "--output-dir-fd" &&
           std::string_view(argv[8]) == "--fixed-dispatch-end",
       "Stage18 fixed worker argv differs");
  const int request_fd = argument(argv[3]), context_fd = argument(argv[5]),
            output_fd = argument(argv[7]);
  need(std::set<int>{request_fd, context_fd, output_fd}.size() == 3U,
       "Stage18 inherited descriptors alias");
  const auto request_raw = sealed(request_fd, maximum_request),
             context_raw = sealed(context_fd, maximum_context);
  const O request = parse(request_raw), context = parse(context_raw);
  in::fields(request, {"schema_version", "profile", "source_revision", "worker_sha256",
                       "worker_size_bytes", "synthetic_test_only", "session", "custody",
                       "sink_limits"});
  in::fields(context,
             {"schema_version", "request_sha256", "execution_admission_sha256",
              "readiness_scope", "issued_at_epoch_seconds", "expires_at_epoch_seconds",
              "boot_id", "output_directory", "channels", "program_scope",
              "startup_deadline_monotonic_ns", "synthetic_test_only"});
  need(in::text(request, "schema_version") ==
               "cpu-prefetch-stage18-native-worker-request/1" &&
           in::text(request, "profile") == profile &&
           in::text(context, "schema_version") ==
               "cpu-prefetch-stage18-native-worker-context/1" &&
           in::text(context, "readiness_scope") ==
               (demo ? "D463-DEMO360-SCOPED-READY-v1"
                     : "D402-QHCB8-PILOT-SCOPED-READY-v1") &&
           hash(context, "request_sha256") == digest(request_raw),
       "Stage18 exact request/profile/readiness differs");
  boolean(request, "synthetic_test_only", operations.synthetic_test_only());
  boolean(context, "synthetic_test_only", operations.synthetic_test_only());
  const auto self = stage17::inspect_s180_executable();
  need(self.has_value(), "Stage18 self image unavailable");
  need(hash(request, "worker_sha256") == self.value().sha256 &&
           in::number(request, "worker_size_bytes") == self.value().size_bytes,
       "Stage18 actual executable differs");
  const auto build = foundation::repository_info();
  need(in::text(request, "source_revision") == build.source_revision &&
           (operations.synthetic_test_only() || !build.source_dirty),
       "Stage18 exact clean source required");
  const auto actual_boot = boot();
  need(in::text(context, "boot_id") == actual_boot, "Stage18 boot differs");
  const auto& s = in::object(request, "session");
  in::fields(s, {"family_input", "declaration", "scope", "window", "family_id",
                 "requested_boot_id", "budgets"});
  auto family = ExactPilotFamily::parse(in::object(s, "family_input"));
  need(family.has_value(), "Stage18 exact family malformed");
  need(family.value()->profile() == (demo ? PilotFamilyProfile::exploratory_demo360
                                          : PilotFamilyProfile::full_qhcb8),
       "Stage18 fixed entry/family profiles differ");
  const auto family_shape = family.value()->shape();
  const auto sc = scope(in::object(s, "scope"));
  const auto& w = in::object(s, "window");
  in::fields(w, {"session_id", "declaration_sha256", "exact_request_sha256",
                 "start_monotonic_ns", "end_monotonic_ns", "prospective_runtime_ns"});
  PilotSessionWindow window{
      in::text(w, "session_id"),         hash(w, "declaration_sha256"),
      hash(w, "exact_request_sha256"),   in::number(w, "start_monotonic_ns"),
      in::number(w, "end_monotonic_ns"), in::number(w, "prospective_runtime_ns")};
  need(window.start_monotonic_ns == sc.window_start_monotonic_ns &&
           window.end_monotonic_ns == sc.window_end_monotonic_ns &&
           window.end_monotonic_ns > window.start_monotonic_ns &&
           window.end_monotonic_ns - window.start_monotonic_ns ==
               family_shape.operational_cap_ns &&
           in::text(s, "requested_boot_id") == actual_boot,
       "Stage18 original window/boot differs");
  const auto& output = in::object(context, "output_directory");
  in::fields(output, {"device", "inode"});
  struct stat dir{};
  need(::fstat(output_fd, &dir) == 0 && S_ISDIR(dir.st_mode) &&
           dir.st_uid == ::geteuid() && (dir.st_mode & 0077) == 0 &&
           in::number(output, "device") == dir.st_dev &&
           in::number(output, "inode") == dir.st_ino,
       "Stage18 output identity differs");
  const auto& channel = in::object(context, "channels");
  in::fields(channel, {"source_descriptor", "checkpoint_descriptor", "start_descriptor",
                       "controller_pid"});
  const int source_fd = descriptor(in::number(channel, "source_descriptor")),
            checkpoint_fd = descriptor(in::number(channel, "checkpoint_descriptor")),
            start_fd = descriptor(in::number(channel, "start_descriptor"));
  need(in::number(channel, "controller_pid") ==
               static_cast<std::uint64_t>(::getppid()) &&
           ::getppid() > 1 &&
           std::set<int>{request_fd, context_fd, output_fd, source_fd, checkpoint_fd,
                         start_fd}
                   .size() == 6U,
       "Stage18 parent/channel descriptors differ");
  const auto& custody = in::object(request, "custody");
  in::fields(custody,
             {"store_scope_sha256", "storage_policy_sha256", "governance_sha256"});
  need(hash(custody, "storage_policy_sha256") == expected_policy &&
           hash(custody, "governance_sha256") == expected_governance,
       "Stage18 accepted custody/governance differs");
  const auto& program = in::object(context, "program_scope");
  in::fields(program,
             {"schema_version", "session_id", "declaration_sha256",
              "exact_request_sha256", "source_bank_report_sha256", "source_revision",
              "worker_sha256", "storage_policy_sha256", "governance_sha256",
              "namespace_id", "family_id", "requested_boot_id",
              "window_start_monotonic_ns", "window_end_monotonic_ns",
              "output_directory", "budgets_sha256", "sink_limits_sha256"});
  need(in::text(program, "schema_version") ==
               "cpu-prefetch-stage18-native-program-scope/1" &&
           digest(canonical(program)) == sc.program_scope_sha256 &&
           in::text(program, "session_id") == sc.session_id &&
           hash(program, "declaration_sha256") == sc.declaration_sha256 &&
           hash(program, "exact_request_sha256") == sc.exact_request_sha256 &&
           hash(program, "source_bank_report_sha256") == sc.source_bank_report_sha256 &&
           in::text(program, "source_revision") == build.source_revision &&
           hash(program, "worker_sha256") == self.value().sha256 &&
           hash(program, "storage_policy_sha256") == expected_policy &&
           hash(program, "governance_sha256") == expected_governance &&
           !in::text(program, "namespace_id").empty() &&
           in::text(program, "namespace_id").size() <= 256U &&
           in::text(program, "family_id") == in::text(s, "family_id") &&
           in::text(program, "requested_boot_id") == actual_boot &&
           in::number(program, "window_start_monotonic_ns") ==
               window.start_monotonic_ns &&
           in::number(program, "window_end_monotonic_ns") == window.end_monotonic_ns &&
           in::object(program, "output_directory") == output &&
           hash(program, "budgets_sha256") ==
               digest(canonical(in::object(s, "budgets"))) &&
           hash(program, "sink_limits_sha256") ==
               digest(canonical(in::object(request, "sink_limits"))),
       "Stage18 complete program scope differs");
  const auto current = clock_read(CLOCK_MONOTONIC),
             startup = in::number(context, "startup_deadline_monotonic_ns");
  need(window.start_monotonic_ns <= current && current < startup &&
           startup <= window.end_monotonic_ns &&
           window.prospective_runtime_ns <= window.end_monotonic_ns - current,
       "Stage18 original startup/runtime window unavailable");
  need(stage17::s180_epoch_authority_covers_window(
           {in::number(context, "issued_at_epoch_seconds"),
            in::number(context, "expires_at_epoch_seconds"),
            clock_read(CLOCK_REALTIME) / 1000000000U,
            window.end_monotonic_ns - current}),
       "Stage18 admission epoch cannot cover original window");
  const auto& sl = in::object(request, "sink_limits");
  in::fields(sl, {"maximum_artifact_bytes", "total_bytes", "maximum_files",
                  "reserve_bytes", "deadline_monotonic_ns"});
  PilotDirectorySinkLimits sink_limits{
      in::number(sl, "maximum_artifact_bytes"), in::number(sl, "total_bytes"),
      in::number(sl, "maximum_files"), in::number(sl, "reserve_bytes"),
      in::number(sl, "deadline_monotonic_ns")};
  auto input = PilotNativeSessionInput{family.value(),
                                       in::object(s, "declaration"),
                                       sc,
                                       window,
                                       in::text(s, "family_id"),
                                       in::text(s, "requested_boot_id"),
                                       budgets(in::object(s, "budgets"))};
  need(sink_limits.deadline_monotonic_ns == window.end_monotonic_ns &&
           sink_limits.maximum_files >= family_shape.captures * 9U + 2U &&
           sink_limits.total_bytes >= maximum_entry &&
           input.budgets.total_output_bytes <= sink_limits.total_bytes - maximum_entry,
       "Stage18 complete native sink budget differs");
  auto output_sink = PilotDirectorySink::create_serialized(output_fd, sink_limits);
  need(output_sink.has_value(), "Stage18 private empty output unavailable");
  PilotNativeSessionChannels channels{source_fd,
                                      checkpoint_fd,
                                      ::getppid(),
                                      {request_fd, context_fd, output_fd, start_fd}};
  PilotEncodedCustodyBinding binding{hash(custody, "store_scope_sha256"),
                                     hash(context, "execution_admission_sha256")};
  {
    auto checked = native_session_detail::Journal::create_encoded(
        input, channels, binding, *output_sink.value());
    if (!checked)
      throw std::invalid_argument(
          "Stage18 cold native input/channel preflight failed: " +
          checked.errors().front().message.substr(0U, 1024U));
  }
  O entry{{"schema_version", text("cpu-prefetch-stage18-native-worker-entry/1")},
          {"profile", text(profile)},
          {"request_sha256", text(digest(request_raw))},
          {"context_sha256", text(digest(context_raw))},
          {"program_scope_sha256", text(sc.program_scope_sha256)},
          {"execution_admission_sha256", text(binding.execution_admission_sha256)},
          {"store_scope_sha256", text(binding.store_scope_sha256)},
          {"source_revision", text(build.source_revision)},
          {"observed_worker_sha256", text(self.value().sha256)},
          {"observed_worker_size_bytes", number(self.value().size_bytes)},
          {"observed_boot_id", text(actual_boot)},
          {"observed_native_pid", number(static_cast<std::uint64_t>(::getpid()))},
          {"observed_controller_pid", number(static_cast<std::uint64_t>(::getppid()))},
          {"observed_output_directory", V(output)},
          {"synthetic_test_only", V(operations.synthetic_test_only())},
          {"waiting_for_parent_start_grant", V(true)},
          {"admission_signature_verified_by_worker", V(false)},
          {"native_process_exit_verified", V(false)},
          {"final_custody_verified", V(false)},
          {"execution_authority", V(false)}};
  const auto raw = canonical(entry);
  need(raw.size() <= maximum_entry, "Stage18 entry record budget exceeded");
  const auto bytes = std::as_bytes(std::span(raw));
  auto published =
      output_sink.value()->publish({"STAGE18_NATIVE_WORKER_ENTRY",
                                    "cpu-prefetch-stage18-native-worker-entry/1",
                                    "application/json",
                                    "s18-native-worker-entry.json",
                                    {bytes.begin(), bytes.end()}});
  need(published.has_value(), "Stage18 entry record not durable");
  grant(start_fd, channels.controller_pid, sc.program_scope_sha256, startup);
  auto result = operations.execute(std::move(input), channels, std::move(binding),
                                   *output_sink.value());
  need(result.has_value(), "Stage18 native execution did not retain a result");
  const auto& r = result.value().session;
  O summary{{"schema_version", text("cpu-prefetch-stage18-native-worker-return/1")},
            {"stop", number(static_cast<std::uint64_t>(r.stop))},
            {"attempted", number(r.attempted)},
            {"completed", number(r.completed)},
            {"retained", number(r.retained)},
            {"analyzed", number(r.analyzed)},
            {"restoration_verified", V(r.restoration_verified)},
            {"cleanup_verified", V(r.cleanup_verified)},
            {"final_publication_succeeded", V(r.final_publication_succeeded)},
            {"synthetic_test_only", V(operations.synthetic_test_only())},
            {"native_process_exit_verified", V(false)},
            {"final_custody_verified", V(false)},
            {"execution_authority", V(false)}};
  std::cout << canonical(summary) << '\n';
  need(static_cast<bool>(std::cout), "Stage18 return summary write failed");
  return r.stop == PilotSessionStop::complete && r.restoration_verified &&
                 r.cleanup_verified && r.final_publication_succeeded &&
                 result.value().ledger.has_value() &&
                 !result.value().unconfirmed_write_may_exist
             ? 0
             : 1;
}
} // namespace cpu_prefetch::runner::stage18
