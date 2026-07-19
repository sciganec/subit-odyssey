import yaml
from typing import Dict, Any
from .models import Coordinate, State
from .specs import TransitionSpec, Patch

class Parser:
    @staticmethod
    def parse(yaml_path: str) -> Dict[str, Any]:
        with open(yaml_path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)

class Resolver:
    @staticmethod
    def resolve_templates_and_inherits(data: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        templates = data.get("templates", {})
        resolved_templates = {}
        for tname, tdata in templates.items():
            resolved_templates[tname] = {
                "who": tdata.get("who", "unknown"),
                "where": tdata.get("where", "unknown"),
                "when": tdata.get("when", "unknown"),
                "meta": tdata.get("meta", {})
            }
        
        states_raw = data.get("states", {})
        resolved_states = {}
        
        for sid, sdata in states_raw.items():
            base = {}
            if "uses" in sdata and sdata["uses"] in resolved_templates:
                base = resolved_templates[sdata["uses"]].copy()
            
            current = {
                "who": sdata.get("who", base.get("who", "unknown")),
                "where": sdata.get("where", base.get("where", "unknown")),
                "when": sdata.get("when", base.get("when", "unknown")),
                "meta": {**base.get("meta", {}), **sdata.get("meta", {})}
            }
            
            if "inherits" in sdata and sdata["inherits"] in resolved_states:
                parent = resolved_states[sdata["inherits"]]
                current["who"] = sdata.get("who", parent["who"])
                current["where"] = sdata.get("where", parent["where"])
                current["when"] = sdata.get("when", parent["when"])
                current["meta"] = {**parent["meta"], **current["meta"]}
            
            if "effects" in sdata:
                eff = sdata["effects"]
                if "who" in eff: current["who"] = eff["who"]
                if "where" in eff: current["where"] = eff["where"]
                if "when" in eff: current["when"] = eff["when"]
            
            resolved_states[sid] = current
        
        return resolved_states

class Builder:
    @staticmethod
    def build(resolved_states: Dict[str, Dict[str, Any]], 
              entities: Dict[str, Coordinate]) -> Dict[str, State]:
        states_map = {}
        for sid, attrs in resolved_states.items():
            who = entities.get(attrs["who"], Coordinate(attrs["who"]))
            where = entities.get(attrs["where"], Coordinate(attrs["where"]))
            when = entities.get(attrs["when"], Coordinate(attrs["when"]))
            
            states_map[sid] = State(
                id=sid,
                who=who,
                where=where,
                when=when,
                meta=attrs.get("meta", {})
            )
        return states_map

def load_universe(path: str) -> Dict[str, Any]:
    data = Parser.parse(path)
    
    entities = {}
    for name, attrs in data.get("entities", {}).items():
        children = {}
        for k, v in attrs.get("children", {}).items():
            if isinstance(v, dict):
                children[k] = Coordinate(name=k, code=v.get("code", "00"))
            else:
                children[k] = Coordinate(name=k, code="00")
        
        entities[name] = Coordinate(
            name=name,
            code=attrs.get("code", "00"),
            children=children,
            attributes=attrs.get("attributes", {})
        )
    
    resolved_states = Resolver.resolve_templates_and_inherits(data)
    states_map = Builder.build(resolved_states, entities)
    
    start_id = data.get("start_state")
    
    specs = []
    for tdata in data.get("transitions", []):
        patch = Patch(
            who=tdata.get("effects", {}).get("who"),
            where=tdata.get("effects", {}).get("where"),
            when=tdata.get("effects", {}).get("when")
        )
        specs.append(TransitionSpec(
            id=tdata["id"],
            domain=tdata.get("domain"),
            codomain=tdata.get("codomain"),
            preconditions=tdata.get("preconditions", {}),
            patch=patch,
            probability=tdata.get("probability", 1.0),
            weight=tdata.get("weight", 1.0),
            meta=tdata.get("meta", {})
        ))
    
    return {
        "entities": entities,
        "states": states_map,
        "specs": specs,
        "start_id": start_id
    }