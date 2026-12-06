#include "cpu_prefetch/runner/stage18_checkpoint_channel.hpp"
#include "stage17_formal_input_detail.hpp"
#include <array>
#include <climits>
#include <fcntl.h>
#include <poll.h>
#include <sys/socket.h>
#include <sys/un.h>
#include <unistd.h>

namespace cpu_prefetch::runner::stage18 {
namespace {
namespace input = stage17::formal_input_detail;
using V = protocol::json::Value;
using O = V::Object;
void need(bool ok, const char* message) {
  if (!ok)
    throw std::invalid_argument(message);
}
auto hexadecimal(std::string_view s, std::size_t width) -> bool {
  return s.size() == width && std::ranges::all_of(s, [](char c) {
           return (c >= '0' && c <= '9') || (c >= 'a' && c <= 'f');
         });
}
auto hash(std::string_view s) -> bool { return hexadecimal(s, 64U); }
auto text(std::string_view s) -> V { return V(std::string(s)); }
auto number(std::uint64_t n) -> V {
  return V(protocol::json::Number{protocol::json::Number::Kind::unsigned_integer,
                                  std::to_string(n), n});
}
auto canonical(O value) -> std::string {
  auto encoded = protocol::json::canonicalize(V(std::move(value)));
  need(encoded.has_value(), "Stage18 checkpoint encoding failed");
  return encoded.value();
}
void false_field(const O& value, std::string_view field) {
  const auto* observed = input::member(value, field).as_bool();
  need(observed != nullptr && !*observed, "Stage18 acknowledgement grants authority");
}
auto outcome(const PilotCaptureOutcome& o) -> O {
  return {{"native_complete", V(o.native_complete)},
          {"measurement_offered", number(o.measurement_offered)},
          {"measurement_accepted", number(o.measurement_accepted)},
          {"measurement_full", number(o.measurement_full)}};
}
auto parsed_outcome(const O& value) -> PilotCaptureOutcome {
  input::fields(value, {"native_complete", "measurement_offered",
                        "measurement_accepted", "measurement_full"});
  const auto* complete = input::member(value, "native_complete").as_bool();
  need(complete != nullptr && *complete, "Stage18 analysis is incomplete");
  PilotCaptureOutcome o{true, input::number(value, "measurement_offered"),
                        input::number(value, "measurement_accepted"),
                        input::number(value, "measurement_full")};
  need(o.measurement_offered > 0U && o.measurement_full <= o.measurement_offered &&
           o.measurement_accepted == o.measurement_offered - o.measurement_full,
       "Stage18 analyzed count equation differs");
  return o;
}
auto now() -> std::uint64_t {
  timespec t{};
  need(::clock_gettime(CLOCK_MONOTONIC, &t) == 0 && t.tv_sec >= 0 && t.tv_nsec >= 0 &&
           t.tv_nsec < 1'000'000'000,
       "Stage18 checkpoint clock unavailable");
  const auto sec = static_cast<std::uint64_t>(t.tv_sec);
  const auto ns = static_cast<std::uint64_t>(t.tv_nsec);
  need(sec <= (std::numeric_limits<std::uint64_t>::max() - ns) / 1'000'000'000U,
       "Stage18 checkpoint clock overflow");
  return sec * 1'000'000'000U + ns;
}
void peer(int fd, int controller) {
  need(fd > 2 && controller > 0, "Stage18 channel descriptor/controller invalid");
  int type = 0;
  socklen_t length = sizeof(type);
  need(::getsockopt(fd, SOL_SOCKET, SO_TYPE, &type, &length) == 0 &&
           length == sizeof(type) && type == SOCK_SEQPACKET,
       "Stage18 channel must be SOCK_SEQPACKET");
  sockaddr_un address{};
  length = sizeof(address);
  need(::getsockname(fd, reinterpret_cast<sockaddr*>(&address), &length) == 0 &&
           address.sun_family == AF_UNIX,
       "Stage18 channel must be local");
  ucred credentials{};
  length = sizeof(credentials);
  need(::getsockopt(fd, SOL_SOCKET, SO_PEERCRED, &credentials, &length) == 0 &&
           length == sizeof(credentials) && credentials.pid == controller &&
           credentials.uid == ::geteuid() && credentials.gid == ::getegid(),
       "Stage18 channel peer credentials differ");
}
struct ReceiveContext final {
  int fd, controller_pid;
};
auto receive(ReceiveContext request) -> std::string {
  const auto [fd, controller_pid] = request;
  std::array<char, kPilotCheckpointPacketBytes> bytes{};
  alignas(cmsghdr) std::array<unsigned char, 256U> ancillary{};
  iovec vector{bytes.data(), bytes.size()};
  msghdr message{};
  message.msg_iov = &vector;
  message.msg_iovlen = 1U;
  message.msg_control = ancillary.data();
  message.msg_controllen = ancillary.size();
  const auto count = ::recvmsg(fd, &message, MSG_DONTWAIT | MSG_CMSG_CLOEXEC);
  bool unexpected = false;
  std::size_t credentials = 0U;
  for (auto* c = CMSG_FIRSTHDR(&message); c != nullptr; c = CMSG_NXTHDR(&message, c)) {
    if (c->cmsg_level == SOL_SOCKET && c->cmsg_type == SCM_CREDENTIALS &&
        c->cmsg_len == CMSG_LEN(sizeof(ucred))) {
      ++credentials;
      const auto* observed = reinterpret_cast<const ucred*>(CMSG_DATA(c));
      unexpected = unexpected || observed->pid != controller_pid ||
                   observed->uid != ::geteuid() || observed->gid != ::getegid();
      continue;
    }
    unexpected = true;
    if (c->cmsg_level == SOL_SOCKET && c->cmsg_type == SCM_RIGHTS &&
        c->cmsg_len >= CMSG_LEN(0U)) {
      const auto n = (c->cmsg_len - CMSG_LEN(0U)) / sizeof(int);
      const auto* descriptors = reinterpret_cast<const int*>(CMSG_DATA(c));
      for (std::size_t i = 0U; i < n; ++i)
        static_cast<void>(::close(descriptors[i]));
    }
  }
  need(count > 0 && static_cast<std::size_t>(count) <= bytes.size() &&
           (message.msg_flags & (MSG_TRUNC | MSG_CTRUNC)) == 0 && !unexpected &&
           credentials == 1U,
       "Stage18 acknowledgement empty, oversized or descriptor-bearing");
  return {bytes.data(), static_cast<std::size_t>(count)};
}
} // namespace
struct PilotCheckpointChannel::State final {
  PilotCheckpointChannelContext context;
  PilotFamilyProfile profile{PilotFamilyProfile::full_qhcb8};
  std::optional<std::pair<std::string, std::string>> encoded_bindings;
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
         "Stage18 original window/deadline differs");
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
         "Stage18 channel unavailable, interrupted or timed out");
    static_cast<void>(window(deadline));
  }
};
PilotCheckpointChannel::PilotCheckpointChannel(std::unique_ptr<State> s)
    : state_(std::move(s)) {}
PilotCheckpointChannel::~PilotCheckpointChannel() noexcept = default;
auto PilotCheckpointChannel::profile() const noexcept -> PilotFamilyProfile {
  return state_->profile;
}
auto PilotCheckpointChannel::create(PilotCheckpointChannelContext context)
    -> protocol::Result<std::shared_ptr<PilotCheckpointChannel>> {
  return create_profile(std::move(context), PilotFamilyProfile::full_qhcb8);
}
auto PilotCheckpointChannel::create_profile(PilotCheckpointChannelContext context,
                                            PilotFamilyProfile profile)
    -> protocol::Result<std::shared_ptr<PilotCheckpointChannel>> {
  try {
    const auto& s = context.scope;
    need(!s.session_id.empty() && s.session_id.size() <= 256U &&
             hash(s.declaration_sha256) && hash(s.exact_request_sha256) &&
             hash(s.program_scope_sha256) && hash(s.source_bank_report_sha256) &&
             s.window_start_monotonic_ns < s.window_end_monotonic_ns &&
             s.window_end_monotonic_ns - s.window_start_monotonic_ns ==
                 pilot_family_shape(profile).operational_cap_ns,
         "Stage18 channel scope malformed");
    peer(context.descriptor, context.controller_pid);
    auto state = std::make_unique<State>();
    state->profile = profile;
    state->context = std::move(context);
    state->fd = ::fcntl(state->context.descriptor, F_DUPFD_CLOEXEC, 3);
    need(state->fd > 2, "Stage18 channel duplication failed");
    const int enabled = 1;
    need(::setsockopt(state->fd, SOL_SOCKET, SO_PASSCRED, &enabled, sizeof(enabled)) ==
             0,
         "Stage18 checkpoint per-message credentials unavailable");
    static_cast<void>(state->window(state->context.scope.window_end_monotonic_ns));
    peer(state->fd, state->context.controller_pid);
    return protocol::Result<std::shared_ptr<PilotCheckpointChannel>>::success(
        std::shared_ptr<PilotCheckpointChannel>(
            new PilotCheckpointChannel(std::move(state))));
  } catch (const std::exception& e) {
    return protocol::Result<std::shared_ptr<PilotCheckpointChannel>>::failure(
        {protocol::ErrorCategory::cross_field, "$stage18/channel", "S18-CHANNEL",
         e.what()});
  }
}
auto PilotCheckpointChannel::create_encoded(PilotEncodedCheckpointContext context)
    -> protocol::Result<std::shared_ptr<PilotCheckpointChannel>> {
  return create_encoded_profile(std::move(context), PilotFamilyProfile::full_qhcb8);
}
auto PilotCheckpointChannel::create_encoded_demo(PilotEncodedCheckpointContext context)
    -> protocol::Result<std::shared_ptr<PilotCheckpointChannel>> {
  return create_encoded_profile(std::move(context),
                                PilotFamilyProfile::exploratory_demo360);
}
auto PilotCheckpointChannel::create_encoded_profile(
    PilotEncodedCheckpointContext context, PilotFamilyProfile profile)
    -> protocol::Result<std::shared_ptr<PilotCheckpointChannel>> {
  if (!hash(context.store_scope_sha256) || !hash(context.execution_admission_sha256))
    return protocol::Result<std::shared_ptr<PilotCheckpointChannel>>::failure(
        {protocol::ErrorCategory::cross_field, "$stage18/channel",
         "S18-ENCODED-BINDING", "Stage18 encoded Store/admission hashes malformed"});
  auto result = create_profile(std::move(context.channel), profile);
  if (result)
    result.value()->state_->encoded_bindings =
        std::pair{std::move(context.store_scope_sha256),
                  std::move(context.execution_admission_sha256)};
  return result;
}
auto PilotCheckpointChannel::exchange(PilotCheckpointIdentity incoming_identity,
                                      stage17::ArtifactBinding incoming_checkpoint,
                                      PilotCaptureOutcome native,
                                      std::uint64_t deadline)
    -> protocol::Result<PilotCheckpointAcknowledgement> {
  auto& s = *state_;
  const auto identity = std::move(incoming_identity);
  const auto checkpoint = std::move(incoming_checkpoint);
  try {
    need(!s.stopped && identity.execution_ordinal == s.ordinal &&
             s.ordinal < pilot_family_shape(s.profile).captures,
         "Stage18 checkpoint stream stopped, repeated or out of order");
    const auto name = "s18-e" + std::to_string(s.ordinal);
    need(!identity.run_id.empty() && identity.run_id.size() <= 4096U &&
             !identity.warmup_run_id.empty() &&
             identity.warmup_run_id.size() <= 4096U &&
             identity.run_id != identity.warmup_run_id &&
             hash(identity.prospective_capture_sha256) &&
             checkpoint.role == "STAGE18_CAPTURE_CHECKPOINT" &&
             checkpoint.schema_identity ==
                 "cpu-prefetch-stage18-pilot-capture-checkpoint/1" &&
             checkpoint.media_type == "application/json" &&
             checkpoint.file_name == name + "-checkpoint.json" &&
             checkpoint.size_bytes > 0U && hash(checkpoint.sha256),
         "Stage18 original checkpoint identity malformed");
    static_cast<void>(s.window(deadline));
    const auto& scope = s.context.scope;
    O binding{{"session_id", text(scope.session_id)},
              {"declaration_sha256", text(scope.declaration_sha256)},
              {"exact_request_sha256", text(scope.exact_request_sha256)},
              {"program_scope_sha256", text(scope.program_scope_sha256)},
              {"source_bank_report_sha256", text(scope.source_bank_report_sha256)},
              {"window_start_monotonic_ns", number(scope.window_start_monotonic_ns)},
              {"window_end_monotonic_ns", number(scope.window_end_monotonic_ns)},
              {"execution_ordinal", number(s.ordinal)},
              {"run_id", text(identity.run_id)},
              {"warmup_run_id", text(identity.warmup_run_id)},
              {"prospective_capture_sha256", text(identity.prospective_capture_sha256)},
              {"checkpoint_sha256", text(checkpoint.sha256)}};
    const auto request = canonical(
        {{"schema_version", text("cpu-prefetch-stage18-live-checkpoint-request/1")},
         {"binding", V(binding)},
         {"deadline_monotonic_ns", number(deadline)},
         {"checkpoint", V(O{{"file_name", text(checkpoint.file_name)},
                            {"size_bytes", number(checkpoint.size_bytes)},
                            {"sha256", text(checkpoint.sha256)}})},
         {"native_outcome", V(outcome(native))},
         {"execution_authority", V(false)}});
    need(request.size() <= kPilotCheckpointPacketBytes,
         "Stage18 request packet exceeds bound");
    peer(s.fd, s.context.controller_pid);
    s.ready({.event = POLLOUT, .deadline = deadline});
    need(::send(s.fd, request.data(), request.size(), MSG_DONTWAIT | MSG_NOSIGNAL) ==
             static_cast<ssize_t>(request.size()),
         "Stage18 request not sent atomically");
    s.ready({.event = POLLIN, .deadline = deadline});
    const auto raw = receive({.fd = s.fd, .controller_pid = s.context.controller_pid});
    auto parsed = protocol::json::parse(raw);
    need(parsed.has_value() && parsed.value().as_object() != nullptr,
         "Stage18 acknowledgement is not an object");
    const auto& response = *parsed.value().as_object();
    need(canonical(response) == raw, "Stage18 acknowledgement is not canonical");
    if (s.encoded_bindings) {
      input::fields(response,
                    {"schema_version", "binding", "deadline_monotonic_ns", "status",
                     "receipt", "analyzed_capture", "primary_gate",
                     "execution_authority", "final_custody_verified",
                     "raw_release_authority", "transaction_id", "store_scope_sha256",
                     "execution_admission_sha256", "working_copy_release_completed",
                     "workspace_credit_committed"});
      need(input::text(response, "store_scope_sha256") == s.encoded_bindings->first &&
               input::text(response, "execution_admission_sha256") ==
                   s.encoded_bindings->second,
           "Stage18 encoded Store/admission binding differs");
      for (const auto* field :
           {"working_copy_release_completed", "workspace_credit_committed"}) {
        const auto* observed = input::member(response, field).as_bool();
        need(observed != nullptr && *observed,
             "Stage18 encoded release/credit incomplete");
      }
    } else
      input::fields(response, {"schema_version", "binding", "deadline_monotonic_ns",
                               "status", "receipt", "analyzed_capture", "primary_gate",
                               "execution_authority", "final_custody_verified",
                               "raw_release_authority"});
    need(input::text(response, "schema_version") ==
                 (s.encoded_bindings ? "cpu-prefetch-stage18-live-checkpoint-ack/2"
                                     : "cpu-prefetch-stage18-live-checkpoint-ack/1") &&
             input::object(response, "binding") == binding &&
             input::number(response, "deadline_monotonic_ns") == deadline &&
             input::text(response, "status") == (s.encoded_bindings
                                                     ? "ENCODED_ANALYZED_AND_RELEASED"
                                                     : "RETAINED_AND_ANALYZED"),
         "Stage18 acknowledgement binding/status differs");
    for (const auto* field :
         {"execution_authority", "final_custody_verified", "raw_release_authority"})
      false_field(response, field);
    const auto checked = parsed_outcome(input::object(response, "analyzed_capture"));
    need(outcome(checked) == outcome(native), "Stage18 native/raw facts differ");
    const auto& gate = input::text(response, "primary_gate");
    need(gate == "PASS" || gate == "FAIL" || gate == "UNRESOLVED",
         "Stage18 primary gate unknown");
    const auto selected = gate == "PASS"   ? PilotEffectiveGate::pass
                          : gate == "FAIL" ? PilotEffectiveGate::fail
                                           : PilotEffectiveGate::unresolved;
    const auto& receipt = input::object(response, "receipt");
    input::fields(receipt, {"file_name", "size_bytes", "sha256"});
    std::string receipt_name = name + "-live-retention.json";
    if (s.encoded_bindings) {
      const auto& tx = input::text(response, "transaction_id");
      need(hexadecimal(tx, 32U), "Stage18 release transaction malformed");
      receipt_name = tx + ".json";
    }
    need(input::text(receipt, "file_name") == receipt_name &&
             input::number(receipt, "size_bytes") > 0U &&
             hash(input::text(receipt, "sha256")),
         "Stage18 retention receipt malformed");
    peer(s.fd, s.context.controller_pid);
    static_cast<void>(s.window(deadline));
    ++s.ordinal;
    s.stopped = s.ordinal == pilot_family_shape(s.profile).captures ||
                checked.measurement_full != 0U ||
                (selected == PilotEffectiveGate::fail &&
                 pilot_family_shape(s.profile).primary_effective_count_is_stopping);
    return protocol::Result<PilotCheckpointAcknowledgement>::success(
        {{true, selected, checked},
         {s.encoded_bindings ? "STAGE18_PILOT_RELEASE" : "STAGE18_LIVE_RETENTION",
          s.encoded_bindings ? "cpu-prefetch-stage18-pilot-release-receipt/1"
                             : "cpu-prefetch-stage18-live-retention/1",
          "application/json", input::text(receipt, "file_name"),
          input::number(receipt, "size_bytes"), input::text(receipt, "sha256")}});
  } catch (const std::exception& e) {
    s.stopped = s.failed = true;
    return protocol::Result<PilotCheckpointAcknowledgement>::failure(
        {protocol::ErrorCategory::cross_field, "$stage18/channel",
         "S18-CHECKPOINT-EXCHANGE", e.what()});
  }
}
auto PilotCheckpointChannel::stopped() const noexcept -> bool {
  return state_->stopped;
}
auto PilotCheckpointChannel::failed() const noexcept -> bool { return state_->failed; }
auto PilotCheckpointChannel::next_ordinal() const noexcept -> std::uint64_t {
  return state_->ordinal;
}
auto PilotCheckpointChannel::reserved_descriptor() const noexcept -> int {
  return state_->fd;
}
} // namespace cpu_prefetch::runner::stage18
