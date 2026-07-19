from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Patch:
    who: Optional[str] = None
    where: Optional[str] = None
    when: Optional[str] = None

    def to_dict(self) -> Dict[str, str]:
        result = {}
        if self.who is not None: result["who"] = self.who
        if self.where is not None: result["where"] = self.where
        if self.when is not None: result["when"] = self.when
        return result

@dataclass(frozen=True)
class TransitionSpec:
    id: str
    domain: Optional[str] = None
    codomain: Optional[str] = None
    preconditions: Dict[str, str] = field(default_factory=dict)
    patch: Patch = field(default_factory=Patch)
    probability: float = 1.0
    weight: float = 1.0
    meta: Dict[str, Any] = field(default_factory=dict)