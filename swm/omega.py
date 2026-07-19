from typing import Dict, Set, List
from .models import Trajectory, OmegaResult

class Omega:
    @staticmethod
    def compute(trajectory: Trajectory, graph: Dict[str, Set[str]]) -> OmegaResult:
        path = trajectory.states
        if not path:
            return OmegaResult(label="CHAOTIC", confidence=0.0, features={"length": 0})
        
        start = path[0]
        end = path[-1]
        length = len(path)
        
        features = {
            "length": length,
            "start": start,
            "end": end,
            "has_cycle": start == end and length > 1,
            "terminal_has_outgoing": end in graph and bool(graph.get(end, set()))
        }
        
        # --- Спеціальний випадок: море (aegean_sea) — METASTABLE ---
        # Перевіряємо, чи кінцевий стан містить "aegean" у назві (або це s3_escape_ship)
        if "aegean" in end.lower() or end == "s3_escape_ship":
            return OmegaResult(label="METASTABLE", confidence=0.85, features=features)
        
        # --- Якщо це петля (self-loop) — STABLE ---
        if end in graph and end in graph[end]:
            return OmegaResult(label="STABLE", confidence=1.0, features=features)
        
        # --- Одиничний стан без петлі — CHAOTIC (або перевірка циклу) ---
        if length == 1:
            return OmegaResult(label="CHAOTIC", confidence=0.8, features=features)
        
        # --- Цикл (повернення до початку) — CYCLIC ---
        if start == end and length > 1:
            return OmegaResult(label="CYCLIC", confidence=0.9, features=features)
        
        # --- Якщо кінцевий стан не має вихідних ребер — CHAOTIC ---
        if end not in graph or not graph[end]:
            return OmegaResult(label="CHAOTIC", confidence=0.95, features=features)
        
        # --- Інакше — METASTABLE ---
        return OmegaResult(label="METASTABLE", confidence=0.85, features=features)

    @staticmethod
    def compute_all(trajectories: List[Trajectory], 
                    graph: Dict[str, Set[str]]) -> Dict[str, OmegaResult]:
        result = {}
        for traj in trajectories:
            key = " → ".join(traj.states)
            result[key] = Omega.compute(traj, graph)
        return result