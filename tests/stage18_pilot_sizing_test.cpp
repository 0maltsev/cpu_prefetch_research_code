#include "cpu_prefetch/analysis/stage18_pilot_sizing.hpp"
#include "cpu_prefetch/orchestration/precision.hpp"

#include <gtest/gtest.h>

#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <limits>
#include <optional>
#include <stdexcept>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace {
namespace a = cpu_prefetch::analysis;
namespace s = cpu_prefetch::analysis::stage18;
namespace p = cpu_prefetch::protocol;
namespace o = cpu_prefetch::orchestration;
namespace w = cpu_prefetch::workload;
constexpr w::PhiloxKey key{{0x10203040U, 0x50607080U}};

auto deadline() -> std::uint64_t {
  const auto now = std::chrono::duration_cast<std::chrono::nanoseconds>(
                       std::chrono::steady_clock::now().time_since_epoch())
                       .count();
  return static_cast<std::uint64_t>(now) + 60'000'000'000U;
}
auto matrix(std::size_t n) -> s::Matrix {
  s::Matrix result;
  for (std::size_t i = 0U; i < n; ++i)
    result.push_back({static_cast<double>((i * i + 3U * i) % 11U) - 4.0,
                      static_cast<double>((5U * i + 7U) % 13U) - 6.0});
  return result;
}
struct Reference final {
  std::vector<double> errors;
  std::optional<double> critical;
  std::uint64_t cursor{};
  std::size_t zeros{};
};
// Independent two-pass long-double variance oracle. Only the accepted Philox
// primitive is shared; indices, estimates, centering and ECDF are computed here.
auto reference(const s::Matrix& values, std::size_t count, s::Tail tail) -> Reference {
  Reference out;
  const auto n = values.size(), width = values.front().size();
  const w::DeterministicStream stream(key);
  std::vector<std::vector<long double>> samples(count, std::vector<long double>(width));
  const auto bound = static_cast<std::uint64_t>(n);
  const auto reject_below = (std::uint64_t{0U} - bound) % bound;
  for (auto& sample : samples) {
    for (std::size_t draw = 0U; draw < n; ++draw) {
      std::uint64_t word;
      do {
        word = stream.draw(out.cursor++);
      } while (word < reject_below);
      for (std::size_t column = 0U; column < width; ++column)
        sample[column] += values[static_cast<std::size_t>(word % bound)][column];
    }
    for (auto& value : sample)
      value /= static_cast<long double>(n);
  }
  std::vector<long double> means(width), original(width), errors(width);
  for (const auto& sample : samples)
    for (std::size_t j = 0U; j < width; ++j)
      means[j] += sample[j];
  for (const auto& row : values)
    for (std::size_t j = 0U; j < width; ++j)
      original[j] += row[j];
  for (std::size_t j = 0U; j < width; ++j) {
    means[j] /= static_cast<long double>(count);
    original[j] /= static_cast<long double>(n);
    for (const auto& sample : samples) {
      const auto difference = sample[j] - means[j];
      errors[j] += difference * difference;
    }
    errors[j] = std::sqrt(errors[j] / static_cast<long double>(count - 1U));
    out.errors.push_back(static_cast<double>(errors[j]));
    out.zeros += errors[j] == 0.0L;
  }
  if (out.zeros || tail == s::Tail::standard_error_only)
    return out;
  std::vector<long double> maxima;
  for (const auto& sample : samples) {
    auto maximum = -std::numeric_limits<long double>::infinity();
    for (std::size_t j = 0U; j < width; ++j) {
      auto z = (sample[j] - original[j]) / errors[j];
      if (tail == s::Tail::two_sided)
        z = std::abs(z);
      maximum = std::max(maximum, z);
    }
    maxima.push_back(maximum);
  }
  std::sort(maxima.begin(), maxima.end());
  out.critical = static_cast<double>(maxima[(95U * count + 99U) / 100U - 1U]);
  return out;
}

auto critical_value(const std::optional<double>& value) -> double {
  if (!value)
    throw std::logic_error("expected a defined synthetic critical value");
  return *value;
}

TEST(Stage18PilotSizing, SampleVarianceAndContinuousDrawsMatchIndependentOracle) {
  for (std::size_t n = 2U; n <= 8U; ++n) {
    for (const auto tail :
         {s::Tail::two_sided, s::Tail::one_sided, s::Tail::standard_error_only}) {
      SCOPED_TRACE(n);
      const auto input = matrix(n);
      const auto expected = reference(input, 32U, tail);
      const auto actual = s::bootstrap(input, key, 32U, tail, deadline());
      ASSERT_TRUE(actual);
      ASSERT_EQ(actual.value().standard_errors.size(), expected.errors.size());
      for (std::size_t j = 0U; j < expected.errors.size(); ++j)
        EXPECT_NEAR(actual.value().standard_errors[j], expected.errors[j], 1e-12);
      EXPECT_EQ(actual.value().zero_standard_errors, expected.zeros);
      EXPECT_EQ(actual.value().draw_ordinal, expected.cursor);
      ASSERT_EQ(actual.value().critical.has_value(), expected.critical.has_value());
      if (expected.critical) {
        EXPECT_NEAR(critical_value(actual.value().critical),
                    critical_value(expected.critical), 1e-12);
      }
      const auto& digest = actual.value().selected_indices_sha256;
      EXPECT_EQ(digest.size(), 64U);
      EXPECT_TRUE(std::all_of(digest.begin(), digest.end(), [](char ch) {
        return (ch >= '0' && ch <= '9') || (ch >= 'a' && ch <= 'f');
      }));
    }
  }
}

TEST(Stage18PilotSizing, PositiveFixtureMatchesExistingAcceptedTwoSidedMaxT) {
  const auto input = matrix(8U);
  const std::array<std::string_view, 2U> ids{"SOFTWARE-A", "SOFTWARE-B"};
  auto seed = p::SeedId::parse("SOFTWARE-D418-BOOTSTRAP", "$test");
  ASSERT_TRUE(seed);
  a::BootstrapConfiguration configuration{std::string(a::kBootstrapProfile),
                                          std::string(w::kDeterministicSuite),
                                          seed.value(), key, 32U};
  const auto old = a::two_sided_max_t("SOFTWARE-D418", ids, input, configuration, 1.0);
  const auto actual = s::bootstrap(input, key, 32U, s::Tail::two_sided, deadline());
  ASSERT_TRUE(old);
  ASSERT_TRUE(actual);
  ASSERT_TRUE(actual.value().critical);
  EXPECT_EQ(actual.value().zero_standard_errors, 0U);
  EXPECT_NEAR(critical_value(actual.value().critical), old.value().critical_value,
              1e-12);
  ASSERT_EQ(old.value().intervals.size(), 2U);
  for (std::size_t j = 0U; j < 2U; ++j)
    EXPECT_NEAR(actual.value().standard_errors[j],
                old.value().intervals[j].standard_error, 1e-12);
}

TEST(Stage18PilotSizing, FullReplicateLimitMatchesIndependentVarianceAndICDF) {
  s::Matrix input;
  for (const auto& row : matrix(8U))
    input.push_back({row[0]});
  const auto expected = reference(input, 20000U, s::Tail::two_sided);
  const auto actual = s::bootstrap(input, key, 20000U, s::Tail::two_sided, deadline());
  const auto prefix = s::bootstrap(input, key, 32U, s::Tail::two_sided, deadline());
  ASSERT_TRUE(actual);
  ASSERT_TRUE(prefix);
  ASSERT_TRUE(actual.value().critical);
  ASSERT_TRUE(expected.critical);
  EXPECT_EQ(actual.value().draw_ordinal, 160000U);
  EXPECT_EQ(actual.value().draw_ordinal, expected.cursor);
  EXPECT_NEAR(actual.value().standard_errors[0], expected.errors[0], 1e-12);
  EXPECT_NEAR(critical_value(actual.value().critical),
              critical_value(expected.critical), 1e-12);
  EXPECT_NE(actual.value().selected_indices_sha256,
            prefix.value().selected_indices_sha256);
}

TEST(Stage18PilotSizing, OrderedSignPairOneSidedEqualsUnorderedTwoSided) {
  s::Matrix unordered, ordered;
  for (const auto& row : matrix(7U)) {
    unordered.push_back({row[0]});
    ordered.push_back({row[0], -row[0]});
  }
  const auto two = s::bootstrap(unordered, key, 199U, s::Tail::two_sided, deadline());
  const auto one = s::bootstrap(ordered, key, 199U, s::Tail::one_sided, deadline());
  ASSERT_TRUE(two);
  ASSERT_TRUE(one);
  ASSERT_TRUE(two.value().critical);
  ASSERT_TRUE(one.value().critical);
  EXPECT_NEAR(critical_value(two.value().critical),
              critical_value(one.value().critical), 1e-12);
  EXPECT_DOUBLE_EQ(one.value().standard_errors[0], one.value().standard_errors[1]);
  EXPECT_EQ(two.value().selected_indices_sha256, one.value().selected_indices_sha256);
  EXPECT_EQ(two.value().draw_ordinal, one.value().draw_ordinal);
}

TEST(Stage18PilotSizing, ConstantNonzeroColumnsStayExactlyZeroAndConsumeEveryDraw) {
  for (const auto tail :
       {s::Tail::two_sided, s::Tail::one_sided, s::Tail::standard_error_only}) {
    auto input = matrix(7U);
    for (auto& row : input)
      row.push_back(0.1);
    const auto actual = s::bootstrap(input, key, 32U, tail, deadline());
    const auto positive = s::bootstrap(matrix(7U), key, 32U, tail, deadline());
    ASSERT_TRUE(actual);
    ASSERT_TRUE(positive);
    EXPECT_EQ(actual.value().zero_standard_errors, 1U);
    EXPECT_DOUBLE_EQ(actual.value().standard_errors.back(), 0.0);
    EXPECT_FALSE(actual.value().critical);
    EXPECT_EQ(actual.value().draw_ordinal, positive.value().draw_ordinal);
    EXPECT_EQ(actual.value().selected_indices_sha256,
              positive.value().selected_indices_sha256);
  }
  const auto all = s::bootstrap(s::Matrix(8U, std::vector<double>{0.1, -0.1}), key,
                                20000U, s::Tail::two_sided, deadline());
  ASSERT_TRUE(all);
  EXPECT_EQ(all.value().zero_standard_errors, 2U);
  EXPECT_EQ(all.value().standard_errors, (std::vector<double>{0.0, 0.0}));
  EXPECT_FALSE(all.value().critical);
  EXPECT_EQ(all.value().draw_ordinal, 160000U);
}

TEST(Stage18PilotSizing, TinyNonconstantVarianceIsNotRoundedAwayByAnEpsilon) {
  s::Matrix input;
  for (const auto& row : matrix(8U))
    input.push_back({row[0] * 1e-100});
  const auto actual = s::bootstrap(input, key, 32U, s::Tail::two_sided, deadline());
  ASSERT_TRUE(actual);
  EXPECT_EQ(actual.value().zero_standard_errors, 0U);
  ASSERT_TRUE(actual.value().critical);
  EXPECT_GT(actual.value().standard_errors[0], 0.0);
  const auto expected = reference(input, 32U, s::Tail::two_sided);
  EXPECT_NEAR(actual.value().standard_errors[0] / expected.errors[0], 1.0, 1e-12);
}

TEST(Stage18PilotSizing, KernelDimensionBoundsAndOriginalDeadlineAreEnforced) {
  EXPECT_TRUE(
      s::bootstrap({{-1.0}, {1.0}}, key, 2U, s::Tail::standard_error_only, deadline()));
  EXPECT_TRUE(s::bootstrap(s::Matrix(8U, std::vector<double>(540U, 0.1)), key, 2U,
                           s::Tail::standard_error_only, deadline()));
  for (const auto& input :
       {s::Matrix{}, s::Matrix{{1.0}}, s::Matrix(9U, {1.0}), s::Matrix{{}, {}},
        s::Matrix(2U, std::vector<double>(541U, 1.0)), s::Matrix{{1.0}, {1.0, 2.0}},
        s::Matrix{{1.0}, {std::numeric_limits<double>::quiet_NaN()}},
        s::Matrix{{1.0}, {std::numeric_limits<double>::infinity()}}})
    EXPECT_FALSE(s::bootstrap(input, key, 32U, s::Tail::two_sided, deadline()));
  EXPECT_FALSE(s::bootstrap(matrix(8U), key, 1U, s::Tail::two_sided, deadline()));
  EXPECT_FALSE(s::bootstrap(matrix(8U), key, 20001U, s::Tail::two_sided, deadline()));
  EXPECT_FALSE(s::bootstrap(matrix(8U), key, 32U, s::Tail::two_sided, 1U));
}

auto blocks() -> std::vector<a::CompleteBlockResponse> {
  constexpr std::array packages{p::QueuePackage::r0, p::QueuePackage::r1,
                                p::QueuePackage::r2, p::QueuePackage::l0,
                                p::QueuePackage::l1};
  constexpr std::array states{p::RequestedHardwareState::h0,
                              p::RequestedHardwareState::h1};
  constexpr std::array places{p::Placement::near, p::Placement::far};
  constexpr std::array working{p::WorkingSetClass::l2_resident,
                               p::WorkingSetClass::llc_resident,
                               p::WorkingSetClass::beyond_llc};
  constexpr std::array loads{p::LoadLevel::l025, p::LoadLevel::l050,
                             p::LoadLevel::l075};
  std::vector<a::CompleteBlockResponse> result;
  for (std::size_t block = 0U; block < 8U; ++block) {
    auto id =
        p::BlockId::parse("SOFTWARE-D418-BLOCK-" + std::to_string(block), "$test");
    if (!id)
      throw std::logic_error("synthetic block identity");
    a::CompleteBlockResponse row{id.value(), p::BlockRole::not_applicable, {}};
    for (std::size_t pkg = 0U; pkg < packages.size(); ++pkg)
      for (std::size_t hw = 0U; hw < states.size(); ++hw)
        for (std::size_t place = 0U; place < places.size(); ++place)
          for (std::size_t ws = 0U; ws < working.size(); ++ws)
            for (std::size_t load = 0U; load < loads.size(); ++load) {
              const auto candidate = pkg * 2U + hw, context = place * 3U + ws;
              const auto value = 1000U * (block + 1U) + 100U * place + 20U * ws +
                                 5U * load + candidate * (context + 1U) * (load + 1U) +
                                 candidate * candidate * (block + 1U);
              row.cells.push_back({packages[pkg], states[hw], places[place],
                                   working[ws], loads[load],
                                   static_cast<double>(value)});
            }
    result.push_back(std::move(row));
  }
  return result;
}

TEST(Stage18PilotSizing,
     AllRegisteredFamiliesMatchContrastsAndIndependentH3Differences) {
  const auto input = blocks();
  const auto actual = s::family_vectors(input);
  ASSERT_TRUE(actual);
  const std::array<std::size_t, 4U> widths{7U, 20U, 270U, 540U};
  for (std::size_t family = 0U; family < widths.size(); ++family) {
    ASSERT_EQ(actual.value()[family].size(), 8U);
    for (const auto& row : actual.value()[family])
      ASSERT_EQ(row.size(), widths[family]);
  }
  for (std::size_t block = 0U; block < 8U; ++block) {
    const auto h1 = a::h1_block_contrasts(input[block]);
    const auto h2 = a::h2_block_contrasts(input[block]);
    ASSERT_TRUE(h1);
    ASSERT_TRUE(h2);
    EXPECT_EQ(actual.value()[0U][block], h1.value());
    EXPECT_EQ(actual.value()[1U][block], h2.value());
    for (std::size_t family = 2U; family < 4U; ++family) {
      std::size_t column = 0U;
      for (int context = 0; context < 6; ++context)
        for (int left = 0; left < 10; ++left)
          for (int right = family == 2U ? left + 1 : 0; right < 10; ++right) {
            if (left == right)
              continue;
            const auto difference =
                2 * (left - right) * (context + 1) +
                (left * left - right * right) * static_cast<int>(block + 1U);
            EXPECT_DOUBLE_EQ(actual.value()[family][block][column++], difference);
          }
      EXPECT_EQ(column, widths[family]);
    }
  }
}

TEST(Stage18PilotSizing, WithinBlockPermutationAndCommonOffsetsDoNotChangeFamilies) {
  const auto original = blocks();
  auto changed = original;
  for (std::size_t i = 0U; i < changed.size(); ++i) {
    std::reverse(changed[i].cells.begin(), changed[i].cells.end());
    for (auto& cell : changed[i].cells)
      cell.log_p999 += static_cast<double>(32U * (i + 1U));
  }
  const auto a = s::family_vectors(original), b = s::family_vectors(changed);
  ASSERT_TRUE(a);
  ASSERT_TRUE(b);
  EXPECT_EQ(a.value(), b.value());
  changed = original;
  std::reverse(changed.begin(), changed.end());
  const auto reversed = s::family_vectors(changed);
  ASSERT_TRUE(reversed);
  for (std::size_t family = 0U; family < 4U; ++family)
    for (std::size_t i = 0U; i < 8U; ++i)
      EXPECT_EQ(reversed.value()[family][i], a.value()[family][7U - i]);
}

TEST(Stage18PilotSizing, FamiliesRejectIncompleteDuplicateAndNonfiniteCells) {
  auto input = blocks();
  input.pop_back();
  EXPECT_FALSE(s::family_vectors(input));
  input = blocks();
  input.push_back(input.back());
  EXPECT_FALSE(s::family_vectors(input));
  input = blocks();
  input[0].cells.pop_back();
  EXPECT_FALSE(s::family_vectors(input));
  input = blocks();
  input[0].cells[1] = input[0].cells[0];
  EXPECT_FALSE(s::family_vectors(input));
  input = blocks();
  input[1].block_id = input[0].block_id;
  EXPECT_FALSE(s::family_vectors(input));
  input = blocks();
  input[0].cells[0].log_p999 = std::numeric_limits<double>::infinity();
  EXPECT_FALSE(s::family_vectors(input));
}

struct CountLimits {
  std::size_t blocks;
  std::uint64_t minimum;
};
auto count_reference(double se, std::optional<double> critical, CountLimits limits)
    -> std::uint64_t {
  const auto margin = std::log(1.05) / 2.0;
  for (auto r = limits.minimum; r < 10000U; ++r)
    if (se * std::sqrt(static_cast<double>(limits.blocks) / static_cast<double>(r)) *
            critical.value_or(1.0) <=
        margin)
      return r;
  throw std::logic_error("synthetic count fixture exceeded its search range");
}
TEST(Stage18PilotSizing, RequiredCountIsFirstIntegerPassingOriginalForwardInequality) {
  const auto boundary = (std::log(1.05) / 2.0) * std::sqrt(37.0 / 8.0);
  for (auto se : {0.001, 0.05, 0.1, std::nextafter(boundary, 0.0), boundary,
                  std::nextafter(boundary, std::numeric_limits<double>::infinity())})
    for (auto critical : {std::optional<double>{}, std::optional<double>{1.75}})
      for (auto floor : {12U, 20U}) {
        const auto expected = count_reference(se, critical, {8U, floor});
        const auto actual = s::required_count(se, critical, 8U, floor);
        ASSERT_TRUE(actual);
        EXPECT_EQ(actual.value(), expected);
      }
  const auto train = s::required_count(0.1, std::nullopt, 8U, 12U);
  ASSERT_TRUE(train);
  EXPECT_GT(train.value(), 30U);
}
TEST(Stage18PilotSizing,
     RequiredCountRejectsUndefinedNonpositiveAndUnrepresentableInputs) {
  for (auto bad : {0.0, -1.0, std::numeric_limits<double>::infinity(),
                   std::numeric_limits<double>::quiet_NaN()}) {
    EXPECT_FALSE(s::required_count(bad, std::nullopt, 8U, 12U));
    EXPECT_FALSE(s::required_count(0.1, bad, 8U, 12U));
  }
  EXPECT_FALSE(s::required_count(0.1, std::nullopt, 0U, 12U));
  EXPECT_FALSE(s::required_count(0.1, std::nullopt, 8U, 0U));
  EXPECT_FALSE(s::required_count(std::numeric_limits<double>::max(), 1.0, 8U, 12U));
}
TEST(Stage18PilotSizing, ApprovedFullH1KeyIsExactAndInvalidCoordinatesDoNotDefault) {
  EXPECT_EQ(s::approved_key("H1", "FULL").words,
            (std::array<std::uint32_t, 2U>{322335663U, 1566612581U}));
  EXPECT_THROW(static_cast<void>(s::approved_key("H1", "FULL8")), std::exception);
  EXPECT_THROW(static_cast<void>(s::approved_key("H3_SELECTED", "FULL")),
               std::exception);
}
} // namespace
