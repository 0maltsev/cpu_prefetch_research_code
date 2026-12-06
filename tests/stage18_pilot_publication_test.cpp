#include "stage18_publication_test_support.hpp"
namespace {
using namespace cpu_prefetch::test::stage18_publication;
TEST(Stage18Publication, OriginalSnapshotsAndHeadersUseDistinctStage18Bindings) {
  run_case([](auto& f, auto& bound, auto& view) {
    Sink sink;
    const auto result =
        e::publish_pilot_capture(sink, bound, binding(f), view, limits());
    ASSERT_TRUE(result) << (result ? "" : result.errors().front().message);
    ASSERT_EQ(sink.artifacts.size(), 6U);
    for (std::size_t i = 0U; i < 2U; ++i) {
      const auto p = view.producer[i]->primary.snapshot(),
                 q = view.consumer[i]->primary.snapshot();
      EXPECT_EQ(sink.artifacts[2U * i].bytes,
                (std::vector<std::byte>(p.bytes.begin(), p.bytes.end())));
      EXPECT_EQ(sink.artifacts[2U * i + 1U].bytes,
                (std::vector<std::byte>(q.bytes.begin(), q.bytes.end())));
      EXPECT_EQ(sink.artifacts[2U * i].role, "STAGE18_PRIMARY_RAW");
    }
    const auto doc = document(sink);
    const auto& o = *doc.as_object();
    EXPECT_EQ(text(o, "schema_version"), e::kPilotControlSchema);
    EXPECT_EQ(text(o, "method_id"), e::kPilotControlMethod);
    EXPECT_EQ(o.at("prospective_capture"), V(f.row));
    EXPECT_TRUE(
        o.at("prospective_capture").as_object()->at("verified_geometry").is_null());
    EXPECT_FALSE(*o.at("execution_authority").as_bool());
    EXPECT_FALSE(*o.at("phase18_authority").as_bool());
    EXPECT_FALSE(o.contains("schedules"));
    EXPECT_EQ(sink.artifacts[4U].role, "STAGE18_NODE_ORDER");
    EXPECT_EQ(result.value().back().sha256,
              workload::sha256(sink.artifacts.back().bytes).hex());
    if (const auto* path =
            std::getenv("CPU_PREFETCH_STAGE18_SOFTWARE_PUBLICATION_DIR")) {
      const std::filesystem::path dir(path);
      ASSERT_TRUE(std::filesystem::create_directory(dir));
      for (const auto& a : sink.artifacts) {
        std::ofstream out(dir / a.file_name, std::ios::binary);
        out.write(reinterpret_cast<const char*>(a.bytes.data()),
                  static_cast<std::streamsize>(a.bytes.size()));
        ASSERT_TRUE(out.good());
      }
    }
  });
}
TEST(Stage18Publication, AllTenPairedSettingsAndTwoHundredSecondWindowBindCold) {
  for (std::size_t i = 0U; i < 10U; ++i)
    run_case(
        [](auto& f, auto& b, auto& v) {
          Sink sink;
          auto result = e::publish_pilot_capture(sink, b, binding(f), v, limits());
          ASSERT_TRUE(result) << (result ? "" : result.errors().front().message);
          EXPECT_EQ(sink.artifacts.size(), 6U);
        },
        i);
  run_case(
      [](auto& f, auto& b, auto& v) {
        Sink sink;
        auto result = e::publish_pilot_capture(sink, b, binding(f), v, limits());
        ASSERT_TRUE(result);
        EXPECT_EQ(
            number(*document(sink).as_object()->at("prospective_capture").as_object(),
                   "measurement_ns"),
            200000000000U);
      },
      0U, false, true);
}
TEST(Stage18Publication, EighthBlockKeepsItsOwnIdentityBeyondS180OrdinalLimit) {
  run_case(
      [](auto& f, auto& b, auto& v) {
        Sink sink;
        const auto result = e::publish_pilot_capture(sink, b, binding(f), v, limits());
        ASSERT_TRUE(result) << (result ? "" : result.errors().front().message);
        const auto doc = document(sink);
        EXPECT_GE(number(*doc.as_object(), "execution_ordinal"), 1260U);
        EXPECT_EQ(doc.as_object()->at("prospective_capture"), V(f.row));
        EXPECT_EQ(sink.artifacts.size(), 6U);
      },
      0U, false, false, true);
}
TEST(Stage18Publication, BoundedInputSnapshotSurvivesSinkCallbacks) {
  run_case([](auto& f, auto& b, auto& v) {
    Sink sink;
    auto input = binding(f);
    const auto original = input.prospective_capture;
    sink.before_publish = [&] {
      input.prospective_capture.at("run_id") = V(std::string("CHANGED"));
    };
    const auto result = e::publish_pilot_capture(sink, b, input, v, limits());
    ASSERT_TRUE(result);
    EXPECT_EQ(document(sink).as_object()->at("prospective_capture"), V(original));
  });
}
TEST(Stage18Publication, FailedMeasurementRetainsWarmupAndUnknownHardware) {
  run_case(
      [](auto& f, auto& b, auto& v) {
        Sink sink;
        auto result = e::publish_pilot_capture(sink, b, binding(f), v, limits());
        ASSERT_TRUE(result);
        EXPECT_GT(sink.artifacts[0U].bytes.size(), 0U);
        EXPECT_TRUE(sink.artifacts[2U].bytes.empty());
        const auto doc = document(sink);
        EXPECT_FALSE(*doc.as_object()
                          ->at("hardware_preparation")
                          .as_object()
                          ->at("attempted")
                          .as_bool());
      },
      0U, true);
}
TEST(Stage18Publication,
     MismatchedBindingLayoutSourceAndSharedViewsRejectBeforeWrites) {
  run_case([](auto& f, auto& b, auto& v) {
    for (unsigned kind = 0U; kind < 5U; ++kind) {
      Sink sink;
      auto input = binding(f);
      c::NativePilotCaptureLayout wrong = v.layout;
      if (kind == 2U)
        wrong.workers.phases[1U].producer_raw += 64U;
      c::NativePilotPublicationView view{v.result,   wrong,      v.observations,
                                         v.shared,   v.producer, v.consumer,
                                         v.schedules};
      if (kind == 0U)
        input.declaration_sha256 = "WRONG";
      if (kind == 1U)
        input.prospective_capture.at("run_id") = V(std::string("WRONG"));
      if (kind == 3U)
        view.shared.data = nullptr;
      if (kind == 4U)
        view.schedules[1U]->origin_ticks += 1U;
      EXPECT_FALSE(e::publish_pilot_capture(sink, b, input, view, limits()));
      EXPECT_TRUE(sink.artifacts.empty());
    }
  });
}
TEST(Stage18Publication, ExplicitWorkOutputAndClockLimitsRejectBeforeWrites) {
  run_case([](auto& f, auto& b, auto& v) {
    for (unsigned kind = 0U; kind < 4U; ++kind) {
      Sink sink;
      auto q = limits();
      if (kind == 0U)
        q.input_items = 1U;
      if (kind == 1U)
        q.input_text_bytes = 1U;
      if (kind == 2U)
        q.total_output_bytes = 1U;
      if (kind == 3U)
        q.deadline_monotonic_ns = 0U;
      EXPECT_FALSE(e::publish_pilot_capture(sink, b, binding(f), v, q));
      EXPECT_TRUE(sink.artifacts.empty());
    }
  });
}
TEST(Stage18Publication, SinkFailureFalseBindingAndControlQuotaKeepPartialOriginals) {
  run_case([](auto& f, auto& b, auto& v) {
    for (unsigned kind = 0U; kind < 3U; ++kind) {
      Sink sink;
      auto q = limits();
      if (kind == 0U)
        sink.fail_at = 2U;
      if (kind == 1U)
        sink.corrupt_at = 0U;
      if (kind == 2U)
        q.encoded_control_bytes = 1U;
      EXPECT_FALSE(e::publish_pilot_capture(sink, b, binding(f), v, q));
      EXPECT_EQ(sink.artifacts.size(), kind == 0U ? 2U : kind == 1U ? 1U : 5U);
    }
  });
}
} // namespace
