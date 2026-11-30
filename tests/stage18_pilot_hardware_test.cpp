#include "cpu_prefetch/runner/stage18_pilot_hardware.hpp"
#include <algorithm>
#include <cerrno>
#include <cstdarg>
#include <cstdlib>
#include <cstring>
#include <fcntl.h>
#include <fstream>
#include <gtest/gtest.h>
#include <iterator>
#include <map>
#include <unistd.h>

namespace {
namespace e = cpu_prefetch::runner::stage18;
namespace p = cpu_prefetch::platform;
namespace protocol = cpu_prefetch::protocol;
auto request() -> protocol::json::Value::Object {
  const auto* path = std::getenv("CPU_PREFETCH_STAGE18_SOFTWARE_HARDWARE_REQUEST");
  if (!path)
    throw std::runtime_error("SOFTWARE hardware request required");
  std::ifstream in(path, std::ios::binary | std::ios::ate);
  const auto size = in.tellg();
  if (!in || size <= 0 || size > std::streamoff{16} * 1024 * 1024)
    throw std::runtime_error("bounded request required");
  in.seekg(0);
  const std::string raw{std::istreambuf_iterator<char>(in), {}};
  const auto parsed = protocol::json::parse(raw);
  if (!parsed || !parsed.value().as_object())
    throw std::runtime_error("request object required");
  return *parsed.value().as_object();
}
auto family() -> const e::ExactPilotFamily& {
  static const auto saved = [] {
    auto parsed = e::ExactPilotFamily::parse(request());
    if (!parsed)
      throw std::runtime_error(parsed.errors().front().message);
    return parsed.value();
  }();
  return *saved;
}
auto original() -> std::vector<p::HardwarePrefetchMsrValue> {
  const auto plan = family().definition(0U).value()->metadata_plan();
  return {plan.controls.hardware_prestate.begin(),
          plan.controls.hardware_prestate.end()};
}
struct Event final {
  char kind;
  std::uint32_t cpu;
  std::uint64_t value;
};
struct Software final {
  std::map<std::uint32_t, std::uint64_t> memory;
  std::map<int, std::uint32_t> descriptors;
  std::vector<Event> events;
  std::size_t opens{0U}, reads{0U}, writes{0U}, closes{0U}, cpuid{0U};
  std::size_t fail_write{0U}, fail_read{0U}, wrong_read{0U}, fail_close{0U};
  bool wrong_identity{false}, identity_failure{false}, apply_on_failed_write{false};
  Software() {
    for (const auto& v : original())
      memory[v.cpu] = v.value;
  }
  auto restored() const -> bool {
    for (const auto& v : original())
      if (memory.at(v.cpu) != v.value)
        return false;
    return true;
  }
};
auto active() -> Software*& {
  static Software* value = nullptr;
  return value;
}
class HardwareTest : public ::testing::Test {
protected:
  Software software;
  std::shared_ptr<e::PilotHardwareControl> control;
  void SetUp() override {
    active() = &software;
    auto c = e::PilotHardwareControl::create(family());
    ASSERT_TRUE(c);
    control = std::move(c.value());
  }
  void TearDown() override {
    control.reset();
    EXPECT_TRUE(software.descriptors.empty());
    active() = nullptr;
  }
  void h1() {
    ASSERT_TRUE(control->enter(0U));
    ASSERT_TRUE(control->restore());
    ASSERT_TRUE(control->enter(1U));
  }
};
} // namespace
extern "C" auto actual_open(const char*, int, ...) -> int asm("__real_open");
extern "C" auto software_open(const char*, int, ...) -> int asm("__wrap_open");
extern "C" auto software_open(const char* path, int flags, ...) -> int {
  auto* s = active();
  const std::string name(path);
  if (!s || !name.starts_with("/dev/cpu/")) {
    mode_t mode = 0U;
    if ((flags & O_CREAT) != 0) {
      va_list args;
      va_start(args, flags);
      mode = va_arg(args, mode_t);
      va_end(args);
    }
    return actual_open(path, flags, mode);
  }
  ++s->opens;
  for (const auto& [cpu, value] : s->memory) {
    static_cast<void>(value);
    if (name == "/dev/cpu/" + std::to_string(cpu) + "/msr") {
      EXPECT_TRUE(flags == (O_RDONLY | O_CLOEXEC) || flags == (O_WRONLY | O_CLOEXEC));
      const auto fd = 100000 + static_cast<int>(s->opens);
      s->descriptors.emplace(fd, cpu);
      return fd;
    }
  }
  ADD_FAILURE() << "unexpected fixed MSR path " << name;
  errno = EPERM;
  return -1;
}
extern "C" auto actual_pread(int, void*, std::size_t, off_t) -> ssize_t
    asm("__real_pread");
extern "C" auto software_pread(int, void*, std::size_t, off_t) -> ssize_t
    asm("__wrap_pread");
extern "C" auto software_pread(int fd, void* out, std::size_t size, off_t offset)
    -> ssize_t {
  auto* s = active();
  if (!s || !s->descriptors.contains(fd))
    return actual_pread(fd, out, size, offset);
  EXPECT_EQ(size, 8U);
  EXPECT_EQ(offset, 0x1a4);
  ++s->reads;
  const auto cpu = s->descriptors.at(fd);
  auto value = s->memory.at(cpu);
  if (s->reads == s->wrong_read)
    value ^= 0x100000U;
  s->events.push_back({'r', cpu, value});
  if (s->reads == s->fail_read) {
    errno = EIO;
    return -1;
  }
  std::memcpy(out, &value, 8U);
  return 8;
}
extern "C" auto actual_pwrite(int, const void*, std::size_t, off_t) -> ssize_t
    asm("__real_pwrite");
extern "C" auto software_pwrite(int, const void*, std::size_t, off_t) -> ssize_t
    asm("__wrap_pwrite");
extern "C" auto software_pwrite(int fd, const void* bytes, std::size_t size,
                                off_t offset) -> ssize_t {
  auto* s = active();
  if (!s || !s->descriptors.contains(fd))
    return actual_pwrite(fd, bytes, size, offset);
  EXPECT_EQ(size, 8U);
  EXPECT_EQ(offset, 0x1a4);
  ++s->writes;
  std::uint64_t value = 0U;
  std::memcpy(&value, bytes, 8U);
  const auto cpu = s->descriptors.at(fd);
  s->events.push_back({'w', cpu, value});
  if (s->writes == s->fail_write) {
    if (s->apply_on_failed_write)
      s->memory.at(cpu) = value;
    return 7;
  }
  s->memory.at(cpu) = value;
  return 8;
}
extern "C" auto actual_close(int) -> int asm("__real_close");
extern "C" auto software_close(int) -> int asm("__wrap_close");
extern "C" auto software_close(int fd) -> int {
  auto* s = active();
  if (!s || !s->descriptors.contains(fd))
    return actual_close(fd);
  s->descriptors.erase(fd);
  ++s->closes;
  if (s->closes == s->fail_close) {
    errno = EIO;
    return -1;
  }
  return 0;
}
auto software_identity() -> p::Result<p::CpuFamilyModel> asm(
    "__wrap__ZN12cpu_prefetch8platform21read_x86_family_modelEv");
auto software_identity() -> p::Result<p::CpuFamilyModel> {
  if (!active())
    throw std::logic_error("physical CPUID forbidden in SOFTWARE check");
  auto& s = *active();
  ++s.cpuid;
  if (s.identity_failure)
    return p::Result<p::CpuFamilyModel>::failure({p::ErrorCategory::io_error,
                                                  "$software", "SOFTWARE-CPUID",
                                                  "constructed CPUID failure"});
  return p::Result<p::CpuFamilyModel>::success({6U, s.wrong_identity ? 85U : 62U});
}
TEST_F(HardwareTest, CreationBindsFullFamilyWithoutHardwareIO) {
  EXPECT_EQ(software.opens, 0U);
  EXPECT_EQ(software.cpuid, 0U);
  EXPECT_TRUE(control->records().empty());
  EXPECT_FALSE(control->complete());
  EXPECT_FALSE(control->failed());
  EXPECT_EQ(control->declaration_sha256(),
            *family().report().at("declaration_sha256").as_string());
  EXPECT_EQ(control->exact_request_sha256(),
            *family().report().at("native_request_sha256").as_string());
}
TEST_F(HardwareTest,
       AllSixteenPlotsPreserveCompleteValuesAndIndependentPerPlotRecords) {
  constexpr std::array<unsigned, 16U> states{0U, 1U, 1U, 0U, 1U, 0U, 0U, 1U,
                                             1U, 0U, 0U, 1U, 0U, 1U, 1U, 0U};
  const auto prior = original();
  for (std::size_t i = 0U; i < 16U; ++i) {
    const auto writes = software.writes;
    ASSERT_TRUE(control->enter(i));
    ASSERT_TRUE(control->restore());
    const auto& r = control->records().back();
    EXPECT_EQ(r.ordinal, i);
    EXPECT_EQ(r.requested_state, states[i] ? protocol::RequestedHardwareState::h1
                                           : protocol::RequestedHardwareState::h0);
    ASSERT_TRUE(r.entry_succeeded);
    ASSERT_TRUE(r.restoration_verified);
    EXPECT_TRUE(software.restored());
    EXPECT_EQ(software.writes - writes, states[i] ? 2U * prior.size() : 0U);
    ASSERT_EQ(r.apply_readbacks.size(), states[i] ? prior.size() : 0U);
    ASSERT_EQ(r.restore_readbacks.size(), states[i] ? prior.size() : 0U);
    for (std::size_t j = 0U; j < r.apply_readbacks.size(); ++j) {
      EXPECT_EQ(r.apply_readbacks[j],
                (p::HardwarePrefetchMsrValue{prior[j].cpu, prior[j].value | 15U}));
      EXPECT_EQ(r.restore_readbacks[j], prior[prior.size() - 1U - j]);
    }
    ASSERT_EQ(r.independent_restore_observations.size(), prior.size());
    for (std::size_t j = 0U; j < prior.size(); ++j) {
      const auto& v = r.independent_restore_observations[j];
      EXPECT_EQ(v.cpu, prior[j].cpu);
      EXPECT_EQ(v.requested_prestate, prior[j].value);
      EXPECT_EQ(v.observed_value, prior[j].value);
    }
  }
  EXPECT_TRUE(control->complete());
  EXPECT_FALSE(control->failed());
  EXPECT_EQ(software.cpuid, 16U);
}
TEST_F(HardwareTest, WrongOrdinalFailsPermanentlyWithoutIO) {
  EXPECT_FALSE(control->enter(1U));
  EXPECT_FALSE(control->enter(0U));
  EXPECT_TRUE(control->failed());
  EXPECT_FALSE(control->restore());
  EXPECT_EQ(software.opens, 0U);
  EXPECT_TRUE(control->records().empty());
}
TEST_F(HardwareTest, DuplicateEntryStillRestoresTheOwnedActivePlot) {
  h1();
  const auto calls = software.opens;
  EXPECT_FALSE(control->enter(1U));
  EXPECT_EQ(software.opens, calls);
  EXPECT_TRUE(control->restore());
  EXPECT_TRUE(software.restored());
  EXPECT_FALSE(control->enter(2U));
}
TEST_F(HardwareTest, RepeatedRestoreAndDestructorNeverRepeatHardwareOperations) {
  EXPECT_FALSE(control->restore());
  h1();
  ASSERT_TRUE(control->restore());
  const auto calls = software.opens;
  EXPECT_TRUE(control->restore());
  control.reset();
  EXPECT_EQ(software.opens, calls);
}
TEST_F(HardwareTest, WrongCpuIdentityNeverTouchesMsrsEvenOnExit) {
  software.wrong_identity = true;
  EXPECT_FALSE(control->enter(0U));
  EXPECT_FALSE(control->restore());
  control.reset();
  EXPECT_EQ(software.opens, 0U);
  EXPECT_EQ(software.cpuid, 1U);
}
TEST_F(HardwareTest, UnknownCpuIdentityNeverTouchesMsrs) {
  software.identity_failure = true;
  EXPECT_FALSE(control->enter(0U));
  EXPECT_FALSE(control->restore());
  EXPECT_FALSE(control->records().back().identity_verified);
  EXPECT_EQ(software.opens, 0U);
}
TEST_F(HardwareTest, BaselineMismatchBlocksWritesAndRemainsObservedOnRestore) {
  software.memory.begin()->second |= 1U;
  EXPECT_FALSE(control->enter(0U));
  EXPECT_FALSE(control->restore());
  EXPECT_EQ(software.writes, 0U);
  ASSERT_EQ(control->records().back().independent_restore_observations.size(), 3U);
  EXPECT_NE(
      control->records().back().independent_restore_observations.front().observed_value,
      original().front().value);
}
TEST_F(HardwareTest, EveryPartialApplyFailureRestoresTouchedCpusAndStops) {
  for (std::size_t index = 1U; index <= 3U; ++index) {
    control.reset();
    software = Software{};
    auto c = e::PilotHardwareControl::create(family());
    ASSERT_TRUE(c);
    control = std::move(c.value());
    ASSERT_TRUE(control->enter(0U));
    ASSERT_TRUE(control->restore());
    software.fail_write = index;
    software.apply_on_failed_write = true;
    EXPECT_FALSE(control->enter(1U));
    const auto writes = software.writes;
    EXPECT_TRUE(control->restore());
    EXPECT_EQ(software.writes, writes);
    EXPECT_TRUE(software.restored());
    EXPECT_TRUE(control->failed());
    EXPECT_FALSE(control->enter(2U));
    EXPECT_EQ(control->records().back().apply_readbacks.size(), index - 1U);
  }
}
TEST_F(HardwareTest, ApplyReadbackMismatchRetainsExactPrefixAndRestores) {
  ASSERT_TRUE(control->enter(0U));
  ASSERT_TRUE(control->restore());
  software.wrong_read = software.reads + 5U;
  EXPECT_FALSE(control->enter(1U));
  EXPECT_TRUE(control->restore());
  EXPECT_TRUE(software.restored());
  EXPECT_EQ(control->records().back().apply_readbacks.size(), 1U);
  EXPECT_TRUE(control->failed());
}
TEST_F(HardwareTest, FailedRestoreAttemptsEveryRemainingCpuWithoutAutomaticRetry) {
  h1();
  software.fail_write = software.writes + 1U;
  const auto writes = software.writes;
  EXPECT_FALSE(control->restore());
  EXPECT_EQ(software.writes - writes, 3U);
  EXPECT_EQ(control->records().back().independent_restore_observations.size(), 3U);
  EXPECT_FALSE(control->enter(2U));
  const auto calls = software.opens;
  EXPECT_FALSE(control->restore());
  control.reset();
  EXPECT_EQ(software.opens, calls);
}
TEST_F(HardwareTest, RestoreReadbackFailureCannotBePromotedBySuccessfulFinalReads) {
  h1();
  software.fail_read = software.reads + 1U;
  EXPECT_FALSE(control->restore());
  EXPECT_TRUE(software.restored());
  const auto& r = control->records().back();
  EXPECT_FALSE(r.restoration_verified);
  EXPECT_EQ(r.restore_readbacks.size(), 2U);
  EXPECT_EQ(r.independent_restore_observations.size(), 3U);
  EXPECT_TRUE(control->failed());
}
TEST_F(HardwareTest, EveryIndependentReadFailureRetainsUnknownAndContinues) {
  for (std::size_t index = 0U; index < 3U; ++index) {
    control.reset();
    software = Software{};
    auto c = e::PilotHardwareControl::create(family());
    ASSERT_TRUE(c);
    control = std::move(c.value());
    h1();
    software.fail_read = software.reads + 4U + index;
    EXPECT_FALSE(control->restore());
    const auto& r = control->records().back();
    ASSERT_EQ(r.independent_restore_observations.size(), 3U);
    EXPECT_FALSE(r.independent_restore_observations[index].observed_value);
    EXPECT_EQ(r.restore_readbacks.size(), 3U);
    EXPECT_FALSE(control->enter(2U));
  }
}
TEST_F(HardwareTest, DestructorRestoresAnEnteredPlot) {
  h1();
  EXPECT_FALSE(software.restored());
  control.reset();
  EXPECT_TRUE(software.restored());
}
TEST_F(HardwareTest, WriteCloseFailureRestoresAndPreventsNextPlot) {
  ASSERT_TRUE(control->enter(0U));
  ASSERT_TRUE(control->restore());
  software.fail_close = software.closes + 4U;
  EXPECT_FALSE(control->enter(1U));
  EXPECT_TRUE(control->restore());
  EXPECT_TRUE(software.restored());
  EXPECT_TRUE(control->failed());
}
namespace {
auto change_prestate(protocol::json::Value::Object doc, bool reverse,
                     bool disabled = false) -> protocol::json::Value::Object {
  using V = protocol::json::Value;
  auto ceiling = *doc.at("ceiling_request").as_object();
  auto captures = *ceiling.at("captures").as_array();
  for (std::size_t i = 0U; i < captures.size(); ++i) {
    if (!reverse && !disabled && i != 1U)
      continue;
    auto capture = *captures[i].as_object();
    auto hardware = *capture.at("hardware").as_object();
    auto prior = *hardware.at("declared_prestate").as_array();
    if (reverse)
      std::reverse(prior.begin(), prior.end());
    else {
      auto row = *prior[0U].as_object();
      row.at("value") = V(protocol::json::Number{
          protocol::json::Number::Kind::unsigned_integer, disabled ? "8193" : "8192",
          std::uint64_t{disabled ? 8193U : 8192U}});
      prior[0U] = V(std::move(row));
    }
    hardware.at("declared_prestate") = V(std::move(prior));
    capture.at("hardware") = V(std::move(hardware));
    captures[i] = V(std::move(capture));
  }
  ceiling.at("captures") = V(std::move(captures));
  doc.at("ceiling_request") = V(std::move(ceiling));
  return doc;
}
} // namespace
TEST_F(HardwareTest, CrossCapturePrestateConflictRejectsBeforeHardwareIO) {
  const auto altered = e::ExactPilotFamily::parse(change_prestate(request(), false));
  ASSERT_TRUE(altered);
  EXPECT_FALSE(e::PilotHardwareControl::create(*altered.value()));
  EXPECT_EQ(software.opens, 0U);
  EXPECT_EQ(software.cpuid, 0U);
}
TEST_F(HardwareTest, NoncanonicalCpuOrderRejectsBeforeHardwareIO) {
  const auto altered = e::ExactPilotFamily::parse(change_prestate(request(), true));
  ASSERT_TRUE(altered);
  EXPECT_FALSE(e::PilotHardwareControl::create(*altered.value()));
  EXPECT_EQ(software.opens, 0U);
}
TEST_F(HardwareTest, IndependentReadbackMismatchRetainsObservedValueAndFails) {
  h1();
  software.wrong_read = software.reads + 4U;
  EXPECT_FALSE(control->restore());
  const auto& r = control->records().back();
  ASSERT_EQ(r.independent_restore_observations.size(), 3U);
  EXPECT_EQ(r.independent_restore_observations[0U].observed_value,
            original()[0U].value ^ 0x100000U);
  EXPECT_FALSE(r.restoration_verified);
  EXPECT_FALSE(control->enter(2U));
}

TEST_F(HardwareTest, DisabledH0BaselineRejectsBeforeHardwareIO) {
  const auto altered =
      e::ExactPilotFamily::parse(change_prestate(request(), false, true));
  ASSERT_TRUE(altered);
  EXPECT_FALSE(e::PilotHardwareControl::create(*altered.value()));
  EXPECT_EQ(software.opens, 0U);
  EXPECT_EQ(software.cpuid, 0U);
}
