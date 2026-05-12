from __future__ import annotations

from dataclasses import asdict, dataclass, is_dataclass
from typing import Any, Iterable, Mapping


PRIMARY_AUDIENCES = ("general", "developer", "security")

KEYWORD_RULES: dict[str, tuple[str, ...]] = {
    "general": (
        "사용자",
        "개인정보",
        "계정",
        "비밀번호",
        "로그인",
        "스미싱",
        "피싱",
        "사칭",
        "앱 업데이트",
        "브라우저 업데이트",
        "윈도우 업데이트",
        "안드로이드",
        "아이폰",
        "크롬",
        "safari",
        "chrome",
        "ios",
        "android",
        "windows",
        "macos",
    ),
    "developer": (
        "cve-",
        "취약점",
        "원격 코드 실행",
        "rce",
        "xss",
        "sql injection",
        "deserialization",
        "dependency",
        "library",
        "오픈소스",
        "framework",
        "패치",
        "업그레이드",
        "업데이트 권고",
        "버전",
        "api",
        "server",
        "backend",
        "frontend",
        "github",
        "apache",
        "nginx",
        "spring",
        "django",
        "node.js",
        "python",
        "java",
    ),
    "security": (
        "ioc",
        "탐지",
        "침해사고",
        "악성코드",
        "랜섬웨어",
        "위협",
        "공격자",
        "공격",
        "취약점 분석",
        "포렌식",
        "시그니처",
        "침해지표",
        "yara",
        "snort",
        "sigma",
        "tactics",
        "ttp",
        "mitre",
        "c2",
        "캠페인",
    ),
}

SUPPLEMENTARY_TAG_RULES: dict[str, tuple[str, ...]] = {
    "product_user": (
        "사용자",
        "앱",
        "브라우저",
        "크롬",
        "safari",
        "ios",
        "android",
        "windows",
        "macos",
    ),
    "web_backend": (
        "api",
        "server",
        "backend",
        "apache",
        "nginx",
        "spring",
        "django",
        "flask",
        "fastapi",
        "node.js",
    ),
    "mobile_app": (
        "안드로이드",
        "아이폰",
        "ios",
        "android",
        "앱 업데이트",
        "mobile",
    ),
    "infra_ops": (
        "서버",
        "운영",
        "인프라",
        "클라우드",
        "docker",
        "kubernetes",
        "aws",
        "azure",
        "gcp",
        "linux",
    ),
    "security_ops": (
        "ioc",
        "탐지",
        "침해사고",
        "악성코드",
        "포렌식",
        "시그니처",
        "yara",
        "snort",
        "sigma",
        "mitre",
    ),
    "enterprise_admin": (
        "관리자",
        "admin",
        "정책",
        "권고",
        "보안 업데이트",
        "메일 서버",
        "방화벽",
        "active directory",
        "microsoft",
        "office 365",
    ),
}


@dataclass(slots=True)
class AudienceTagResult:
    primary_audience: str
    audience_tags: list[str]
    confidence: float
    reason: str
    scores: dict[str, int]


def _issue_to_mapping(issue: Any) -> dict[str, Any]:
    if is_dataclass(issue):
        return asdict(issue)
    if isinstance(issue, Mapping):
        return dict(issue)

    extracted: dict[str, Any] = {}
    for field in ("source", "title", "content", "url", "published_at"):
        if hasattr(issue, field):
            extracted[field] = getattr(issue, field)
    return extracted


def _combined_text(item: Mapping[str, Any]) -> str:
    return " ".join(
        str(item.get(key, "") or "")
        for key in ("title", "content", "source", "url")
    ).lower()


def _score_rules(text: str, rules: Mapping[str, Iterable[str]]) -> dict[str, int]:
    scores: dict[str, int] = {}
    for name, keywords in rules.items():
        score = sum(1 for keyword in keywords if keyword.lower() in text)
        if score:
            scores[name] = score
    return scores


def _boost_scores(item: Mapping[str, Any], scores: dict[str, int]) -> dict[str, int]:
    boosted = dict(scores)
    title = str(item.get("title", "") or "").lower()
    content = str(item.get("content", "") or "").lower()
    source = str(item.get("source", "") or "").lower()

    if "cve-" in title:
        boosted["developer"] = boosted.get("developer", 0) + 2
        boosted["security"] = boosted.get("security", 0) + 1

    if any(keyword in content for keyword in ("긴급", "주의", "권고")):
        boosted["general"] = boosted.get("general", 0) + 1

    if any(keyword in content for keyword in ("ioc", "탐지", "분석", "침해사고")):
        boosted["security"] = boosted.get("security", 0) + 2

    if source in {"kisa", "kr-cert", "krcert"}:
        boosted["general"] = boosted.get("general", 0) + 1

    return boosted


def _select_primary(scores: Mapping[str, int]) -> str:
    if not scores:
        return "general"

    ranked = sorted(
        ((audience, scores.get(audience, 0)) for audience in PRIMARY_AUDIENCES),
        key=lambda item: (item[1], PRIMARY_AUDIENCES.index(item[0]) * -1),
        reverse=True,
    )
    return ranked[0][0]


def _build_reason(primary_audience: str, matched_tags: list[str], scores: Mapping[str, int]) -> str:
    detail = ", ".join(f"{audience}={scores.get(audience, 0)}" for audience in PRIMARY_AUDIENCES)
    if matched_tags:
        return f"{primary_audience} 우선 대상. 보조 태그: {', '.join(matched_tags)}. 점수: {detail}."
    return f"{primary_audience} 우선 대상. 명확한 보조 태그 없음. 점수: {detail}."


def _calculate_confidence(scores: Mapping[str, int], primary_audience: str) -> float:
    primary_score = scores.get(primary_audience, 0)
    total_score = sum(scores.values())
    if total_score <= 0:
        return 0.35
    confidence = primary_score / total_score
    return round(min(max(confidence, 0.35), 0.98), 2)


def classify_issue(issue: Any) -> AudienceTagResult:
    item = _issue_to_mapping(issue)
    text = _combined_text(item)

    audience_scores = _score_rules(text, KEYWORD_RULES)
    audience_scores = _boost_scores(item, audience_scores)
    supplementary_scores = _score_rules(text, SUPPLEMENTARY_TAG_RULES)

    primary_audience = _select_primary(audience_scores)
    audience_tags = [primary_audience]

    matched_supplementary_tags = [
        tag for tag, score in sorted(supplementary_scores.items(), key=lambda item: item[1], reverse=True)
        if score > 0
    ]
    audience_tags.extend(matched_supplementary_tags[:3])

    return AudienceTagResult(
        primary_audience=primary_audience,
        audience_tags=audience_tags,
        confidence=_calculate_confidence(audience_scores, primary_audience),
        reason=_build_reason(primary_audience, matched_supplementary_tags[:3], audience_scores),
        scores={audience: audience_scores.get(audience, 0) for audience in PRIMARY_AUDIENCES},
    )


def classify_issues(issues: Iterable[Any]) -> list[AudienceTagResult]:
    return [classify_issue(issue) for issue in issues]


def classify_lambda_payload(payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    items = payload.get("items", [])
    results: list[dict[str, Any]] = []

    for item in items:
        classification = classify_issue(item)
        enriched = dict(_issue_to_mapping(item))
        enriched["tagging"] = asdict(classification)
        results.append(enriched)

    return results
