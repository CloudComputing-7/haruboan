from datetime import date

from app.crawlers import kisa_rss
from app.crawlers.kisa_rss import KisaRssItem
from llm.pipeline import (
    build_daily_brief,
    build_daily_brief_payload,
    build_issue_digest,
    validate_daily_brief_payload,
    validate_issue_digest_payload,
)


class DummyClient:
    def generate_json(self, system_prompt: str, user_prompt: str) -> dict:
        return {
            "title": "브라우저 보안 업데이트",
            "summary": "핵심 요약",
            "why_it_matters": "중요 이유",
            "affected_targets": ["브라우저 사용자"],
            "keywords": ["업데이트", "보안 공지"],
            "recommended_actions": {
                "general": ["업데이트 적용"],
                "developer": ["배포 버전 점검"],
                "security": ["관련 알림 모니터링"],
            },
            "signals": {
                "has_cve": False,
                "has_patch": True,
                "has_user_action": True,
                "is_active_exploitation": False,
                "vendor_official": True,
            },
            "severity": {
                "level": "high",
                "reason": "공식 권고",
            },
        }


class DummyIssueDigest:
    def __init__(self, title: str, score: int, severity: str, actions: dict[str, list[str]], audience: str) -> None:
        self.source = "kisa_rss"
        self.source_title = title
        self.source_url = "https://example.com"
        self.published_at = "2026-04-19"
        self.primary_audience = audience
        self.audience_tags = [audience]
        self.confidence = 0.9
        self.reason = ""
        self.priority_score = score
        self.digest = {
            "title": title,
            "summary": f"{title} 요약",
            "severity": {"level": severity, "reason": ""},
            "recommended_actions": actions,
        }


def test_build_daily_brief_sorts_and_collects_checkpoints() -> None:
    issues = [
        DummyIssueDigest(
            title="중요 이슈",
            score=120,
            severity="critical",
            actions={
                "general": ["공식 업데이트를 즉시 적용"],
                "developer": ["취약 버전을 최신 버전으로 교체"],
                "security": ["관련 IOC를 탐지 룰에 반영"],
            },
            audience="security",
        ),
        DummyIssueDigest(
            title="보조 이슈",
            score=80,
            severity="high",
            actions={
                "general": ["의심 링크 클릭 금지"],
                "developer": ["로그에서 비정상 요청 확인"],
                "security": ["침해 흔적 여부 점검"],
            },
            audience="developer",
        ),
    ]

    brief = build_daily_brief(issues, top_n=2)

    assert brief.headline == "긴급 대응 필요: 중요 이슈"
    assert [item["title"] for item in brief.top_issues] == ["중요 이슈", "보조 이슈"]
    assert brief.general_checkpoints == ["공식 업데이트를 즉시 적용", "의심 링크 클릭 금지"]
    assert brief.developer_checkpoints == ["취약 버전을 최신 버전으로 교체", "로그에서 비정상 요청 확인"]
    assert brief.security_checkpoints == ["관련 IOC를 탐지 룰에 반영", "침해 흔적 여부 점검"]


def test_validate_issue_digest_payload_normalizes_required_fields() -> None:
    payload = validate_issue_digest_payload(
        {
            "title": "테스트 이슈",
            "summary": "요약",
            "affected_targets": "Windows 사용자",
            "keywords": ["windows", "update"],
            "recommended_actions": {"general": "업데이트 적용"},
            "signals": {"has_patch": 1, "vendor_official": ""},
            "severity": {"level": "HIGH", "reason": "공식 공지"},
        }
    )

    assert payload["affected_targets"] == ["Windows 사용자"]
    assert payload["recommended_actions"]["general"] == ["업데이트 적용"]
    assert payload["recommended_actions"]["developer"] == []
    assert payload["signals"]["has_patch"] is True
    assert payload["signals"]["vendor_official"] is False
    assert payload["severity"]["level"] == "high"


def test_build_issue_digest_returns_normalized_json() -> None:
    item = KisaRssItem(
        title="브라우저 보안 업데이트 권고",
        link="https://example.com",
        published_at=None,
        content="사용자는 최신 보안 업데이트를 적용해야 합니다.",
    )

    issue = build_issue_digest(item, client=DummyClient())

    assert issue.primary_audience == "general"
    assert issue.digest["title"] == "브라우저 보안 업데이트"
    assert issue.digest["severity"]["level"] == "high"
    assert issue.digest["recommended_actions"]["general"] == ["업데이트 적용"]
    assert issue.priority_score > 0


def test_build_daily_brief_payload_shape() -> None:
    items = [
        KisaRssItem(
            title="브라우저 보안 업데이트 권고",
            link="https://example.com",
            published_at=None,
            content="사용자는 최신 보안 업데이트를 적용해야 합니다.",
        )
    ]

    payload = build_daily_brief_payload(items, client=DummyClient(), top_n=3)
    issue_payload = payload["issues"][0]
    brief_payload = validate_daily_brief_payload(payload["daily_brief"])

    assert "issues" in payload
    assert "daily_brief" in payload
    assert issue_payload["digest"]["severity"]["level"] == "high"
    assert brief_payload["general_checkpoints"] == ["업데이트 적용"]
    assert brief_payload["top_issues"][0]["title"] == "브라우저 보안 업데이트"


def test_fetch_rss_items_to_digest_pipeline(monkeypatch) -> None:
    rss_xml = """<?xml version="1.0" encoding="UTF-8"?>
    <rss version="2.0">
      <channel>
        <item>
          <title>브라우저 보안 업데이트 권고</title>
          <link>https://example.com/security-update</link>
          <pubDate>Sat, 19 Apr 2026 01:00:00 +0900</pubDate>
        </item>
      </channel>
    </rss>
    """
    detail_html = """
    <html>
      <body>
        <div class="content_html">
          브라우저 제작사는 보안 취약점을 수정한 업데이트를 배포했습니다.
          사용자는 최신 버전으로 즉시 업데이트해야 합니다.
        </div>
      </body>
    </html>
    """

    class FakeResponse:
        def __init__(self, text: str) -> None:
            self.text = text

        def raise_for_status(self) -> None:
            return None

    def fake_get(self, url: str, timeout: int = 15, follow_redirects: bool = True):
        if "rss.do" in url:
            return FakeResponse(rss_xml)
        if "security-update" in url:
            return FakeResponse(detail_html)
        raise AssertionError(f"unexpected url: {url}")

    monkeypatch.setattr(kisa_rss.httpx.Client, "get", fake_get)
    monkeypatch.setattr(kisa_rss.time, "sleep", lambda _: None)

    items = kisa_rss.fetch_rss_items(
        since=date(2026, 4, 18),
        limit=5,
        fetch_full_content=True,
        delay=0,
    )
    payload = build_daily_brief_payload(items, client=DummyClient(), top_n=3)

    assert len(items) == 1
    assert items[0].title == "브라우저 보안 업데이트 권고"
    assert "최신 버전으로 즉시 업데이트" in items[0].content
    assert payload["issues"][0]["source"] == "kisa_rss"
    assert payload["issues"][0]["primary_audience"] in {"general", "developer", "security"}
    assert payload["issues"][0]["digest"]["summary"] == "핵심 요약"
    assert payload["daily_brief"]["top_issues"][0]["title"] == "브라우저 보안 업데이트"
    assert payload["daily_brief"]["general_checkpoints"] == ["업데이트 적용"]
