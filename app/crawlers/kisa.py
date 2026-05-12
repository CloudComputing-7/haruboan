"""
KISA 보호나라 보안공지 크롤러
대상: https://www.boho.or.kr/kr/bbs/list.do?menuNo=205020&bbsId=B0000133
"""

import httpx
from bs4 import BeautifulSoup
from dataclasses import dataclass, field
from datetime import datetime, date, timedelta
from typing import Optional
import time
import logging

logger = logging.getLogger(__name__)

BASE_URL = "https://www.boho.or.kr"
LIST_URL = f"{BASE_URL}/kr/bbs/list.do"
VIEW_URL = f"{BASE_URL}/kr/bbs/view.do"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "ko-KR,ko;q=0.9",
    "Referer": BASE_URL,
}

LIST_PARAMS = {
    "menuNo": "205020",
    "bbsId": "B0000133",
}


@dataclass
class KisaIssue:
    ntt_id: str
    title: str
    url: str
    published_at: Optional[date]
    content: str = ""
    has_attachment: bool = False
    source: str = "kisa"
    raw_html: str = field(default="", repr=False)


def fetch_list_page(client: httpx.Client, page: int = 1) -> list[dict]:
    """목록 페이지에서 게시글 메타 정보 수집."""
    params = {**LIST_PARAMS, "pageIndex": str(page)}
    resp = client.get(LIST_URL, params=params, timeout=15)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    rows = soup.select("tbody tr")

    items = []
    for row in rows:
        num_td = row.select_one("td.num")
        title_td = row.select_one("td.sbj a")
        date_td = row.select_one("td.date")
        attach_td = row.select_one("td.attach img")

        if not title_td or not date_td:
            continue

        href = title_td.get("href", "")
        # nttId 파싱
        ntt_id = None
        for part in href.split("&"):
            if part.startswith("nttId="):
                ntt_id = part.split("=")[1]
                break

        if not ntt_id:
            continue

        date_str = date_td.get_text(strip=True)
        try:
            published_at = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            published_at = None

        # 고정 공지 여부 (num이 숫자가 아닌 경우)
        is_notice = num_td is not None and not num_td.get_text(strip=True).isdigit()

        items.append({
            "ntt_id": ntt_id,
            "title": title_td.get_text(strip=True),
            "url": BASE_URL + href.split("?")[0] + "?" + href.split("?")[1] if "?" in href else BASE_URL + href,
            "published_at": published_at,
            "has_attachment": attach_td is not None,
            "is_notice": is_notice,
        })

    return items


def fetch_detail(client: httpx.Client, ntt_id: str) -> tuple[str, str]:
    """상세 페이지에서 본문 텍스트와 raw HTML 반환."""
    params = {
        **LIST_PARAMS,
        "nttId": ntt_id,
    }
    url = VIEW_URL
    resp = client.get(url, params=params, timeout=15)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")
    content_div = soup.select_one("div.content_html")

    if not content_div:
        return "", ""

    raw_html = str(content_div)
    # 태그 제거 후 순수 텍스트 추출
    text = content_div.get_text(separator="\n", strip=True)
    return text, raw_html


def crawl(
    since: Optional[date] = None,
    max_pages: int = 3,
    fetch_content: bool = True,
    delay: float = 0.5,
) -> list[KisaIssue]:
    """
    KISA 보안공지 크롤링 메인 함수.

    Args:
        since: 이 날짜 이후 게시글만 수집 (None이면 오늘 기준 1일 전)
        max_pages: 최대 탐색 페이지 수
        fetch_content: 상세 페이지 본문 수집 여부
        delay: 요청 간 딜레이(초)

    Returns:
        KisaIssue 리스트
    """
    if since is None:
        since = date.today() - timedelta(days=1)

    results: list[KisaIssue] = []
    stop = False

    with httpx.Client(headers=HEADERS, follow_redirects=True) as client:
        for page in range(1, max_pages + 1):
            if stop:
                break

            logger.info(f"[KISA] 목록 페이지 {page} 수집 중...")
            items = fetch_list_page(client, page)

            if not items:
                logger.info(f"[KISA] 페이지 {page}: 게시글 없음, 종료")
                break

            for item in items:
                pub = item["published_at"]
                is_notice = item.get("is_notice", False)

                # 일반 게시글이 기준일보다 오래됐으면 이후 페이지도 불필요하므로 종료
                # 고정 공지(is_notice=True)는 날짜 무관하게 항상 수집
                if not is_notice and pub and pub < since:
                    logger.info(f"[KISA] 기준일({since}) 이전 게시글 도달, 수집 종료")
                    stop = True
                    break

                issue = KisaIssue(
                    ntt_id=item["ntt_id"],
                    title=item["title"],
                    url=item["url"],
                    published_at=pub,
                    has_attachment=item["has_attachment"],
                )

                if fetch_content:
                    time.sleep(delay)
                    try:
                        text, raw_html = fetch_detail(client, item["ntt_id"])
                        issue.content = text
                        issue.raw_html = raw_html
                        logger.info(f"[KISA] 상세 수집 완료: {item['title'][:40]}...")
                    except Exception as e:
                        logger.warning(f"[KISA] 상세 수집 실패 nttId={item['ntt_id']}: {e}")

                results.append(issue)
                time.sleep(delay)

    logger.info(f"[KISA] 총 {len(results)}건 수집 완료")
    return results


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )

    # 테스트: 최근 7일치, 최대 2페이지
    issues = crawl(
        since=date.today() - timedelta(days=7),
        max_pages=2,
        fetch_content=True,
    )

    print(f"\n{'='*60}")
    print(f"수집 결과: {len(issues)}건")
    print(f"{'='*60}\n")

    for i, issue in enumerate(issues, 1):
        print(f"[{i}] {issue.title}")
        print(f"     날짜: {issue.published_at}  |  nttId: {issue.ntt_id}  |  첨부: {issue.has_attachment}")
        print(f"     URL: {issue.url}")
        if issue.content:
            # 본문 첫 200자만 미리보기
            preview = issue.content[:200].replace("\n", " ")
            print(f"     본문: {preview}...")
        print()
