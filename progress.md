# HaruBoan — 개발 진행 현황

## 세션 로그

### 2026-04-27 — FastAPI 단순화 + DB 설계

**변경 사항**
- 아키텍처: AWS Lambda → 단일 FastAPI 서버 + APScheduler cron
- 신규: `app/scheduler.py` — cron 잡 3개 (crawl/process/send)
- 신규: `app/config.py` — pydantic-settings 환경변수
- 신규: `app/db.py` — async engine/session
- 신규: `app/models.py` — SQLAlchemy ORM 4개 테이블
- 신규: `alembic/` — 마이그레이션 초기화
- 신규: `.env.example`
- 수정: `app/main.py` — lifespan으로 스케줄러 연결
- 수정: `pyproject.toml` — aiomysql, alembic, sqlalchemy, apscheduler 추가

**검증**
- `from app.models import Base, ...` → OK

---

## 완료된 구성 요소

| # | 작업 | 산출물 |
|---|---|---|
| 1 | 서비스 기획 | `PROJECT_PLAN.md` |
| 2 | KISA RSS 크롤러 | `app/crawlers/kisa_rss.py` |
| 3 | LLM 파이프라인 | `llm/pipeline.py` |
| 4 | 키워드 분류기 | `tag/classifier.py` |
| 5 | FastAPI + cron | `app/main.py`, `app/scheduler.py` |
| 6 | DB 모델 | `app/models.py` (4테이블) |
| 7 | Alembic 설정 | `alembic/env.py` |
| 8 | 환경변수 설정 | `app/config.py`, `.env.example` |

---

## 남은 작업

### 다음 단계 (Phase 3 — cron 잡 실구현)
- [ ] MySQL 서버 띄우기 + `.env` 작성
- [ ] `alembic revision --autogenerate -m "init"` + `alembic upgrade head`
- [ ] `run_crawl()` — raw_issues upsert
- [ ] `run_process()` — LLM 처리 → issue_digests, daily_briefs 저장
- [ ] `run_send()` — 이메일 발송
