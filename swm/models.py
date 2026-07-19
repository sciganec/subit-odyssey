from typing import Dict, Any, Optional, List, ClassVar
from dataclasses import dataclass, field
import hashlib

@dataclass(frozen=True)
class Coordinate:
    name: str
    code: str = "00"
    children: Dict[str, 'Coordinate'] = field(default_factory=dict)
    attributes: Dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class State:
    id: str
    who: Coordinate
    where: Coordinate
    when: Coordinate
    meta: Dict[str, Any] = field(default_factory=dict)

    _registry: ClassVar[Dict[tuple, str]] = {}
    _start_id: ClassVar[Optional[str]] = None

    @classmethod
    def generate_id(cls, who: Coordinate, where: Coordinate, when: Coordinate) -> str:
        content = f"{who.name}|{where.name}|{when.name}"
        return hashlib.md5(content.encode()).hexdigest()[:8]

    def apply_patch(self, patch: Dict[str, str], entities: Dict[str, Coordinate]) -> 'State':
        new_who = entities.get(patch.get("who", self.who.name), self.who)
        new_where = entities.get(patch.get("where", self.where.name), self.where)
        new_when = entities.get(patch.get("when", self.when.name), self.when)

        key = (new_who.name, new_where.name, new_when.name)
        if key in self._registry and self._registry[key] != self._start_id:
            new_id = self._registry[key]
        else:
            hash_val = self.generate_id(new_who, new_where, new_when)
            new_id = f"state_{new_who.name}_{new_where.name}_{new_when.name}_{hash_val}"

        return State(
            id=new_id,
            who=new_who,
            where=new_where,
            when=new_when,
            meta={**self.meta, "patched": patch}
        )

@dataclass(frozen=True)
class Trajectory:
    states: List[str]

    def __len__(self) -> int:
        return len(self.states)

@dataclass(frozen=True)
class OmegaResult:
    label: str
    confidence: float = 1.0
    features: Dict[str, Any] = field(default_factory=dict)