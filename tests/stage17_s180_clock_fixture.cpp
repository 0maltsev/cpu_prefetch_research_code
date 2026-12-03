// Software-only clock process endpoint; never linked into the research worker.
#include <csignal>
#include <cstdio>
#include <cstring>
#include <fcntl.h>
#include <string>
#include <sys/stat.h>
#include <unistd.h>

void write_demo_raw(std::FILE* output, bool near, bool failed, bool strict_failure) {
  const auto lower = failed ? -300000 : strict_failure ? -150000 : -60000;
  const auto upper = -lower;
  const auto width = upper - lower;
  const auto* strict_passed = failed || strict_failure ? "false" : "true";
  const std::string window =
      "{\"interval_nonempty\":true,\"lower_picoseconds\":" + std::to_string(lower) +
      ",\"midpoint_twice_picoseconds\":0,\"upper_picoseconds\":" +
      std::to_string(upper) + ",\"width_picoseconds\":" + std::to_string(width) + "}";
  const std::string direction =
      "{\"causal_regressions\":0,\"exchange_count_per_window\":100000,"
      "\"midpoint_range_twice_picoseconds\":0,\"window_start_span_nanoseconds\":"
      "60000000000,"
      "\"windows\":[" +
      window + "," + window + "," + window + "]}";
  const std::string observations = "{\"consumer_to_producer\":" + direction +
                                   ",\"producer_to_consumer\":" + direction + "}";
  static_cast<void>(std::fprintf(
      output,
      "{\"consumer_cpu\":%d,\"consumer_delta_count\":10000000,"
      "\"consumer_per_core_passed\":true,\"consumer_pinned\":true,"
      "\"consumer_prime_read_count\":100000,\"consumer_to_producer_window_count\":3,"
      "\"cross_core_observations\":%s,\"cross_core_passed\":%s,"
      "\"exchanges_per_window\":100000,\"pair\":\"%s\","
      "\"policy_id\":\"CLOCK-QUAL-LMRV2-DEMO-ONLY\","
      "\"policy_limits\":{\"interval_width_picoseconds\":500000,"
      "\"midpoint_range_twice_picoseconds\":200000,\"offset_lower_picoseconds\":-"
      "250000,"
      "\"offset_upper_picoseconds\":250000},"
      "\"producer_cpu\":0,\"producer_delta_count\":10000000,"
      "\"producer_per_core_passed\":true,\"producer_pinned\":true,"
      "\"producer_prime_read_count\":100000,\"producer_to_consumer_window_count\":3,"
      "\"schema_version\":\"cpu-prefetch-stage18-demo-clock-pair-raw/2\","
      "\"strict_cross_core_passed\":%s,\"strict_pair_passed\":%s}",
      near ? 1 : 8, observations.c_str(), failed ? "false" : "true",
      near ? "near" : "far", strict_passed, strict_passed));
}

auto main(int argc, char** argv) -> int {
  const bool demo = argc == 7;
  if ((argc != 5 && argc != 7) || std::strcmp(argv[1], "--qualify-pair") != 0 ||
      std::strcmp(argv[3], "--output") != 0 ||
      (demo && (std::strcmp(argv[5], "--clock-policy") != 0 ||
                std::strcmp(argv[6], "CLOCK-QUAL-LMRV2-DEMO-ONLY") != 0)))
    return 91;
  const bool near = std::strcmp(argv[2], "near") == 0;
  if (!near && std::strcmp(argv[2], "far") != 0)
    return 92;
  char root[4096]{};
  if (std::snprintf(root, sizeof(root), "%s", argv[4]) < 0)
    return 93;
  for (int n = 0; n < 3; ++n) {
    auto* slash = std::strrchr(root, '/');
    if (slash == nullptr)
      return 94;
    *slash = '\0';
  }
  char witness[8192]{};
  static_cast<void>(std::snprintf(witness, sizeof(witness),
                                  "%s/compaction/worker-%s.json", root, argv[2]));
  // Wait for actual parent pidfd/image/cgroup registration. This is test-only
  // coordination, not a qualification time/count or a research entry point.
  struct stat st{};
  int polls = 0;
  while (::stat(witness, &st) != 0 && polls++ < 500)
    static_cast<void>(::usleep(10000));
  if (polls >= 500)
    return 95;
  char mode_path[8192]{};
  static_cast<void>(std::snprintf(mode_path, sizeof(mode_path), "%s/test-mode", root));
  char mode[64]{};
  if (auto* f = std::fopen(mode_path, "rb")) {
    static_cast<void>(std::fread(mode, 1, sizeof(mode) - 1, f));
    static_cast<void>(std::fclose(f));
  }
  if (std::strcmp(mode, "timeout") == 0) {
    for (;;)
      static_cast<void>(::pause());
  }
  if (std::strcmp(mode, "signal") == 0) {
    static_cast<void>(::kill(::getppid(), SIGTERM));
    for (;;)
      static_cast<void>(::pause());
  }
  if (std::strcmp(mode, "escape") == 0) {
    const auto child = ::fork();
    if (child < 0)
      return 97;
    if (child == 0) {
      static_cast<void>(::setsid());
      static_cast<void>(::close(STDOUT_FILENO));
      static_cast<void>(::close(STDERR_FILENO));
      for (;;)
        static_cast<void>(::pause());
    }
  }
  if (std::strcmp(mode, "console") == 0) {
    char block[4096]{};
    for (int n = 0; n < 16; ++n)
      static_cast<void>(::write(STDOUT_FILENO, block, sizeof(block)));
  }
  const bool fail = (near && std::strcmp(mode, "fail-near") == 0) ||
                    (!near && std::strcmp(mode, "fail-far") == 0);
  const bool strict_failure = std::strcmp(mode, "strict-fail-demo-pass") == 0;
  const bool selected_failure = fail || (!demo && strict_failure);
  auto* output = std::fopen(argv[4], "wb");
  if (output == nullptr)
    return 96;
  if (std::strcmp(mode, "malformed") == 0) {
    static_cast<void>(std::fputs("{partial", output));
  } else if (demo) {
    write_demo_raw(output, near, fail, strict_failure);
  } else {
    static_cast<void>(std::fprintf(
        output,
        "{\"consumer_cpu\":%d,\"consumer_delta_count\":10000000,"
        "\"consumer_per_core_passed\":true,\"consumer_pinned\":true,"
        "\"consumer_prime_read_count\":100000,\"consumer_to_producer_window_count\":3,"
        "\"cross_core_passed\":%s,\"exchanges_per_window\":100000,\"pair\":\"%s\","
        "\"producer_cpu\":0,\"producer_delta_count\":10000000,"
        "\"producer_per_core_passed\":true,\"producer_pinned\":true,"
        "\"producer_prime_read_count\":100000,\"producer_to_consumer_window_count\":3,"
        "\"schema_version\":\"cpu-prefetch-stage17-q15-clock-pair-raw/1\"}",
        near ? 1 : 8, selected_failure ? "false" : "true", argv[2]));
  }
  static_cast<void>(std::fclose(output));
  return selected_failure ? 7 : 0;
}
