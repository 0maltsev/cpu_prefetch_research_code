#include "cpu_prefetch/runner/stage18_pilot_layout.hpp"
#include <iostream>

auto main() -> int {
  using Value = cpu_prefetch::protocol::json::Value;
  const auto refuses = [](Value::Object request, std::string_view reason) {
    const auto result =
        cpu_prefetch::runner::stage18::describe_pilot_layouts(std::move(request));
    return !result && result.errors().front().message.find(reason) != std::string::npos;
  };
  const auto eight_mib = std::size_t{8U} * 1024U * 1024U;
  if (!refuses({{"a", Value(std::string(eight_mib, 'x'))},
                {"b", Value(std::string(eight_mib, 'x'))}},
               "aggregate"))
    return 1;
  if (!refuses({{"a", Value(std::string(std::size_t{3U} * 1024U * 1024U, '\0'))}},
               "aggregate"))
    return 2;
  Value nested(nullptr);
  for (std::size_t i = 0U; i < 40U; ++i)
    nested = Value(Value::Array{std::move(nested)});
  if (!refuses({{"a", std::move(nested)}}, "structural"))
    return 3;
  std::cout << "PASS: aggregate bytes, escaped bytes and API nesting reject before "
               "canonicalization\n";
  return 0;
}
