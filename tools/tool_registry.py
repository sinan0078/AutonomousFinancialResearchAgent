from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List


ToolFn = Callable[[Dict[str, Any]], Dict[str, Any]]


@dataclass
class ToolDefinition:
    name: str
    description: str
    input_schema: Dict[str, Any]
    handler: ToolFn
    fallbacks: List[str] = field(default_factory=list)


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: Dict[str, ToolDefinition] = {}

    def register(self, tool: ToolDefinition) -> None:
        self._tools[tool.name] = tool

    def list_tools(self) -> List[ToolDefinition]:
        return list(self._tools.values())

    def get(self, name: str) -> ToolDefinition:
        if name not in self._tools:
            raise KeyError(f"Unknown tool: {name}")
        return self._tools[name]

    def execute(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        tool = self.get(name)
        failure = {"tool": name, "ok": False, "error": "Tool unavailable"}
        try:
            self._validate(tool, args)
            failure = tool.handler(args)
            failure.setdefault("tool", name)
            failure.setdefault("ok", True)
            if failure["ok"]:
                return failure
        except Exception:
            failure = {"tool": name, "ok": False, "error": "Tool execution failed"}
        for fallback in tool.fallbacks:
            try:
                alternate = self.get(fallback)
                self._validate(alternate, args)
                result = alternate.handler(args)
                if result.get("ok", True):
                    result.setdefault("tool", fallback)
                    result["fallback_for"] = name
                    result.setdefault("ok", True)
                    return result
            except Exception:
                continue
        return failure

    @staticmethod
    def _validate(tool: ToolDefinition, args: Dict[str, Any]) -> None:
        required = tool.input_schema.get("required", [])
        missing = [key for key in required if key not in args or args[key] in (None, "")]
        if missing:
            raise ValueError(f"{tool.name} missing required input(s): {', '.join(missing)}")
