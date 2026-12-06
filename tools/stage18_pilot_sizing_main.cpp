#include "cpu_prefetch/analysis/stage18_pilot_sizing.hpp"
#include <array>
#include <fcntl.h>
#include <iostream>
#include <stdexcept>
#include <sys/stat.h>
#include <unistd.h>

namespace {
constexpr std::size_t maximum_bytes = std::size_t{1U} * 1024U * 1024U;
class Input final {
public:
  explicit Input(const char* path)
      : fd_(::open(path, O_RDONLY | O_CLOEXEC | O_NONBLOCK)) {
    if (fd_ < 0)
      throw std::runtime_error("metadata open failed");
  }
  ~Input() { ::close(fd_); }
  Input(const Input&) = delete;
  auto operator=(const Input&) -> Input& = delete;
  [[nodiscard]] auto read() const -> std::string {
    struct stat info{};
    if (::fstat(fd_, &info) != 0 || !S_ISREG(info.st_mode) || info.st_size <= 0 ||
        static_cast<std::uint64_t>(info.st_size) > maximum_bytes)
      throw std::runtime_error("metadata must be a bounded regular file");
    std::string raw;
    std::array<char, 65536U> buffer{};
    for (;;) {
      const auto n = ::read(fd_, buffer.data(), buffer.size());
      if (n < 0)
        throw std::runtime_error("metadata read failed");
      if (n == 0)
        break;
      if (static_cast<std::size_t>(n) > maximum_bytes - raw.size())
        throw std::runtime_error("metadata byte bound");
      raw.append(buffer.data(), static_cast<std::size_t>(n));
    }
    // Protect the generic recursive JSON parser before it sees untrusted nesting.
    bool quoted = false, escaped = false;
    std::size_t depth = 0U;
    for (const auto ch : raw) {
      if (quoted) {
        if (escaped)
          escaped = false;
        else if (ch == '\\')
          escaped = true;
        else if (ch == '"')
          quoted = false;
      } else if (ch == '"')
        quoted = true;
      else if (ch == '[' || ch == '{') {
        if (++depth > 32U)
          throw std::runtime_error("metadata nesting bound");
      } else if (ch == ']' || ch == '}') {
        if (depth == 0U)
          throw std::runtime_error("metadata nesting invalid");
        --depth;
      }
    }
    return raw;
  }

private:
  int fd_;
};
} // namespace
auto main(int argc, char** argv) -> int {
  try {
    if (argc != 2)
      throw std::runtime_error(
          "usage: cpu_prefetch_stage18_pilot_sizing_tool METADATA_JSON");
    const Input input(argv[1]);
    auto parsed = cpu_prefetch::protocol::json::parse(input.read());
    if (!parsed || !parsed.value().as_object())
      throw std::runtime_error("invalid metadata JSON object");
    auto result = cpu_prefetch::analysis::stage18::describe_pilot_sizing(
        *parsed.value().as_object());
    if (!result)
      throw std::runtime_error(result.errors().front().message);
    const auto output = cpu_prefetch::protocol::json::canonicalize(
        cpu_prefetch::protocol::json::Value(std::move(result.value())));
    if (!output || output.value().size() > maximum_bytes)
      throw std::runtime_error("sizing output byte bound");
    std::cout << output.value() << '\n';
    return std::cout ? 0 : 1;
  } catch (const std::exception& e) {
    std::cerr << "Stage18 cold sizing: " << e.what() << '\n';
    return 1;
  }
}
