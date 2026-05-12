from __future__ import annotations

from dataclasses import asdict, dataclass, is_dataclass
from datetime import UTC, datetime
from typing import Any, Mapping, Protocol

from tag import classify_issue

from .digest_prompts import build_issue_digest_user_prompt, get_issue_digest_system_prompt


SEVERITY_SCORES = {
    "critical": 100,
    "high": 70,
    "medium": 40,
    "low": 10,
    "unknown": 0,
}


class JsonGenerationClient(Protocol):
    def generate_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        ...


@dataclass(slots=True)
class IssueDigest:
    source: str
    source_title: str
    source_url: str
    published_at: str
    primary_audience: str
    audience_tags: list[str]
    confidence: float
    reason: str
    digest: dict[str, Any]
    priority_score: int


@dataclass(slots=True)
class DailyBrief:
    generated_at: str
    headline: str
    top_issues: list[dict[str, Any]]
    developer_checkpoints: list[str]
    general_checkpoints: list[str]
    security_checkpoints: list[str]
    issue_count: int


def validate_issue_digest_payload(payload: Mapping[str, Any]) -> dict[str, Any]:
    return _normalize_digest(payload, fallback_title="")


def validate_daily_brief_payload(payload: Mapping[str, Any]) -> dict[str, Any]:
    top_issues = payload.get("top_issues", [])
    if not isinstance(top_issues, list):
        top_issues = []

    return {
        "generated_at": str(payload.get("generated_at", "")).strip(),
        "headline": str(payload.get("headline", "")).strip(),
        "top_issues": [dict(item) for item in top_issues if isinstance(item, Mapping)],
        "developer_checkpoints": _normalize_str_list(payload.get("developer_checkpoints")),
        "general_checkpoints": _normalize_str_list(payload.get("general_checkpoints")),
        "security_checkpoints": _normalize_str_list(payload.get("security_checkpoints")),
        "issue_count": int(payload.get("issue_count", 0) or 0),
    }


def _to_mapping(item: Any) -> dict[str, Any]:
    if is_dataclass(item):
        return asdict(item)
    if isinstance(item, Mapping):
        return dict(item)
    raise TypeError(f"Unsupported item type: {type(item)!r}")


def _normalize_str_list(value: Any) -> list[str]:
    if not value:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    text = str(value).strip()
    return [text] if text else []


def _normalize_actions(value: Any) -> dict[str, list[str]]:
    actions = value if isinstance(value, Mapping) else {}
    return {
        "general": _normalize_str_list(actions.get("general")),
        "developer": _normalize_str_list(actions.get("developer")),
        "security": _normalize_str_list(actions.get("security")),
    }


def _normalize_signals(value: Any) -> dict[str, bool]:
    signals = value if isinstance(value, Mapping) else {}
    normalized: dict[str, bool] = {}
    for key in (
        "has_cve",
        "has_patch",
        "has_user_action",
        "is_active_exploitation",
        "vendor_official",
    ):
        normalized[key] = bool(signals.get(key, False))
    return normalized


def _normalize_severity(value: Any) -> dict[str, str]:
    severity = value if isinstance(value, Mapping) else {}
    level = str(severity.get("level", "unknown")).lower().strip()
    if level not in SEVERITY_SCORES:
        level = "unknown"
    return {
        "level": level,
        "reason": str(severity.get("reason", "")).strip(),
    }


def _normalize_digest(payload: Mapping[str, Any], fallback_title: str) -> dict[str, Any]:
    normalized = dict(payload)
    normalized["title"] = str(normalized.get("title") or fallback_title).strip()
    normalized["summary"] = str(normalized.get("summary", "")).strip()
    normalized["why_it_matters"] = str(normalized.get("why_it_matters", "")).strip()
    normalized["affected_targets"] = _normalize_str_list(normalized.get("affected_targets"))
    normalized["keywords"] = _normalize_str_list(normalized.get("keywords"))
    normalized["recommended_actions"] = _normalize_actions(normalized.get("recommended_actions"))
    normalized["signals"] = _normalize_signals(normalized.get("signals"))
    normalized["severity"] = _normalize_severity(normalized.get("severity"))
    return normalized


def _score_issue(digest: Mapping[str, Any], primary_audience: str) -> int:
    severity = digest.get("severity", {})
    signals = digest.get("signals", {})

    score = SEVERITY_SCORES.get(str(severity.get("level", "unknown")), 0)
    if signals.get("is_active_exploitation"):
        score += 40
    if signals.get("has_patch"):
        score += 15
    if signals.get("has_cve"):
        score += 10
    if signals.get("vendor_official"):
        score += 10
    if signals.get("has_user_action"):
        score += 8

    if primary_audience == "security":
        score += 8
    elif primary_audience == "developer":
        score += 5
    else:
        score += 3

    return score


def build_issue_digest(item: Any, client: JsonGenerationClient) -> IssueDigest:
    payload = _to_mapping(item)

    tagging = payload.get("tagging")
    if not isinstance(tagging, Mapping):
        tagging = asdict(classify_issue(payload))
        payload["tagging"] = tagging

    digest = client.generate_json(
        system_prompt=get_issue_digest_system_prompt(),
        user_prompt=build_issue_digest_user_prompt(payload),
    )
    digest = _normalize_digest(digest, fallback_title=str(payload.get("title", "")))
    priority_score = _score_issue(digest, primary_audience=str(tagging.get("primary_audience", "general")))

    return IssueDigest(
        source=str(payload.get("source", "")),
        source_title=str(payload.get("title", "")),
        source_url=str(payload.get("url", "")),
        published_at=str(payload.get("published_at", "")),
        primary_audience=str(tagging.get("primary_audience", "general")),
        audience_tags=[str(tag) for tag in tagging.get("audience_tags", [])],
        confidence=float(tagging.get("confidence", 0.0)),
        reason=str(tagging.get("reason", "")),
        digest=digest,
        priority_score=priority_score,
    )


def build_issue_digests(items: list[Any], client: JsonGenerationClient) -> list[IssueDigest]:
    return [build_issue_digest(item, client=client) for item in items]


def _dedupe_texts(values: list[str], limit: int) -> list[str]:
    results: list[str] = []
    seen: set[str] = set()

    for value in values:
        normalized = " ".join(value.split())
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        results.append(normalized)
        if len(results) >= limit:
            break

    return results


def _collect_checkpoints(issue_digests: list[IssueDigest], audience: str, limit: int = 5) -> list[str]:
    actions: list[str] = []
    for issue in issue_digests:
        audience_actions = issue.digest.get("recommended_actions", {}).get(audience, [])
        actions.extend(str(action) for action in audience_actions)
    return _dedupe_texts(actions, limit=limit)


def _build_headline(top_issues: list[IssueDigest]) -> str:
    if not top_issues:
        return "오늘 주목할 보안 이슈 없음"

    critical_titles = [
        issue.digest["title"] for issue in top_issues if issue.digest.get("severity", {}).get("level") == "critical"
    ]
    if critical_titles:
        return f"긴급 대응 필요: {critical_titles[0]}"

    if len(top_issues) >= 2:
        return f"오늘의 주요 보안 이슈: {top_issues[0].digest['title']} 외 {len(top_issues) - 1}건"

    return f"오늘의 주요 보안 이슈: {top_issues[0].digest['title']}"


def build_daily_brief(issue_digests: list[IssueDigest], top_n: int = 3) -> DailyBrief:
    ranked = sorted(issue_digests, key=lambda issue: issue.priority_score, reverse=True)
    top_issues = ranked[:top_n]

    top_issue_payloads = [
        {
            "title": issue.digest.get("title", issue.source_title),
            "summary": issue.digest.get("summary", ""),
            "severity": issue.digest.get("severity", {}),
            "primary_audience": issue.primary_audience,
            "audience_tags": issue.audience_tags,
            "priority_score": issue.priority_score,
            "source": issue.source,
            "url": issue.source_url,
        }
        for issue in top_issues
    ]

    return DailyBrief(
        generated_at=datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z"),
        headline=_build_headline(top_issues),
        top_issues=top_issue_payloads,
        developer_checkpoints=_collect_checkpoints(top_issues, "developer"),
        general_checkpoints=_collect_checkpoints(top_issues, "general"),
        security_checkpoints=_collect_checkpoints(top_issues, "security"),
        issue_count=len(issue_digests),
    )


def build_daily_brief_payload(items: list[Any], client: JsonGenerationClient, top_n: int = 3) -> dict[str, Any]:
    issue_digests = build_issue_digests(items, client=client)
    brief = build_daily_brief(issue_digests, top_n=top_n)
    return {
        "issues": [asdict(issue) for issue in issue_digests],
        "daily_brief": asdict(brief),
    }
