#include "cpu_prefetch/analysis/stage18_pilot_sizing.hpp"
#include <algorithm>
#include <bit>
#include <cmath>
#include <limits>
#include <set>
#include <stdexcept>
#include <time.h>

namespace cpu_prefetch::analysis::stage18 {
namespace {
using Value = protocol::json::Value;
using Object = Value::Object;
constexpr std::array<std::string_view, 4U> names{"H1", "H2", "H3_TRAIN",
                                                 "H3_VALIDATION"};
constexpr std::array<std::size_t, 4U> widths{7U, 20U, 270U, 540U};
constexpr std::array<std::uint64_t, 4U> floors{20U, 20U, 12U, 8U};
constexpr std::string_view selector_sha =
    "a46a8fee33d807a8836e827c82822a63e604305bca01ed71872590b382a5e2cd";
constexpr std::string_view method_sha =
    "bec6abcfe6316aad27297b7c64f669cd79f9d881b03eb87b076e9249333349a6";
void need(bool ok, const char* message) {
  if (!ok)
    throw std::invalid_argument(message);
}
void before(std::uint64_t deadline) {
  timespec now{};
  need(::clock_gettime(CLOCK_MONOTONIC, &now) == 0 && now.tv_sec >= 0,
       "monotonic clock unavailable");
  const auto value = static_cast<std::uint64_t>(now.tv_sec) * 1000000000ULL +
                     static_cast<std::uint64_t>(now.tv_nsec);
  need(value < deadline, "original numerical analysis deadline expired");
}
template <class T> auto failure(const std::exception& e) -> protocol::Result<T> {
  return protocol::Result<T>::failure(
      {{protocol::ErrorCategory::cross_field, "$stage18/sizing",
        "D418-NUMERICAL-BOUNDARY", e.what()}});
}
auto sha(std::span<const std::byte> bytes) -> std::string {
  return workload::sha256(bytes).hex();
}
auto canonical_sha(const Object& value) -> std::string {
  auto raw = protocol::json::canonicalize(Value(value));
  need(raw.has_value(), "canonical numerical metadata failed");
  const auto& text = raw.value();
  return sha(std::as_bytes(std::span(text.data(), text.size())));
}
auto bits(double value) -> Value {
  need(std::isfinite(value), "nonfinite numerical result cannot be serialized");
  constexpr std::string_view hex = "0123456789abcdef";
  auto word = std::bit_cast<std::uint64_t>(value);
  std::string out(16U, '0');
  for (std::size_t i = 0U; i < 16U; ++i) {
    out[15U - i] = hex[word & 15U];
    word >>= 4U;
  }
  return Value(std::move(out));
}
auto string(std::string_view value) -> Value { return Value(std::string(value)); }
auto number(std::uint64_t value) -> Value {
  return Value(protocol::json::Number{protocol::json::Number::Kind::unsigned_integer,
                                      std::to_string(value), value});
}
auto member(const Object& o, std::string_view key) -> const Value& {
  const auto i = o.find(key);
  need(i != o.end(), "missing sizing field");
  return i->second;
}
void fields(const Object& o, std::initializer_list<std::string_view> keys) {
  need(o.size() == keys.size(), "sizing field set differs");
  for (const auto key : keys)
    static_cast<void>(member(o, key));
}
auto object(const Value& v) -> const Object& {
  need(v.as_object() != nullptr, "sizing object required");
  return *v.as_object();
}
auto text(const Object& o, std::string_view key) -> const std::string& {
  const auto* p = member(o, key).as_string();
  need(p != nullptr, "sizing text required");
  return *p;
}
auto integer(const Value& v) -> std::uint64_t {
  const auto* p = v.as_number();
  need(p && p->kind == protocol::json::Number::Kind::unsigned_integer,
       "exact unsigned sizing integer required");
  return std::get<std::uint64_t>(p->value);
}
auto integer(const Object& o, std::string_view key) -> std::uint64_t {
  return integer(member(o, key));
}
auto array(const Object& o, std::string_view key, std::size_t n)
    -> const Value::Array& {
  const auto* p = member(o, key).as_array();
  need(p && p->size() == n, "complete sizing array required");
  return *p;
}
void hash_field(const Object& o, std::string_view key) {
  const auto& s = text(o, key);
  need(s.size() == 64U && std::all_of(s.begin(), s.end(),
                                      [](char ch) {
                                        return (ch >= '0' && ch <= '9') ||
                                               (ch >= 'a' && ch <= 'f');
                                      }),
       "canonical sizing digest required");
}
auto block_name(std::size_t i) -> std::string {
  return "S18-D402-PILOT-00" + std::to_string(i + 1U);
}
auto subset_name(std::size_t i) -> std::string {
  return i == 0U ? "FULL" : "OMIT-" + block_name(i - 1U);
}
auto key_json(workload::PhiloxKey key) -> Value {
  return Value(Value::Array{number(key.words[0]), number(key.words[1])});
}
auto scale_met(double maximum, double minimum) -> bool {
  static_assert(std::numeric_limits<double>::is_iec559 &&
                std::numeric_limits<double>::digits == 53);
  int a = 0, b = 0;
  const auto x = static_cast<std::uint64_t>(std::ldexp(std::frexp(maximum, &a), 53));
  const auto y = static_cast<std::uint64_t>(std::ldexp(std::frexp(minimum, &b), 53));
  if (a - b > 1)
    return false;
  if (a < b)
    return true;
  return (a == b ? 4U : 8U) * x <= 5U * y;
}
auto comparison_value(const CompleteBlockResponse& block, protocol::H3Context context,
                      const protocol::H3Candidate& candidate) -> double {
  const auto contexts = orchestration::h3_contexts();
  const auto i = std::find(contexts.begin(), contexts.end(), context);
  need(i != contexts.end(), "registered H3 context required");
  const auto n = static_cast<std::size_t>(i - contexts.begin());
  const auto placement = n < 3U ? protocol::Placement::near : protocol::Placement::far;
  const auto working = static_cast<protocol::WorkingSetClass>(n % 3U);
  for (const auto& cell : block.cells)
    if (cell.package == candidate.package &&
        cell.hardware_state == candidate.requested_hardware_state &&
        cell.placement == placement && cell.working_set == working &&
        cell.load == protocol::LoadLevel::l050)
      return cell.log_p999;
  throw std::invalid_argument("missing required H3 candidate");
}
} // namespace

auto approved_key(std::string_view family, std::string_view subset)
    -> workload::PhiloxKey {
  need(std::find(names.begin(), names.end(), family) != names.end(),
       "registered family key required");
  bool valid = false;
  for (std::size_t i = 0U; i < 9U; ++i)
    valid = valid || subset == subset_name(i);
  need(valid, "registered subset key required");
  std::string preimage = "CPU-PREFETCH/STAGE18/D402/PILOT-SIZING/PHILOX-KEY-v1";
  preimage.push_back('\0');
  preimage += family;
  preimage.push_back('\0');
  preimage += subset;
  const auto digest =
      workload::sha256(std::as_bytes(std::span(preimage.data(), preimage.size())));
  workload::PhiloxKey out{{0U, 0U}};
  for (std::size_t i = 0U; i < 8U; ++i)
    out.words[i / 4U] |= std::to_integer<std::uint32_t>(digest.bytes()[i])
                         << (8U * (i % 4U));
  return out;
}

auto family_vectors(std::span<const CompleteBlockResponse> blocks)
    -> protocol::Result<std::array<Matrix, 4U>> {
  try {
    need(blocks.size() == 8U, "eight complete temporal blocks required");
    const auto expected = orchestration::expected_stage_a_cells();
    std::set<std::string> ids;
    std::array<Matrix, 4U> out;
    for (const auto& block : blocks) {
      need(ids.insert(std::string(block.block_id.value())).second &&
               !block.block_id.value().empty() && block.cells.size() == 180U,
           "distinct complete block identities required");
      std::set<decltype(expected)::value_type> cells;
      for (const auto& c : block.cells) {
        const auto key = std::make_tuple(c.package, c.hardware_state, c.placement,
                                         c.working_set, c.load);
        need(std::isfinite(c.log_p999) &&
                 std::find(expected.begin(), expected.end(), key) != expected.end() &&
                 cells.insert(key).second,
             "finite registered unique cell required");
      }
      auto h1 = h1_block_contrasts(block);
      auto h2 = h2_block_contrasts(block);
      need(h1.has_value() && h2.has_value(), "registered contrast construction failed");
      out[0].push_back(h1.value());
      out[1].push_back(h2.value());
      std::vector<double> train, validation;
      for (const auto& p : orchestration::h3_training_pairs())
        train.push_back(comparison_value(block, p.context, p.left) -
                        comparison_value(block, p.context, p.right));
      for (const auto& p : orchestration::h3_validation_family())
        validation.push_back(comparison_value(block, p.context, p.left) -
                             comparison_value(block, p.context, p.right));
      out[2].push_back(std::move(train));
      out[3].push_back(std::move(validation));
    }
    return protocol::Result<std::array<Matrix, 4U>>::success(out);
  } catch (const std::exception& e) {
    return failure<std::array<Matrix, 4U>>(e);
  }
}

auto bootstrap(const Matrix& input, workload::PhiloxKey key, std::size_t replicates,
               Tail tail, std::uint64_t deadline_ns)
    -> protocol::Result<BootstrapSummary> {
  try {
    before(deadline_ns);
    const auto n = input.size();
    need(n >= 2U && n <= 8U && replicates >= 2U && replicates <= 20000U,
         "bounded bootstrap dimensions required");
    need(tail == Tail::two_sided || tail == Tail::one_sided ||
             tail == Tail::standard_error_only,
         "registered bootstrap tail required");
    const auto width = input.front().size();
    need(width > 0U && width <= 540U, "bounded bootstrap family width required");
    for (const auto& row : input)
      need(row.size() == width &&
               std::all_of(row.begin(), row.end(),
                           [](double v) { return std::isfinite(v); }),
           "finite rectangular complete-block vectors required");
    std::vector<double> original(width, 0.0);
    std::vector<bool> constant(width, true);
    for (const auto& row : input)
      for (std::size_t j = 0U; j < width; ++j) {
        original[j] += row[j];
        constant[j] = constant[j] && row[j] == input[0][j];
      }
    for (auto& value : original)
      value /= static_cast<double>(n);
    // Only this bounded B*width working matrix is kept; never returned through
    // Result::success, which otherwise copies its argument.
    std::vector<double> estimates(replicates * width, 0.0);
    std::vector<double> means(width, 0.0);
    workload::DeterministicStream stream(key);
    std::uint64_t ordinal = 0U;
    std::string domain = "D418-PILOT-BOOTSTRAP-INDEX-U8-v1";
    domain.push_back('\0');
    std::vector<std::byte> draws;
    draws.reserve(domain.size() + 9U + replicates * n);
    for (const auto ch : domain)
      draws.push_back(static_cast<std::byte>(ch));
    draws.push_back(static_cast<std::byte>(n));
    for (unsigned i = 0U; i < 8U; ++i)
      draws.push_back(static_cast<std::byte>(
          (static_cast<std::uint64_t>(replicates) >> (56U - 8U * i)) & 255U));
    const auto bound = static_cast<std::uint64_t>(n);
    const auto threshold = (std::uint64_t{0U} - bound) % bound;
    for (std::size_t b = 0U; b < replicates; ++b) {
      if (b % 256U == 0U)
        before(deadline_ns);
      for (std::size_t draw_index = 0U; draw_index < n; ++draw_index) {
        std::uint64_t selected = 0U;
        for (;;) {
          need(ordinal != std::numeric_limits<std::uint64_t>::max(),
               "bootstrap draw ordinal overflow");
          const auto draw = stream.draw(ordinal++);
          if (draw >= threshold) {
            selected = draw % bound;
            break;
          }
        }
        draws.push_back(static_cast<std::byte>(selected));
        for (std::size_t j = 0U; j < width; ++j)
          estimates[b * width + j] += input[static_cast<std::size_t>(selected)][j];
      }
      for (std::size_t j = 0U; j < width; ++j) {
        estimates[b * width + j] /= static_cast<double>(n);
        means[j] += estimates[b * width + j];
      }
    }
    for (auto& value : means)
      value /= static_cast<double>(replicates);
    std::vector<double> errors(width, 0.0);
    for (std::size_t b = 0U; b < replicates; ++b) {
      if (b % 256U == 0U)
        before(deadline_ns);
      for (std::size_t j = 0U; j < width; ++j) {
        const auto d = estimates[b * width + j] - means[j];
        errors[j] += d * d;
      }
    }
    std::size_t zeros = 0U;
    for (std::size_t j = 0U; j < width; ++j) {
      errors[j] = constant[j]
                      ? 0.0
                      : std::sqrt(errors[j] / static_cast<double>(replicates - 1U));
      need(std::isfinite(errors[j]), "nonfinite bootstrap standard error");
      if (errors[j] == 0.0)
        ++zeros;
    }
    std::optional<double> critical;
    if (zeros == 0U && tail != Tail::standard_error_only) {
      std::vector<double> statistics;
      statistics.reserve(replicates);
      for (std::size_t b = 0U; b < replicates; ++b) {
        if (b % 256U == 0U)
          before(deadline_ns);
        double maximum = 0.0;
        for (std::size_t j = 0U; j < width; ++j) {
          const auto d = (estimates[b * width + j] - original[j]) / errors[j];
          need(std::isfinite(d), "nonfinite bootstrap standardized deviation");
          maximum = std::max(maximum, tail == Tail::one_sided ? d : std::abs(d));
        }
        statistics.push_back(maximum);
      }
      std::sort(statistics.begin(), statistics.end());
      critical = statistics[(95U * replicates + 99U) / 100U - 1U];
    }
    const auto digest = sha(draws);
    before(deadline_ns);
    return protocol::Result<BootstrapSummary>::success(
        {std::move(errors), critical, zeros, ordinal, digest});
  } catch (const std::exception& e) {
    return failure<BootstrapSummary>(e);
  }
}

auto required_count(double se, std::optional<double> critical, std::size_t n,
                    std::uint64_t floor) -> protocol::Result<std::uint64_t> {
  try {
    need(std::isfinite(se) && se > 0.0 &&
             (!critical || (std::isfinite(*critical) && *critical > 0.0)) && n >= 2U &&
             n <= 8U && floor > 0U,
         "positive finite sizing scale and valid subset required");
    const auto target = std::log(21.0 / 20.0) / 2.0;
    const auto met = [&](std::uint64_t r) {
      auto width = se * std::sqrt(static_cast<double>(n) / static_cast<double>(r));
      if (critical)
        width *= *critical;
      return std::isfinite(width) && width <= target;
    };
    std::uint64_t high = floor;
    while (!met(high)) {
      if (high > std::numeric_limits<std::uint64_t>::max() / 2U) {
        high = std::numeric_limits<std::uint64_t>::max();
        need(met(high), "required count outside uint64 domain");
        break;
      }
      high *= 2U;
    }
    auto low = floor;
    while (low < high) {
      const auto mid = low + (high - low) / 2U;
      if (met(mid))
        high = mid;
      else
        low = mid + 1U;
    }
    return protocol::Result<std::uint64_t>::success(low);
  } catch (const std::exception& e) {
    return failure<std::uint64_t>(e);
  }
}

// The fixed production metadata adapter is separate from the generic numerical
// kernels above, so software tests cannot relax the experiment's B or family.
auto describe_pilot_sizing(const Object& request) -> protocol::Result<Object> {
  try {
    fields(request,
           {"schema_version", "approved_selector_sha256",
            "approved_method_contract_sha256", "declaration_sha256",
            "candidate_report_sha256", "numerical_report_bindings_sha256", "cell_order",
            "bootstrap_profile", "rng_algorithm_version", "bootstrap_replicates",
            "analysis_deadline_monotonic_ns", "blocks", "keys"});
    need(text(request, "schema_version") ==
                 "cpu-prefetch-stage18-pilot-sizing-input/1" &&
             text(request, "approved_selector_sha256") == selector_sha &&
             text(request, "approved_method_contract_sha256") == method_sha,
         "fixed accepted method binding differs");
    for (const auto key : {"declaration_sha256", "candidate_report_sha256",
                           "numerical_report_bindings_sha256"})
      hash_field(request, key);
    need(text(request, "cell_order") == "PACKAGE_STATE_PLACEMENT_WORKING_LOAD-v1" &&
             text(request, "bootstrap_profile") == kBootstrapProfile &&
             text(request, "rng_algorithm_version") == workload::kDeterministicSuite &&
             integer(request, "bootstrap_replicates") == 20000U,
         "fixed pilot bootstrap contract differs");
    const auto deadline = integer(request, "analysis_deadline_monotonic_ns");
    before(deadline);
    const auto& keys = array(request, "keys", 36U);
    for (std::size_t f = 0U; f < 4U; ++f)
      for (std::size_t s = 0U; s < 9U; ++s) {
        const auto& item = object(keys[f * 9U + s]);
        fields(item, {"family", "subset", "key_words_u32_le"});
        need(text(item, "family") == names[f] && text(item, "subset") == subset_name(s),
             "fixed key membership/order differs");
        const auto& words = array(item, "key_words_u32_le", 2U);
        const auto expected = approved_key(names[f], subset_name(s));
        need(integer(words[0]) == expected.words[0] &&
                 integer(words[1]) == expected.words[1],
             "fixed key words differ");
      }
    std::vector<CompleteBlockResponse> blocks;
    const auto expected = orchestration::expected_stage_a_cells();
    const auto& source_blocks = array(request, "blocks", 8U);
    std::size_t undefined = 0U;
    for (std::size_t bi = 0U; bi < 8U; ++bi) {
      const auto& block = object(source_blocks[bi]);
      fields(block, {"block_id", "p999_ticks"});
      need(text(block, "block_id") == block_name(bi),
           "fixed complete block membership differs");
      auto parsed = protocol::BlockId::parse(block_name(bi), "$block");
      need(parsed.has_value(), "block identity failed");
      CompleteBlockResponse response{
          parsed.value(), protocol::BlockRole::not_applicable, {}};
      const auto& quantiles = array(block, "p999_ticks", 180U);
      for (std::size_t ci = 0U; ci < 180U; ++ci) {
        const auto& q = quantiles[ci];
        const auto value = q.is_null() ? 0U : integer(q);
        if (value == 0U)
          ++undefined;
        const auto [p, h, place, w, l] = expected[ci];
        // Placeholder logs are never analyzed when any required quantile is
        // empty/zero. Their complete unresolved population is retained below.
        response.cells.push_back(
            {p, h, place, w, l,
             value == 0U ? 0.0 : std::log(static_cast<double>(value))});
      }
      blocks.push_back(std::move(response));
    }
    const auto request_sha = canonical_sha(request);
    std::optional<std::array<Matrix, 4U>> vectors;
    if (undefined == 0U) {
      auto result = family_vectors(blocks);
      need(result.has_value(), "complete pilot contrasts invalid");
      vectors = std::move(result.value());
    }
    Value::Array families;
    std::array<std::optional<std::uint64_t>, 4U> worst{};
    bool all = true;
    for (std::size_t f = 0U; f < 4U; ++f) {
      Value::Array subsets;
      std::vector<double> scales;
      std::uint64_t largest = 0U;
      bool valid = true;
      for (std::size_t s = 0U; s < 9U; ++s) {
        before(deadline);
        const auto n = s == 0U ? 8U : 7U;
        const auto key = approved_key(names[f], subset_name(s));
        Object row{{"subset", Value(subset_name(s))},
                   {"subset_blocks", number(n)},
                   {"family_width", number(widths[f])},
                   {"key_words_u32_le", key_json(key)},
                   {"bootstrap_replicates_evaluated", number(0U)},
                   {"draw_ordinal", number(0U)},
                   {"selected_indices_sha256", Value()},
                   {"standard_errors_bits", Value(Value::Array{})},
                   {"maximum_standard_error_bits", Value()},
                   {"critical_value_bits", Value()},
                   {"scale_bits", Value()},
                   {"candidate_count", Value()},
                   {"zero_standard_error_columns", Value()},
                   {"status", string("UNRESOLVED_INPUT_QUANTILE")}};
        if (vectors) {
          Matrix selected;
          for (std::size_t bi = 0U; bi < 8U; ++bi)
            if (s == 0U || bi != s - 1U)
              selected.push_back((*vectors)[f][bi]);
          const auto tail = f == 2U   ? Tail::standard_error_only
                            : f == 3U ? Tail::one_sided
                                      : Tail::two_sided;
          auto result = bootstrap(selected, key, 20000U, tail, deadline);
          need(result.has_value(), "pilot bootstrap computation failed");
          const auto& summary = result.value();
          Value::Array errors;
          for (const auto value : summary.standard_errors)
            errors.push_back(bits(value));
          const auto maximum = *std::max_element(summary.standard_errors.begin(),
                                                 summary.standard_errors.end());
          row["standard_errors_bits"] = Value(std::move(errors));
          row["maximum_standard_error_bits"] = bits(maximum);
          row["bootstrap_replicates_evaluated"] = number(20000U);
          row["draw_ordinal"] = number(summary.draw_ordinal);
          row["selected_indices_sha256"] = Value(summary.selected_indices_sha256);
          row["zero_standard_error_columns"] = number(summary.zero_standard_errors);
          if (summary.critical)
            row["critical_value_bits"] = bits(*summary.critical);
          if (summary.zero_standard_errors != 0U) {
            row["status"] = string("UNRESOLVED_REQUIRED_STANDARD_ERROR");
            valid = false;
          } else {
            const auto scale = maximum * std::sqrt(static_cast<double>(n)) *
                               (summary.critical ? *summary.critical : 1.0);
            auto count = required_count(maximum, summary.critical, n, floors[f]);
            if (!(std::isfinite(scale) && scale > 0.0 && count.has_value())) {
              row["status"] = string("UNRESOLVED_COUNT_OR_SCALE");
              valid = false;
            } else {
              row["status"] = string("NUMERICAL_CANDIDATE_ONLY");
              row["scale_bits"] = bits(scale);
              row["candidate_count"] = number(count.value());
              scales.push_back(scale);
              largest = std::max(largest, count.value());
            }
          }
        } else
          valid = false;
        subsets.emplace_back(std::move(row));
      }
      Value sensitivity, ratio;
      if (valid && scales.size() == 9U) {
        const auto extrema = std::minmax_element(scales.begin(), scales.end());
        const auto value = *extrema.second / *extrema.first;
        ratio = bits(value);
        const auto met = scale_met(*extrema.second, *extrema.first);
        sensitivity = Value(met);
        if (met)
          worst[f] = largest;
        else
          all = false;
      } else
        all = false;
      Value go;
      if (f < 2U && valid)
        go = Value(largest <= 30U);
      if (f < 2U && (!valid || largest > 30U))
        all = false;
      families.emplace_back(
          Object{{"family", Value(std::string(names[f]))},
                 {"family_width", number(widths[f])},
                 {"minimum_count", number(floors[f])},
                 {"subsets", Value(std::move(subsets))},
                 {"scale_ratio_bits", ratio},
                 {"sensitivity_met", sensitivity},
                 {"worst_candidate_count", valid ? number(largest) : Value()},
                 {"h1h2_go_no_go_met", go}});
    }
    Value counts;
    if (all && std::all_of(worst.begin(), worst.end(),
                           [](const auto& v) { return v.has_value(); })) {
      const auto r12 = std::max(*worst[0], *worst[1]);
      if (*worst[2] <= std::numeric_limits<std::uint64_t>::max() - *worst[3]) {
        const auto total = std::max(r12, *worst[2] + *worst[3]);
        if (total <= std::numeric_limits<std::uint64_t>::max() / 180U)
          counts = Value(Object{{"r_h1", number(*worst[0])},
                                {"r_h2", number(*worst[1])},
                                {"r12", number(r12)},
                                {"r_train", number(*worst[2])},
                                {"r_validation", number(*worst[3])},
                                {"r_total", number(total)},
                                {"planned_captures", number(180U * total)}});
      }
    }
    Object out{{"schema_version", string("cpu-prefetch-stage18-pilot-sizing/1")},
               {"method_id", string("D402-QHCB8-PILOT-SIZING-v1")},
               {"native_request_sha256", Value(request_sha)},
               {"declaration_sha256", member(request, "declaration_sha256")},
               {"candidate_report_sha256", member(request, "candidate_report_sha256")},
               {"numerical_report_bindings_sha256",
                member(request, "numerical_report_bindings_sha256")},
               {"approved_selector_sha256", Value(std::string(selector_sha))},
               {"approved_method_contract_sha256", Value(std::string(method_sha))},
               {"numeric_encoding", string("IEEE754_BINARY64_HEX_BITS-v1")},
               {"status", string(counts.is_null() ? "NUMERICAL_SIZING_UNRESOLVED"
                                                  : "NUMERICAL_COUNTS_ONLY")},
               {"required_captures", number(1440U)},
               {"required_blocks", number(8U)},
               {"bootstrap_replicates", number(20000U)},
               {"undefined_quantile_cells", number(undefined)},
               {"families", Value(std::move(families))},
               {"provisional_counts", counts},
               {"bootstrap_matrix_payload_peak_bytes",
                number(undefined == 0U ? 86400000U : 0U)}};
    for (const auto flag :
         {"raw_reconciliation_performed", "source_provenance_verified",
          "measurement_zero_loss_verified", "run_validity_assessed",
          "empirical_covariance_qualified", "final_repetitions_selected",
          "restricted_analysis_access_verified", "treatment_effects_released",
          "h3_candidates_selected", "whole_process_resources_qualified",
          "whole_runtime_eta_qualified", "execution_authority", "phase18_authority"})
      out.emplace(flag, Value(false));
    before(deadline);
    return protocol::Result<Object>::success(out);
  } catch (const std::exception& e) {
    return failure<Object>(e);
  }
}
} // namespace cpu_prefetch::analysis::stage18
