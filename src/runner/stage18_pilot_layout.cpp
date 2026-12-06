#include "cpu_prefetch/runner/stage18_pilot_layout.hpp"
#include "cpu_prefetch/calibration/native_pilot_capture.hpp"
#include "cpu_prefetch/workload/deterministic.hpp"
#include "stage17_formal_input_detail.hpp"
#include <set>

namespace cpu_prefetch::runner::stage18 {
namespace {
using namespace stage17::formal_input_detail;
namespace c = calibration;
void require(bool ok, const char* message) {
  if (!ok)
    throw std::invalid_argument(message);
}
auto item(const Value& v) -> const Object& {
  require(v.as_object() != nullptr, "Stage18 array entry must be an object");
  return *v.as_object();
}
auto hash(const Object& o, std::string_view key) -> const std::string& {
  const auto& s = text(o, key);
  require(s.size() == 64U && std::all_of(s.begin(), s.end(),
                                         [](char ch) {
                                           return (ch >= '0' && ch <= '9') ||
                                                  (ch >= 'a' && ch <= 'f');
                                         }),
          "Stage18 hash requires canonical lowercase hex");
  return s;
}
template <class T> auto identity(const std::string& s) -> T {
  auto result = T::parse(s, "$stage18");
  require(result.has_value(), "Stage18 typed identity invalid");
  return result.value();
}
auto bounded_id(const Object& o, std::string_view key) -> const std::string& {
  const auto& s = text(o, key);
  require(s.size() <= 256U, "Stage18 identity byte limit");
  return s;
}
auto requested_stack(const Object& o) -> platform::OwnerMappingPlan {
  fields(o, {"bytes", "requested_base_page_bytes", "owner_cpu", "requested_node"});
  return {size(o, "bytes"), size(o, "requested_base_page_bytes"), word(o, "owner_cpu"),
          word(o, "requested_node")};
}
void consume(std::size_t n, std::size_t& budget) {
  require(n <= 16777216U - budget, "Stage18 aggregate encoded metadata bound");
  budget += n;
}
void text_bound(std::string_view text, std::size_t& budget) {
  consume(2U, budget);
  for (const auto byte : text) {
    const auto ch = static_cast<unsigned char>(byte);
    consume(ch < 0x20U ? 6U : ch == '"' || ch == '\\' ? 2U : 1U, budget);
  }
}
void metadata_bound(const Value& value, unsigned depth, std::size_t& nodes,
                    std::size_t& budget) {
  require(depth <= 32U && ++nodes <= 500000U, "Stage18 metadata structural bound");
  if (const auto* o = value.as_object()) {
    require(o->size() <= 500000U - nodes, "Stage18 metadata object bound");
    consume(2U + o->size() + (o->empty() ? 0U : o->size() - 1U), budget);
    for (const auto& [key, child] : *o) {
      text_bound(key, budget);
      metadata_bound(child, depth + 1U, nodes, budget);
    }
  } else if (const auto* a = value.as_array()) {
    require(a->size() <= 500000U - nodes, "Stage18 metadata array bound");
    consume(2U + (a->empty() ? 0U : a->size() - 1U), budget);
    for (const auto& child : *a)
      metadata_bound(child, depth + 1U, nodes, budget);
  } else if (const auto* s = value.as_string()) {
    text_bound(*s, budget);
  } else if (const auto* n = value.as_number()) {
    require(n->kind == protocol::json::Number::Kind::unsigned_integer,
            "Stage18 metadata requires exact unsigned integers");
    consume(std::to_string(std::get<std::uint64_t>(n->value)).size(), budget);
  } else
    consume(value.as_bool() && !*value.as_bool() ? 5U : 4U, budget);
}
struct ControlDocuments final {
  const Object& resources;
  const Object& monitoring;
  const Object& hardware;
};
auto controls(ControlDocuments documents, protocol::RequestedHardwareState state)
    -> c::NativePilotCaptureControlPlan {
  const auto& resources = documents.resources;
  const auto& monitoring = documents.monitoring;
  const auto& hardware = documents.hardware;
  fields(resources,
         {"workers", "controller_stack", "tls_module_capacity", "thread_stat_bytes",
          "thread_status_bytes", "thread_affinity_words", "initial_consumer_state",
          "phase_capacity"});
  fields(monitoring, {"during_first_page", "during_page_count", "during_offset_ticks",
                      "observer_wait_poll_limit", "control_region_index",
                      "counter_limits", "environment_sources"});
  const auto& workers = object(resources, "workers");
  fields(workers, {"producer_stack", "consumer_stack"});
  const auto& hw = object(hardware, "identity");
  c::NativePilotCaptureControlPlan out{
      {requested_stack(object(workers, "producer_stack")),
       requested_stack(object(workers, "consumer_stack"))},
      requested_stack(object(resources, "controller_stack")),
      size(resources, "tls_module_capacity"),
      size(resources, "thread_stat_bytes"),
      size(resources, "thread_status_bytes"),
      size(resources, "thread_affinity_words"),
      {},
      {},
      {},
      number(monitoring, "observer_wait_poll_limit"),
      size(monitoring, "control_region_index"),
      {},
      {word(hw, "family"), word(hw, "model")},
      state,
      {},
      {}};
  const auto& first = array(monitoring, "during_first_page", 9U);
  const auto& count = array(monitoring, "during_page_count", 9U);
  for (std::size_t i = 0U; i < 9U; ++i) {
    out.during_first_page[i] = size(first[i]);
    out.during_page_count[i] = size(count[i]);
  }
  const auto& offsets = array(monitoring, "during_offset_ticks", 2U);
  const auto& bounds = array(monitoring, "counter_limits", 2U);
  for (std::size_t i = 0U; i < 2U; ++i) {
    out.during_offset_ticks[i] = number(offsets[i]);
    const auto* pair = bounds[i].as_array();
    require(pair && pair->size() == 2U,
            "Stage18 disturbance limits require two workers");
    for (std::size_t j = 0U; j < 2U; ++j)
      out.counter_limits[i][j] = limits((*pair)[j]);
  }
  const auto* sources = member(monitoring, "environment_sources").as_array();
  require(sources != nullptr, "Stage18 environmental observations are missing");
  std::set<std::string_view> paths;
  for (const auto& value : *sources) {
    const auto& source = item(value);
    fields(source,
           {"path", "byte_capacity", "chunk_bytes", "max_data_reads", "requested"});
    platform::FileSnapshotPlan p{text(source, "path"),
                                 size(source, "byte_capacity"),
                                 size(source, "chunk_bytes"),
                                 size(source, "max_data_reads"),
                                 {}};
    const auto& requested = array(source, "requested", platform::kFileSnapshotGroups);
    for (std::size_t i = 0U; i < requested.size(); ++i) {
      require(requested[i].as_bool() != nullptr,
              "Stage18 observation request is not boolean");
      p.requested[i] = *requested[i].as_bool();
    }
    require(platform::valid_file_snapshot_plan(p) && paths.insert(p.path).second,
            "Stage18 environmental observation is invalid or duplicated");
    out.environment_sources.push_back(p);
  }
  return out;
}
auto numeric(std::uint64_t value) -> Value {
  return Value(protocol::json::Number{protocol::json::Number::Kind::unsigned_integer,
                                      std::to_string(value), value});
}
template <typename Range> auto numeric_array(const Range& values) -> Value {
  Value::Array out;
  for (auto value : values)
    out.push_back(numeric(value));
  return Value(std::move(out));
}
auto layout_json(const c::NativePilotCaptureLayout& p) -> Value {
  const auto& w = p.workers;
  Value::Array phases;
  for (const auto& v : w.phases)
    phases.emplace_back(Object{
        {"producer_object", numeric(v.producer_object)},
        {"producer_raw", numeric(v.producer_raw)},
        {"consumer_object", numeric(v.consumer_object)},
        {"consumer_raw", numeric(v.consumer_raw)},
        {"raw", Value(Object{{"producer_bytes", numeric(v.raw.producer_bytes)},
                             {"consumer_bytes", numeric(v.raw.consumer_bytes)}})}});
  return Value(Object{
      {"core_bytes", numeric(p.core_bytes)},
      {"monitor_bytes", numeric(p.monitor_bytes)},
      {"total_mapping_bytes", numeric(p.total_mapping_bytes)},
      {"region_bytes", numeric_array(p.region_bytes)},
      {"workers", Value(Object{{"records_bytes", numeric(w.records_bytes)},
                               {"producer_bytes", numeric(w.producer_bytes)},
                               {"consumer_bytes", numeric(w.consumer_bytes)},
                               {"schedule_offsets", numeric_array(w.schedule_offsets)},
                               {"emitter_object", numeric(w.emitter_object)},
                               {"package_object", numeric(w.package_object)},
                               {"phases", Value(std::move(phases))}})}});
}
constexpr std::array<std::string_view, 2U> placements{"NEAR", "FAR"};
constexpr std::array<std::string_view, 3U> working_sets{"L2_RESIDENT", "LLC_RESIDENT",
                                                        "BEYOND_LLC"};
constexpr std::array<std::string_view, 5U> packages{"R0", "R1", "R2", "L0", "L1"};
constexpr std::array<std::uint64_t, 18U> windows{6U, 200U, 6U,   8U,  7U,   200U,
                                                 8U, 5U,   7U,   8U,  171U, 33U,
                                                 6U, 7U,   133U, 11U, 200U, 83U};
constexpr std::array<std::size_t, 8U> first_state{0U, 1U, 1U, 0U, 1U, 0U, 0U, 1U};
struct Context final {
  c::MappedPilotDataPlan data;
  const Object* geometry;
  std::size_t distance;
  std::string calibration;
};
auto build_layouts(
    Object request, const Value::Array* exact_sources = nullptr, bool tighten = false,
    std::vector<std::shared_ptr<const PilotCaptureDefinition>>* definitions = nullptr)
    -> protocol::Result<Object> {
  try {
    const Value full(std::move(request));
    const auto& doc = *full.as_object();
    std::size_t nodes = 0U, budget = 0U;
    metadata_bound(full, 0U, nodes, budget);
    const auto encoded = protocol::json::canonicalize(full);
    require(encoded.has_value() && encoded.value().size() <= 16777216U,
            "Stage18 metadata encoding/byte bound");
    const auto digest =
        workload::sha256(
            std::as_bytes(std::span(encoded.value().data(), encoded.value().size())))
            .hex();
    const bool demo = text(doc, "schema_version") ==
                      "cpu-prefetch-stage18-demo-native-layout-request/1";
    if (demo)
      fields(doc, {"schema_version", "approved_selector_sha256",
                   "approved_method_contract_sha256", "declaration_sha256",
                   "source_count_basis", "contexts", "captures",
                   "demo_first_hardware_state"});
    else
      fields(doc, {"schema_version", "approved_selector_sha256",
                   "approved_method_contract_sha256", "declaration_sha256",
                   "source_count_basis", "contexts", "captures"});
    const auto shape = pilot_family_shape(demo ? PilotFamilyProfile::exploratory_demo360
                                               : PilotFamilyProfile::full_qhcb8);
    require(text(doc, "schema_version") ==
                    (demo ? "cpu-prefetch-stage18-demo-native-layout-request/1"
                          : "cpu-prefetch-stage18-pilot-native-layout-request/1") &&
                text(doc, "approved_selector_sha256") ==
                    (demo ? "e207aeea5826bab47edacd5168edd5195a7a5c3fe858d28445ef095665"
                            "9212e7"
                          : "a46a8fee33d807a8836e827c82822a63e604305bca01ed71872590b382"
                            "a5e2cd") &&
                text(doc, "approved_method_contract_sha256") ==
                    (demo ? "0838ca465808c909f6640b55731655754168d655ca1f23b53f37ce3a39"
                            "ce276b"
                          : "bec6abcfe6316aad27297b7c64f669cd79f9d881b03eb87b076e924933"
                            "3349a6") &&
                text(doc, "source_count_basis") == "PROSPECTIVE_CEILINGS_ONLY",
            "Stage18 exact approved metadata contract differs");
    std::size_t demo_first = 0U;
    if (demo) {
      const auto& state = text(doc, "demo_first_hardware_state");
      require(state == "H0" || state == "H1", "Stage18 demo first state invalid");
      demo_first = state == "H0" ? 0U : 1U;
    }
    static_cast<void>(hash(doc, "declaration_sha256"));
    std::vector<Context> contexts;
    Value::Array context_reports, capture_reports;
    std::set<std::string> namespaces, source_ids, run_ids, seeds;
    std::array<std::string, 8U> block_seeds{};
    for (const auto& value : array(doc, "contexts", shape.contexts)) {
      const auto& row = item(value);
      fields(row, {"shared_context_ordinal", "block_ordinal", "seed_hex", "placement",
                   "working_set_class", "arena_namespace", "node_order_namespace",
                   "requested_geometry", "r2_distance"});
      const auto ordinal = contexts.size(), block = ordinal / 6U, slot = ordinal % 6U;
      require(number(row, "shared_context_ordinal") == ordinal &&
                  number(row, "block_ordinal") == block &&
                  text(row, "placement") == placements[slot / 3U] &&
                  text(row, "working_set_class") == working_sets[slot % 3U],
              "Stage18 requested context order differs");
      const auto& seed = seed_text(row);
      if (slot == 0U) {
        require(seeds.insert(seed).second, "Stage18 block seed aliases another block");
        block_seeds[block] = seed;
      }
      require(seed == block_seeds[block],
              "Stage18 shared context seed differs within block");
      const auto& arena_ns = bounded_id(row, "arena_namespace");
      const auto& node_ns = bounded_id(row, "node_order_namespace");
      static_cast<void>(identity<protocol::NamespaceId>(arena_ns));
      static_cast<void>(identity<protocol::NamespaceId>(node_ns));
      require(namespaces.insert(arena_ns).second && namespaces.insert(node_ns).second,
              "Stage18 shared namespaces alias");
      const auto& geo = object(row, "requested_geometry");
      fields(geo, {"capacity", "cache_line_bytes", "base_page_bytes", "producer_cpu",
                   "consumer_cpu", "producer_node", "consumer_node", "shared_node"});
      require(word(geo, "producer_cpu") != word(geo, "consumer_cpu") &&
                  word(geo, "shared_node") == word(geo, "producer_node") &&
                  ((word(geo, "producer_node") == word(geo, "consumer_node")) ==
                   (slot < 3U)),
              "Stage18 requested CPU/node placement differs");
      const auto master = workload::MasterSeed::from_hex(seed);
      c::MappedPilotDataPlan data{
          {protocol::parse_placement(text(row, "placement"), "$stage18").value(),
           protocol::parse_working_set_class(text(row, "working_set_class"), "$stage18")
               .value()},
          {size(geo, "capacity"), size(geo, "cache_line_bytes"),
           size(geo, "base_page_bytes"), master, arena_ns},
          {master, node_ns, size(geo, "base_page_bytes")},
          word(geo, "producer_cpu"),
          word(geo, "shared_node")};
      const auto& distance = object(row, "r2_distance");
      fields(distance, {"cache_lines", "calibration_sha256"});
      const auto d = size(distance, "cache_lines");
      require(d > 0U && d < data.arena.capacity,
              "Stage18 R2 requested distance invalid");
      const auto shared = c::mapped_pilot_data_layout(data);
      contexts.push_back(
          {std::move(data), &geo, d, hash(distance, "calibration_sha256")});
      context_reports.emplace_back(
          Object{{"shared_context_ordinal", numeric(ordinal)},
                 {"records_bytes", numeric(shared.records_bytes)},
                 {"queues_bytes", numeric(shared.queues_bytes)}});
    }
    std::array<bool, 180U> seen{};
    std::vector<std::optional<Object>> source_pairs(shape.sources);
    std::vector<std::size_t> source_uses(shape.sources);
    for (const auto& value : array(doc, "captures", shape.captures)) {
      const auto& row = item(value);
      fields(row,
             {"execution_ordinal", "block_ordinal", "cell_ordinal",
              "shared_context_ordinal", "package", "requested_hardware_state", "run_id",
              "warmup_run_id", "warmup_ns", "measurement_ns", "resources", "monitoring",
              "hardware", "phases", "barrier_poll_limit"});
      const auto ordinal = capture_reports.size(), block = ordinal / 180U;
      if (ordinal % 180U == 0U)
        seen.fill(false);
      const auto cell = size(row, "cell_ordinal");
      require(cell < seen.size() && !seen[cell],
              "Stage18 cell order is not a complete permutation");
      seen[cell] = true;
      const auto state = (cell % 36U) / 18U, context_slot = (cell % 18U) / 3U,
                 load = cell % 3U;
      const auto context_ordinal = block * 6U + context_slot;
      const auto block_first =
          demo ? (block == 0U ? demo_first : 1U - demo_first) : first_state[block];
      const auto expected_state = ordinal % 180U < 90U ? block_first : 1U - block_first;
      require(number(row, "execution_ordinal") == ordinal &&
                  number(row, "block_ordinal") == block &&
                  number(row, "shared_context_ordinal") == context_ordinal &&
                  state == expected_state &&
                  text(row, "requested_hardware_state") ==
                      (state == 0U ? "H0" : "H1") &&
                  text(row, "package") == packages[cell / 36U] &&
                  number(row, "warmup_ns") == 5000000000U &&
                  number(row, "measurement_ns") ==
                      (demo ? 1U : windows[context_slot * 3U + load]) * 1000000000U,
              "Stage18 factor/whole-plot/window projection differs");
      const auto& context = contexts[context_ordinal];
      const auto& geo = *context.geometry;
      const auto& resources = object(row, "resources");
      const auto& hardware = object(row, "hardware");
      fields(hardware,
             {"identity", "declared_prestate", "software_prefetch_mapping_id"});
      fields(object(hardware, "identity"), {"family", "model"});
      const auto* prestate = member(hardware, "declared_prestate").as_array();
      require(prestate && !prestate->empty() && prestate->size() <= 1024U,
              "Stage18 hypothetical MSR metadata missing/oversized");
      std::vector<platform::HardwarePrefetchMsrValue> declared;
      std::set<std::uint32_t> cpus;
      for (const auto& entry : *prestate) {
        const auto& p = item(entry);
        fields(p, {"cpu", "value"});
        const auto cpu = word(p, "cpu");
        require(cpus.insert(cpu).second, "Stage18 hypothetical MSR CPU duplicated");
        declared.push_back({cpu, number(p, "value")});
      }
      const auto requested = state == 0U ? protocol::RequestedHardwareState::h0
                                         : protocol::RequestedHardwareState::h1;
      auto ctl = controls({resources, object(row, "monitoring"), hardware}, requested);
      ctl.hardware_prestate = declared;
      const auto& producer = ctl.workers.producer_stack;
      const auto& consumer = ctl.workers.consumer_stack;
      require(producer.owner_cpu == word(geo, "producer_cpu") &&
                  consumer.owner_cpu == word(geo, "consumer_cpu") &&
                  producer.requested_node == word(geo, "producer_node") &&
                  consumer.requested_node == word(geo, "consumer_node") &&
                  ctl.controller_stack.owner_cpu != producer.owner_cpu &&
                  ctl.controller_stack.owner_cpu != consumer.owner_cpu &&
                  producer.verified_base_page_bytes == size(geo, "base_page_bytes") &&
                  consumer.verified_base_page_bytes == size(geo, "base_page_bytes") &&
                  ctl.controller_stack.verified_base_page_bytes ==
                      size(geo, "base_page_bytes"),
              "Stage18 requested stack/geometry differs");
      c::ServiceSessionPlan session{{}, number(row, "barrier_poll_limit")};
      require(session.barrier_poll_limit > 0U, "Stage18 barrier bound missing");
      std::array<c::FormalServicePhaseCapacity, 2U> capacity{};
      std::vector<c::ScheduledPhasePlan> schedules;
      schedules.reserve(2U);
      const auto& phases = array(row, "phases", 2U);
      const auto& capacities = array(resources, "phase_capacity", 2U);
      std::array<PilotCaptureSource, 2U> exact_bindings{};
      std::array<std::uint64_t, 2U> exact_counts{};
      std::array<std::size_t, 2U> source_ordinals{};
      for (std::size_t phase = 0U; phase < 2U; ++phase) {
        const auto& p = item(phases[phase]);
        fields(p,
               {"source_ordinal", "schedule_id", "namespace_id", "source_origin_ticks",
                "source_horizon_ticks", "count_ceiling", "producer_attempt_limit",
                "consumer_poll_limit", "drain_duration_ticks"});
        const auto source = block * 36U + (context_slot * 3U + load) * 2U + phase;
        const auto duration =
            ticks(number(row, phase == 0U ? "warmup_ns" : "measurement_ns"));
        const auto origin = number(p, "source_origin_ticks"),
                   end = number(p, "source_horizon_ticks"),
                   ceiling = number(p, "count_ceiling");
        const auto attempts = number(p, "producer_attempt_limit");
        require(number(p, "source_ordinal") == source && end > origin &&
                    end - origin == duration && ceiling > 0U &&
                    ceiling <= 576460752303423487U && attempts >= ceiling &&
                    number(p, "consumer_poll_limit") > 0U &&
                    number(p, "drain_duration_ticks") > 0U,
                "Stage18 source window/count/finite controls differ");
        const auto& cap = item(capacities[phase]);
        fields(cap, {"producer_primary_rows", "consumer_primary_rows"});
        require(number(cap, "producer_primary_rows") >= attempts &&
                    number(cap, "consumer_primary_rows") >= attempts,
                "Stage18 raw capacities do not cover the attempt bound");
        capacity[phase] = {number(cap, "producer_primary_rows"),
                           number(cap, "consumer_primary_rows")};
        session.phases[phase] = {duration, attempts, number(p, "consumer_poll_limit"),
                                 number(p, "drain_duration_ticks")};
        const auto& id = bounded_id(p, "schedule_id");
        const auto& ns = bounded_id(p, "namespace_id");
        auto offered = ceiling;
        source_ordinals[phase] = source;
        if (exact_sources) {
          const auto& original = item((*exact_sources)[source]);
          require(
              text(original, "artifact_id") == id &&
                  text(original, "namespace_id") == ns &&
                  number(original, "origin_ticks") == origin &&
                  number(original, "horizon_ticks") == end,
              "Stage18 exact source identity/window differs from ceiling declaration");
          offered = number(original, "offered_count");
          require(offered <= ceiling,
                  "Stage18 exact source count exceeds original ceiling");
          exact_bindings[phase] = {id, hash(original, "canonical_sha256"), offered,
                                   origin, end};
          if (tighten) {
            const auto bound = std::max<std::uint64_t>(1U, offered);
            session.phases[phase].producer_attempt_limit = bound;
            capacity[phase] = {bound, bound};
          }
        }
        exact_counts[phase] = offered;
        schedules.push_back({origin, end, offered, identity<protocol::ScheduleId>(id),
                             identity<protocol::NamespaceId>(ns)});
        Object paired;
        for (const auto key :
             {"source_ordinal", "schedule_id", "namespace_id", "source_origin_ticks",
              "source_horizon_ticks", "count_ceiling"})
          paired.emplace(key, member(p, key));
        if (!source_pairs[source]) {
          require(source_ids.insert(id).second && namespaces.insert(ns).second,
                  "Stage18 independent source IDs/namespaces alias");
          source_pairs[source] = std::move(paired);
        } else
          require(*source_pairs[source] == paired,
                  "Stage18 paired source metadata differs");
        ++source_uses[source];
      }
      const auto& run = bounded_id(row, "run_id");
      const auto& warmup = bounded_id(row, "warmup_run_id");
      require(run_ids.insert(run).second && run_ids.insert(warmup).second,
              "Stage18 run IDs alias");
      const auto pkg =
          protocol::parse_queue_package(text(row, "package"), "$stage18").value();
      c::MappedFormalServicePlan service{
          pkg,
          session,
          context.data.arena,
          {identity<protocol::RunId>(warmup), identity<protocol::RunId>(run)},
          {number(resources, "initial_consumer_state")},
          capacity,
          std::nullopt,
          std::nullopt};
      if (pkg == protocol::QueuePackage::l0 || pkg == protocol::QueuePackage::l1)
        service.linked_order = context.data.node_order;
      if (pkg == protocol::QueuePackage::r1 || pkg == protocol::QueuePackage::r2)
        service.ring_distance = c::FormalRingDistancePlan{
            pkg == protocol::QueuePackage::r1 ? 1U : context.distance,
            pkg == protocol::QueuePackage::r1 ? std::string{} : context.calibration};
      c::NativePilotCapturePlan native{
          {{std::move(service), {schedules[0U], schedules[1U]}, {}}, {}},
          std::move(ctl),
          text(hardware, "software_prefetch_mapping_id")};
      if (!exact_sources) {
        const auto layout = c::prospective_native_pilot_layout(native, context.data);
        capture_reports.emplace_back(Object{{"execution_ordinal", numeric(ordinal)},
                                            {"cell_ordinal", numeric(cell)},
                                            {"expected_layout", layout_json(layout)}});
      } else {
        Value expected_layout(nullptr);
        const bool compatible = exact_counts[1U] != 0U;
        std::shared_ptr<const PilotCaptureDefinition> definition;
        if (compatible) {
          auto parsed = PilotCaptureDefinition::create(
              std::move(native), context.data, exact_bindings, block,
              context_slot * 3U + load,
              demo ? PilotFamilyProfile::exploratory_demo360
                   : PilotFamilyProfile::full_qhcb8);
          if (!parsed)
            return protocol::Result<Object>::failure(parsed.errors());
          definition = parsed.value();
          expected_layout = layout_json(definition->expected_layout());
        }
        definitions->push_back(std::move(definition));
        Value::Array capacities_json;
        for (const auto& cap : capacity)
          capacities_json.emplace_back(
              Object{{"producer_primary_rows", numeric(cap.producer_primary_rows)},
                     {"consumer_primary_rows", numeric(cap.consumer_primary_rows)}});
        capture_reports.emplace_back(Object{
            {"execution_ordinal", numeric(ordinal)},
            {"cell_ordinal", numeric(cell)},
            {"source_ordinals", numeric_array(source_ordinals)},
            {"offered_counts", numeric_array(exact_counts)},
            {"producer_attempt_limits",
             Value(Value::Array{numeric(session.phases[0U].producer_attempt_limit),
                                numeric(session.phases[1U].producer_attempt_limit)})},
            {"phase_capacity", Value(std::move(capacities_json))},
            {"status",
             Value(std::string(compatible ? "NATIVE_LAYOUT_COMPUTED"
                                          : "INCOMPATIBLE_EMPTY_MEASUREMENT"))},
            {"expected_layout", std::move(expected_layout)}});
      }
    }
    require(std::all_of(source_uses.begin(), source_uses.end(),
                        [](auto n) { return n == 10U; }),
            "Stage18 source does not serve exactly ten paired captures");
    return protocol::Result<Object>::success(Object{
        {"schema_version",
         Value(std::string(demo ? "cpu-prefetch-stage18-demo-native-layouts/1"
                                : "cpu-prefetch-stage18-pilot-native-layouts/1"))},
        {"declaration_sha256", member(doc, "declaration_sha256")},
        {"native_request_sha256", Value(digest)},
        {"source_count_basis", Value(std::string("PROSPECTIVE_CEILINGS_ONLY"))},
        {"geometry_status", Value(std::string("REQUESTED_NOT_VERIFIED"))},
        {"source_status", Value(std::string("CEILINGS_ONLY_NO_SOURCE_BYTES"))},
        {"hardware_status", Value(std::string("DECLARED_NOT_OBSERVED"))},
        {"source_generation_performed", Value(false)},
        {"session_admission_performed", Value(false)},
        {"hardware_state_verified", Value(false)},
        {"whole_process_memory_qualified", Value(false)},
        {"execution_authority", Value(false)},
        {"phase18_authority", Value(false)},
        {"contexts", Value(std::move(context_reports))},
        {"captures", Value(std::move(capture_reports))}});
  } catch (const std::exception& e) {
    return protocol::Result<Object>::failure({protocol::ErrorCategory::cross_field,
                                              "$stage18/layout", "S18-NATIVE-LAYOUT",
                                              e.what()});
  }
}
} // namespace

auto describe_pilot_layouts(Object request) -> protocol::Result<Object> {
  return build_layouts(std::move(request));
}

struct ExactPilotFamilyState final {
  PilotFamilyProfile profile{PilotFamilyProfile::full_qhcb8};
  Object report;
  std::vector<std::shared_ptr<const PilotCaptureDefinition>> definitions;
};
auto ExactPilotFamily::profile() const -> PilotFamilyProfile { return state_->profile; }
auto ExactPilotFamily::shape() const -> PilotFamilyShape {
  return pilot_family_shape(state_->profile);
}
auto ExactPilotFamily::report() const -> const Object& { return state_->report; }
auto ExactPilotFamily::definition(std::size_t ordinal) const
    -> protocol::Result<std::shared_ptr<const PilotCaptureDefinition>> {
  using Result = protocol::Result<std::shared_ptr<const PilotCaptureDefinition>>;
  if (ordinal >= state_->definitions.size() || !state_->definitions[ordinal])
    return Result::failure(
        {protocol::ErrorCategory::cross_field, "$stage18/capture",
         "S18-EXACT-DEFINITION",
         "capture ordinal invalid or incompatible empty measurement"});
  return Result::success(state_->definitions[ordinal]);
}
auto ExactPilotFamily::parse(Object request)
    -> protocol::Result<std::shared_ptr<const ExactPilotFamily>> {
  using Result = protocol::Result<std::shared_ptr<const ExactPilotFamily>>;
  try {
    const Value full(std::move(request));
    const auto& doc = *full.as_object();
    std::size_t nodes = 0U, budget = 0U;
    metadata_bound(full, 0U, nodes, budget);
    fields(doc, {"schema_version", "capacity_policy", "ceiling_request",
                 "source_bank_report_sha256", "source_bindings"});
    const bool demo =
        text(doc, "schema_version") == "cpu-prefetch-stage18-exact-demo-family-input/1";
    require(demo || text(doc, "schema_version") ==
                        "cpu-prefetch-stage18-exact-pilot-family-input/1",
            "Stage18 exact family schema differs");
    const auto profile =
        demo ? PilotFamilyProfile::exploratory_demo360 : PilotFamilyProfile::full_qhcb8;
    const auto shape = pilot_family_shape(profile);
    const auto& policy = text(doc, "capacity_policy");
    require(policy == "PRESERVE_REQUESTED_BOUNDS" || policy == "TIGHT_EXACT_COUNTS_V1",
            "Stage18 explicit capacity policy required");
    const auto& bank_sha = hash(doc, "source_bank_report_sha256");
    const auto& ceiling = object(doc, "ceiling_request");
    require(text(ceiling, "schema_version") ==
                (demo ? "cpu-prefetch-stage18-demo-native-layout-request/1"
                      : "cpu-prefetch-stage18-pilot-native-layout-request/1"),
            "Stage18 family/ceiling profile differs");
    // Never weaken or reinterpret D412's accepted ceiling entry. Validate it in
    // full before applying the separate exact-count overlay, including zero rows.
    auto admitted = describe_pilot_layouts(ceiling);
    if (!admitted)
      return Result::failure(admitted.errors());
    const auto& sources = array(doc, "source_bindings", shape.sources);
    std::set<std::string> artifacts, namespaces;
    for (std::size_t i = 0U; i < sources.size(); ++i) {
      const auto& row = item(sources[i]);
      fields(row, {"source_ordinal", "artifact_id", "namespace_id", "canonical_sha256",
                   "offered_count", "size_bytes", "origin_ticks", "horizon_ticks"});
      const auto count = number(row, "offered_count");
      require(number(row, "source_ordinal") == i && count <= 576460752303423487U &&
                  number(row, "size_bytes") == count * 8U &&
                  artifacts.insert(bounded_id(row, "artifact_id")).second &&
                  namespaces.insert(bounded_id(row, "namespace_id")).second,
              "Stage18 exact source catalog extent/order/identity differs");
      static_cast<void>(hash(row, "canonical_sha256"));
    }
    auto state = std::make_shared<ExactPilotFamilyState>();
    state->profile = profile;
    auto report = build_layouts(ceiling, &sources, policy == "TIGHT_EXACT_COUNTS_V1",
                                &state->definitions);
    if (!report)
      return Result::failure(report.errors());
    const auto canonical = protocol::json::canonicalize(full);
    require(canonical.has_value(), "Stage18 exact input canonicalization failed");
    state->report = std::move(report.value());
    auto& out = state->report;
    out["schema_version"] =
        Value(std::string(demo ? "cpu-prefetch-stage18-exact-demo-family/1"
                               : "cpu-prefetch-stage18-exact-pilot-family/1"));
    out["ceiling_request_sha256"] = out.at("native_request_sha256");
    out["native_request_sha256"] =
        Value(workload::sha256(std::as_bytes(std::span(canonical.value().data(),
                                                       canonical.value().size())))
                  .hex());
    out["source_count_basis"] =
        Value(std::string("EXACT_ORIGINAL_COUNTS_PARENT_PROVENANCE"));
    out["source_status"] =
        Value(std::string("DECLARED_BINDINGS_NATIVE_BYTES_NOT_YET_LOADED"));
    out.emplace("source_bank_report_sha256", Value(bank_sha));
    out.emplace("capacity_policy", Value(policy));
    const auto compatible = static_cast<std::uint64_t>(
        std::count_if(state->definitions.begin(), state->definitions.end(),
                      [](const auto& p) { return bool(p); }));
    out.emplace("native_compatible_captures", numeric(compatible));
    out.emplace("all_captures_native_compatible", Value(compatible == shape.captures));
    out.emplace("accepted_generation_verified", Value(false));
    out.emplace("native_capture_plan_prepared", Value(false));
    return Result::success(std::shared_ptr<const ExactPilotFamily>(
        new ExactPilotFamily(std::move(state))));
  } catch (const std::exception& e) {
    return Result::failure({protocol::ErrorCategory::cross_field,
                            "$stage18/exact-family", "S18-EXACT-FAMILY", e.what()});
  }
}
} // namespace cpu_prefetch::runner::stage18
