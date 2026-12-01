#include "cpu_prefetch/runner/stage18_directory_sink.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include <algorithm>
#include <array>
#include <cerrno>
#include <cstdlib>
#include <fcntl.h>
#include <filesystem>
#include <fstream>
#include <functional>
#include <gtest/gtest.h>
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
