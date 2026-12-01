#include "cpu_prefetch/runner/stage18_source_channel.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"

#include <array>
#include <cerrno>
#include <charconv>
#include <chrono>
#include <cstdlib>
#include <cstring>
#include <dirent.h>
#include <fcntl.h>
#include <fstream>
#include <future>
#include <gtest/gtest.h>
#include <iostream>
#include <linux/memfd.h>
#include <poll.h>
#include <stdexcept>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <unistd.h>

namespace {
namespace s = cpu_prefetch::runner::stage18;
namespace p = cpu_prefetch::protocol;
namespace json = p::json;
using V = json::Value;
using O = V::Object;
using Transfer = p::Result<s::PilotSourceTransfer>;

// Constructed SOFTWARE bytes only. Kernel descriptors/seals, SCM_RIGHTS and
// fixed native loading are real; no capture envelope or hardware is invoked.
void need(bool condition, const char* message) {
  if (!condition)
    throw std::runtime_error(message);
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
  explicit Pair(int type = SOCK_SEQPACKET) {
    int descriptors[2]{};
    need(::socketpair(AF_UNIX, type | SOCK_CLOEXEC, 0, descriptors) == 0,
         "test socketpair failed");
    client.reset(descriptors[0]);
    parent.reset(descriptors[1]);
  }
};
auto now() -> std::uint64_t {
  return static_cast<std::uint64_t>(
      std::chrono::duration_cast<std::chrono::nanoseconds>(
          std::chrono::steady_clock::now().time_since_epoch())
          .count());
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
auto digest(std::string_view bytes) -> std::string {
  return cpu_prefetch::workload::sha256(std::as_bytes(std::span(bytes))).hex();
}
auto object(const V& value) -> const O& {
  need(value.as_object() != nullptr, "test object required");
  return *value.as_object();
}
auto family() -> const s::ExactPilotFamily& {
  static const auto stored = [] {
    const auto* path =
        std::getenv("CPU_PREFETCH_STAGE18_SOFTWARE_SOURCE_CHANNEL_REQUEST");
    need(path != nullptr, "bounded SOFTWARE source-channel fixture required");
    std::ifstream input(path, std::ios::binary);
    need(input.is_open(), "cannot open SOFTWARE family");
    constexpr auto bound = std::size_t{16U} * 1024U * 1024U;
    std::string raw(bound + 1U, '\0');
    input.read(raw.data(), static_cast<std::streamsize>(raw.size()));
    need(!input.bad(), "SOFTWARE family read failed");
    raw.resize(static_cast<std::size_t>(input.gcount()));
    need(!raw.empty() && raw.size() <= bound, "SOFTWARE family exceeds 16MiB bound");
    auto parsed = json::parse(raw);
    need(parsed.has_value(), "SOFTWARE family parse failed");
    need(canonical(parsed.value()) == raw, "SOFTWARE family must be canonical");
    auto result = s::ExactPilotFamily::parse(object(parsed.value()));
    if (!result)
      throw std::runtime_error(result.errors().front().message);
    return result.value();
  }();
  return *stored;
}
auto definition(std::size_t ordinal = 0U)
    -> std::shared_ptr<const s::PilotCaptureDefinition> {
  auto result = family().definition(ordinal);
  need(result.has_value(), "SOFTWARE definition rejected");
  return result.value();
}
auto scope() -> s::PilotCheckpointScope {
  const auto& report = family().report();
  const auto start = now() - 1'000'000'000U;
  return {"SOFTWARE-stage18-source-channel",
          *report.at("declaration_sha256").as_string(),
          *report.at("native_request_sha256").as_string(),
          std::string(64U, 'c'),
          *report.at("source_bank_report_sha256").as_string(),
          start,
          start + family().shape().operational_cap_ns};
}
auto channel_for_family(s::PilotCheckpointChannelContext context)
    -> p::Result<std::shared_ptr<s::PilotSourceChannel>> {
  return family().profile() == s::PilotFamilyProfile::exploratory_demo360
             ? s::PilotSourceChannel::create_demo(std::move(context))
             : s::PilotSourceChannel::create(std::move(context));
}
auto identity(std::size_t ordinal = 0U) -> s::PilotCheckpointIdentity {
  const auto plan = definition(ordinal)->metadata_plan();
  const auto& ids = plan.capture.scheduled.service.run_ids;
  return {ordinal, std::string(ids[1U].value()), std::string(ids[0U].value()),
          std::string(64U, 'e')};
}
auto binding(const s::PilotCheckpointScope& sc, const s::PilotCheckpointIdentity& id)
    -> V {
  return V(O{{"session_id", text(sc.session_id)},
             {"declaration_sha256", text(sc.declaration_sha256)},
             {"exact_request_sha256", text(sc.exact_request_sha256)},
             {"program_scope_sha256", text(sc.program_scope_sha256)},
             {"source_bank_report_sha256", text(sc.source_bank_report_sha256)},
             {"window_start_monotonic_ns", number(sc.window_start_monotonic_ns)},
             {"window_end_monotonic_ns", number(sc.window_end_monotonic_ns)},
             {"execution_ordinal", number(id.execution_ordinal)},
             {"run_id", text(id.run_id)},
             {"warmup_run_id", text(id.warmup_run_id)},
             {"prospective_capture_sha256", text(id.prospective_capture_sha256)}});
}
auto stat_fd(int fd) -> struct stat {
  struct stat result{};
  need(::fstat(fd, &result) == 0, "test fstat failed");
  return result;
} auto aliases(const struct stat& source) -> std::size_t {
  auto* directory = ::opendir("/proc/self/fd");
  need(directory != nullptr, "test FD table unavailable");
  std::size_t count = 0U;
  while (const auto* row = ::readdir(directory)) {
    const std::string_view name(row->d_name);
    int fd{};
    const auto parsed = std::from_chars(name.data(), name.data() + name.size(), fd);
    if (parsed.ec != std::errc{} || parsed.ptr != name.data() + name.size())
      continue;
    struct stat value{};
    if (::fstat(fd, &value) == 0 && value.st_dev == source.st_dev &&
        value.st_ino == source.st_ino)
      ++count;
  }
  need(::closedir(directory) == 0, "test FD table close failed");
  return count;
}
struct Source final {
  Fd fd;
  struct stat info{};
  explicit Source(const s::PilotCaptureSource& source, bool sealed = true,
                  bool writable = false, bool corrupt = false) {
    std::array<unsigned char, 16U> bytes{};
    const std::array<std::uint64_t, 2U> words{source.origin_ticks + 101U,
                                              source.origin_ticks + 202U};
    for (std::size_t i = 0U; i < words.size(); ++i)
      for (std::size_t j = 0U; j < 8U; ++j)
        bytes[i * 8U + j] =
            static_cast<unsigned char>((words[i] >> ((7U - j) * 8U)) & 255U);
    if (corrupt)
      bytes.back() ^= 1U;
    Fd writer(static_cast<int>(::syscall(SYS_memfd_create, "SOFTWARE-stage18-source",
                                         MFD_CLOEXEC | MFD_ALLOW_SEALING)));
    need(writer.get() > 2, "test memfd creation failed");
    need(::write(writer.get(), bytes.data(), bytes.size()) ==
             static_cast<ssize_t>(bytes.size()),
         "test BE source write failed");
    if (sealed)
      need(::fcntl(writer.get(), F_ADD_SEALS,
                   F_SEAL_WRITE | F_SEAL_GROW | F_SEAL_SHRINK | F_SEAL_SEAL) == 0,
           "test memfd seals failed");
    fd.reset(::open(("/proc/self/fd/" + std::to_string(writer.get())).c_str(),
                    (writable ? O_RDWR : O_RDONLY) | O_CLOEXEC));
    need(fd.get() > 2, "test source reopen failed");
    info = stat_fd(fd.get());
  }
};
enum class PacketSender : unsigned char { controller, foreign_process };
void send_packet(int fd, std::string raw, std::span<const int> descriptors = {},
                 PacketSender sender = PacketSender::controller) {
  need(descriptors.size() <= 4U, "test rights bound exceeded");
  alignas(cmsghdr) std::array<unsigned char, CMSG_SPACE(4U * sizeof(int))> control{};
  iovec data{raw.data(), raw.size()};
  msghdr message{};
  message.msg_iov = &data;
  message.msg_iovlen = 1U;
  if (!descriptors.empty()) {
    message.msg_control = control.data();
    message.msg_controllen = CMSG_SPACE(descriptors.size_bytes());
    auto* header = CMSG_FIRSTHDR(&message);
    header->cmsg_level = SOL_SOCKET;
    header->cmsg_type = SCM_RIGHTS;
    header->cmsg_len = CMSG_LEN(descriptors.size_bytes());
    std::memcpy(CMSG_DATA(header), descriptors.data(), descriptors.size_bytes());
  }
  const auto expected = static_cast<ssize_t>(raw.size());
  if (sender == PacketSender::foreign_process) {
    // The endpoint still has the controller's SO_PEERCRED. The real sender of
    // this otherwise valid packet is a different PID. Build everything before
    // fork: the native receiver is another thread, so the child only performs
    // async-signal-safe sendmsg/_exit and never runs C++ cleanup.
    const auto child = ::fork();
    need(child >= 0, "test foreign sender fork failed");
    if (child == 0)
      ::_exit(::sendmsg(fd, &message, MSG_NOSIGNAL) == expected ? 0 : 1);
    int status{};
    pid_t waited{};
    do {
      waited = ::waitpid(child, &status, 0);
    } while (waited < 0 && errno == EINTR);
    need(waited == child && WIFEXITED(status) && WEXITSTATUS(status) == 0,
         "test foreign sender did not send and exit successfully");
  } else {
    need(::sendmsg(fd, &message, MSG_NOSIGNAL) == expected,
         "test SCM_RIGHTS packet send failed");
  }
}
auto receive_packet(int fd) -> std::string {
  pollfd wait{fd, POLLIN, 0};
  need(::poll(&wait, 1U, 5000) == 1, "test packet receive timed out");
  std::array<char, s::kPilotSourcePacketBytes + 1U> bytes{};
  alignas(cmsghdr) std::array<unsigned char, CMSG_SPACE(8U * sizeof(int))> control{};
  iovec data{bytes.data(), bytes.size()};
  msghdr message{};
  message.msg_iov = &data;
  message.msg_iovlen = 1U;
  message.msg_control = control.data();
  message.msg_controllen = control.size();
  const auto received = ::recvmsg(fd, &message, MSG_CMSG_CLOEXEC);
  need(received >= 0 && (message.msg_flags & (MSG_TRUNC | MSG_CTRUNC)) == 0,
       "test receive failed or truncated");
  bool rights = false;
  for (auto* header = CMSG_FIRSTHDR(&message); header;
       header = CMSG_NXTHDR(&message, header)) {
    if (header->cmsg_level == SOL_SOCKET && header->cmsg_type == SCM_RIGHTS) {
      rights = true;
      const auto count = (header->cmsg_len - CMSG_LEN(0U)) / sizeof(int);
      for (std::size_t i = 0U; i < count; ++i) {
        int leaked{};
        std::memcpy(&leaked, CMSG_DATA(header) + i * sizeof(int), sizeof(leaked));
        static_cast<void>(::close(leaked));
      }
    }
  }
  need(!rights, "native request/LOADED must never carry descriptors");
  return {bytes.data(), static_cast<std::size_t>(received)};
}

class Stage18SourceSoftware : public ::testing::Test {
protected:
  Pair sockets;
  s::PilotCheckpointScope original_scope{scope()};
  std::shared_ptr<s::PilotSourceChannel> channel;
  void SetUp() override {
    int observed_type{};
    socklen_t length = sizeof(observed_type);
    ASSERT_EQ(::getsockopt(sockets.client.get(), SOL_SOCKET, SO_TYPE, &observed_type,
                           &length),
              0)
        << "test socket descriptor=" << sockets.client.get() << " errno=" << errno;
    ASSERT_EQ(observed_type, SOCK_SEQPACKET);
    auto made = channel_for_family(
        {sockets.client.get(), static_cast<int>(::getpid()), original_scope});
    ASSERT_TRUE(made) << (made.errors().empty() ? "no diagnostic"
                                                : made.errors().front().message);
    channel = made.value();
  }
  auto request(const s::PilotCheckpointIdentity& id, std::uint64_t maximum,
               std::uint64_t deadline) -> V {
    return V(O{{"schema_version", text("cpu-prefetch-stage18-source-request/1")},
               {"binding", binding(original_scope, id)},
               {"maximum_vector_bytes", number(maximum)},
               {"deadline_monotonic_ns", number(deadline)},
               {"execution_authority", V(false)}});
  }
  enum class WaitAtLoaded : unsigned char { no, yes };
  auto exchange(std::string_view fault = {}, std::size_t ordinal = 0U,
                WaitAtLoaded wait_at_loaded = WaitAtLoaded::yes) -> Transfer {
    const auto def = definition(ordinal);
    const auto id = identity(ordinal);
    Source warmup(def->sources()[0U], fault != "unsealed", fault == "writable",
                  fault == "payload_hash");
    Source measurement(def->sources()[1U]);
    std::vector<int> descriptors{warmup.fd.get(), measurement.fd.get()};
    std::vector<int> reserved;
    if (fault == "reserved_alias")
      reserved.push_back(warmup.fd.get());
    const auto deadline =
        now() + (fault == "missing_release" ? 200'000'000U : 5'000'000'000U);
    const std::uint64_t maximum = fault == "budget" ? 47U : 48U;
    auto future = std::async(std::launch::async, [&] {
      return channel->acquire(def, id, {maximum, deadline}, reserved);
    });
    const auto raw_request = receive_packet(sockets.parent.get());
    EXPECT_EQ(raw_request, canonical(request(id, maximum, deadline)));
    auto parsed = json::parse(raw_request);
    need(parsed.has_value(), "native source request is malformed");
    const auto& req = object(parsed.value());
    const auto& capture =
        object(family().report().at("captures").as_array()->at(ordinal));
    const auto& source_ordinals = *capture.at("source_ordinals").as_array();
    V::Array rows;
    const std::array<Source*, 2U> originals{&warmup, &measurement};
    for (std::size_t i = 0U; i < originals.size(); ++i) {
      const auto& source = def->sources()[i];
      const auto& original = *originals[i];
      rows.emplace_back(
          O{{"phase", text(i == 0U ? "warmup" : "measurement")},
            {"source_ordinal", source_ordinals[i]},
            {"artifact_id", text(source.artifact_id)},
            {"canonical_sha256", text(source.canonical_sha256)},
            {"offered_count", number(source.offered_count)},
            {"origin_ticks", number(source.origin_ticks)},
            {"horizon_ticks", number(source.horizon_ticks)},
            {"device", number(original.info.st_dev)},
            {"inode", number(original.info.st_ino)},
            {"size_bytes", number(static_cast<std::uint64_t>(original.info.st_size))},
            {"offset_bytes", number(0U)}});
    }
    auto first = object(rows[0U]);
    if (fault == "count")
      first.at("offered_count") = number(3U);
    if (fault == "hash")
      first.at("canonical_sha256") = text(std::string(64U, '0'));
    if (fault == "extent")
      first.at("size_bytes") = number(8U);
    if (fault == "offset")
      first.at("offset_bytes") = number(1U);
    if (fault == "inode")
      first.at("inode") = number(0U);
    if (fault == "source_ordinal")
      first.at("source_ordinal") = number(287U);
    rows[0U] = V(std::move(first));
    O offer{{"schema_version", text("cpu-prefetch-stage18-source-offer/1")},
            {"binding", req.at("binding")},
            {"maximum_vector_bytes", number(maximum)},
            {"deadline_monotonic_ns", number(deadline)},
            {"block_ordinal", number(def->block_ordinal())},
            {"context_ordinal", number(def->context_ordinal())},
            {"sources", V(rows)},
            {"execution_authority", V(false)}};
    if (fault == "context")
      offer.at("context_ordinal") = number(17U);
    if (fault == "binding") {
      auto changed = object(offer.at("binding"));
      changed.at("session_id") = text("different-session");
      offer.at("binding") = V(std::move(changed));
    }
    if (fault == "deadline")
      offer.at("deadline_monotonic_ns") = number(deadline - 1U);
    if (fault == "authority")
      offer.at("execution_authority") = V(true);
    if (fault == "missing_fd")
      descriptors.pop_back();
    if (fault == "extra_fd")
      descriptors.push_back(warmup.fd.get());
    if (fault == "duplicate_fd")
      descriptors[1U] = descriptors[0U];
    Fd wrong(::open("/dev/null", O_RDONLY | O_CLOEXEC));
    need(wrong.get() > 2, "test wrong descriptor open failed");
    const auto wrong_identity = stat_fd(wrong.get());
    const auto wrong_aliases = aliases(wrong_identity);
    if (fault == "wrong_fd")
      descriptors[0U] = wrong.get();
    const auto raw_offer = canonical(V(offer));
    std::string raw_loaded, raw_released;
    send_packet(sockets.parent.get(),
                fault == "oversized" ? std::string(s::kPilotSourcePacketBytes + 1U, ' ')
                                     : raw_offer,
                descriptors,
                fault == "foreign_offer" ? PacketSender::foreign_process
                                         : PacketSender::controller);
    const bool loads = fault.empty() || fault == "missing_release" ||
                       fault == "wrong_release" || fault == "release_fd" ||
                       fault == "foreign_release";
    if (loads) {
      V::Array summaries;
      for (std::size_t i = 0U; i < rows.size(); ++i) {
        auto summary = object(rows[i]);
        summary.emplace("loaded_count", number(2U));
        summary.emplace("first_deadline",
                        number(def->sources()[i].origin_ticks + 101U));
        summary.emplace("last_deadline", number(def->sources()[i].origin_ticks + 202U));
        summary.emplace("descriptor_closed", V(true));
        summaries.emplace_back(std::move(summary));
      }
      const O expected_loaded{
          {"schema_version", text("cpu-prefetch-stage18-source-loaded/1")},
          {"binding", req.at("binding")},
          {"deadline_monotonic_ns", number(deadline)},
          {"transfer_sha256", text(digest(raw_offer))},
          {"sources", V(summaries)},
          {"execution_authority", V(false)}};
      raw_loaded = receive_packet(sockets.parent.get());
      EXPECT_EQ(raw_loaded, canonical(V(expected_loaded)));
      // Only our two parent handles may survive at LOADED. This observes real
      // kernel aliases, including received SCM_RIGHTS copies, before RELEASED.
      EXPECT_EQ(aliases(warmup.info), 1U);
      EXPECT_EQ(aliases(measurement.info), 1U);
      EXPECT_EQ(::lseek(warmup.fd.get(), 0, SEEK_CUR), 0);
      EXPECT_EQ(::lseek(measurement.fd.get(), 0, SEEK_CUR), 0);
      EXPECT_EQ(future.wait_for(std::chrono::milliseconds(
                    wait_at_loaded == WaitAtLoaded::yes ? 20 : 0)),
                std::future_status::timeout);
      if (fault != "foreign_release") {
        warmup.fd.reset();
        measurement.fd.reset();
        EXPECT_EQ(aliases(warmup.info), 0U);
        EXPECT_EQ(aliases(measurement.info), 0U);
      }
      if (fault != "missing_release") {
        O released{
            {"schema_version", text("cpu-prefetch-stage18-source-released/1")},
            {"binding", req.at("binding")},
            {"deadline_monotonic_ns", number(deadline)},
            {"transfer_sha256", text(fault == "wrong_release" ? std::string(64U, '0')
                                                              : digest(raw_offer))},
            {"source_pair_released", V(true)},
            {"execution_authority", V(false)}};
        const std::array<int, 1U> extra{wrong.get()};
        raw_released = canonical(V(released));
        send_packet(sockets.parent.get(), raw_released,
                    fault == "release_fd" ? std::span<const int>(extra)
                                          : std::span<const int>{},
                    fault == "foreign_release" ? PacketSender::foreign_process
                                               : PacketSender::controller);
      }
    }
    auto result = future.get();
    if (!loads) {
      EXPECT_TRUE(receive_packet(sockets.parent.get()).empty())
          << "an invalid offer must fail before LOADED";
    }
    if (fault == "missing_release") {
      EXPECT_GE(now(), deadline);
    }
    EXPECT_EQ(aliases(warmup.info), warmup.fd.get() >= 0 ? 1U : 0U);
    EXPECT_EQ(aliases(measurement.info), measurement.fd.get() >= 0 ? 1U : 0U);
    EXPECT_EQ(aliases(wrong_identity), wrong_aliases);
    if (fault.empty() && wait_at_loaded == WaitAtLoaded::yes && result) {
      // The Python fixture driver validates these exact sent/received bytes
      // against the final schema. Never substitute reconstructed examples.
      for (const auto& packet : {raw_request, raw_offer, raw_loaded, raw_released})
        std::cout << "STAGE18_SOURCE_PACKET " << packet << '\n';
    }
    return result;
  }
  void rejected(const Transfer& result, std::uint64_t ordinal = 0U) {
    EXPECT_FALSE(result);
    EXPECT_TRUE(channel->stopped());
    EXPECT_TRUE(channel->failed());
    EXPECT_EQ(channel->next_ordinal(), ordinal);
  }
};

TEST_F(Stage18SourceSoftware, LoadsOwnedVectorsClosesBeforeLoadedAndWaitsForRelease) {
  const auto result = exchange();
  ASSERT_TRUE(result);
  const auto& report = result.value().report;
  EXPECT_EQ(report.at("parent_release_observed"), V(true));
  EXPECT_EQ(report.at("original_descriptors_closed"), V(true));
  EXPECT_EQ(report.at("owned_capture_prepared"), V(true));
  const auto& rows = *report.at("sources").as_array();
  ASSERT_EQ(rows.size(), 2U);
  for (std::size_t i = 0U; i < rows.size(); ++i) {
    const auto& row = object(rows[i]);
    EXPECT_EQ(row.at("loaded_count"), number(2U));
    EXPECT_EQ(row.at("first_deadline"),
              number(definition()->sources()[i].origin_ticks + 101U));
    EXPECT_EQ(row.at("last_deadline"),
              number(definition()->sources()[i].origin_ticks + 202U));
    EXPECT_EQ(row.at("descriptor_closed"), V(true));
  }
  EXPECT_FALSE(result.value().capture.bind({}));
  EXPECT_FALSE(channel->failed());
  EXPECT_FALSE(channel->stopped());
  EXPECT_EQ(channel->next_ordinal(), 1U);
  for (const auto key :
       {"execution_authority", "native_capture_executed", "hardware_access_performed",
        "accepted_generation_verified", "phase18_authority"})
    EXPECT_EQ(report.at(key), V(false));
}

class Stage18SourceBadOfferSoftware
    : public Stage18SourceSoftware,
      public ::testing::WithParamInterface<std::string> {};
TEST_P(Stage18SourceBadOfferSoftware, RejectsAndClosesRightsWithoutRetry) {
  rejected(exchange(GetParam()));
  rejected(
      channel->acquire(definition(), identity(), {48U, now() + 1'000'000'000U}, {}));
}
INSTANTIATE_TEST_SUITE_P(
    All, Stage18SourceBadOfferSoftware,
    ::testing::Values("missing_fd", "extra_fd", "duplicate_fd", "wrong_fd", "writable",
                      "unsealed", "payload_hash", "hash", "count", "extent", "offset",
                      "inode", "source_ordinal", "context", "binding", "deadline",
                      "authority", "reserved_alias", "budget", "oversized"));

TEST_F(Stage18SourceSoftware, MissingReleaseUsesOriginalDeadlineAndStops) {
  rejected(exchange("missing_release"));
}
TEST_F(Stage18SourceSoftware, WrongReleaseDigestStopsWithoutReturningCapture) {
  rejected(exchange("wrong_release"));
}
TEST_F(Stage18SourceSoftware, ReleaseMustBeDescriptorFree) {
  rejected(exchange("release_fd"));
}
TEST_F(Stage18SourceSoftware, ForeignPidOfferClosesRightsAndStopsBeforeLoaded) {
  rejected(exchange("foreign_offer"));
  rejected(
      channel->acquire(definition(), identity(), {48U, now() + 1'000'000'000U}, {}));
}
TEST_F(Stage18SourceSoftware, ForeignPidReleaseCannotReleaseStillActiveParentPair) {
  rejected(exchange("foreign_release"));
  rejected(
      channel->acquire(definition(), identity(), {48U, now() + 1'000'000'000U}, {}));
}
TEST_F(Stage18SourceSoftware, FactoryDuplicatesAuthenticatedEndpoint) {
  const int owned = channel->reserved_descriptor();
  ASSERT_NE(owned, sockets.client.get());
  EXPECT_NE(::fcntl(owned, F_GETFD) & FD_CLOEXEC, 0);
  sockets.client.reset();
  ASSERT_TRUE(exchange());
  channel.reset();
  EXPECT_EQ(::fcntl(owned, F_GETFD), -1);
}
TEST_F(Stage18SourceSoftware, OutOfOrderExpiredAndOutsideWindowStopBeforeIo) {
  for (unsigned mode = 0U; mode < 3U; ++mode) {
    Pair fresh;
    auto made = channel_for_family(
        {fresh.client.get(), static_cast<int>(::getpid()), original_scope});
    ASSERT_TRUE(made);
    channel = made.value();
    const auto id = identity(mode == 0U ? 1U : 0U);
    const auto deadline = mode == 1U   ? now() - 1U
                          : mode == 2U ? original_scope.window_end_monotonic_ns + 1U
                                       : now() + 1'000'000'000U;
    rejected(channel->acquire(definition(), id, {48U, deadline}, {}));
    std::array<char, 1U> byte{};
    const auto received =
        ::recv(fresh.parent.get(), byte.data(), byte.size(), MSG_DONTWAIT);
    EXPECT_LE(received, 0);
  }
}
TEST_F(Stage18SourceSoftware, ReplayStopsAtAlreadyAdvancedOrdinal) {
  ASSERT_TRUE(exchange());
  rejected(
      channel->acquire(definition(), identity(), {48U, now() + 1'000'000'000U}, {}),
      1U);
}
TEST_F(Stage18SourceSoftware, CompleteProfileStreamStopsWithoutCaptureOrRetry) {
  for (std::size_t ordinal = 0U; ordinal < family().shape().captures; ++ordinal) {
    SCOPED_TRACE(ordinal);
    ASSERT_TRUE(exchange({}, ordinal, WaitAtLoaded::no));
    ASSERT_EQ(channel->next_ordinal(), ordinal + 1U);
    ASSERT_FALSE(channel->failed());
    ASSERT_EQ(channel->stopped(), ordinal + 1U == family().shape().captures);
  }
  auto exhausted = identity();
  exhausted.execution_ordinal = family().shape().captures;
  rejected(channel->acquire(definition(), exhausted, {48U, now() + 1'000'000'000U}, {}),
           family().shape().captures);
}
TEST_F(Stage18SourceSoftware, ClosedConstructorsRejectWrongWindowAndCaptureProfile) {
  Pair fresh;
  auto four = original_scope, seven = original_scope;
  four.window_end_monotonic_ns = four.window_start_monotonic_ns + 345600000000000U;
  seven.window_end_monotonic_ns =
      seven.window_start_monotonic_ns + s::kPilotOperationalCapNs;
  EXPECT_FALSE(s::PilotSourceChannel::create(
      {fresh.client.get(), static_cast<int>(::getpid()), four}));
  EXPECT_FALSE(s::PilotSourceChannel::create_demo(
      {fresh.client.get(), static_cast<int>(::getpid()), seven}));
  auto wrong = family().profile() == s::PilotFamilyProfile::exploratory_demo360
                   ? s::PilotSourceChannel::create(
                         {fresh.client.get(), static_cast<int>(::getpid()), seven})
                   : s::PilotSourceChannel::create_demo(
                         {fresh.client.get(), static_cast<int>(::getpid()), four});
  ASSERT_TRUE(wrong);
  EXPECT_NE(wrong.value()->profile(), family().profile());
  EXPECT_FALSE(
      wrong.value()->acquire(definition(), identity(), {48U, now() + 1000000000U}, {}));
  char byte{};
  EXPECT_LE(::recv(fresh.parent.get(), &byte, 1U, MSG_DONTWAIT), 0);
}
TEST(Stage18SourceFactorySoftware, RejectsStreamAndWrongKernelPeer) {
  Pair stream(SOCK_STREAM), packet;
  EXPECT_FALSE(
      channel_for_family({stream.client.get(), static_cast<int>(::getpid()), scope()}));
  EXPECT_FALSE(channel_for_family(
      {packet.client.get(), static_cast<int>(::getpid()) + 1, scope()}));
}
} // namespace
