#include "cpu_prefetch/runner/stage18_source_channel.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include "stage17_formal_input_detail.hpp"
#include <array>
#include <climits>
#include <fcntl.h>
#include <poll.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/un.h>
#include <unistd.h>
#include <utility>

namespace cpu_prefetch::runner::stage18 {
namespace {
namespace input = stage17::formal_input_detail;
using V = protocol::json::Value;
using O = V::Object;
void need(bool ok, const char* message) {
  if (!ok)
    throw std::invalid_argument(message);
}
auto hash(std::string_view s) -> bool {
  return s.size() == 64U && std::ranges::all_of(s, [](char c) {
           return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f');
         });
}
auto text(std::string_view s) -> V { return V(std::string(s)); }
auto number(std::uint64_t n) -> V {
  return V(protocol::json::Number{protocol::json::Number::Kind::unsigned_integer,
                                  std::to_string(n), n});
}
auto canonical(O value) -> std::string {
  auto encoded = protocol::json::canonicalize(V(std::move(value)));
  need(encoded.has_value(), "Stage18 source encoding failed");
  return encoded.value();
}
void no_authority(const O& value) {
  const auto* observed = input::member(value, "execution_authority").as_bool();
  need(observed != nullptr && !*observed, "Stage18 source packet grants authority");
}
auto now() -> std::uint64_t {
  timespec t{};
  need(::clock_gettime(CLOCK_MONOTONIC, &t) == 0 && t.tv_sec >= 0 && t.tv_nsec >= 0 &&
           t.tv_nsec < 1'000'000'000,
       "Stage18 source clock unavailable");
  const auto sec = static_cast<std::uint64_t>(t.tv_sec);
  const auto ns = static_cast<std::uint64_t>(t.tv_nsec);
  need(sec <= (std::numeric_limits<std::uint64_t>::max() - ns) / 1'000'000'000U,
       "Stage18 source clock overflow");
  return sec * 1'000'000'000U + ns;
}
void peer(int fd, int controller) {
  need(fd > 2 && controller > 0, "Stage18 source descriptor/controller invalid");
  int type = 0;
  socklen_t length = sizeof(type);
  need(::getsockopt(fd, SOL_SOCKET, SO_TYPE, &type, &length) == 0 &&
           length == sizeof(type) && type == SOCK_SEQPACKET,
       "Stage18 source channel must be SOCK_SEQPACKET");
  sockaddr_un address{};
  length = sizeof(address);
  need(::getsockname(fd, reinterpret_cast<sockaddr*>(&address), &length) == 0 &&
           address.sun_family == AF_UNIX,
       "Stage18 source channel must be local");
  ucred credentials{};
  length = sizeof(credentials);
  need(::getsockopt(fd, SOL_SOCKET, SO_PEERCRED, &credentials, &length) == 0 &&
           length == sizeof(credentials) && credentials.pid == controller &&
           credentials.uid == ::geteuid() && credentials.gid == ::getegid(),
       "Stage18 source peer credentials differ");
}
struct Packet final {
  std::string raw;
  std::vector<int> descriptors;
  Packet() = default;
  Packet(const Packet&) = delete;
  auto operator=(const Packet&) -> Packet& = delete;
  Packet(Packet&& other) noexcept
      : raw(std::move(other.raw)), descriptors(std::exchange(other.descriptors, {})) {}
  ~Packet() noexcept {
    for (const int fd : descriptors)
      static_cast<void>(::close(fd));
  }
  void close() {
    bool ok = true;
    for (const int fd : std::exchange(descriptors, {}))
      if (::close(fd) != 0)
        ok = false;
    need(ok, "Stage18 transferred descriptor close failed");
  }
};
struct ReceiveRequest final {
  int fd;
  std::size_t expected;
  int controller_pid;
};
auto receive(ReceiveRequest request) -> Packet {
  const auto [fd, expected, controller_pid] = request;
  Packet packet;
  // Reserve before recvmsg so adopting installed descriptors cannot allocate.
  packet.descriptors.reserve(80U);
  std::array<char, kPilotSourcePacketBytes> bytes{};
  alignas(cmsghdr) std::array<unsigned char,
                              CMSG_SPACE(64U * sizeof(int)) + CMSG_SPACE(sizeof(ucred))>
      ancillary{};
  iovec vector{bytes.data(), bytes.size()};
  msghdr message{};
  message.msg_iov = &vector;
  message.msg_iovlen = 1U;
  message.msg_control = ancillary.data();
  message.msg_controllen = ancillary.size();
  const auto count = ::recvmsg(fd, &message, MSG_DONTWAIT | MSG_CMSG_CLOEXEC);
  bool malformed = false;
  std::size_t rights = 0U, credentials = 0U;
  for (auto* c = CMSG_FIRSTHDR(&message); c != nullptr; c = CMSG_NXTHDR(&message, c)) {
    if (c->cmsg_level == SOL_SOCKET && c->cmsg_type == SCM_CREDENTIALS &&
        c->cmsg_len == CMSG_LEN(sizeof(ucred))) {
      ++credentials;
      const auto* observed = reinterpret_cast<const ucred*>(CMSG_DATA(c));
      malformed = malformed || observed->pid != controller_pid ||
                  observed->uid != ::geteuid() || observed->gid != ::getegid();
      continue;
    }
    if (c->cmsg_level != SOL_SOCKET || c->cmsg_type != SCM_RIGHTS ||
        c->cmsg_len < CMSG_LEN(0U)) {
      malformed = true;
      continue;
    }
    ++rights;
    const auto size = c->cmsg_len - CMSG_LEN(0U);
    malformed = malformed || size % sizeof(int) != 0U;
    const auto* descriptors = reinterpret_cast<const int*>(CMSG_DATA(c));
    for (std::size_t i = 0U; i < size / sizeof(int); ++i)
      packet.descriptors.push_back(descriptors[i]);
  }
  need(count > 0 && static_cast<std::size_t>(count) <= bytes.size() &&
           (message.msg_flags & (MSG_TRUNC | MSG_CTRUNC)) == 0 && !malformed &&
           packet.descriptors.size() == expected && credentials == 1U &&
           rights == (expected == 0U ? 0U : 1U),
       "Stage18 source packet empty, truncated or wrong descriptors");
  packet.raw.assign(bytes.data(), static_cast<std::size_t>(count));
  return packet;
}
auto parse(const std::string& raw) -> O {
  auto parsed = protocol::json::parse(raw);
  need(parsed.has_value() && parsed.value().as_object() != nullptr,
       "Stage18 source packet is not an object");
  const auto& result = *parsed.value().as_object();
  need(canonical(result) == raw, "Stage18 source packet is not canonical");
  return result;
}
void descriptor(const O& row, int fd) {
  struct stat info{};
  const auto offset = ::lseek(fd, 0, SEEK_CUR);
  const auto flags = ::fcntl(fd, F_GETFD);
  need(fd > 2 && ::fstat(fd, &info) == 0 && info.st_size >= 0 && offset >= 0 &&
           flags >= 0 && (flags & FD_CLOEXEC) != 0 &&
           static_cast<std::uint64_t>(info.st_dev) == input::number(row, "device") &&
           static_cast<std::uint64_t>(info.st_ino) == input::number(row, "inode") &&
           static_cast<std::uint64_t>(info.st_size) ==
               input::number(row, "size_bytes") &&
           static_cast<std::uint64_t>(offset) == input::number(row, "offset_bytes"),
       "Stage18 transferred descriptor identity/extent/offset differs");
}
} // namespace
struct PilotSourceChannel::State final {
  PilotCheckpointChannelContext context;
  PilotFamilyProfile profile{PilotFamilyProfile::full_qhcb8};
  int fd{-1};
  std::uint64_t ordinal{0U};
  std::optional<std::uint64_t> last_monotonic_ns;
  bool stopped{false}, failed{false};
  ~State() noexcept {
    if (fd >= 0)
      static_cast<void>(::close(fd));
  }
  auto window(std::uint64_t deadline) -> std::uint64_t {
    const auto current = now();
    need((!last_monotonic_ns || current >= *last_monotonic_ns) &&
             current >= context.scope.window_start_monotonic_ns && current < deadline &&
             deadline <= context.scope.window_end_monotonic_ns,
         "Stage18 source original window/deadline differs");
    last_monotonic_ns = current;
    return current;
  }
  struct Readiness final {
    short event;
    std::uint64_t deadline;
  };
  void ready(Readiness request) {
    const auto [event, deadline] = request;
    const auto remaining = deadline - window(deadline);
    const auto ms = remaining / 1'000'000U + (remaining % 1'000'000U != 0U ? 1U : 0U);
    pollfd item{fd, event, 0};
    need(::poll(&item, 1U, static_cast<int>(std::min<std::uint64_t>(ms, INT_MAX))) ==
                 1 &&
             (item.revents & event) != 0 &&
             (item.revents & (POLLERR | POLLHUP | POLLNVAL)) == 0,
         "Stage18 source channel unavailable, interrupted or timed out");
    static_cast<void>(window(deadline));
  }
  void send(O value, std::uint64_t deadline) {
    const auto raw = canonical(std::move(value));
    need(raw.size() <= kPilotSourcePacketBytes, "Stage18 source packet exceeds bound");
    peer(fd, context.controller_pid);
    ready({.event = POLLOUT, .deadline = deadline});
    need(::send(fd, raw.data(), raw.size(), MSG_DONTWAIT | MSG_NOSIGNAL) ==
             static_cast<ssize_t>(raw.size()),
         "Stage18 source packet not sent atomically");
  }
};
PilotSourceChannel::PilotSourceChannel(std::unique_ptr<State> s)
    : state_(std::move(s)) {}
PilotSourceChannel::~PilotSourceChannel() noexcept = default;
auto PilotSourceChannel::profile() const noexcept -> PilotFamilyProfile {
  return state_->profile;
}
auto PilotSourceChannel::create(PilotCheckpointChannelContext context)
    -> protocol::Result<std::shared_ptr<PilotSourceChannel>> {
  return create_profile(std::move(context), PilotFamilyProfile::full_qhcb8);
}
auto PilotSourceChannel::create_demo(PilotCheckpointChannelContext context)
    -> protocol::Result<std::shared_ptr<PilotSourceChannel>> {
  return create_profile(std::move(context), PilotFamilyProfile::exploratory_demo360);
}
auto PilotSourceChannel::create_profile(PilotCheckpointChannelContext context,
                                        PilotFamilyProfile profile)
    -> protocol::Result<std::shared_ptr<PilotSourceChannel>> {
  try {
    const auto& s = context.scope;
    need(!s.session_id.empty() && s.session_id.size() <= 256U &&
             hash(s.declaration_sha256) && hash(s.exact_request_sha256) &&
             hash(s.program_scope_sha256) && hash(s.source_bank_report_sha256) &&
             s.window_start_monotonic_ns < s.window_end_monotonic_ns &&
             s.window_end_monotonic_ns - s.window_start_monotonic_ns ==
                 pilot_family_shape(profile).operational_cap_ns,
         "Stage18 source scope malformed");
    peer(context.descriptor, context.controller_pid);
    auto state = std::make_unique<State>();
    state->profile = profile;
    state->context = std::move(context);
    state->fd = ::fcntl(state->context.descriptor, F_DUPFD_CLOEXEC, 3);
    need(state->fd > 2, "Stage18 source channel duplication failed");
    const int enabled = 1;
    need(::setsockopt(state->fd, SOL_SOCKET, SO_PASSCRED, &enabled, sizeof(enabled)) ==
             0,
         "Stage18 source per-message credentials unavailable");
    static_cast<void>(state->window(state->context.scope.window_end_monotonic_ns));
    peer(state->fd, state->context.controller_pid);
    return protocol::Result<std::shared_ptr<PilotSourceChannel>>::success(
        std::shared_ptr<PilotSourceChannel>(new PilotSourceChannel(std::move(state))));
  } catch (const std::exception& e) {
    return protocol::Result<std::shared_ptr<PilotSourceChannel>>::failure(
        {protocol::ErrorCategory::cross_field, "$stage18/source-channel",
         "S18-SOURCE-CHANNEL", e.what()});
  }
}
auto PilotSourceChannel::acquire(
    std::shared_ptr<const PilotCaptureDefinition> definition,
    PilotCheckpointIdentity incoming_identity, PilotSourceTransferLimits limits,
    std::span<const int> reserved) -> protocol::Result<PilotSourceTransfer> {
  auto& s = *state_;
  const auto identity = std::move(incoming_identity);
  try {
    need(!s.stopped && identity.execution_ordinal == s.ordinal &&
             s.ordinal < pilot_family_shape(s.profile).captures && definition &&
             definition->profile() == s.profile && limits.maximum_vector_bytes > 0U,
         "Stage18 source stream stopped, repeated, incomplete or out of order");
    need(!identity.run_id.empty() && identity.run_id.size() <= 4096U &&
             !identity.warmup_run_id.empty() &&
             identity.warmup_run_id.size() <= 4096U &&
             identity.run_id != identity.warmup_run_id &&
             hash(identity.prospective_capture_sha256),
         "Stage18 source capture identity malformed");
    const auto deadline = limits.deadline_monotonic_ns;
    static_cast<void>(s.window(deadline));
    const auto& scope = s.context.scope;
    const O binding{
        {"session_id", text(scope.session_id)},
        {"declaration_sha256", text(scope.declaration_sha256)},
        {"exact_request_sha256", text(scope.exact_request_sha256)},
        {"program_scope_sha256", text(scope.program_scope_sha256)},
        {"source_bank_report_sha256", text(scope.source_bank_report_sha256)},
        {"window_start_monotonic_ns", number(scope.window_start_monotonic_ns)},
        {"window_end_monotonic_ns", number(scope.window_end_monotonic_ns)},
        {"execution_ordinal", number(s.ordinal)},
        {"run_id", text(identity.run_id)},
        {"warmup_run_id", text(identity.warmup_run_id)},
        {"prospective_capture_sha256", text(identity.prospective_capture_sha256)}};
    s.send({{"schema_version", text("cpu-prefetch-stage18-source-request/1")},
            {"binding", V(binding)},
            {"maximum_vector_bytes", number(limits.maximum_vector_bytes)},
            {"deadline_monotonic_ns", number(deadline)},
            {"execution_authority", V(false)}},
           deadline);
    s.ready({.event = POLLIN, .deadline = deadline});
    auto packet = receive(
        {.fd = s.fd, .expected = 2U, .controller_pid = s.context.controller_pid});
    const auto offer = parse(packet.raw);
    input::fields(offer, {"schema_version", "binding", "maximum_vector_bytes",
                          "deadline_monotonic_ns", "block_ordinal", "context_ordinal",
                          "sources", "execution_authority"});
    no_authority(offer);
    need(
        input::text(offer, "schema_version") == "cpu-prefetch-stage18-source-offer/1" &&
            input::object(offer, "binding") == binding &&
            input::number(offer, "deadline_monotonic_ns") == deadline &&
            input::number(offer, "block_ordinal") == definition->block_ordinal() &&
            input::number(offer, "context_ordinal") == definition->context_ordinal() &&
            input::number(offer, "maximum_vector_bytes") > 0U &&
            input::number(offer, "maximum_vector_bytes") <= limits.maximum_vector_bytes,
        "Stage18 source offer binding/budget/context differs");
    PilotSourcePairPlan plan{definition->block_ordinal(),
                             definition->context_ordinal(),
                             {},
                             input::number(offer, "maximum_vector_bytes"),
                             deadline};
    plan.profile = definition->profile();
    const auto& rows = input::array(offer, "sources", 2U);
    V::Array loaded;
    for (std::size_t i = 0U; i < 2U; ++i) {
      need(rows[i].as_object() != nullptr, "Stage18 source offer row is not an object");
      const auto& row = *rows[i].as_object();
      input::fields(row, {"phase", "source_ordinal", "artifact_id", "canonical_sha256",
                          "offered_count", "origin_ticks", "horizon_ticks", "device",
                          "inode", "size_bytes", "offset_bytes"});
      need(input::text(row, "phase") == (i == 0U ? "warmup" : "measurement") &&
               input::number(row, "source_ordinal") ==
                   plan.block_ordinal * 36U + plan.context_ordinal * 2U + i,
           "Stage18 source phase/ordinal differs");
      descriptor(row, packet.descriptors[i]);
      plan.phases[i] = {
          input::text(row, "artifact_id"),     input::text(row, "canonical_sha256"),
          input::number(row, "offered_count"), input::number(row, "origin_ticks"),
          input::number(row, "horizon_ticks"), packet.descriptors[i]};
    }
    std::vector<int> protected_fds(reserved.begin(), reserved.end());
    protected_fds.push_back(s.fd);
    auto capture = prepare_pilot_capture(std::move(definition), plan, protected_fds);
    need(capture.has_value(), "Stage18 original sealed source loading failed");
    for (std::size_t i = 0U; i < 2U; ++i) {
      const auto& row = *rows[i].as_object();
      descriptor(row, packet.descriptors[i]);
      auto summary = row;
      const auto& values = capture.value().sources_->deadlines[i];
      summary.emplace("loaded_count", number(values.size()));
      summary.emplace("first_deadline",
                      values.empty() ? V(nullptr) : number(values.front()));
      summary.emplace("last_deadline",
                      values.empty() ? V(nullptr) : number(values.back()));
      summary.emplace("descriptor_closed", V(true));
      loaded.emplace_back(V(std::move(summary)));
    }
    const auto digest =
        workload::sha256(std::as_bytes(std::span(packet.raw.data(), packet.raw.size())))
            .hex();
    packet.close();
    s.send({{"schema_version", text("cpu-prefetch-stage18-source-loaded/1")},
            {"binding", V(binding)},
            {"deadline_monotonic_ns", number(deadline)},
            {"transfer_sha256", text(digest)},
            {"sources", V(loaded)},
            {"execution_authority", V(false)}},
           deadline);
    s.ready({.event = POLLIN, .deadline = deadline});
    auto released = receive(
        {.fd = s.fd, .expected = 0U, .controller_pid = s.context.controller_pid});
    const auto response = parse(released.raw);
    input::fields(response,
                  {"schema_version", "binding", "deadline_monotonic_ns",
                   "transfer_sha256", "source_pair_released", "execution_authority"});
    no_authority(response);
    const auto* complete = input::member(response, "source_pair_released").as_bool();
    need(input::text(response, "schema_version") ==
                 "cpu-prefetch-stage18-source-released/1" &&
             input::object(response, "binding") == binding &&
             input::number(response, "deadline_monotonic_ns") == deadline &&
             input::text(response, "transfer_sha256") == digest &&
             complete != nullptr && *complete,
         "Stage18 parent source release differs");
    peer(s.fd, s.context.controller_pid);
    static_cast<void>(s.window(deadline));
    ++s.ordinal;
    s.stopped = s.ordinal == pilot_family_shape(s.profile).captures;
    return protocol::Result<PilotSourceTransfer>::success(
        {capture.value(),
         {{"schema_version",
           text("cpu-prefetch-stage18-source-transfer-native-proof/1")},
          {"binding", V(binding)},
          {"transfer_sha256", text(digest)},
          {"sources", V(std::move(loaded))},
          {"owned_capture_prepared", V(true)},
          {"original_descriptors_closed", V(true)},
          {"parent_release_observed", V(true)},
          {"accepted_generation_verified", V(false)},
          {"hardware_access_performed", V(false)},
          {"native_capture_executed", V(false)},
          {"execution_authority", V(false)},
          {"phase18_authority", V(false)}}});
  } catch (const std::exception& e) {
    s.stopped = s.failed = true;
    static_cast<void>(::shutdown(s.fd, SHUT_RDWR));
    return protocol::Result<PilotSourceTransfer>::failure(
        {protocol::ErrorCategory::cross_field, "$stage18/source-channel",
         "S18-SOURCE-TRANSFER", e.what()});
  }
}
auto PilotSourceChannel::stopped() const noexcept -> bool { return state_->stopped; }
auto PilotSourceChannel::failed() const noexcept -> bool { return state_->failed; }
auto PilotSourceChannel::next_ordinal() const noexcept -> std::uint64_t {
  return state_->ordinal;
}
auto PilotSourceChannel::reserved_descriptor() const noexcept -> int {
  return state_->fd;
}
} // namespace cpu_prefetch::runner::stage18
