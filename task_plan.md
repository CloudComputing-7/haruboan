# HaruBoan — 현재 기획 및 개발 현황 정리

## 목표
매일 아침 보안 이슈를 자동 수집·분석하여 구독자 직군(일반인/개발자/보안직군)에 맞는 보고서를 이메일로 발송하는 자동화 보안 뉴스레터 서비스.

---

## 아키텍처 (2026-04-27 기준)

| 항목 | 현재 방향 |
|---|---|
| 실행 환경 | 단일 FastAPI 서버 (uvicorn) |
| 스케줄러 | APScheduler cron (in-process) |
| DB | MySQL + SQLAlchemy (asyncio) + Alembic |
| 이메일 발송 | SendGrid 또는 SES (미구현) |
| 비밀 관리 | .env |

---

## Phase 1 — 완료

- [x] KISA HTML/RSS 크롤러 (`app/crawlers/`)
- [x] LLM 파이프라인: IssueDigest + DailyBrief (`llm/pipeline.py`)
- [x] 키워드 분류기 (`tag/classifier.py`)
- [x] FastAPI 서버 + APScheduler cron (`app/main.py`, `app/scheduler.py`)
- [x] 프론트엔드 초안 (`fe/`)

---

## Phase 2 — DB 레이어 (진행 중)

### 설계 결정: MySQL + SQLAlchemy async + Alembic
- DB: MySQL (간단, 관리 용이)
- ORM: SQLAlchemy 2.x (asyncio 모드)
- 드라이버: aiomysql
- 마이그레이션: Alembic

### 테이블 설계 (간단 원칙)
- `subscribers` — 구독자 (email, audience, unsubscribe_token)
- `raw_issues` — 크롤링 결과 (url UNIQUE)
- `issue_digests` — LLM 처리 결과 (JSON 컬럼)
- `daily_briefs` — 일별 브리프 (JSON 컬럼)

### 작업 항목
- [ ] `pyproject.toml` — SQLAlchemy, aiomysql, alembic 추가
- [ ] `app/config.py` — 환경변수 로딩 (pydantic-settings)
- [ ] `app/models.py` — SQLAlchemy ORM 모델 4개 테이블
- [ ] `alembic/` — 마이그레이션 초기 설정
- [ ] `app/db.py` — async engine/session 팩토리
- [ ] `.env.example` — 환경변수 예시

---

## Phase 3 — cron 잡 실구현

- [ ] `run_crawl()` — 크롤 후 `raw_issues` upsert
- [ ] `run_process()` — `raw_issues` 읽어 LLM 처리 → `issue_digests`, `daily_briefs` 저장
- [ ] `run_send()` — `daily_briefs` 읽어 `subscribers` 에게 이메일 발송

---

## Phase 4 — 이메일 발송

- [ ] `app/mailer/sender.py`
- [ ] `app/mailer/templates/` — Jinja2 HTML 3종
- [ ] 구독 해지 토큰 (`itsdangerous`)

---

## Phase 5 — API + 인프라

- [ ] `POST /subscribe`, `DELETE /unsubscribe/{token}`
- [ ] `docker-compose.yml` (로컬 MySQL 포함)
- [ ] `.env.example`
- [ ] E2E 통합 테스트

---

## 알려진 이슈

| 이슈 | 우선순위 |
|---|---|
| `llm/client.py` 모델 `claude-sonnet-4-5` → `claude-sonnet-4-6` 수정 필요 | 높음 |
| 프롬프트 캐싱 (`cache_control: ephemeral`) 미적용 | 중간 |
| `lambda_handler.py`, `package/` 레거시 파일 (무시) | 낮음 |
