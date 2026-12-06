#ifndef CPU_PREFETCH_ANALYSIS_STAGE18_PILOT_SIZING_HPP
#define CPU_PREFETCH_ANALYSIS_STAGE18_PILOT_SIZING_HPP
#include "cpu_prefetch/analysis/analysis.hpp"
#include "cpu_prefetch/protocol/json.hpp"
#include <array>

namespace cpu_prefetch::analysis::stage18 {
using Matrix = std::vector<std::vector<double>>;
enum class Tail : std::uint8_t { two_sided, standard_error_only, one_sided };
struct BootstrapSummary final {
  std::vector<double> standard_errors;
  std::optional<double> critical;
  std::size_t zero_standard_errors;
  std::uint64_t draw_ordinal;
  std::string selected_indices_sha256;
};
// Numerical reference kernel. Production metadata fixes n=7/8, B=20000 and
// complete family widths/keys. This generic kernel grants no run authority.
[[nodiscard]] auto bootstrap(const Matrix&, workload::PhiloxKey, std::size_t replicates,
                             Tail, std::uint64_t deadline_ns)
    -> protocol::Result<BootstrapSummary>;
[[nodiscard]] auto family_vectors(std::span<const CompleteBlockResponse>)
    -> protocol::Result<std::array<Matrix, 4U>>;
[[nodiscard]] auto required_count(double maximum_se, std::optional<double> critical,
                                  std::size_t subset_blocks, std::uint64_t floor)
    -> protocol::Result<std::uint64_t>;
[[nodiscard]] auto approved_key(std::string_view family, std::string_view subset)
    -> workload::PhiloxKey;
// Cold metadata only: no worker dispatcher, mappings, raw reads or H3 selection.
[[nodiscard]] auto describe_pilot_sizing(const protocol::json::Value::Object&)
    -> protocol::Result<protocol::json::Value::Object>;
} // namespace cpu_prefetch::analysis::stage18
#endif
