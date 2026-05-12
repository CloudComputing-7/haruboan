import os

import pytest

from app.crawlers.kisa_rss import KisaRssItem
from llm import OpenAICompatClient, OpenAICompatSettings
from llm.pipeline import build_issue_digest, validate_issue_digest_payload


REQUIRED_ENV_VARS = ("OPENAI_COMPAT_BASE_URL", "OPENAI_COMPAT_MODEL")


pytestmark = pytest.mark.skipif(
    any(not os.getenv(name, "").strip() for name in REQUIRED_ENV_VARS),
    reason="Local LLM integration env vars are not configured.",
)


def test_local_llm_returns_valid_issue_digest_json() -> None:
    client = OpenAICompatClient(OpenAICompatSettings.from_env())
    item = KisaRssItem(
        title="보안 업데이트 권고",
        link="https://example.com/security-update",
        published_at=None,
        content=(
            "브라우저 제작사는 보안 취약점을 수정한 업데이트를 배포했습니다. "
            "사용자는 최신 버전으로 즉시 업데이트해야 하며, 기업 관리자는 배포 현황을 점검해야 합니다."
        ),
    )

    digest = build_issue_digest(item, client=client)
    normalized = validate_issue_digest_payload(digest.digest)

    assert normalized["title"]
    assert normalized["summary"]
    assert normalized["severity"]["level"] in {"critical", "high", "medium", "low", "unknown"}
    assert isinstance(normalized["recommended_actions"]["general"], list)
    assert isinstance(normalized["recommended_actions"]["developer"], list)
    assert isinstance(normalized["signals"]["has_user_action"], bool)
