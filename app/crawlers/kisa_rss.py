"""
KISA RSS 예시 수집기.

HTML 화면을 파싱하지 않고, RSS XML 피드에서 게시글 메타데이터를 읽는다.
"""

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from email.utils import parsedate_to_datetime
from html import unescape
import logging
import time
from typing import Optional
from xml.etree import ElementTree

from bs4 import BeautifulSoup
import httpx

logger = logging.getLogger(__name__)

KISA_SECURITY_NOTICE_RSS_URL = "https://www.boho.or.kr/kr/rss.do?bbsId=B0000133"

HEADERS = {
    "User-Agent": "haruboan/0.1 (+https://www.boho.or.kr)",
    "Accept": "application/rss+xml, application/xml, text/xml;q=0.9, */*;q=0.8",
}


@dataclass
class KisaRssItem:
    title: str
    link: str
    published_at: Optional[datetime]
    content: str
    source: str = "kisa_rss"


def _child_text(element: ElementTree.Element, tag: str) -> str:
    child = element.find(tag)
    if child is None:
        return ""

    text = "".join(child.itertext()).strip()
    return unescape(text)


def _first_available_text(element: ElementTree.Element, tags: list[str]) -> str:
    for tag in tags:
        value = _child_text(element, tag)
        if value:
            return value
    return ""


def _parse_pub_date(value: str) -> Optional[datetime]:
    if not value:
        return None

    try:
        return parsedate_to_datetime(value)
    except (TypeError, ValueError):
        return None


def _extract_content_from_html(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    content_div = soup.select_one("div.content_html")
    if content_div is None:
        return ""

    lines = [
        " ".join(line.split())
        for line in content_div.get_text(separator="\n", strip=True).splitlines()
    ]
    return "\n".join(line for line in lines if line)


def _fetch_content_from_detail(
    client: httpx.Client,
    url: str,
) -> str:
    response = client.get(url, timeout=15, follow_redirects=True)
    response.raise_for_status()
    return _extract_content_from_html(response.text)


def fetch_rss_items(
    since: Optional[date] = None,
    limit: int = 20,
    rss_url: str = KISA_SECURITY_NOTICE_RSS_URL,
    fetch_full_content: bool = True,
    delay: float = 0.3,
) -> list[KisaRssItem]:
    if since is None:
        since = date.today() - timedelta(days=1)

    with httpx.Client(headers=HEADERS, follow_redirects=True) as client:
        response = client.get(rss_url, timeout=15)
        response.raise_for_status()

        root = ElementTree.fromstring(response.text)
        items: list[KisaRssItem] = []

        for item in root.findall("./channel/item"):
            published_at = _parse_pub_date(_child_text(item, "pubDate"))
            if published_at and published_at.date() < since:
                continue

            link = _child_text(item, "link")
            content = ""

            if fetch_full_content and link:
                try:
                    time.sleep(delay)
                    content = _fetch_content_from_detail(client, link)
                except httpx.HTTPError as exc:
                    logger.warning("[KISA RSS] 상세 본문 수집 실패: %s", exc)

            rss_item = KisaRssItem(
                title=_child_text(item, "title"),
                link=link,
                published_at=published_at,
                content=content,
            )
            items.append(rss_item)

            if len(items) >= limit:
                break

    logger.info("[KISA RSS] %s건 수집 완료", len(items))
    return items


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    items = fetch_rss_items(since=date.today() - timedelta(days=7), limit=5)
    for index, item in enumerate(items, start=1):
        print(f"[{index}] {item.title}")
        print(f"     날짜: {item.published_at}")
        print(f"     링크: {item.link}")
        print("     본문:")
        print(item.content or "(본문 없음)")
        print()
