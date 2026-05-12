from __future__ import annotations

import json
from typing import Any, Mapping


ISSUE_DIGEST_RESPONSE_FORMAT = {
    "title": "이슈 제목",
    "summary": "핵심 요약 2~4문장",
    "why_it_matters": "왜 중요한지 1~3문장",
    "affected_targets": ["영향 대상 1", "영향 대상 2"],
    "keywords": ["키워드1", "키워드2"],
    "recommended_actions": {
        "general": ["일반 사용자 조치 1"],
        "developer": ["개발자 조치 1"],
        "security": ["보안 담당자 조치 1"],
    },
    "signals": {
        "has_cve": True,
        "has_patch": False,
        "has_user_action": True,
        "is_active_exploitation": False,
        "vendor_official": False,
    },
    "severity": {
        "level": "critical|high|medium|low|unknown",
        "reason": "심각도 판단 근거",
    },
}


def _compact_json(data: Mapping[str, Any]) -> str:
    return json.dumps(data, ensure_ascii=False, indent=2, default=str)


def get_issue_digest_system_prompt() -> str:
    return (
        "당신은 한국어 보안 이슈 구조화 요약기다. "
        "입력 본문을 읽고 실제 사실만 사용해 압축된 JSON을 만든다. "
        "반드시 유효한 JSON만 반환하고, 코드블록이나 설명문은 출력하지 않는다. "
        "본문에 없는 내용은 지어내지 말고 비어 있는 배열 또는 unknown을 사용한다."
    )


def build_issue_digest_user_prompt(item: Mapping[str, Any]) -> str:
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
        "다음 보안 이슈를 구조화된 JSON으로 요약하라.\n"
        "목표는 최종 일간 보고서 조립에 쓸 작은 digest를 만드는 것이다.\n"
        "권고 조치는 audience별로 분리하라.\n"
        "signals는 본문에 근거해 참/거짓을 판단하라.\n\n"
        "[입력 데이터]\n"
        f"{_compact_json(source_payload)}\n\n"
        "[출력 JSON 형식]\n"
        f"{_compact_json(ISSUE_DIGEST_RESPONSE_FORMAT)}"
    )
