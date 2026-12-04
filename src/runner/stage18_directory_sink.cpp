#include "cpu_prefetch/runner/stage18_directory_sink.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include <cerrno>
#include <dirent.h>
#include <fcntl.h>
#include <limits>
#include <sys/stat.h>
#include <sys/statvfs.h>
#include <unistd.h>

namespace cpu_prefetch::runner::stage18 {
namespace {
void need(bool ok, const char* message) {
  if (!ok)
    throw std::invalid_argument(message);
}
auto error(std::string message) -> protocol::ValidationError {
  return {protocol::ErrorCategory::cross_field, "$stage18/directory-sink",
          "S18-DURABLE-PUBLICATION", std::move(message)};
}
auto now() -> std::uint64_t {
  timespec value{};
  need(::clock_gettime(CLOCK_MONOTONIC, &value) == 0 && value.tv_sec >= 0 &&
           value.tv_nsec >= 0 && value.tv_nsec < 1000000000,
       "publication clock failed");
  const auto seconds = static_cast<std::uint64_t>(value.tv_sec);
  const auto nanos = static_cast<std::uint64_t>(value.tv_nsec);
  need(seconds <= (std::numeric_limits<std::uint64_t>::max() - nanos) / 1000000000U,
       "publication clock overflow");
  return seconds * 1000000000U + nanos;
}
auto directory(int fd) -> struct stat {
  struct stat value{};
  need(::fstat(fd, &value) == 0 && S_ISDIR(value.st_mode) &&
           value.st_uid == ::geteuid() && (value.st_mode & 0077) == 0,
       "private owned output directory required");
  return value;
} void empty_directory(int fd) {
  const int independent =
      ::openat(fd, ".", O_RDONLY | O_DIRECTORY | O_NOFOLLOW | O_CLOEXEC);
  need(independent >= 0, "cannot inspect fresh output directory");
  auto* scan = ::fdopendir(independent);
  if (!scan) {
    static_cast<void>(::close(independent));
    throw std::invalid_argument("cannot inspect fresh output entries");
  }
  bool empty = true;
  errno = 0;
  while (const auto* row = ::readdir(scan)) {
    const std::string_view name(row->d_name);
    if (name != "." && name != "..") {
      empty = false;
      break;
    }
  }
  const bool scanned = errno == 0;
  const bool closed = ::closedir(scan) == 0;
  need(empty && scanned && closed,
       "fresh empty output directory required; no adoption");
}
} // namespace
PilotDirectorySink::PilotDirectorySink(int fd, PilotDirectorySinkLimits limits,
                                       bool serialized)
    : directory_(fd), pid_(::getpid()), thread_(std::this_thread::get_id()),
      limits_(limits), serialized_(serialized) {
  const auto value = directory(fd);
  device_ = value.st_dev;
  inode_ = value.st_ino;
}
auto PilotDirectorySink::create(int fd, PilotDirectorySinkLimits limits)
    -> protocol::Result<std::shared_ptr<PilotDirectorySink>> {
  return create_impl(fd, limits, false);
}
auto PilotDirectorySink::create_serialized(int fd, PilotDirectorySinkLimits limits)
    -> protocol::Result<std::shared_ptr<PilotDirectorySink>> {
  return create_impl(fd, limits, true);
}
auto PilotDirectorySink::create_impl(int fd, PilotDirectorySinkLimits limits,
                                     bool serialized)
    -> protocol::Result<std::shared_ptr<PilotDirectorySink>> {
  int owned = -1;
  try {
    need(fd > 2 && limits.maximum_artifact_bytes > 0U &&
             limits.maximum_artifact_bytes <= limits.total_bytes &&
             limits.maximum_files > 0U,
         "positive finite publication limits required");
    static_cast<void>(directory(fd));
    const int flags = ::fcntl(fd, F_GETFL);
    need(flags >= 0 && (flags & O_PATH) == 0 && (flags & O_ACCMODE) == O_RDONLY,
         "readable output-directory descriptor required");
    empty_directory(fd);
    owned = ::fcntl(fd, F_DUPFD_CLOEXEC, 3);
    need(owned > 2, "output directory duplication failed");
    auto sink = std::unique_ptr<PilotDirectorySink>(
        new PilotDirectorySink(owned, limits, serialized));
    owned = -1;
    sink->guard();
    return protocol::Result<std::shared_ptr<PilotDirectorySink>>::success(
        std::shared_ptr<PilotDirectorySink>(std::move(sink)));
  } catch (const std::exception& e) {
    if (owned >= 0)
      static_cast<void>(::close(owned));
    return protocol::Result<std::shared_ptr<PilotDirectorySink>>::failure(
        error(e.what()));
  }
}
PilotDirectorySink::~PilotDirectorySink() noexcept {
  static_cast<void>(::close(directory_));
}
void PilotDirectorySink::guard() {
  need(::getpid() == pid_ && (serialized_ || std::this_thread::get_id() == thread_),
       "publication owner PID/thread differs");
  need(!failed_, "publication owner stopped; no retry");
  const auto value = directory(directory_);
  need(value.st_dev == device_ && value.st_ino == inode_,
       "owned output directory changed");
  const auto current = now();
  need((!last_ || current >= *last_) && current < limits_.deadline_monotonic_ns,
       "original publication deadline expired or clock regressed");
  last_ = current;
}
auto PilotDirectorySink::publish(stage17::ArtifactPayload payload)
    -> protocol::Result<stage17::ArtifactBinding> {
  int output = -1;
  std::unique_lock<std::recursive_mutex> publication_lock(publication_,
                                                          std::defer_lock);
  try {
    // Reject a fork before touching its inherited mutex. The default factory
    // also retains strict thread ownership; the capture factory opts in.
    need(::getpid() == pid_ && (serialized_ || std::this_thread::get_id() == thread_),
         "publication owner PID/thread differs");
    need(publication_lock.try_lock(), "concurrent publication forbidden");
    guard();
    need(!busy_, "reentrant publication forbidden");
    busy_ = true;
    need(!payload.file_name.empty() && payload.file_name.size() <= 256U &&
             payload.file_name != "." && payload.file_name != ".." &&
             payload.file_name.find('/') == std::string::npos &&
             payload.file_name.find('\0') == std::string::npos,
         "invalid fixed output name");
    need(payload.bytes.size() <= limits_.maximum_artifact_bytes &&
             payload.bytes.size() <= limits_.total_bytes - used_ &&
             files_ < limits_.maximum_files,
         "prospective publication byte/file quota exceeded");
    struct statvfs space{};
    need(::fstatvfs(directory_, &space) == 0 && space.f_frsize > 0U,
         "output free-space observation failed");
    const auto unit = static_cast<std::uint64_t>(space.f_frsize);
    need(payload.bytes.size() <= std::numeric_limits<std::uint64_t>::max() - unit + 1U,
         "publication extent overflow");
    const auto blocks =
        payload.bytes.size() / unit + (payload.bytes.size() % unit != 0U ? 1U : 0U);
    need(space.f_bavail > 0U && blocks < space.f_bavail &&
             (space.f_bavail - blocks - 1U) >=
                 limits_.reserve_bytes / unit +
                     (limits_.reserve_bytes % unit != 0U ? 1U : 0U) &&
             space.f_favail > 0U,
         "output free space/inodes/reserve exceeded");
    const auto digest = workload::sha256(payload.bytes).hex();
    guard();
    output = ::openat(directory_, payload.file_name.c_str(),
                      O_WRONLY | O_CREAT | O_EXCL | O_NOFOLLOW | O_CLOEXEC, 0600);
    need(output >= 0, "original output already exists or exclusive creation failed");
    ++files_;
    used_ += payload.bytes.size();
    std::size_t offset = 0U;
    while (offset < payload.bytes.size()) {
      guard();
      const auto count =
          ::write(output, payload.bytes.data() + offset, payload.bytes.size() - offset);
      need(count > 0 &&
               static_cast<std::size_t>(count) <= payload.bytes.size() - offset,
           "original output write incomplete");
      offset += static_cast<std::size_t>(count);
    }
    guard();
    need(::fchmod(output, 0400) == 0 && ::fsync(output) == 0,
         "original file chmod/fsync failed");
    const int closing = output;
    output = -1; // Linux close is never retried, including EINTR.
    const bool closed = ::close(closing) == 0;
    const bool durable = ::fsync(directory_) == 0;
    need(closed && durable, "original writer close/directory fsync failed");
    guard();
    busy_ = false;
    return protocol::Result<stage17::ArtifactBinding>::success(
        {std::move(payload.role), std::move(payload.schema_identity),
         std::move(payload.media_type), std::move(payload.file_name),
         payload.bytes.size(), digest});
  } catch (const std::exception& e) {
    // An unowned competing call must not clear busy_ or poison the active
    // publisher. Recursive calls own the lock and still stop the outer call.
    if (publication_lock.owns_lock()) {
      failed_ = true;
      busy_ = false;
    }
    if (output >= 0) {
      static_cast<void>(::close(output));
      static_cast<void>(::fsync(directory_)); // Best effort preserves partial evidence;
                                              // never a success claim.
    }
    return protocol::Result<stage17::ArtifactBinding>::failure(error(e.what()));
  }
}
} // namespace cpu_prefetch::runner::stage18
