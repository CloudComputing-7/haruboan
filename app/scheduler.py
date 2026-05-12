import logging
from datetime import date, timedelta

from apscheduler.schedulers.background import BackgroundScheduler

from app.crawlers.kisa_rss import fetch_rss_items

logger = logging.getLogger(__name__)

_scheduler = BackgroundScheduler(timezone="Asia/Seoul")


def run_crawl() -> None:
    logger.info("[cron] 크롤링 시작")
    items = fetch_rss_items(since=date.today() - timedelta(days=1))
    logger.info("[cron] 크롤링 완료: %d건", len(items))


def run_process() -> None:
    logger.info("[cron] LLM 처리 시작 (미구현)")


def run_send() -> None:
    logger.info("[cron] 이메일 발송 시작 (미구현)")


def start() -> None:
    _scheduler.add_job(run_crawl, "cron", hour=6, minute=0, id="crawl")
    _scheduler.add_job(run_process, "cron", hour=7, minute=0, id="process")
    _scheduler.add_job(run_send, "cron", hour=8, minute=0, id="send")
    _scheduler.start()
    logger.info("[scheduler] 시작 완료")


def stop() -> None:
    _scheduler.shutdown(wait=False)
    logger.info("[scheduler] 종료")
