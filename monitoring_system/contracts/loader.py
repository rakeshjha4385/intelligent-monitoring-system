from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from monitoring_system.core.models import ColumnContract, DataContract


def _parse_simple_yaml(text: str) -> dict[str, Any]:
    try:
        import yaml  # type: ignore

        return yaml.safe_load(text)
    except Exception:
        pass

    # Small fallback parser for the included contract shape. In production,
    # install PyYAML and use schema validation.
    result: dict[str, Any] = {}
    stack: list[tuple[int, Any]] = [(-1, result)]
    last_key_at_indent: dict[int, str] = {}

    def cast(value: str) -> Any:
        value = value.strip()
        if value in {"true", "false"}:
            return value == "true"
        if value in {"null", "None"}:
            return None
        if value.startswith('"') and value.endswith('"'):
            return value[1:-1]
        try:
            if "." in value:
                return float(value)
            return int(value)
        except ValueError:
            return value

    for raw in text.splitlines():
        if not raw.strip() or raw.strip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        line = raw.strip()
        while stack and indent <= stack[-1][0]:
            stack.pop()
        parent = stack[-1][1]
        if line.startswith("- "):
            item_text = line[2:]
            if not isinstance(parent, list):
                key = last_key_at_indent.get(indent - 2)
                holder = stack[-1][1]
                if isinstance(holder, dict) and key:
                    holder[key] = []
                    parent = holder[key]
                    stack.append((indent - 1, parent))
            if ":" in item_text:
                key, value = item_text.split(":", 1)
                obj = {key.strip(): cast(value)}
                parent.append(obj)
                stack.append((indent, obj))
            else:
                parent.append(cast(item_text))
            continue
        key, _, value = line.partition(":")
        key = key.strip()
        value = value.strip()
        if value == "":
            parent[key] = {}
            last_key_at_indent[indent] = key
            stack.append((indent, parent[key]))
        else:
            parent[key] = cast(value)
            last_key_at_indent[indent] = key
    return result


def load_contract(path: str | Path) -> DataContract:
    raw = Path(path).read_text(encoding="utf-8")
    data = json.loads(raw) if str(path).endswith(".json") else _parse_simple_yaml(raw)
    return DataContract(
        contract_id=data["contract_id"],
        dataset=data["dataset"],
        pipeline=data["pipeline"],
        owner=data["owner"],
        version=str(data["version"]),
        source=data.get("source", {}),
        schema=[ColumnContract(**column) for column in data["schema"]],
        quality_rules=data.get("quality_rules", {}),
        freshness=data.get("freshness", {}),
        drift_rules=data.get("drift_rules", {}),
        alerting=data.get("alerting", {}),
    )

