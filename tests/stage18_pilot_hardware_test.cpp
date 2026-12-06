#include "cpu_prefetch/runner/stage18_pilot_hardware.hpp"
#include "cpu_prefetch/runner/stage18_pilot_recovery.hpp"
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
  bool scripted_clocks{false}, drift_during_idle{false}, short_first_wait{false};
  std::uint64_t raw_ns{1'000'000'000'000U}, mono_ns{5'000'000'000'000U};
  std::size_t raw_calls{0U}, mono_calls{0U}, sleeps{0U}, fail_raw{0U}, regress_raw{0U},
      fail_mono{0U}, expire_mono{0U};
  int sleep_error{0};
  std::uint64_t mono_advance_per_read{0U};
  bool advance_mono_only_after_sleep{false};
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
  if (!s->advance_mono_only_after_sleep || s->sleeps > 0U)
    s->mono_ns += s->mono_advance_per_read;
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
extern "C" auto actual_clock(clockid_t, timespec*) -> int asm("__real_clock_gettime");
extern "C" auto software_clock(clockid_t, timespec*) -> int asm("__wrap_clock_gettime");
extern "C" auto software_clock(clockid_t id, timespec* out) -> int {
  auto* s = active();
  if (!s || !s->scripted_clocks || (id != CLOCK_MONOTONIC_RAW && id != CLOCK_MONOTONIC))
    return actual_clock(id, out);
  const bool raw = id == CLOCK_MONOTONIC_RAW;
  auto& calls = raw ? s->raw_calls : s->mono_calls;
  ++calls;
  if (calls == (raw ? s->fail_raw : s->fail_mono)) {
    errno = EIO;
    return -1;
  }
  auto& saved = raw ? s->raw_ns : s->mono_ns;
  auto value = saved++;
  if (raw && calls == s->regress_raw)
    value = 1U;
  if (!raw && calls == s->expire_mono)
    value += family().shape().operational_cap_ns;
  out->tv_sec = static_cast<time_t>(value / 1'000'000'000U);
  out->tv_nsec = static_cast<long>(value % 1'000'000'000U);
  return 0;
}
extern "C" auto software_sleep(clockid_t, int, const timespec*, timespec*)
    -> int asm("__wrap_clock_nanosleep");
extern "C" auto software_sleep(clockid_t id, int flags, const timespec* requested,
                               timespec*) -> int {
  auto* s = active();
  if (!s || !s->scripted_clocks) {
    ADD_FAILURE() << "physical recovery sleep forbidden in SOFTWARE check";
    return ENOTSUP;
  }
  EXPECT_EQ(id, CLOCK_MONOTONIC);
  EXPECT_EQ(flags, 0);
  EXPECT_TRUE(s->restored()); // Recovery always occurs at complete original H0.
  const auto ns = static_cast<std::uint64_t>(requested->tv_sec) * 1'000'000'000U +
                  static_cast<std::uint64_t>(requested->tv_nsec);
  ++s->sleeps;
  s->events.push_back({'s', 0U, ns});
  s->raw_ns += s->short_first_wait && s->sleeps == 1U ? ns - 1'000'000U : ns + 7U;
  s->mono_ns += ns + 7U;
  if (s->drift_during_idle)
    s->memory.begin()->second ^= 0x100000U;
  return s->sleep_error;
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
TEST_F(HardwareTest, EveryPlotPreservesCompleteValuesAndIndependentPerPlotRecords) {
  std::vector<unsigned> states;
  for (std::size_t i = 0U; i < family().shape().plots; ++i)
    states.push_back(
        family().definition(i * 90U).value()->metadata_plan().controls.hardware_state ==
                protocol::RequestedHardwareState::h1
            ? 1U
            : 0U);
  const auto prior = original();
  for (std::size_t i = 0U; i < family().shape().plots; ++i) {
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
  EXPECT_EQ(software.cpuid, family().shape().plots);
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

namespace {
auto recorded(const std::optional<cpu_prefetch::timing::AbsoluteClockReadResult>& value)
    -> const cpu_prefetch::timing::AbsoluteClockReadResult& {
  if (!value.has_value())
    throw std::logic_error("required recorded clock is absent");
  return value.value();
}
class RecoveryTest : public HardwareTest {
protected:
  std::shared_ptr<e::PilotRecoveryControl> recovery;
  void SetUp() override {
    HardwareTest::SetUp();
    software.scripted_clocks = true;
    e::PilotSessionWindow window{
        "SOFTWARE-RECOVERY-A",
        *family().report().at("declaration_sha256").as_string(),
        *family().report().at("native_request_sha256").as_string(),
        software.mono_ns - 1U,
        software.mono_ns - 1U + family().shape().operational_cap_ns,
        family().shape().operational_cap_ns - 1U};
    auto c = e::PilotRecoveryControl::create(family(), window);
    ASSERT_TRUE(c);
    recovery = std::move(c.value());
  }
  void TearDown() override {
    recovery.reset();
    HardwareTest::TearDown();
  }
  void h1_recovery() {
    ASSERT_TRUE(recovery->begin_plot(0U));
    ASSERT_TRUE(recovery->restore_plot());
    ASSERT_TRUE(recovery->begin_plot(1U));
  }
};
} // namespace
TEST_F(RecoveryTest, ColdCreationHasNoClockOrHardwareIO) {
  EXPECT_EQ(software.opens, 0U);
  EXPECT_EQ(software.raw_calls, 0U);
  EXPECT_EQ(software.mono_calls, 0U);
  EXPECT_EQ(software.sleeps, 0U);
  EXPECT_TRUE(recovery->records().empty());
}
TEST_F(RecoveryTest, AllPlotsIncludingFirstRecoverAtH0BeforeApplyingTarget) {
  for (std::size_t i = 0U; i < family().shape().plots; ++i) {
    ASSERT_TRUE(recovery->begin_plot(i));
    const auto& r = recovery->records().back();
    EXPECT_EQ(r.ordinal, i);
    EXPECT_EQ(r.profile, "BASELINE_H0_THEN_APPLY");
    EXPECT_TRUE(r.before_idle.verified);
    EXPECT_TRUE(r.after_idle.verified);
    ASSERT_EQ(r.before_idle.cpus.size(), 3U);
    ASSERT_EQ(r.after_idle.cpus.size(), 3U);
    ASSERT_EQ(r.waits.size(), 1U);
    ASSERT_TRUE(r.recovery_begin.has_value());
    ASSERT_TRUE(r.application_begin.has_value());
    ASSERT_TRUE(r.application_end.has_value());
    EXPECT_GE(r.waits.back().raw_after.absolute_nanoseconds -
                  recorded(r.recovery_begin).absolute_nanoseconds,
              60'000'000'000U);
    EXPECT_GT(r.waits.back().raw_after.absolute_nanoseconds -
                  recorded(r.recovery_begin).absolute_nanoseconds,
              r.waits.back().requested_ns); // Keep actual scheduler overshoot.
    EXPECT_LE(r.waits.back().raw_after.absolute_nanoseconds,
              recorded(r.application_begin).absolute_nanoseconds);
    EXPECT_LE(recorded(r.application_begin).absolute_nanoseconds,
              recorded(r.application_end).absolute_nanoseconds);
    EXPECT_TRUE(r.application_verified);
    ASSERT_TRUE(recovery->restore_plot());
    EXPECT_TRUE(r.hardware_restored);
    EXPECT_TRUE(r.restoration_timing_verified);
    EXPECT_TRUE(software.restored());
  }
  EXPECT_EQ(software.sleeps, family().shape().plots);
  EXPECT_TRUE(recovery->complete());
  EXPECT_FALSE(recovery->failed());
  ASSERT_EQ(recovery->hardware_records().size(), family().shape().plots);
  // Every physical write follows that plot's observed idle interval.
  std::size_t sleeps = 0U;
  for (const auto& event : software.events) {
    if (event.kind == 's')
      ++sleeps;
    if (event.kind == 'w') {
      EXPECT_GT(sleeps, 0U);
    }
  }
}
TEST_F(RecoveryTest, BaselineMismatchIsObservedWithoutRepairOrSleep) {
  software.memory.begin()->second ^= 0x100000U;
  EXPECT_FALSE(recovery->begin_plot(0U));
  const auto& r = recovery->records().back();
  ASSERT_EQ(r.before_idle.cpus.size(), 3U);
  EXPECT_EQ(r.before_idle.cpus[0U].observed_value, original()[0U].value ^ 0x100000U);
  EXPECT_FALSE(r.before_idle.verified);
  EXPECT_EQ(software.writes, 0U);
  EXPECT_EQ(software.sleeps, 0U);
  EXPECT_FALSE(recovery->begin_plot(0U));
}
TEST_F(RecoveryTest, BaselineReadFailureRetainsUnknownAndChecksAllCpus) {
  software.fail_read = 2U;
  EXPECT_FALSE(recovery->begin_plot(0U));
  const auto& r = recovery->records().back();
  ASSERT_EQ(r.before_idle.cpus.size(), 3U);
  EXPECT_FALSE(r.before_idle.cpus[1U].observed_value);
  EXPECT_TRUE(r.before_idle.cpus[2U].observed_value);
  EXPECT_EQ(software.reads, 3U);
  EXPECT_EQ(software.writes, 0U);
}
TEST_F(RecoveryTest, WrongCpuIdentityNeverReadsMsrsOrSleeps) {
  software.wrong_identity = true;
  EXPECT_FALSE(recovery->begin_plot(0U));
  EXPECT_EQ(software.opens, 0U);
  EXPECT_EQ(software.sleeps, 0U);
}
TEST_F(RecoveryTest, PostIdleDriftBlocksApplicationWithoutRepair) {
  software.drift_during_idle = true;
  EXPECT_FALSE(recovery->begin_plot(0U));
  const auto& r = recovery->records().back();
  EXPECT_TRUE(r.before_idle.verified);
  EXPECT_TRUE(r.recovery_verified);
  EXPECT_FALSE(r.after_idle.verified);
  EXPECT_EQ(software.writes, 0U);
  EXPECT_FALSE(r.application_begin);
}
TEST_F(RecoveryTest, RawBeginFailureIsRetainedAndDoesNotSleep) {
  software.fail_raw = 1U;
  EXPECT_FALSE(recovery->begin_plot(0U));
  const auto& begin = recovery->records().back().recovery_begin;
  ASSERT_TRUE(begin.has_value());
  EXPECT_EQ(recorded(begin).status, cpu_prefetch::timing::ClockReadStatus::call_failed);
  EXPECT_EQ(software.sleeps, 0U);
}
TEST_F(RecoveryTest, RawEndFailureIsRetainedAndCannotApply) {
  software.fail_raw = 2U;
  EXPECT_FALSE(recovery->begin_plot(0U));
  ASSERT_EQ(recovery->records().back().waits.size(), 1U);
  EXPECT_EQ(recovery->records().back().waits[0U].raw_after.status,
            cpu_prefetch::timing::ClockReadStatus::call_failed);
  EXPECT_EQ(software.sleeps, 1U);
  EXPECT_EQ(software.writes, 0U);
}
TEST_F(RecoveryTest, ShortRawAdvanceCompletesSameIdleAndRetainsBothWaits) {
  software.short_first_wait = true;
  ASSERT_TRUE(recovery->begin_plot(0U));
  const auto& r = recovery->records().back();
  ASSERT_EQ(r.waits.size(), 2U);
  ASSERT_TRUE(r.recovery_begin.has_value());
  EXPECT_LT(r.waits[0U].raw_after.absolute_nanoseconds -
                recorded(r.recovery_begin).absolute_nanoseconds,
            60'000'000'000U);
  EXPECT_LT(r.waits[1U].requested_ns, 1'000'000U);
  EXPECT_GE(r.waits[1U].raw_after.absolute_nanoseconds -
                recorded(r.recovery_begin).absolute_nanoseconds,
            60'000'000'000U);
  EXPECT_TRUE(r.recovery_verified);
}
TEST_F(RecoveryTest, InterruptedSleepStopsWithoutAutomaticRetry) {
  software.sleep_error = EINTR;
  EXPECT_FALSE(recovery->begin_plot(0U));
  ASSERT_EQ(recovery->records().back().waits.size(), 1U);
  EXPECT_EQ(recovery->records().back().waits[0U].syscall_status, EINTR);
  EXPECT_EQ(software.sleeps, 1U);
  EXPECT_EQ(software.writes, 0U);
  EXPECT_FALSE(recovery->begin_plot(0U));
}
TEST_F(RecoveryTest, OperationalClockFailureBlocksBeforeHardwareIO) {
  software.fail_mono = 1U;
  EXPECT_FALSE(recovery->begin_plot(0U));
  const auto& before = recovery->records().back().monotonic_before;
  ASSERT_TRUE(before.has_value());
  EXPECT_EQ(recorded(before).status,
            cpu_prefetch::timing::ClockReadStatus::call_failed);
  EXPECT_EQ(software.opens, 0U);
}
TEST_F(RecoveryTest, ExpiredOriginalWindowCannotBeResetOrStartSleep) {
  software.expire_mono = 1U;
  EXPECT_FALSE(recovery->begin_plot(0U));
  EXPECT_EQ(software.sleeps, 0U);
  EXPECT_EQ(software.opens, 0U);
  EXPECT_FALSE(recovery->begin_plot(0U));
}
TEST_F(RecoveryTest, ExpiryDuringIdleRetainsWaitAndBlocksApplication) {
  software.expire_mono = 3U;
  EXPECT_FALSE(recovery->begin_plot(0U));
  ASSERT_EQ(recovery->records().back().waits.size(), 1U);
  EXPECT_EQ(software.sleeps, 1U);
  EXPECT_EQ(software.writes, 0U);
  EXPECT_FALSE(recovery->records().back().application_begin);
}
TEST_F(RecoveryTest, BaselineReadsCannotSpendTheAllowanceThenStartRecovery) {
  software.mono_advance_per_read = family().shape().operational_cap_ns / 3U;
  EXPECT_FALSE(recovery->begin_plot(0U));
  EXPECT_TRUE(recovery->records().back().before_idle.verified);
  EXPECT_TRUE(recovery->records().back().monotonic_before_idle.has_value());
  EXPECT_EQ(software.sleeps, 0U);
  EXPECT_EQ(software.writes, 0U);
}
TEST_F(RecoveryTest, PostIdleBaselineExpiryBlocksApplication) {
  software.mono_advance_per_read = family().shape().operational_cap_ns / 3U;
  software.advance_mono_only_after_sleep = true;
  EXPECT_FALSE(recovery->begin_plot(0U));
  EXPECT_TRUE(recovery->records().back().after_idle.verified);
  EXPECT_EQ(software.sleeps, 1U);
  EXPECT_EQ(software.writes, 0U);
}
TEST_F(RecoveryTest, ExpiryAfterH1ApplicationStillRestoresOriginalState) {
  ASSERT_TRUE(recovery->begin_plot(0U));
  ASSERT_TRUE(recovery->restore_plot());
  software.expire_mono = software.mono_calls + 5U;
  EXPECT_FALSE(recovery->begin_plot(1U));
  EXPECT_FALSE(software.restored());
  EXPECT_TRUE(recovery->restore_plot());
  EXPECT_TRUE(software.restored());
  EXPECT_FALSE(recovery->begin_plot(2U));
}
TEST_F(RecoveryTest, FailedPartialApplyRetainsConservativeRestorationBounds) {
  ASSERT_TRUE(recovery->begin_plot(0U));
  ASSERT_TRUE(recovery->restore_plot());
  software.fail_write = software.writes + 1U;
  software.apply_on_failed_write = true;
  EXPECT_FALSE(recovery->begin_plot(1U));
  EXPECT_TRUE(software.restored()); // enter() already restored the touched CPU.
  const auto writes = software.writes;
  EXPECT_TRUE(recovery->restore_plot());
  EXPECT_EQ(software.writes, writes); // Explicit restore never repeats the writes.
  const auto& r = recovery->records().back();
  EXPECT_TRUE(r.restoration_interval_conservative);
  const auto& lower = r.restore_begin;
  const auto& application = r.application_begin;
  const auto& application_end = r.application_end;
  const auto& call_begin = r.restore_call_begin;
  ASSERT_TRUE(lower.has_value() && application.has_value() &&
              application_end.has_value() && call_begin.has_value());
  EXPECT_EQ(recorded(lower).absolute_nanoseconds,
            recorded(application).absolute_nanoseconds);
  EXPECT_GT(recorded(call_begin).absolute_nanoseconds,
            recorded(application_end).absolute_nanoseconds);
  EXPECT_TRUE(r.hardware_restored);
  EXPECT_TRUE(r.restoration_timing_verified);
}
TEST_F(RecoveryTest, ApplicationClockRegressionStillRestoresH1WithoutRetry) {
  ASSERT_TRUE(recovery->begin_plot(0U));
  ASSERT_TRUE(recovery->restore_plot());
  software.regress_raw = software.raw_calls + 4U;
  EXPECT_FALSE(recovery->begin_plot(1U));
  EXPECT_FALSE(software.restored());
  const auto& end = recovery->records().back().application_end;
  ASSERT_TRUE(end.has_value());
  EXPECT_EQ(recorded(end).absolute_nanoseconds, 1U);
  EXPECT_TRUE(recovery->restore_plot());
  EXPECT_TRUE(software.restored());
  EXPECT_TRUE(recovery->failed());
  const auto io = software.opens, samples = software.raw_calls;
  EXPECT_FALSE(recovery->begin_plot(2U));
  EXPECT_TRUE(recovery->restore_plot());
  recovery.reset();
  EXPECT_EQ(software.opens, io);
  EXPECT_EQ(software.raw_calls, samples);
}
TEST_F(RecoveryTest, CleanupClockFailureCannotSuppressAnyHardwareRestore) {
  h1_recovery();
  software.fail_raw = software.raw_calls + 1U;
  const auto writes = software.writes;
  EXPECT_FALSE(recovery->restore_plot());
  EXPECT_TRUE(software.restored());
  EXPECT_EQ(software.writes - writes, 3U);
  const auto& r = recovery->records().back();
  EXPECT_TRUE(r.hardware_restored);
  EXPECT_FALSE(r.restoration_timing_verified);
  ASSERT_TRUE(r.restore_begin.has_value());
  EXPECT_EQ(recorded(r.restore_begin).status,
            cpu_prefetch::timing::ClockReadStatus::call_failed);
  const auto calls = software.opens, samples = software.raw_calls;
  EXPECT_FALSE(recovery->restore_plot());
  recovery.reset();
  EXPECT_EQ(software.opens, calls);
  EXPECT_EQ(software.raw_calls, samples);
}
