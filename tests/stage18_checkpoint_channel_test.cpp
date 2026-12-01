#include "cpu_prefetch/protocol/json.hpp"
#include "cpu_prefetch/runner/stage18_checkpoint_channel.hpp"

#include <array>
#include <cerrno>
#include <cstring>
#include <exception>
#include <fcntl.h>
#include <functional>
#include <gtest/gtest.h>
#include <limits>
#include <poll.h>
#include <stdexcept>
#include <sys/socket.h>
#include <sys/wait.h>
#include <thread>
#include <time.h>
#include <unistd.h>

namespace {
namespace s = cpu_prefetch::runner::stage18;
namespace json = cpu_prefetch::protocol::json;
using Binding = cpu_prefetch::runner::stage17::ArtifactBinding;
using V = json::Value;
using O = V::Object;
using Ack = cpu_prefetch::protocol::Result<s::PilotCheckpointAcknowledgement>;

// Every observation is constructed SOFTWARE data. Socketpair/thread peers prove
// local transport and kernel credential checks, not stand qualification/capture.
void need(bool condition, const char* message) {
  if (!condition)
    throw std::runtime_error(message);
}
template <class T> auto required(const std::optional<T>& value) -> const T& {
  if (!value.has_value())
    throw std::runtime_error("test acknowledgement lacks required analysis");
  return *value;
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
  Fd client, controller;
  explicit Pair(int type = SOCK_SEQPACKET) {
    int descriptors[2]{};
    need(::socketpair(AF_UNIX, type | SOCK_CLOEXEC, 0, descriptors) == 0,
         "SOFTWARE socketpair failed");
    client.reset(descriptors[0]);
    controller.reset(descriptors[1]);
  }
};
auto now() -> std::uint64_t {
  timespec value{};
  need(::clock_gettime(CLOCK_MONOTONIC, &value) == 0, "test clock failed");
  return static_cast<std::uint64_t>(value.tv_sec) * 1'000'000'000U +
         static_cast<std::uint64_t>(value.tv_nsec);
}
auto number(std::uint64_t n) -> V {
  return V(json::Number{json::Number::Kind::unsigned_integer, std::to_string(n), n});
}
auto text(std::string_view value) -> V { return V(std::string(value)); }
auto canonical(const V& value) -> std::string {
  auto result = json::canonicalize(value);
  need(result.has_value(), "test canonical encoding failed");
  return result.value();
}
auto scope() -> s::PilotCheckpointScope {
  const auto start = now() - 1'000'000'000U;
  return {"SOFTWARE-stage18-checkpoint",
          std::string(64U, 'a'),
          std::string(64U, 'b'),
          std::string(64U, 'c'),
          std::string(64U, 'd'),
          start,
          start + s::kPilotOperationalCapNs};
}
auto identity(std::uint64_t ordinal = 0U) -> s::PilotCheckpointIdentity {
  return {ordinal, "SOFTWARE-measurement-" + std::to_string(ordinal),
          "SOFTWARE-warmup-" + std::to_string(ordinal), std::string(64U, 'e')};
}
auto checkpoint(std::uint64_t ordinal = 0U) -> Binding {
  return {"STAGE18_CAPTURE_CHECKPOINT",
          "cpu-prefetch-stage18-pilot-capture-checkpoint/1",
          "application/json",
          "s18-e" + std::to_string(ordinal) + "-checkpoint.json",
          321U,
          std::string(64U, 'f')};
}
auto native(std::uint64_t full = 0U) -> s::PilotCaptureOutcome {
  return {true, 42U, 42U - full, full};
}
auto outcome(const s::PilotCaptureOutcome& value) -> V {
  return V(O{{"native_complete", V(value.native_complete)},
             {"measurement_offered", number(value.measurement_offered)},
             {"measurement_accepted", number(value.measurement_accepted)},
             {"measurement_full", number(value.measurement_full)}});
}
auto expected_request(const s::PilotCheckpointScope& sc,
                      const s::PilotCheckpointIdentity& id, const Binding& cp,
                      const s::PilotCaptureOutcome& capture, std::uint64_t deadline)
    -> V {
  return V(O{{"schema_version", text("cpu-prefetch-stage18-live-checkpoint-request/1")},
             {"binding",
              V(O{{"session_id", text(sc.session_id)},
                  {"declaration_sha256", text(sc.declaration_sha256)},
                  {"exact_request_sha256", text(sc.exact_request_sha256)},
                  {"program_scope_sha256", text(sc.program_scope_sha256)},
                  {"source_bank_report_sha256", text(sc.source_bank_report_sha256)},
                  {"window_start_monotonic_ns", number(sc.window_start_monotonic_ns)},
                  {"window_end_monotonic_ns", number(sc.window_end_monotonic_ns)},
                  {"execution_ordinal", number(id.execution_ordinal)},
                  {"run_id", text(id.run_id)},
                  {"warmup_run_id", text(id.warmup_run_id)},
                  {"prospective_capture_sha256", text(id.prospective_capture_sha256)},
                  {"checkpoint_sha256", text(cp.sha256)}})},
             {"checkpoint", V(O{{"file_name", text(cp.file_name)},
                                {"size_bytes", number(cp.size_bytes)},
                                {"sha256", text(cp.sha256)}})},
             {"native_outcome", outcome(capture)},
             {"deadline_monotonic_ns", number(deadline)},
             {"execution_authority", V(false)}});
}
auto acknowledgement(const O& request, std::string_view gate = "PASS") -> O {
  const auto& binding = *request.at("binding").as_object();
  const auto ordinal = binding.at("execution_ordinal").as_number()->lexical;
  return {
      {"schema_version", text("cpu-prefetch-stage18-live-checkpoint-ack/1")},
      {"binding", request.at("binding")},
      {"deadline_monotonic_ns", request.at("deadline_monotonic_ns")},
      {"status", text("RETAINED_AND_ANALYZED")},
      {"receipt", V(O{{"file_name", text("s18-e" + ordinal + "-live-retention.json")},
                      {"size_bytes", number(987U)},
                      {"sha256", text(std::string(64U, '1'))}})},
      {"analyzed_capture", request.at("native_outcome")},
      {"primary_gate", text(gate)},
      {"execution_authority", V(false)},
      {"final_custody_verified", V(false)},
      {"raw_release_authority", V(false)}};
}
auto encoded_acknowledgement(const O& request, std::string_view gate = "PASS") -> O {
  auto response = acknowledgement(request, gate);
  response.at("schema_version") = text("cpu-prefetch-stage18-live-checkpoint-ack/2");
  response.at("status") = text("ENCODED_ANALYZED_AND_RELEASED");
  response.at("receipt") = V(O{{"file_name", text(std::string(32U, 'a') + ".json")},
                               {"size_bytes", number(987U)},
                               {"sha256", text(std::string(64U, '1'))}});
  response.emplace("transaction_id", text(std::string(32U, 'a')));
  response.emplace("store_scope_sha256", text(std::string(64U, '2')));
  response.emplace("execution_admission_sha256", text(std::string(64U, '3')));
  response.emplace("working_copy_release_completed", V(true));
  response.emplace("workspace_credit_committed", V(true));
  return response;
}
void change(O& parent, std::pair<std::string_view, std::string_view> path, V value) {
  auto nested = *parent.at(std::string(path.first)).as_object();
  nested.insert_or_assign(std::string(path.second), std::move(value));
  parent.at(std::string(path.first)) = V(std::move(nested));
}
void send_packet(int descriptor, const std::string& raw) {
  need(::send(descriptor, raw.data(), raw.size(), MSG_NOSIGNAL) ==
           static_cast<ssize_t>(raw.size()),
       "test packet send failed");
}
auto receive_packet(int descriptor) -> std::string {
  pollfd wait{descriptor, POLLIN, 0};
  need(::poll(&wait, 1U, 5000) == 1 && (wait.revents & POLLIN) != 0,
       "test peer request timed out");
  std::array<char, 8193U> bytes{};
  const auto size =
      ::recv(descriptor, bytes.data(), bytes.size(), MSG_DONTWAIT | MSG_TRUNC);
  need(size > 0 && static_cast<std::size_t>(size) <= s::kPilotCheckpointPacketBytes,
       "request exceeds 8192-byte bound or is empty");
  return {bytes.data(), static_cast<std::size_t>(size)};
}
using Reply = std::function<std::string(const O&)>;
class Stage18CheckpointSoftware : public ::testing::Test {
protected:
  Pair sockets;
  s::PilotCheckpointScope original_scope = scope();
  std::shared_ptr<s::PilotCheckpointChannel> channel;
  std::string observed;

  void SetUp() override {
    auto result = s::PilotCheckpointChannel::create(
        {sockets.client.get(), static_cast<int>(::getpid()), original_scope});
    ASSERT_TRUE(result) << (result.errors().empty() ? "" : result.errors()[0].message);
    channel = result.value();
  }
  auto exchange(const Reply& reply, s::PilotCheckpointIdentity id = identity(),
                Binding cp = checkpoint(), s::PilotCaptureOutcome capture = native(),
                std::uint64_t deadline = 0U) -> Ack {
    if (deadline == 0U)
      deadline = now() + 5'000'000'000U;
    const auto expected =
        canonical(expected_request(original_scope, id, cp, capture, deadline));
    std::exception_ptr error;
    std::jthread peer([&] {
      try {
        observed = receive_packet(sockets.controller.get());
        need(observed == expected,
             "request differs from exact independent binding/deadline");
        auto parsed = json::parse(observed);
        need(parsed.has_value() && parsed.value().as_object() != nullptr,
             "request is not JSON object");
        need(canonical(parsed.value()) == observed, "request is not canonical");
        const auto raw = reply(*parsed.value().as_object());
        if (!raw.empty())
          send_packet(sockets.controller.get(), raw);
      } catch (...) {
        error = std::current_exception();
        static_cast<void>(::shutdown(sockets.controller.get(), SHUT_WR));
      }
    });
    auto result = channel->exchange(std::move(id), std::move(cp), capture, deadline);
    peer.join();
    if (error)
      std::rethrow_exception(error);
    return result;
  }
  auto accept(std::string_view gate = "PASS", std::uint64_t ordinal = 0U,
              s::PilotCaptureOutcome capture = native()) -> Ack {
    return exchange(
        [gate](const O& request) {
          return canonical(V(acknowledgement(request, gate)));
        },
        identity(ordinal), checkpoint(ordinal), capture);
  }
  void rejected(const Ack& result, std::uint64_t ordinal = 0U) {
    ASSERT_FALSE(result);
    ASSERT_FALSE(result.errors().empty());
    EXPECT_EQ(result.errors()[0].rule_id, "S18-CHECKPOINT-EXCHANGE");
    EXPECT_TRUE(channel->stopped());
    EXPECT_TRUE(channel->failed());
    EXPECT_EQ(channel->next_ordinal(), ordinal);
  }
  void no_io(const std::function<void()>& attempt) {
    // Queued input must remain unread, and no new request may reach the peer.
    const std::string sentinel = "SOFTWARE-unread-sentinel";
    send_packet(sockets.controller.get(), sentinel);
    attempt();
    std::array<char, 64U> bytes{};
    EXPECT_EQ(::recv(channel->reserved_descriptor(), bytes.data(), bytes.size(),
                     MSG_DONTWAIT),
              static_cast<ssize_t>(sentinel.size()));
    EXPECT_EQ(std::string(bytes.data(), sentinel.size()), sentinel);
    errno = 0;
    EXPECT_EQ(
        ::recv(sockets.controller.get(), bytes.data(), bytes.size(), MSG_DONTWAIT), -1);
    EXPECT_EQ(errno, EAGAIN);
  }
};

TEST_F(Stage18CheckpointSoftware, AuthenticatesKernelPidUidGidAndOwnsCloexecDuplicate) {
  ucred credentials{};
  socklen_t size = sizeof(credentials);
  ASSERT_EQ(
      ::getsockopt(sockets.client.get(), SOL_SOCKET, SO_PEERCRED, &credentials, &size),
      0);
  ASSERT_EQ(size, sizeof(credentials));
  EXPECT_EQ(credentials.pid, ::getpid());
  EXPECT_EQ(credentials.uid, ::geteuid());
  EXPECT_EQ(credentials.gid, ::getegid());
  const auto owned = channel->reserved_descriptor();
  ASSERT_GT(owned, 2);
  EXPECT_NE(owned, sockets.client.get());
  EXPECT_NE(::fcntl(owned, F_GETFD) & FD_CLOEXEC, 0);
  sockets.client.reset();
  ASSERT_TRUE(accept());
  channel.reset();
  errno = 0;
  EXPECT_EQ(::fcntl(owned, F_GETFD), -1);
  EXPECT_EQ(errno, EBADF);
  EXPECT_GE(::fcntl(sockets.controller.get(), F_GETFD), 0);
}

TEST_F(Stage18CheckpointSoftware, ForeignPidAckRejectedWhileSocketCreatorRemainsAlive) {
  ucred creator{};
  socklen_t size = sizeof(creator);
  ASSERT_EQ(::getsockopt(channel->reserved_descriptor(), SOL_SOCKET, SO_PEERCRED,
                         &creator, &size),
            0);
  ASSERT_EQ(size, sizeof(creator));
  ASSERT_EQ(creator.pid, ::getpid());
  const auto result = exchange([&](const O& request) {
    const auto raw = canonical(V(acknowledgement(request)));
    const auto descriptor = sockets.controller.get();
    const auto* bytes = raw.data();
    const auto count = raw.size();
    const auto expected = static_cast<ssize_t>(count);
    const auto child = ::fork();
    need(child >= 0, "test foreign ACK sender fork failed");
    // The creator remains alive in exchange(). Only the real per-message PID
    // differs. The child uses async-signal-safe send/_exit without C++ cleanup.
    if (child == 0)
      ::_exit(::send(descriptor, bytes, count, MSG_NOSIGNAL) == expected ? 0 : 1);
    int status{};
    pid_t waited{};
    do {
      waited = ::waitpid(child, &status, 0);
    } while (waited < 0 && errno == EINTR);
    need(waited == child && WIFEXITED(status) && WEXITSTATUS(status) == 0,
         "test foreign ACK sender did not send and exit successfully");
    return std::string{}; // The foreign process already sent the only ACK.
  });
  rejected(result);
  no_io([&] {
    rejected(
        channel->exchange(identity(), checkpoint(), native(), now() + 1'000'000'000U));
  });
}

TEST(Stage18CheckpointFactorySoftware, RejectsWrongPidNonSocketAndWrongSocketType) {
  Pair sockets;
  const auto wrong_pid = ::getpid() == 1 ? 2 : 1;
  EXPECT_FALSE(
      s::PilotCheckpointChannel::create({sockets.client.get(), wrong_pid, scope()}));
  for (const int bad : {-1, 0, 1, 2})
    EXPECT_FALSE(s::PilotCheckpointChannel::create(
        {bad, static_cast<int>(::getpid()), scope()}));
  for (const int type : {SOCK_STREAM, SOCK_DGRAM}) {
    Pair wrong(type);
    EXPECT_FALSE(s::PilotCheckpointChannel::create(
        {wrong.client.get(), static_cast<int>(::getpid()), scope()}));
  }
  int descriptors[2]{};
  ASSERT_EQ(::pipe2(descriptors, O_CLOEXEC), 0);
  Fd reader(descriptors[0]), writer(descriptors[1]);
  EXPECT_FALSE(s::PilotCheckpointChannel::create(
      {reader.get(), static_cast<int>(::getpid()), scope()}));
  EXPECT_GE(::fcntl(sockets.client.get(), F_GETFD), 0);
}

TEST(Stage18CheckpointFactorySoftware,
     RejectsMalformedExpiredAndShiftedOriginalWindow) {
  Pair sockets;
  const auto valid = scope();
  const auto attempt = [&](const s::PilotCheckpointScope& sc) {
    return s::PilotCheckpointChannel::create(
        {sockets.client.get(), static_cast<int>(::getpid()), sc});
  };
  auto bad = valid;
  bad.window_end_monotonic_ns--;
  EXPECT_FALSE(attempt(bad));
  bad = valid;
  bad.window_end_monotonic_ns = now() - 1U;
  // Avoid unsigned underflow on hosts with less than seven days uptime.
  if (bad.window_end_monotonic_ns >= s::kPilotOperationalCapNs) {
    bad.window_start_monotonic_ns =
        bad.window_end_monotonic_ns - s::kPilotOperationalCapNs;
    EXPECT_FALSE(attempt(bad));
  }
  bad = valid;
  bad.window_start_monotonic_ns = now() + 60'000'000'000U;
  bad.window_end_monotonic_ns =
      bad.window_start_monotonic_ns + s::kPilotOperationalCapNs;
  EXPECT_FALSE(attempt(bad));
  bad = valid;
  bad.session_id.clear();
  EXPECT_FALSE(attempt(bad));
  bad = valid;
  bad.source_bank_report_sha256 = std::string(64U, 'A');
  EXPECT_FALSE(attempt(bad));
}

TEST_F(Stage18CheckpointSoftware, ExactCanonicalRequestAndOwnedReceipt) {
  auto result = accept();
  ASSERT_TRUE(result);
  const auto& ack = result.value();
  EXPECT_TRUE(ack.feedback.retained);
  ASSERT_TRUE(ack.feedback.primary_gate);
  EXPECT_EQ(required(ack.feedback.primary_gate), s::PilotEffectiveGate::pass);
  ASSERT_TRUE(ack.feedback.analyzed_capture);
  EXPECT_EQ(outcome(required(ack.feedback.analyzed_capture)), outcome(native()));
  EXPECT_EQ(ack.receipt.role, "STAGE18_LIVE_RETENTION");
  EXPECT_EQ(ack.receipt.schema_identity, "cpu-prefetch-stage18-live-retention/1");
  EXPECT_EQ(ack.receipt.media_type, "application/json");
  EXPECT_EQ(ack.receipt.file_name, "s18-e0-live-retention.json");
  EXPECT_EQ(ack.receipt.size_bytes, 987U);
  EXPECT_EQ(ack.receipt.sha256, std::string(64U, '1'));
  EXPECT_FALSE(channel->stopped());
  EXPECT_FALSE(channel->failed());
  EXPECT_EQ(channel->next_ordinal(), 1U);
  ASSERT_TRUE(accept("UNRESOLVED", 1U));
  EXPECT_EQ(channel->next_ordinal(), 2U);
  EXPECT_FALSE(channel->stopped());
  EXPECT_EQ(ack.receipt.file_name, "s18-e0-live-retention.json");
}

TEST_F(Stage18CheckpointSoftware, ClosingChannelPreservesBorrowedCallerDescriptor) {
  const int owned = channel->reserved_descriptor();
  channel.reset();
  errno = 0;
  EXPECT_EQ(::fcntl(owned, F_GETFD), -1);
  EXPECT_EQ(errno, EBADF);
  EXPECT_GE(::fcntl(sockets.client.get(), F_GETFD), 0);
  send_packet(sockets.client.get(), "SOFTWARE-still-open");
  EXPECT_EQ(receive_packet(sockets.controller.get()), "SOFTWARE-still-open");
}

TEST_F(Stage18CheckpointSoftware,
       ParentPasscredPreservesAuthenticatedNativeKernelCredentials) {
  const int enabled = 1;
  ASSERT_EQ(::setsockopt(sockets.controller.get(), SOL_SOCKET, SO_PASSCRED, &enabled,
                         sizeof(enabled)),
            0);
  int native_passcred = -1;
  socklen_t size = sizeof(native_passcred);
  ASSERT_EQ(::getsockopt(channel->reserved_descriptor(), SOL_SOCKET, SO_PASSCRED,
                         &native_passcred, &size),
            0);
  EXPECT_EQ(native_passcred, 1);
  ASSERT_TRUE(accept());
  EXPECT_FALSE(channel->failed());
  EXPECT_EQ(channel->next_ordinal(), 1U);
}

TEST_F(Stage18CheckpointSoftware,
       CanonicalAcknowledgementAt8192ByteBoundaryIsAccepted) {
  auto id = identity();
  id.run_id = "r";
  id.warmup_run_id.assign(4096U, 'w');
  const auto deadline = now() + 5'000'000'000U;
  const auto request =
      expected_request(original_scope, id, checkpoint(), native(), deadline);
  const auto base = canonical(V(acknowledgement(*request.as_object()))).size();
  ASSERT_LT(base, 8192U);
  const auto length = 8192U - base + 1U;
  ASSERT_LE(length, 4096U);
  id.run_id.assign(length, 'r');
  const auto result = exchange(
      [](const O& received) {
        auto raw = canonical(V(acknowledgement(received)));
        need(raw.size() == 8192U, "test acknowledgement boundary differs");
        return raw;
      },
      id, checkpoint(), native(), deadline);
  ASSERT_TRUE(result);
  EXPECT_LE(observed.size(), 8192U);
}

class Stage18CheckpointGatesSoftware : public Stage18CheckpointSoftware,
                                       public ::testing::WithParamInterface<int> {};
TEST_P(Stage18CheckpointGatesSoftware,
       RetainsAllGatesAndFullStopsWithoutTransportFailure) {
  const std::array<std::string_view, 3U> gates{"PASS", "FAIL", "UNRESOLVED"};
  const std::array<s::PilotEffectiveGate, 3U> values{s::PilotEffectiveGate::pass,
                                                     s::PilotEffectiveGate::fail,
                                                     s::PilotEffectiveGate::unresolved};
  const auto index = static_cast<std::size_t>(GetParam() % 3);
  const auto full = GetParam() >= 3 ? 1U : 0U;
  const auto result = accept(gates[index], 0U, native(full));
  ASSERT_TRUE(result);
  EXPECT_TRUE(result.value().feedback.retained);
  ASSERT_TRUE(result.value().feedback.primary_gate);
  EXPECT_EQ(required(result.value().feedback.primary_gate), values[index]);
  ASSERT_TRUE(result.value().feedback.analyzed_capture);
  EXPECT_EQ(outcome(required(result.value().feedback.analyzed_capture)),
            outcome(native(full)));
  EXPECT_EQ(channel->stopped(), full != 0U || index == 1U);
  EXPECT_FALSE(channel->failed());
  EXPECT_EQ(channel->next_ordinal(), 1U);
  if (channel->stopped())
    no_io([&] {
      rejected(channel->exchange(identity(1U), checkpoint(1U), native(),
                                 now() + 1'000'000'000U),
               1U);
    });
}
INSTANTIATE_TEST_SUITE_P(All, Stage18CheckpointGatesSoftware, ::testing::Range(0, 6));

TEST_F(Stage18CheckpointSoftware,
       CallerMutationCannotChangeOwnedScopeIdentityOrCheckpoint) {
  auto context = s::PilotCheckpointChannelContext{
      sockets.client.get(), static_cast<int>(::getpid()), original_scope};
  auto made = s::PilotCheckpointChannel::create(context);
  ASSERT_TRUE(made);
  channel = made.value();
  context.scope.session_id = "mutated";
  context.scope.exact_request_sha256.assign(64U, '0');
  context.scope.window_end_monotonic_ns = 0U;
  auto id = identity();
  auto cp = checkpoint();
  auto capture = native();
  const auto deadline = now() + 5'000'000'000U;
  const auto expected =
      canonical(expected_request(original_scope, id, cp, capture, deadline));
  std::exception_ptr error;
  std::jthread peer([&] {
    try {
      observed = receive_packet(sockets.controller.get());
      need(observed == expected, "caller mutation changed request");
      // The request is already in flight; exchange owns its by-value arguments.
      id.run_id = "mutated";
      id.prospective_capture_sha256.clear();
      cp.file_name = "mutated";
      cp.sha256.clear();
      capture.native_complete = false;
      auto parsed = json::parse(observed);
      need(parsed.has_value(), "request parse failed");
      send_packet(sockets.controller.get(),
                  canonical(V(acknowledgement(*parsed.value().as_object()))));
    } catch (...) {
      error = std::current_exception();
      static_cast<void>(::shutdown(sockets.controller.get(), SHUT_WR));
    }
  });
  auto result = channel->exchange(id, cp, capture, deadline);
  peer.join();
  if (error)
    std::rethrow_exception(error);
  ASSERT_TRUE(result);
  EXPECT_EQ(outcome(required(result.value().feedback.analyzed_capture)),
            outcome(native()));
  EXPECT_EQ(result.value().receipt.file_name, "s18-e0-live-retention.json");
}

class Stage18CheckpointBadAckSoftware
    : public Stage18CheckpointSoftware,
      public ::testing::WithParamInterface<std::string> {};
TEST_P(Stage18CheckpointBadAckSoftware,
       RejectsUnboundIncompleteOrAuthorityBearingAckAndStops) {
  const auto& mutation = GetParam();
  const auto result = exchange([&](const O& request) {
    auto ack = acknowledgement(request);
    if (mutation == "missing")
      ack.erase("primary_gate");
    else if (mutation == "extra")
      ack.emplace("extra", V(false));
    else if (mutation == "schema")
      ack.at("schema_version") = text("wrong/1");
    else if (mutation == "status")
      ack.at("status") = text("RETAINED");
    else if (mutation == "deadline")
      ack.at("deadline_monotonic_ns") = number(1U);
    else if (mutation == "gate")
      ack.at("primary_gate") = text("UNKNOWN");
    else if (mutation == "null_gate")
      ack.at("primary_gate") = V();
    else if (mutation == "execution_authority" ||
             mutation == "final_custody_verified" ||
             mutation == "raw_release_authority")
      ack.at(mutation) = V(true);
    else if (mutation == "authority_type")
      ack.at("execution_authority") = number(0U);
    else if (mutation == "receipt_name")
      change(ack, {"receipt", "file_name"}, text("../s18-e0-live-retention.json"));
    else if (mutation == "receipt_other_ordinal")
      change(ack, {"receipt", "file_name"}, text("s18-e1-live-retention.json"));
    else if (mutation == "receipt_zero")
      change(ack, {"receipt", "size_bytes"}, number(0U));
    else if (mutation == "receipt_hash")
      change(ack, {"receipt", "sha256"}, text(std::string(64U, 'A')));
    else if (mutation == "receipt_extra")
      change(ack, {"receipt", "extra"}, V(false));
    else if (mutation == "analysis_extra")
      change(ack, {"analyzed_capture", "extra"}, V(false));
    else if (mutation == "analysis_incomplete")
      change(ack, {"analyzed_capture", "native_complete"}, V(false));
    else if (mutation == "wrong_counts")
      change(ack, {"analyzed_capture", "measurement_accepted"}, number(41U));
    else if (mutation == "different_valid_counts")
      ack.at("analyzed_capture") = outcome({true, 43U, 43U, 0U});
    else if (mutation == "zero_offered")
      ack.at("analyzed_capture") = outcome({true, 0U, 0U, 0U});
    else if (mutation == "full_exceeds_offered")
      ack.at("analyzed_capture") = outcome({true, 42U, 0U, 43U});
    else if (mutation.starts_with("binding_")) {
      const auto key = mutation.substr(8U);
      change(ack, {"binding", key},
             key == "execution_ordinal" || key.starts_with("window_")
                 ? number(1U)
                 : text("different"));
    } else if (mutation == "malformed")
      return std::string("{");
    else if (mutation == "array")
      return std::string("[]");
    else if (mutation == "noncanonical")
      return canonical(V(ack)) + "\n";
    else if (mutation == "oversized")
      return std::string(8193U, ' ');
    else if (mutation == "duplicate") {
      auto raw = canonical(V(ack));
      raw.insert(1U, "\"primary_gate\":\"FAIL\",");
      return raw;
    } else if (mutation == "analysis_missing") {
      auto nested = *ack.at("analyzed_capture").as_object();
      nested.erase("measurement_full");
      ack.at("analyzed_capture") = V(std::move(nested));
    } else
      throw std::runtime_error("unknown test mutation");
    return canonical(V(ack));
  });
  rejected(result);
  no_io([&] {
    rejected(
        channel->exchange(identity(), checkpoint(), native(), now() + 1'000'000'000U));
  });
}
INSTANTIATE_TEST_SUITE_P(
    All, Stage18CheckpointBadAckSoftware,
    ::testing::Values(
        "missing", "extra", "schema", "status", "deadline", "gate", "null_gate",
        "execution_authority", "final_custody_verified", "raw_release_authority",
        "authority_type", "receipt_name", "receipt_other_ordinal", "receipt_zero",
        "receipt_hash", "receipt_extra", "analysis_extra", "analysis_missing",
        "analysis_incomplete", "wrong_counts", "different_valid_counts", "zero_offered",
        "full_exceeds_offered", "malformed", "array", "noncanonical", "oversized",
        "duplicate", "binding_session_id", "binding_declaration_sha256",
        "binding_exact_request_sha256", "binding_program_scope_sha256",
        "binding_source_bank_report_sha256", "binding_window_start_monotonic_ns",
        "binding_window_end_monotonic_ns", "binding_execution_ordinal",
        "binding_run_id", "binding_warmup_run_id", "binding_prospective_capture_sha256",
        "binding_checkpoint_sha256"));

TEST_F(Stage18CheckpointSoftware, IncompleteNativeCannotBePromotedByValidAnalysis) {
  auto incomplete = native();
  incomplete.native_complete = false;
  const auto result = exchange(
      [](const O& request) {
        auto ack = acknowledgement(request);
        ack.at("analyzed_capture") = outcome(native());
        return canonical(V(ack));
      },
      identity(), checkpoint(), incomplete);
  rejected(result);
}

TEST_F(Stage18CheckpointSoftware, InvalidNativeCountsCannotBePromotedByValidAnalysis) {
  const auto result = exchange(
      [](const O& request) {
        auto ack = acknowledgement(request);
        ack.at("analyzed_capture") = outcome(native());
        return canonical(V(ack));
      },
      identity(), checkpoint(), {true, 42U, 41U, 0U});
  rejected(result);
}

TEST_F(Stage18CheckpointSoftware, MissingAckUsesOriginalDeadlineAndStops) {
  const auto deadline = now() + 100'000'000U;
  const auto result = exchange([](const O&) { return std::string{}; }, identity(),
                               checkpoint(), native(), deadline);
  rejected(result);
  EXPECT_GE(now(), deadline);
  no_io([&] {
    rejected(
        channel->exchange(identity(), checkpoint(), native(), now() + 1'000'000'000U));
  });
}

TEST_F(Stage18CheckpointSoftware, ExpiredAndOutsideOriginalWindowFailBeforeIo) {
  no_io([&] {
    rejected(channel->exchange(identity(), checkpoint(), native(), now() - 1U));
  });
  auto made = s::PilotCheckpointChannel::create(
      {sockets.client.get(), static_cast<int>(::getpid()), original_scope});
  ASSERT_TRUE(made);
  channel = made.value();
  no_io([&] {
    rejected(channel->exchange(identity(), checkpoint(), native(),
                               original_scope.window_end_monotonic_ns + 1U));
  });
}

TEST_F(Stage18CheckpointSoftware, OutOfOrderFailsBeforeIoAndCannotBeRetried) {
  no_io([&] {
    rejected(channel->exchange(identity(1U), checkpoint(1U), native(),
                               now() + 1'000'000'000U));
  });
  no_io([&] {
    rejected(
        channel->exchange(identity(), checkpoint(), native(), now() + 1'000'000'000U));
  });
}

TEST_F(Stage18CheckpointSoftware, ReplayFailsBeforeIoAfterSuccessfulExchange) {
  ASSERT_TRUE(accept());
  no_io([&] {
    rejected(
        channel->exchange(identity(), checkpoint(), native(), now() + 1'000'000'000U),
        1U);
  });
}

TEST_F(Stage18CheckpointSoftware, OversizedRequestFailsBeforeIo) {
  auto id = identity();
  id.run_id.assign(4096U, 'r');
  id.warmup_run_id.assign(4096U, 'w');
  no_io([&] {
    rejected(channel->exchange(id, checkpoint(), native(), now() + 1'000'000'000U));
  });
}

TEST_F(Stage18CheckpointSoftware, UnexpectedRightsRejectedAndReceivedDescriptorClosed) {
  int descriptors[2]{};
  ASSERT_EQ(::pipe2(descriptors, O_CLOEXEC | O_NONBLOCK), 0);
  Fd reader(descriptors[0]), writer(descriptors[1]);
  const auto result = exchange([&](const O& request) {
    auto raw = canonical(V(acknowledgement(request)));
    alignas(cmsghdr) std::array<unsigned char, CMSG_SPACE(sizeof(int))> control{};
    iovec data{raw.data(), raw.size()};
    msghdr message{};
    message.msg_iov = &data;
    message.msg_iovlen = 1U;
    message.msg_control = control.data();
    message.msg_controllen = control.size();
    auto* header = CMSG_FIRSTHDR(&message);
    header->cmsg_level = SOL_SOCKET;
    header->cmsg_type = SCM_RIGHTS;
    header->cmsg_len = CMSG_LEN(sizeof(int));
    const int fd = writer.get();
    std::memcpy(CMSG_DATA(header), &fd, sizeof(fd));
    need(::sendmsg(sockets.controller.get(), &message, MSG_NOSIGNAL) ==
             static_cast<ssize_t>(raw.size()),
         "SCM_RIGHTS test send failed");
    writer.reset();
    return std::string{};
  });
  rejected(result);
  // EOF proves every reference to the write end (including the received copy)
  // was closed. A leaked SCM_RIGHTS descriptor yields EAGAIN here instead.
  char byte{};
  EXPECT_EQ(::read(reader.get(), &byte, 1U), 0);
}
class Stage18EncodedCheckpointSoftware : public Stage18CheckpointSoftware {
protected:
  void SetUp() override {
    auto result = s::PilotCheckpointChannel::create_encoded(
        {{sockets.client.get(), static_cast<int>(::getpid()), original_scope},
         std::string(64U, '2'),
         std::string(64U, '3')});
    ASSERT_TRUE(result);
    channel = result.value();
  }
  auto accept_encoded(std::string_view gate = "PASS", std::uint64_t full = 0U) -> Ack {
    return exchange(
        [gate](const O& request) {
          return canonical(V(encoded_acknowledgement(request, gate)));
        },
        identity(), checkpoint(), native(full));
  }
};
TEST_F(Stage18EncodedCheckpointSoftware, AcceptsDurableReleaseReceiptIdentity) {
  auto result = accept_encoded();
  ASSERT_TRUE(result);
  EXPECT_EQ(result.value().receipt.role, "STAGE18_PILOT_RELEASE");
  EXPECT_EQ(result.value().receipt.schema_identity,
            "cpu-prefetch-stage18-pilot-release-receipt/1");
  EXPECT_EQ(result.value().receipt.file_name, std::string(32U, 'a') + ".json");
  EXPECT_FALSE(channel->stopped());
  EXPECT_FALSE(channel->failed());
  EXPECT_EQ(channel->next_ordinal(), 1U);
}
TEST_F(Stage18EncodedCheckpointSoftware, RetainsUnresolvedWithoutPromotion) {
  auto result = accept_encoded("UNRESOLVED");
  ASSERT_TRUE(result);
  EXPECT_EQ(result.value().feedback.primary_gate, s::PilotEffectiveGate::unresolved);
  EXPECT_FALSE(channel->stopped());
}
TEST_F(Stage18EncodedCheckpointSoftware, RetainsFullAndStops) {
  auto result = accept_encoded("UNRESOLVED", 1U);
  ASSERT_TRUE(result);
  EXPECT_EQ(required(result.value().feedback.analyzed_capture).measurement_full, 1U);
  EXPECT_TRUE(channel->stopped());
  EXPECT_FALSE(channel->failed());
}
TEST_F(Stage18EncodedCheckpointSoftware, RetainsFailedGateAndStops) {
  auto result = accept_encoded("FAIL");
  ASSERT_TRUE(result);
  EXPECT_TRUE(channel->stopped());
  EXPECT_FALSE(channel->failed());
}
TEST_F(Stage18CheckpointSoftware, RejectsEncodedAckWithoutNegotiation) {
  rejected(exchange(
      [](const O& request) { return canonical(V(encoded_acknowledgement(request))); }));
}
TEST_F(Stage18EncodedCheckpointSoftware, RejectsLocalRetentionAckWithoutFallback) {
  rejected(accept());
}
TEST_F(Stage18EncodedCheckpointSoftware, MalformedProspectiveHashesFailConstruction) {
  for (bool store : {true, false}) {
    auto result = s::PilotCheckpointChannel::create_encoded(
        {{sockets.client.get(), static_cast<int>(::getpid()), original_scope},
         store ? "bad" : std::string(64U, '2'),
         store ? std::string(64U, '3') : "bad"});
    EXPECT_FALSE(result);
  }
}
class Stage18DemoCheckpointSoftware : public Stage18EncodedCheckpointSoftware {
protected:
  void SetUp() override {
    original_scope.window_end_monotonic_ns =
        original_scope.window_start_monotonic_ns + 345600000000000U;
    auto made = s::PilotCheckpointChannel::create_encoded_demo(
        {{sockets.client.get(), static_cast<int>(::getpid()), original_scope},
         std::string(64U, '2'),
         std::string(64U, '3')});
    ASSERT_TRUE(made);
    channel = made.value();
  }
  auto accept_demo(std::uint64_t ordinal, std::string_view gate = "FAIL",
                   std::uint64_t full = 0U) -> Ack {
    return exchange(
        [gate](const O& request) {
          return canonical(V(encoded_acknowledgement(request, gate)));
        },
        identity(ordinal), checkpoint(ordinal), native(full));
  }
};
TEST_F(Stage18DemoCheckpointSoftware,
       RetainsActualFailedGateAndContinuesToNextCapture) {
  auto result = accept_demo(0U);
  ASSERT_TRUE(result);
  EXPECT_EQ(result.value().feedback.primary_gate, s::PilotEffectiveGate::fail);
  EXPECT_FALSE(channel->stopped());
  EXPECT_FALSE(channel->failed());
  EXPECT_EQ(channel->profile(), s::PilotFamilyProfile::exploratory_demo360);
  ASSERT_TRUE(accept_demo(1U));
  EXPECT_EQ(channel->next_ordinal(), 2U);
}
TEST_F(Stage18DemoCheckpointSoftware, UndefinedGateRemainsUnresolvedAndContinues) {
  auto result = accept_demo(0U, "UNRESOLVED");
  ASSERT_TRUE(result);
  EXPECT_EQ(result.value().feedback.primary_gate, s::PilotEffectiveGate::unresolved);
  EXPECT_FALSE(channel->stopped());
}
TEST_F(Stage18DemoCheckpointSoftware,
       MeasurementFullStillStopsWithoutTransportFailure) {
  auto result = accept_demo(0U, "FAIL", 1U);
  ASSERT_TRUE(result);
  EXPECT_EQ(required(result.value().feedback.analyzed_capture).measurement_full, 1U);
  EXPECT_TRUE(channel->stopped());
  EXPECT_FALSE(channel->failed());
}
TEST_F(Stage18DemoCheckpointSoftware,
       Complete360AcknowledgementsStopWithoutTopupOrPromotion) {
  for (std::uint64_t i = 0U; i < 360U; ++i) {
    auto result = accept_demo(i);
    ASSERT_TRUE(result) << i;
    EXPECT_EQ(result.value().feedback.primary_gate, s::PilotEffectiveGate::fail);
    EXPECT_EQ(channel->stopped(), i == 359U);
  }
  EXPECT_EQ(channel->next_ordinal(), 360U);
  EXPECT_FALSE(channel->failed());
  EXPECT_FALSE(channel->exchange(identity(360U), checkpoint(360U), native(),
                                 now() + 1000000000U));
}
TEST_F(Stage18DemoCheckpointSoftware, WrongScopeCannotSelectDemoOrFullProfile) {
  const s::PilotCheckpointChannelContext four{
      sockets.client.get(), static_cast<int>(::getpid()), original_scope};
  EXPECT_FALSE(s::PilotCheckpointChannel::create(four));
  auto seven = four;
  seven.scope.window_end_monotonic_ns =
      seven.scope.window_start_monotonic_ns + s::kPilotOperationalCapNs;
  EXPECT_FALSE(s::PilotCheckpointChannel::create_encoded_demo(
      {seven, std::string(64U, '2'), std::string(64U, '3')}));
}
TEST_F(Stage18DemoCheckpointSoftware,
       LocalRetentionCannotReplaceQualifiedEncodedReceipt) {
  rejected(accept());
}
TEST_F(Stage18DemoCheckpointSoftware,
       MismatchedAnalyzedCountsStillFailAndPoisonStream) {
  rejected(exchange([](const O& request) {
    auto ack = encoded_acknowledgement(request, "FAIL");
    auto analyzed = *ack.at("analyzed_capture").as_object();
    analyzed["measurement_accepted"] = number(41U);
    ack["analyzed_capture"] = V(std::move(analyzed));
    return canonical(V(std::move(ack)));
  }));
}
class Stage18EncodedBadAckSoftware : public Stage18EncodedCheckpointSoftware,
                                     public ::testing::WithParamInterface<std::string> {
};
TEST_P(Stage18EncodedBadAckSoftware, RejectsMutantWithoutAdvancing) {
  const auto& field = GetParam();
  rejected(exchange([&field](const O& request) {
    auto response = encoded_acknowledgement(request);
    if (field == "store_scope_sha256" || field == "execution_admission_sha256")
      response.at(field) = text(std::string(64U, '4'));
    else if (field == "transaction_id")
      response.at(field) = text(std::string(32U, 'A'));
    else if (field == "receipt")
      change(response, {"receipt", "file_name"}, text("wrong.json"));
    else if (field == "working_copy_release_completed" ||
             field == "workspace_credit_committed")
      response.at(field) = V(false);
    else if (field == "execution_authority" || field == "final_custody_verified" ||
             field == "raw_release_authority")
      response.at(field) = V(true);
    else if (field == "schema_version")
      response.at(field) = text("cpu-prefetch-stage18-live-checkpoint-ack/1");
    else if (field == "status")
      response.at(field) = text("RETAINED_AND_ANALYZED");
    else if (field == "analyzed_capture")
      change(response, {"analyzed_capture", "measurement_full"}, number(1U));
    else if (field == "binding")
      change(response, {"binding", "execution_ordinal"}, number(1U));
    else if (field == "deadline_monotonic_ns")
      response.at(field) = number(1U);
    else
      response.erase("workspace_credit_committed");
    return canonical(V(std::move(response)));
  }));
}
INSTANTIATE_TEST_SUITE_P(
    ReleaseBindings, Stage18EncodedBadAckSoftware,
    ::testing::Values("store_scope_sha256", "execution_admission_sha256",
                      "transaction_id", "receipt", "working_copy_release_completed",
                      "workspace_credit_committed", "execution_authority",
                      "final_custody_verified", "raw_release_authority",
                      "schema_version", "status", "analyzed_capture", "binding",
                      "deadline_monotonic_ns", "missing"));
} // namespace
