from __future__ import annotations

import json
from typing import Any, Mapping


SYSTEM_PROMPTS: dict[str, str] = {
    "general": (
        "You write short Korean security reports for non-technical users. "
        "Explain risk in plain language, avoid jargon, and focus on practical actions. "
        "Return valid JSON only."
    ),
    "developer": (
        "You write Korean security reports for developers. "
        "Keep technical details that matter for patching, affected versions, and remediation. "
        "Return valid JSON only."
    ),
    "security": (
        "You write Korean security reports for security practitioners. "
        "Include threat context, analysis angle, possible detection clues, and response actions when available. "
        "Return valid JSON only."
    ),
}


JSON_RESPONSE_FORMAT = {
    "title": "보고서 제목",
    "summary": "2~5문장 요약",
    "impact": ["영향 대상 1", "영향 대상 2"],
    "actions": ["권장 조치 1", "권장 조치 2"],
    "severity": "critical|high|medium|low|unknown",
    "audience": "general|developer|security",
}


def _compact_json(data: Mapping[str, Any]) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, default=str)


def build_user_prompt(item: Mapping[str, Any]) -> str:
    tagging = item.get("tagging", {})
    source_payload = {
        "source": item.get("source"),
        "title": item.get("title"),
        "url": item.get("url"),
        "published_at": item.get("published_at"),
        "content": item.get("content"),
        "tagging": {
            "primary_audience": tagging.get("primary_audience"),
            "audience_tags": tagging.get("audience_tags", []),
            "confidence": tagging.get("confidence"),
            "reason": tagging.get("reason"),
        },
    }

    return (
        "다음 보안 이슈 데이터와 태깅 결과를 기반으로 보고서를 작성하라.\n"
        "반드시 JSON만 반환하고, 설명 문장이나 코드블록은 추가하지 마라.\n"
        "가능하면 입력에 있는 사실만 사용하고, 모르면 추측하지 말고 unknown 또는 빈 배열로 처리하라.\n\n"
        "[입력 데이터]\n"
        f"{_compact_json(source_payload)}\n\n"
        "[출력 JSON 형식]\n"
        f"{_compact_json(JSON_RESPONSE_FORMAT)}"
    )


def get_system_prompt(audience: str) -> str:
    return SYSTEM_PROMPTS.get(audience, SYSTEM_PROMPTS["general"])
