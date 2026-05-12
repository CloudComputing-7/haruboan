from __future__ import annotations

from dataclasses import asdict, dataclass, is_dataclass
from typing import Any, Iterable, Mapping

from .client import AnthropicMessagesClient
from .prompts import build_user_prompt, get_system_prompt


@dataclass(slots=True)
class ReportBuildResult:
    source: str
    source_title: str
    primary_audience: str
    audience_tags: list[str]
    report: dict[str, Any]


def _to_mapping(item: Any) -> dict[str, Any]:
    if is_dataclass(item):
        return asdict(item)
    if isinstance(item, Mapping):
        return dict(item)
    raise TypeError(f"Unsupported item type: {type(item)!r}")


def _validate_report_payload(report: Mapping[str, Any], audience: str) -> dict[str, Any]:
    normalized = dict(report)
    normalized.setdefault("title", "")
    normalized.setdefault("summary", "")
    normalized.setdefault("impact", [])
    normalized.setdefault("actions", [])
    normalized.setdefault("severity", "unknown")
    normalized["audience"] = audience

    if not isinstance(normalized["impact"], list):
        normalized["impact"] = [str(normalized["impact"])]
    if not isinstance(normalized["actions"], list):
        normalized["actions"] = [str(normalized["actions"])]

    return normalized


def build_report(item: Any, client: AnthropicMessagesClient) -> ReportBuildResult:
    payload = _to_mapping(item)
    tagging = payload.get("tagging") or {}
    audience = tagging.get("primary_audience", "general")
    audience_tags = list(tagging.get("audience_tags", [audience]))

    system_prompt = get_system_prompt(audience)
    user_prompt = build_user_prompt(payload)
    report = client.generate_json(system_prompt=system_prompt, user_prompt=user_prompt)
    report = _validate_report_payload(report, audience=audience)

    return ReportBuildResult(
        source=str(payload.get("source", "")),
        source_title=str(payload.get("title", "")),
        primary_audience=audience,
        audience_tags=audience_tags,
        report=report,
    )


def build_reports_for_items(
    items: Iterable[Any],
    client: AnthropicMessagesClient,
) -> list[ReportBuildResult]:
    return [build_report(item, client=client) for item in items]
