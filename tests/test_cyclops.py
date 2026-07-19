import pytest
from swm import load_universe, UniversalInterpreter
from swm.omega import Omega

def test_cyclops_micro():
    universe = load_universe("universes/odyssey_micro.yaml")
    start = universe["states"][universe["start_id"]]
    specs = universe["specs"]
    entities = universe["entities"]

    interpreter = UniversalInterpreter(max_depth=5)
    result = interpreter.simulate(start, specs, entities)
    
    graph = result["graph"]
    states_map = result["states"]
    trajectories = result["trajectories"]

    print("\n=== TRAJECTORIES ===")
    for i, traj in enumerate(trajectories):
        print(f"  {i}: {' → '.join(traj.states)}")

    hubris_traj = None
    escape_traj = None

    for traj in trajectories:
        if not traj.states:
            continue
        
        last_id = traj.states[-1]
        last_state = states_map.get(last_id)
        if not last_state:
            continue

        if (last_state.who.name == "odysseus" and 
            last_state.where.name == "cave" and
            (last_id not in graph or not graph[last_id])):
            has_nobody = any(
                states_map.get(sid) and states_map[sid].who.name == "nobody"
                for sid in traj.states
            )
            if has_nobody:
                hubris_traj = traj
        
        if last_state.where.name == "aegean_sea":
            escape_traj = traj

    assert hubris_traj is not None, "Hubris trajectory not found"
    assert escape_traj is not None, "Escape trajectory not found"

    omega_hubris = Omega.compute(hubris_traj, graph)
    omega_escape = Omega.compute(escape_traj, graph)

    print(f"\nHubris: {omega_hubris.label} (conf: {omega_hubris.confidence})")
    print(f"Escape: {omega_escape.label} (conf: {omega_escape.confidence})")

    assert omega_hubris.label == "CHAOTIC"
    assert omega_escape.label == "METASTABLE"

    print("\n✅ TEST PASSED!")

if __name__ == "__main__":
    pytest.main(["-v", __file__])