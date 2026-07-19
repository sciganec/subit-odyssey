from typing import Dict, List, Set, Tuple
from collections import deque
from .models import State, Coordinate, Trajectory
from .specs import TransitionSpec

class Executor:
    @staticmethod
    def apply(state: State, spec: TransitionSpec, 
              entities: Dict[str, Coordinate]) -> Tuple[State, bool]:
        # Якщо вказано domain, перехід застосовується тільки до цього стану
        if spec.domain is not None and state.id != spec.domain:
            return state, False

        # Перевірка передумов
        for key, value in spec.preconditions.items():
            if key == "who" and state.who.name != value:
                return state, False
            elif key == "where" and state.where.name != value:
                return state, False
            elif key == "when" and state.when.name != value:
                return state, False

        patch_dict = spec.patch.to_dict()
        new_state = state.apply_patch(patch_dict, entities)
        
        if spec.codomain:
            new_state = State(
                id=spec.codomain,
                who=new_state.who,
                where=new_state.where,
                when=new_state.when,
                meta={**new_state.meta, "forced_id": spec.codomain}
            )
        
        return new_state, True

class Search:
    @staticmethod
    def bfs(start: State, specs: List[TransitionSpec], 
            entities: Dict[str, Coordinate], max_depth: int = 10) -> Dict[str, any]:
        graph: Dict[str, Set[str]] = {}
        states_map: Dict[str, State] = {start.id: start}
        
        queue = deque([start])
        visited = {start.id}
        depth = {start.id: 0}
        
        while queue:
            current_state = queue.popleft()
            if depth[current_state.id] >= max_depth:
                continue
            
            for spec in specs:
                new_state, success = Executor.apply(current_state, spec, entities)
                if success:
                    states_map[new_state.id] = new_state
                    graph.setdefault(current_state.id, set()).add(new_state.id)
                    if new_state.id not in visited:
                        visited.add(new_state.id)
                        depth[new_state.id] = depth[current_state.id] + 1
                        queue.append(new_state)
        
        trajectories = Search._extract_trajectories(graph, start.id)
        
        return {
            "graph": graph,
            "states": states_map,
            "start": start.id,
            "trajectories": trajectories
        }
    
    @staticmethod
    def _extract_trajectories(graph: Dict[str, Set[str]], start: str) -> List[Trajectory]:
        paths = []
        def dfs(node: str, path: List[str]):
            if node not in graph or not graph[node]:
                paths.append(Trajectory(path))
                return
            for neighbor in graph[node]:
                if neighbor not in path:
                    dfs(neighbor, path + [neighbor])
        dfs(start, [start])
        return paths

class UniversalInterpreter:
    def __init__(self, max_depth: int = 10):
        self.max_depth = max_depth
    
    def simulate(self, start: State, specs: List[TransitionSpec],
                 entities: Dict[str, Coordinate]) -> Dict[str, any]:
        return Search.bfs(start, specs, entities, self.max_depth)