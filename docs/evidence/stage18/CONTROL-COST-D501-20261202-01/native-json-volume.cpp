// SOFTWARE metadata-processing cost probe. Never a runner or admission issuer.
#include <cerrno>
#include <chrono>
#include <cstdint>
#include <fcntl.h>
#include <iostream>
#include <string>
#include <sys/resource.h>
#include <sys/stat.h>
#include <unistd.h>

#include "cpu_prefetch/protocol/json.hpp"

namespace {
auto now() -> std::int64_t {
  return std::chrono::duration_cast<std::chrono::nanoseconds>(
             std::chrono::steady_clock::now().time_since_epoch())
      .count();
}
} // namespace

auto main(int argc, char** argv) -> int {
  if (argc != 2)
    return 2;
  const auto start = now();
  const auto fd = ::open(argv[1], O_RDONLY | O_CLOEXEC | O_NOFOLLOW | O_NONBLOCK);
  if (fd < 0)
    return 3;
  struct stat info {};
  if (::fstat(fd, &info) != 0 || !S_ISREG(info.st_mode) || info.st_nlink != 1 ||
      info.st_size <= 0 || info.st_size > 512LL * 1024LL * 1024LL) {
    ::close(fd);
    return 4;
  }
  std::string input(static_cast<std::size_t>(info.st_size), '\0');
  std::size_t position = 0;
  while (position < input.size()) {
    const auto count = ::read(fd, input.data() + position, input.size() - position);
    if (count < 0 && errno == EINTR)
      continue;
    if (count <= 0) {
      ::close(fd);
      return 5;
    }
    position += static_cast<std::size_t>(count);
  }
  char extra{};
  const auto end_read = ::read(fd, &extra, 1);
  const auto closed = ::close(fd);
  if (end_read != 0 || closed != 0)
    return 6;
  const auto loaded = now();
  std::int64_t parsed_at{}, canonical_at{};
  std::size_t output_bytes{};
  bool equal{};
  {
    auto parsed = cpu_prefetch::protocol::json::parse(input);
    if (!parsed || parsed.value().as_object() == nullptr)
      return 7;
    const auto& object = *parsed.value().as_object();
    const auto marker = object.find("engineering_only");
    if (marker == object.end() || marker->second.as_bool() == nullptr ||
        !*marker->second.as_bool())
      return 8;
    parsed_at = now();
    auto canonical = cpu_prefetch::protocol::json::canonicalize(parsed.value());
    if (!canonical)
      return 9;
    canonical_at = now();
    output_bytes = canonical.value().size();
    equal = canonical.value() == input;
  }
  const auto freed = now();
  struct rusage usage {};
  if (::getrusage(RUSAGE_SELF, &usage) != 0 || !equal)
    return 10;
  std::cout << "{\"schema_version\":\"cpu-prefetch-software-json-volume-cost/1\","
               "\"engineering_only\":true,\"input_bytes\":"
            << input.size() << ",\"output_bytes\":" << output_bytes
            << ",\"read_ns\":" << loaded - start
            << ",\"parse_ns\":" << parsed_at - loaded
            << ",\"canonicalize_ns\":" << canonical_at - parsed_at
            << ",\"compare_and_destroy_ns\":" << freed - canonical_at
            << ",\"elapsed_ns\":" << freed - start
            << ",\"peak_rss_kib\":" << usage.ru_maxrss
            << ",\"canonical_equal_input\":true,\"scientific_measurements\":0,"
               "\"input_buffer_release_in_parent_elapsed_only\":true,"
               "\"execution_authority\":false}\n";
  return 0;
}
