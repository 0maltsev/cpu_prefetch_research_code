#include "cpu_prefetch/runner/stage18_directory_sink.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include <algorithm>
#include <array>
#include <cerrno>
#include <chrono>
#include <cstdlib>
#include <fcntl.h>
#include <filesystem>
#include <fstream>
#include <functional>
#include <future>
#include <gtest/gtest.h>
#include <latch>
#include <limits>
#include <sys/stat.h>
#include <sys/wait.h>
#include <thread>
#include <unistd.h>

namespace {
namespace s = cpu_prefetch::runner::stage18;
using Payload = cpu_prefetch::runner::stage17::ArtifactPayload;
struct Fault final {
  std::string mode;
  std::vector<std::string> events;
  std::function<void()> reenter;
  std::uint64_t expired_clock{0U};
  bool observing{false}, written{false}, sync_completed{false};
};
Fault fault;
auto regular(int fd) -> bool {
  struct stat value{};
  return ::fstat(fd, &value) == 0 && S_ISREG(value.st_mode);
}
auto now() -> std::uint64_t {
  timespec value{};
  if (::clock_gettime(CLOCK_MONOTONIC, &value) != 0)
    throw std::runtime_error("SOFTWARE clock failed");
  return static_cast<std::uint64_t>(value.tv_sec) * 1000000000U +
         static_cast<std::uint64_t>(value.tv_nsec);
}
auto payload(std::string name = "s18-e0-warmup-producer.bin") -> Payload {
  const std::string raw("SOFTWARE\0", 9U);
  const auto bytes = std::as_bytes(std::span(raw));
  return {"SOFTWARE_ORIGINAL",
          "SOFTWARE_ONLY/1",
          "application/octet-stream",
          std::move(name),
          {bytes.begin(), bytes.end()}};
}
class DirectorySinkSoftware : public ::testing::Test {
protected:
  std::filesystem::path root;
  int directory{-1};
  s::PilotDirectorySinkLimits limits{4096U, 16384U, 8U, 0U, 0U};
  std::shared_ptr<s::PilotDirectorySink> sink;
  void SetUp() override {
    fault = {};
    char name[] = "/tmp/stage18-d450-sink-XXXXXX";
    const auto* path = ::mkdtemp(name);
    ASSERT_NE(path, nullptr);
    root = path;
    directory = ::open(root.c_str(), O_RDONLY | O_DIRECTORY | O_CLOEXEC);
    ASSERT_GT(directory, 2);
    limits.deadline_monotonic_ns = now() + 60000000000U;
  }
  void TearDown() override {
    fault.observing = false;
    sink.reset();
    if (directory >= 0)
      static_cast<void>(::close(directory));
    std::error_code ignored;
    std::filesystem::remove_all(root, ignored);
  }
  void create() {
    auto result = s::PilotDirectorySink::create(directory, limits);
    ASSERT_TRUE(result) << (result.errors().empty() ? "" : result.errors()[0].message);
    sink = result.value();
  }
  void create_serialized() {
    auto result = s::PilotDirectorySink::create_serialized(directory, limits);
    ASSERT_TRUE(result) << (result.errors().empty() ? "" : result.errors()[0].message);
    sink = result.value();
  }
  auto publish(Payload value = payload()) {
    fault.observing = true;
    auto result = sink->publish(std::move(value));
    fault.observing = false;
    return result;
  }
  auto raw() -> std::string {
    std::ifstream file(root / "s18-e0-warmup-producer.bin", std::ios::binary);
    return {std::istreambuf_iterator<char>(file), std::istreambuf_iterator<char>()};
  }
  void closed_original() {
    const auto target = root / "s18-e0-warmup-producer.bin";
    struct stat expected{};
    ASSERT_EQ(::stat(target.c_str(), &expected), 0);
    for (const auto& entry : std::filesystem::directory_iterator("/proc/self/fd")) {
      struct stat value{};
      // The directory iterator's own FD may disappear; compare actual originals.
      if (::stat(entry.path().c_str(), &value) == 0) {
        EXPECT_FALSE(value.st_dev == expected.st_dev &&
                     value.st_ino == expected.st_ino);
      }
    }
  }
};
} // namespace

extern "C" auto actual_write(int, const void*, std::size_t) -> ssize_t
    asm("__real_write");
extern "C" auto observed_write(int, const void*, std::size_t) -> ssize_t
    asm("__wrap_write");
extern "C" auto observed_write(int fd, const void* bytes, std::size_t count)
    -> ssize_t {
  if (fault.observing && regular(fd)) {
    fault.events.emplace_back("write");
    if (fault.reenter) {
      auto callback = std::move(fault.reenter);
      callback();
    }
    if (fault.mode == "partial" && fault.written)
      return 0;
    if (fault.mode == "partial" || fault.mode == "short")
      count = std::min(count, std::size_t{3U});
    fault.written = true;
  }
  return actual_write(fd, bytes, count);
}
extern "C" auto actual_fsync(int) -> int asm("__real_fsync");
extern "C" auto observed_fsync(int) -> int asm("__wrap_fsync");
extern "C" auto observed_fsync(int fd) -> int {
  if (fault.observing) {
    const bool file = regular(fd);
    fault.events.emplace_back(file ? "file-fsync" : "directory-fsync");
    if (fault.mode == (file ? "file-fsync" : "directory-fsync")) {
      errno = EIO;
      return -1;
    }
    const int result = actual_fsync(fd);
    if (!file && result == 0)
      fault.sync_completed = true;
    return result;
  }
  return actual_fsync(fd);
}
extern "C" auto actual_close(int) -> int asm("__real_close");
extern "C" auto observed_close(int) -> int asm("__wrap_close");
extern "C" auto observed_close(int fd) -> int {
  const bool file = fault.observing && regular(fd);
  if (file)
    fault.events.emplace_back("writer-close");
  const int result = actual_close(fd);
  if (file && fault.mode == "close") {
    errno = EIO;
    return -1;
  }
  return result;
}
extern "C" auto actual_clock(clockid_t, timespec*) noexcept
    -> int asm("__real_clock_gettime");
extern "C" auto observed_clock(clockid_t, timespec*) noexcept
    -> int asm("__wrap_clock_gettime");
extern "C" auto observed_clock(clockid_t id, timespec* value) noexcept -> int {
  if (fault.observing && fault.sync_completed && fault.expired_clock &&
      id == CLOCK_MONOTONIC) {
    value->tv_sec = static_cast<time_t>(fault.expired_clock / 1000000000U);
    value->tv_nsec = static_cast<long>(fault.expired_clock % 1000000000U);
    return 0;
  }
  return actual_clock(id, value);
}

namespace {
using namespace std::string_literals;
TEST_F(DirectorySinkSoftware, ClosesAndFsyncsBeforeReturningBoundBytes) {
  ASSERT_NO_FATAL_FAILURE(create());
  ASSERT_NE(sink, nullptr);
  ASSERT_EQ(::close(directory), 0);
  directory = -1;
  auto result = publish();
  ASSERT_TRUE(result);
  EXPECT_EQ(raw(), "SOFTWARE\0"s);
  const auto original = payload();
  EXPECT_EQ(result.value().sha256,
            cpu_prefetch::workload::sha256(original.bytes).hex());
  EXPECT_EQ(result.value().size_bytes, 9U);
  EXPECT_EQ(fault.events,
            (std::vector<std::string>{"write", "file-fsync", "writer-close",
                                      "directory-fsync"}));
  struct stat value{};
  ASSERT_EQ(::stat((root / original.file_name).c_str(), &value), 0);
  EXPECT_EQ(value.st_mode & 0777U, 0400U);
  closed_original();
  EXPECT_FALSE(sink->failed());
}
TEST_F(DirectorySinkSoftware, PositiveShortWritesAreCompletedWithoutReopening) {
  ASSERT_NO_FATAL_FAILURE(create());
  fault.mode = "short";
  ASSERT_TRUE(publish());
  EXPECT_EQ(raw(), "SOFTWARE\0"s);
  closed_original();
}
TEST_F(DirectorySinkSoftware, SerializedControllerThreadPrimaryPublicationSucceeds) {
  ASSERT_NO_FATAL_FAILURE(create_serialized());
  const auto creator = std::this_thread::get_id();
  std::thread::id publisher;
  auto primary = payload();
  primary.role = "STAGE18_PRIMARY_RAW";
  primary.schema_identity = "RAW-OBS-U64LE-LP-RUNID-v1";
  auto result =
      cpu_prefetch::protocol::Result<cpu_prefetch::runner::stage17::ArtifactBinding>::
          failure(std::vector<cpu_prefetch::protocol::ValidationError>{});
  std::thread controller([&] {
    publisher = std::this_thread::get_id();
    result = sink->publish(std::move(primary));
  });
  controller.join();
  EXPECT_NE(creator, publisher);
  ASSERT_TRUE(result) << (result.errors().empty() ? "" : result.errors()[0].message);
  EXPECT_EQ(raw(), "SOFTWARE\0"s);
}

TEST_F(DirectorySinkSoftware,
       SerializedControllerPublishesSixArtifactsThenOwnerMetadata) {
  limits.maximum_files = 10U;
  ASSERT_NO_FATAL_FAILURE(create_serialized());
  std::vector<Payload> originals;
  for (const auto* phase : {"warmup", "measurement"}) {
    for (const auto* role : {"producer", "consumer"}) {
      auto value = payload(std::string("s18-e0-") + phase + "-" + role + ".bin");
      value.role = "STAGE18_PRIMARY_RAW";
      value.schema_identity = "RAW-OBS-U64LE-LP-RUNID-v1";
      originals.push_back(std::move(value));
    }
  }
  auto nodes = payload("s18-e0-node-order.bin");
  nodes.role = "STAGE18_NODE_ORDER";
  nodes.schema_identity = "NODEORDER-U64LE-v1";
  originals.push_back(std::move(nodes));
  auto control = payload("s18-e0-control.json");
  control.role = "STAGE18_CAPTURE_CONTROL";
  control.schema_identity = "cpu-prefetch-stage18-pilot-capture-control/1";
  control.media_type = "application/json";
  originals.push_back(std::move(control));
  std::vector<
      cpu_prefetch::protocol::Result<cpu_prefetch::runner::stage17::ArtifactBinding>>
      results;
  std::thread controller([&] {
    for (const auto& value : originals)
      results.push_back(publish(value));
  });
  controller.join();
  ASSERT_EQ(results.size(), 6U);
  for (std::size_t index = 0U; index < results.size(); ++index) {
    ASSERT_TRUE(results[index]);
    const auto& binding = results[index].value();
    const auto& original = originals[index];
    EXPECT_EQ(binding.role, original.role);
    EXPECT_EQ(binding.schema_identity, original.schema_identity);
    EXPECT_EQ(binding.media_type, original.media_type);
    EXPECT_EQ(binding.file_name, original.file_name);
    EXPECT_EQ(binding.size_bytes, original.bytes.size());
    EXPECT_EQ(binding.sha256, cpu_prefetch::workload::sha256(original.bytes).hex());
    std::ifstream file(root / original.file_name, std::ios::binary);
    const std::string bytes{std::istreambuf_iterator<char>(file),
                            std::istreambuf_iterator<char>()};
    EXPECT_EQ(bytes, "SOFTWARE\0"s);
    struct stat value{};
    ASSERT_EQ(::stat((root / original.file_name).c_str(), &value), 0);
    EXPECT_EQ(value.st_mode & 0777U, 0400U);
  }
  for (const auto* name :
       {"s18-e0-checkpoint.json", "s18-native-session-ledger.json"}) {
    auto value = payload(name);
    value.role = "SOFTWARE_METADATA";
    value.schema_identity = "SOFTWARE_METADATA/1";
    value.media_type = "application/json";
    ASSERT_TRUE(publish(std::move(value)));
  }
  EXPECT_EQ(fault.events.size(), 8U * 4U);
  for (std::size_t index = 0U; index < fault.events.size(); index += 4U) {
    EXPECT_EQ(fault.events[index], "write");
    EXPECT_EQ(fault.events[index + 1U], "file-fsync");
    EXPECT_EQ(fault.events[index + 2U], "writer-close");
    EXPECT_EQ(fault.events[index + 3U], "directory-fsync");
  }
  EXPECT_FALSE(sink->failed());
}
TEST_F(DirectorySinkSoftware, SerializedConcurrentCallerCannotPoisonOrClearWriter) {
  ASSERT_NO_FATAL_FAILURE(create_serialized());
  std::promise<void> writing;
  auto entered = writing.get_future();
  std::latch release(1);
  fault.reenter = [&] {
    writing.set_value();
    release.wait();
  };
  auto writer = std::async(std::launch::async, [&] { return publish(); });
  const auto status = entered.wait_for(std::chrono::seconds(5));
  if (status != std::future_status::ready) {
    release.count_down();
    static_cast<void>(writer.get());
    FAIL() << "writer never reached the controlled write boundary";
  }
  auto contender = std::async(std::launch::async, [&] {
    auto result = sink->publish(payload("contender"));
    EXPECT_FALSE(sink->failed());
    return result;
  });
  const auto rejected_without_waiting = contender.wait_for(std::chrono::seconds(5));
  EXPECT_FALSE(sink->failed());
  release.count_down();
  const auto result = contender.get();
  EXPECT_EQ(rejected_without_waiting, std::future_status::ready);
  EXPECT_FALSE(result);
  ASSERT_TRUE(writer.get());
  EXPECT_FALSE(sink->failed());
  EXPECT_EQ(raw(), "SOFTWARE\0"s);
  EXPECT_FALSE(std::filesystem::exists(root / "contender"));
  closed_original();
  ASSERT_TRUE(publish(payload("after-controller")));
}
TEST_F(DirectorySinkSoftware, SerializedReentryRetainsFailureLatchAndPrefix) {
  ASSERT_NO_FATAL_FAILURE(create_serialized());
  fault.reenter = [&] { EXPECT_FALSE(sink->publish(payload("nested"))); };
  EXPECT_FALSE(publish());
  EXPECT_TRUE(sink->failed());
  EXPECT_FALSE(publish(payload("after-failure")));
  EXPECT_FALSE(std::filesystem::exists(root / "nested"));
  EXPECT_FALSE(std::filesystem::exists(root / "after-failure"));
  closed_original();
}
TEST_F(DirectorySinkSoftware, SerializedForkRejectsBeforeInheritedLockedMutex) {
  ASSERT_NO_FATAL_FAILURE(create_serialized());
  bool child_rejected = false;
  fault.reenter = [&] {
    const auto child = ::fork();
    ASSERT_GE(child, 0);
    if (child == 0)
      ::_exit(sink->publish(payload("foreign")) ? 1 : 0);
    int status{};
    ASSERT_EQ(::waitpid(child, &status, 0), child);
    child_rejected = WIFEXITED(status) && WEXITSTATUS(status) == 0;
  };
  ASSERT_TRUE(publish());
  EXPECT_TRUE(child_rejected);
  EXPECT_FALSE(sink->failed());
  EXPECT_FALSE(std::filesystem::exists(root / "foreign"));
}
TEST_F(DirectorySinkSoftware, SerializedInvalidNameRetainsStrictFailureBehavior) {
  ASSERT_NO_FATAL_FAILURE(create_serialized());
  EXPECT_FALSE(publish(payload("../outside")));
  EXPECT_TRUE(sink->failed());
  EXPECT_TRUE(std::filesystem::is_empty(root));
  EXPECT_FALSE(publish(payload("after-invalid")));
}

class DirectorySinkFailureSoftware : public DirectorySinkSoftware,
                                     public ::testing::WithParamInterface<std::string> {
};
TEST_P(DirectorySinkFailureSoftware, KeepsWrittenPrefixClosesWriterAndNeverRetries) {
  ASSERT_NO_FATAL_FAILURE(create());
  fault.mode = GetParam();
  EXPECT_FALSE(publish());
  EXPECT_TRUE(sink->failed());
  EXPECT_EQ(raw(), fault.mode == "partial" ? "SOF" : "SOFTWARE\0"s);
  closed_original();
  EXPECT_FALSE(publish(payload("must-not-be-created")));
  EXPECT_FALSE(std::filesystem::exists(root / "must-not-be-created"));
}
INSTANTIATE_TEST_SUITE_P(ColdSyscalls, DirectorySinkFailureSoftware,
                         ::testing::Values("partial", "file-fsync", "close",
                                           "directory-fsync"));
class DirectorySerializedSinkFailureSoftware
    : public DirectorySinkSoftware,
      public ::testing::WithParamInterface<std::string> {};
TEST_P(DirectorySerializedSinkFailureSoftware,
       KeepsWrittenPrefixClosesWriterAndNeverRetries) {
  ASSERT_NO_FATAL_FAILURE(create_serialized());
  fault.mode = GetParam();
  EXPECT_FALSE(publish());
  EXPECT_TRUE(sink->failed());
  EXPECT_EQ(raw(), fault.mode == "partial" ? "SOF" : "SOFTWARE\0"s);
  closed_original();
  EXPECT_FALSE(publish(payload("must-not-be-created")));
  EXPECT_FALSE(std::filesystem::exists(root / "must-not-be-created"));
}
INSTANTIATE_TEST_SUITE_P(ColdSyscalls, DirectorySerializedSinkFailureSoftware,
                         ::testing::Values("partial", "file-fsync", "close",
                                           "directory-fsync"));

TEST_F(DirectorySinkSoftware, PostFsyncExpiredDeadlineKeepsDataButFails) {
  ASSERT_NO_FATAL_FAILURE(create());
  fault.expired_clock = limits.deadline_monotonic_ns;
  EXPECT_FALSE(publish());
  EXPECT_TRUE(sink->failed());
  EXPECT_EQ(raw(), "SOFTWARE\0"s);
  closed_original();
}
TEST_F(DirectorySinkSoftware, PostFsyncClockRegressionCannotReviveOwner) {
  ASSERT_NO_FATAL_FAILURE(create());
  fault.expired_clock = now() - 1000000000U;
  EXPECT_FALSE(publish());
  fault.expired_clock = 0U;
  EXPECT_TRUE(sink->failed());
  EXPECT_FALSE(publish(payload("must-not-be-created")));
  closed_original();
}
TEST_F(DirectorySinkSoftware, PathOnlyDescriptorCannotOwnPublication) {
  const int descriptor = ::open(root.c_str(), O_PATH | O_DIRECTORY | O_CLOEXEC);
  ASSERT_GT(descriptor, 2);
  EXPECT_FALSE(s::PilotDirectorySink::create(descriptor, limits));
  EXPECT_EQ(::close(descriptor), 0);
  EXPECT_TRUE(std::filesystem::is_empty(root));
}
TEST_F(DirectorySinkSoftware, ExistingOriginalIsNeverOverwrittenOrAdopted) {
  ASSERT_NO_FATAL_FAILURE(create());
  ASSERT_TRUE(publish());
  EXPECT_FALSE(publish());
  EXPECT_EQ(raw(), "SOFTWARE\0"s);
  EXPECT_FALSE(s::PilotDirectorySink::create(directory, limits));
}
TEST_F(DirectorySinkSoftware, FileQuotaStopsBeforeNextCreation) {
  limits.maximum_files = 1U;
  ASSERT_NO_FATAL_FAILURE(create());
  ASSERT_TRUE(publish());
  EXPECT_FALSE(publish(payload("second")));
  EXPECT_FALSE(std::filesystem::exists(root / "second"));
}
TEST_F(DirectorySinkSoftware, TotalByteQuotaStopsBeforeNextCreation) {
  limits.maximum_artifact_bytes = limits.total_bytes = 9U;
  ASSERT_NO_FATAL_FAILURE(create());
  ASSERT_TRUE(publish());
  EXPECT_FALSE(publish(payload("second")));
  EXPECT_FALSE(std::filesystem::exists(root / "second"));
}
TEST_F(DirectorySinkSoftware, ArtifactQuotaRejectsBeforeCreatingAnyFile) {
  limits.maximum_artifact_bytes = 8U;
  create();
  EXPECT_FALSE(publish());
  EXPECT_TRUE(std::filesystem::is_empty(root));
}
TEST_F(DirectorySinkSoftware, ReserveExhaustionStopsBeforeCreation) {
  limits.reserve_bytes = std::numeric_limits<std::uint64_t>::max();
  create();
  EXPECT_FALSE(publish());
  EXPECT_TRUE(std::filesystem::is_empty(root));
}
TEST_F(DirectorySinkSoftware, PermissionDriftStopsBeforeCreation) {
  ASSERT_NO_FATAL_FAILURE(create());
  ASSERT_EQ(::chmod(root.c_str(), 0770), 0);
  EXPECT_FALSE(publish());
  EXPECT_TRUE(std::filesystem::is_empty(root));
}
TEST_F(DirectorySinkSoftware, InvalidNamesAndExpiredLimitsNeverCreateFiles) {
  ASSERT_NO_FATAL_FAILURE(create());
  EXPECT_FALSE(publish(payload("../outside")));
  EXPECT_TRUE(std::filesystem::is_empty(root));
  limits.deadline_monotonic_ns = now() - 1U;
  EXPECT_FALSE(s::PilotDirectorySink::create(directory, limits));
}
TEST_F(DirectorySinkSoftware, ReentrantFailurePoisonsOuterPublication) {
  ASSERT_NO_FATAL_FAILURE(create());
  fault.reenter = [&] { EXPECT_FALSE(sink->publish(payload("nested"))); };
  EXPECT_FALSE(publish());
  EXPECT_TRUE(sink->failed());
  closed_original();
  EXPECT_FALSE(std::filesystem::exists(root / "nested"));
}
TEST_F(DirectorySinkSoftware, ForeignThreadCannotPublishOrPoisonOwner) {
  ASSERT_NO_FATAL_FAILURE(create());
  bool rejected = false;
  std::thread other([&] { rejected = !sink->publish(payload("foreign")); });
  other.join();
  EXPECT_TRUE(rejected);
  EXPECT_FALSE(sink->failed());
  ASSERT_TRUE(publish());
  EXPECT_FALSE(std::filesystem::exists(root / "foreign"));
}
TEST_F(DirectorySinkSoftware, ForkedChildCannotPublishOrPoisonParent) {
  ASSERT_NO_FATAL_FAILURE(create());
  const auto pid = ::fork();
  ASSERT_GE(pid, 0);
  if (pid == 0)
    ::_exit(sink->publish(payload("foreign")) ? 1 : 0);
  int status{};
  ASSERT_EQ(::waitpid(pid, &status, 0), pid);
  ASSERT_TRUE(WIFEXITED(status));
  EXPECT_EQ(WEXITSTATUS(status), 0);
  ASSERT_TRUE(publish());
  EXPECT_FALSE(std::filesystem::exists(root / "foreign"));
}
} // namespace
