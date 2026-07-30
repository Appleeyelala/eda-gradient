#include <algorithm>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <numeric>
#include <set>
#include <string>
#include <vector>
#include <cstdio>

#include <kitty/kitty.hpp>
#include <lorina/genlib.hpp>
#include <lorina/verilog.hpp>
#include <mockturtle/algorithms/cut_enumeration.hpp>
#include <mockturtle/algorithms/emap.hpp>
#include <mockturtle/algorithms/simulation.hpp>
#include <mockturtle/io/write_aiger.hpp>
#include <mockturtle/io/aiger_reader.hpp>
#include <mockturtle/io/genlib_reader.hpp>
#include <mockturtle/io/verilog_reader.hpp>
#include <mockturtle/io/write_dot.hpp>
#include <mockturtle/io/write_verilog.hpp>
#include <mockturtle/networks/aig.hpp>
#include <mockturtle/utils/tech_library.hpp>
#include <nlohmann/json.hpp>

using json = nlohmann::ordered_json;
using namespace mockturtle;
static std::string sha256(std::filesystem::path const& p){auto s=p.string();if(s.find('\'')!=std::string::npos)throw std::runtime_error("unsupported quote in path");std::string cmd="sha256sum '"+s+"'";FILE*f=popen(cmd.c_str(),"r");char b[128]{};if(!f||!fgets(b,sizeof b,f)||pclose(f)!=0)throw std::runtime_error("sha256sum failed");return std::string(b,64);}

static void save_json(std::filesystem::path const& p, json const& j) {
  std::filesystem::create_directories(p.parent_path());
  std::ofstream(p) << j.dump(2) << "\n";
}

static std::set<uint32_t> cone_internal(aig_network const& aig, uint32_t root,
                                        std::set<uint32_t> const& leaves) {
  std::set<uint32_t> result, seen;
  std::function<void(uint32_t)> visit = [&](uint32_t i) {
    if (leaves.count(i) || seen.count(i)) return;
    seen.insert(i);
    auto n = aig.index_to_node(i);
    if (aig.is_pi(n) || aig.is_constant(n)) return;
    result.insert(i);
    aig.foreach_fanin(n, [&](auto const& f) { visit(aig.node_to_index(aig.get_node(f))); });
  };
  visit(root);
  return result;
}

static bool configured_gate_matches(gate const& g, kitty::dynamic_truth_table const& target,
                                    std::vector<uint32_t> const& perm, uint32_t phases) {
  auto n = target.num_vars();
  for (uint32_t assignment = 0; assignment < (1u << n); ++assignment) {
    uint32_t gate_assignment = 0;
    for (uint32_t pin = 0; pin < n; ++pin) {
      auto bit = ((assignment >> perm[pin]) & 1u) ^ ((phases >> pin) & 1u);
      gate_assignment |= bit << pin;
    }
    if (kitty::get_bit(g.function, gate_assignment) != kitty::get_bit(target, assignment)) return false;
  }
  return true;
}

static aig_network build_fixture(std::string const& name) {
  aig_network a;
  if (name == "case1_and2") { auto x=a.create_pi(), y=a.create_pi(); a.create_po(a.create_and(x,y)); }
  else if (name == "case2_and_tree") { auto x=a.create_pi(),y=a.create_pi(),z=a.create_pi(); auto n=a.create_and(x,y); a.create_po(a.create_and(n,z)); }
  else if (name == "case3_and_or") { auto x=a.create_pi(),y=a.create_pi(),z=a.create_pi(); auto n=a.create_and(x,y); a.create_po(a.create_or(n,z)); }
  else if (name == "case4_distributive_a") { auto x=a.create_pi(),y=a.create_pi(),z=a.create_pi(); auto n1=a.create_and(x,y),n2=a.create_and(x,z); a.create_po(a.create_or(n1,n2)); }
  else if (name == "case5_distributive_b") { auto x=a.create_pi(),y=a.create_pi(),z=a.create_pi(); auto n=a.create_or(y,z); a.create_po(a.create_and(x,n)); }
  else if (name == "case6_shared") { auto x=a.create_pi(),y=a.create_pi(),c=a.create_pi(),d=a.create_pi(),e=a.create_pi(),f=a.create_pi(); auto n1=a.create_and(x,y),n2=a.create_and(n1,c),n3=a.create_and(n1,d),n4=a.create_and(n2,e),n5=a.create_and(n3,f); a.create_po(a.create_or(n4,n5)); }
  else throw std::runtime_error("unknown case " + name);
  return a;
}

int main(int argc, char** argv) {
  if (argc != 11) {
    std::cerr << "usage: m0_mapper --input-aiger PATH --case-id ID --genlib PATH --artifact-root PATH --mock-verilog PATH\n";
    return 2;
  }
  std::string name; std::filesystem::path input,genlib,out,mock_v;
  for(int i=1;i<argc;i+=2){std::string k=argv[i],v=argv[i+1];if(k=="--input-aiger")input=v;else if(k=="--case-id")name=v;else if(k=="--genlib")genlib=v;else if(k=="--artifact-root")out=v;else if(k=="--mock-verilog")mock_v=v;else return 2;}
  if(!std::filesystem::exists(input)){std::cerr<<"input AIGER does not exist\n";return 3;}

  aig_network aig;
  std::ifstream probe(input, std::ios::binary); char magic[3]{}; probe.read(magic, 3);
  auto read_result = std::string(magic, 3) == "aag"
    ? lorina::read_ascii_aiger(input.string(), aiger_reader(aig))
    : lorina::read_aiger(input.string(), aiger_reader(aig));
  if(read_result!=lorina::return_code::success){std::cerr<<"failed to read AIGER\n";return 3;}
  if(aig.num_pos()!=1){std::cerr<<"tree-only mode requires exactly one PO\n";return 3;}
  write_aiger(aig, (out / "aiger" / (name + ".aig")).string());
  write_dot(aig, (out / "topology" / (name + ".dot")).string());

  json topo{{"circuit", name},{"input_aiger",std::filesystem::absolute(input).string()},{"input_sha256",sha256(input)},{"input_format","AIGER"},{"reader_commit","25beb0e294e4613bb9fe62319b91d9f2ab764e88"}, {"pis", aig.num_pis()}, {"pos", aig.num_pos()}, {"aig_nodes", aig.num_gates()}, {"ordered_pis",json::array()},{"nodes", json::array()}, {"outputs", json::array()}};
  uint32_t pi_i=0;aig.foreach_pi([&](auto n){topo["ordered_pis"].push_back({{"node",aig.node_to_index(n)},{"name","pi"+std::to_string(pi_i++)}});});
  aig.foreach_node([&](auto n) {
    json x{{"id", aig.node_to_index(n)}, {"is_pi", aig.is_pi(n)}, {"is_constant", aig.is_constant(n)}, {"fanout", aig.fanout_size(n)}, {"fanins", json::array()}};
    aig.foreach_fanin(n, [&](auto const& f) { x["fanins"].push_back({{"node", aig.node_to_index(aig.get_node(f))}, {"complemented", aig.is_complemented(f)}}); });
    topo["nodes"].push_back(x);
  });
  aig.foreach_po([&](auto const& f) { topo["outputs"].push_back({{"node", aig.node_to_index(aig.get_node(f))}, {"complemented", aig.is_complemented(f)}}); });
  auto full_tt = simulate<kitty::dynamic_truth_table>(aig, default_simulator<kitty::dynamic_truth_table>(aig.num_pis()));
  topo["truth_table_hex"] = kitty::to_hex(full_tt.front());
  save_json(out / "topology" / (name + ".json"), topo);

  cut_enumeration_params cps; cps.cut_size = 3; cps.cut_limit = 16; cps.minimize_truth_table = false;
  cut_enumeration_stats cst;
  auto cuts = cut_enumeration<aig_network, true>(aig, cps, &cst);
  json cj{{"circuit", name}, {"cut_size", 3}, {"cut_limit", 16}, {"mockturtle_total_cuts", cuts.total_cuts()}, {"cuts", json::array()}};
  json mj{{"circuit", name}, {"matches", json::array()}};

  std::vector<gate> gates;
  if (lorina::read_genlib(genlib.string(), genlib_reader(gates)) != lorina::return_code::success) return 4;
  tech_library_params tlp; tlp.load_minimum_size_only = false; tlp.remove_dominated_gates = false; tlp.ignore_symmetries = false;
  tech_library<3, classification_type::np_configurations> library(gates, tlp);

  aig.foreach_node([&](auto n) {
    auto root = aig.node_to_index(n); uint32_t cid = 0;
    for (auto const* cut_ptr : cuts.cuts(root)) {
      auto const& cut = *cut_ptr;
      std::vector<uint32_t> leaves(cut.begin(), cut.end());
      auto tt = cuts.truth_table(cut);
      auto internal = cone_internal(aig, root, std::set<uint32_t>(leaves.begin(), leaves.end()));
      std::vector<uint32_t> internal_vec(internal.begin(), internal.end());
      bool trivial = leaves.size() == 1 && leaves[0] == root;
      std::string cut_id = name + ":n" + std::to_string(root) + ":c" + std::to_string(cid++);
      cj["cuts"].push_back(json{{"cut_id", cut_id}, {"root", root}, {"ordered_leaves", leaves}, {"num_leaves", leaves.size()}, {"truth_table_hex", kitty::to_hex(tt)}, {"internal_nodes", internal_vec}, {"trivial", trivial}, {"pruned", false}, {"root_is_pi", aig.is_pi(n)}});
      if (trivial || leaves.empty()) continue;
      for (uint32_t output_phase = 0; output_phase < 2; ++output_phase) {
        auto target = output_phase ? ~tt : tt;
        if (library.get_supergates(kitty::extend_to<6>(target)) == nullptr) continue;
        for (auto const& g : gates) {
          if (g.num_vars != leaves.size() || g.num_vars < 2 || g.num_vars > 3) continue;
          std::vector<uint32_t> perm(g.num_vars); std::iota(perm.begin(), perm.end(), 0);
          do {
            for (uint32_t phases = 0; phases < (1u << g.num_vars); ++phases) {
              if (!configured_gate_matches(g, target, perm, phases)) continue;
              std::vector<uint32_t> input_phases(g.num_vars);
              for (uint32_t i=0;i<g.num_vars;++i) input_phases[i]=(phases>>i)&1u;
              auto mid = name + ":m" + std::to_string(mj["matches"].size());
              mj["matches"].push_back(json{{"match_id", mid}, {"root", root}, {"cut_id", cut_id}, {"cell_name", g.name}, {"cell_area", g.area}, {"input_permutation", perm}, {"input_phases", input_phases}, {"output_phase", output_phase}, {"cut_leaves", leaves}, {"covered_internal_nodes", internal_vec}, {"truth_verified", true}});
            }
          } while (std::next_permutation(perm.begin(), perm.end()));
        }
      }
    }
  });
  save_json(out / "cuts" / (name + ".json"), cj);
  auto& cr=cj["cuts"];size_t trivial=std::count_if(cr.begin(),cr.end(),[](auto const&x){return x["trivial"].template get<bool>();});cj["all_cut_records"]=cr.size();cj["trivial_cuts"]=trivial;cj["pi_cuts"]=std::count_if(cr.begin(),cr.end(),[](auto const&x){return x["root_is_pi"].template get<bool>();});cj["constant_cuts"]=0;cj["pruned_cuts"]=0;cj["nontrivial_cuts"]=cr.size()-trivial;cj["mapping_candidate_cuts"]=cr.size()-trivial;save_json(out / "cuts" / (name + ".json"), cj);
  save_json(out / "matches" / (name + ".json"), mj);

  emap_params eps; eps.area_oriented_mapping = true; eps.matching_mode = emap_params::boolean; eps.map_multioutput = false; eps.cut_enumeration_ps.cut_limit = 16; eps.cut_enumeration_ps.minimize_truth_table = false;
  emap_stats est;
  auto mapped = emap<3>(aig, library, eps, &est);
  json used = json::object();
  mapped.foreach_node([&](auto n) { if (mapped.has_cell(n)) used[mapped.get_cell(n).name] = used.value(mapped.get_cell(n).name, 0) + 1; });
  save_json(out / "mockturtle" / (name + ".json"), {{"circuit",name},{"area",mapped.compute_area()},{"stats_area",est.area},{"cells",used},{"mapping_error",est.mapping_error}});
  write_verilog_with_cell(mapped, mock_v.string());
  return est.mapping_error ? 5 : 0;
}
