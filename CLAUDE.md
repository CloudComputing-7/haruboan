# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 프로젝트 개요

**하루보안(HaruBoan)** — 보안 이슈를 자동 크롤링·LLM 분석 후, 구독자 직군(일반인/개발자/보안직군)에 맞는 보고서를 매일 이메일로 발송하는 Python 기반 뉴스레터 서비스.

전체 기획 및 DB 스키마 상세는 `PROJECT_PLAN.md` 참조.

---

## 개발 환경 설정

```bash
# 의존성 설치
pip install -e ".[dev]"

# 환경변수 설정
cp .env.example .env
# .env에 ANTHROPIC_API_KEY, SENDGRID_API_KEY, DATABASE_URL, REDDIT_CLIENT_ID/SECRET 입력

# DB 마이그레이션
alembic upgrade head

# 전체 스택 실행 (PostgreSQL 포함)
docker-compose up -d

# API 서버만 실행
uvicorn app.main:app --reload
```

## 주요 명령어

```bash
# 테스트 전체 실행
pytest

# 단일 테스트 파일 실행
pytest tests/test_crawlers.py

# 단일 테스트 함수 실행
pytest tests/test_report_builder.py::test_general_audience_report

# 크롤러 단독 실행 (디버깅)
python -m app.crawlers.kisa
python -m app.crawlers.reddit

# 스케줄러 수동 트리거
python -m app.scheduler --job crawl
python -m app.scheduler --job process
python -m app.scheduler --job send

# DB 마이그레이션 새 버전 생성
alembic revision --autogenerate -m "설명"

# 린트
ruff check .
ruff format .
```

---

## 아키텍처

### 데이터 흐름

```
Crawlers → raw_issues (DB) → LLM Processor → reports (DB) → Mailer → 구독자 이메일
```

스케줄: 06:00 크롤링 → 07:00 LLM 처리 → 08:00 메일 발송 (APScheduler)

### 핵심 모듈

**`app/crawlers/`** — 소스별 크롤러. `base.py`의 `BaseCrawler` 추상 클래스를 상속해 구현. 각 크롤러는 `fetch() → list[RawIssue]`를 반환해야 한다. 신규 소스 추가 시 이 패턴을 따를 것.

**`app/processor/`** — LLM 파이프라인.
- `claude_client.py`: Anthropic SDK 래퍼. 프롬프트 캐싱 적용 필수 (시스템 프롬프트는 `cache_control` 블록으로).
- `report_builder.py`: `audience` 파라미터(`general`/`developer`/`security`)에 따라 다른 프롬프트를 적용해 보고서 3종 생성.
- `prompts.py`: 프롬프트 템플릿 모음. 직군별 지침 수정 시 여기만 변경.

**`app/mailer/`** — 이메일 발송.
- `sender.py`: SendGrid API 호출. 발송 실패 시 로그 기록 후 재시도 없이 넘어감(다음 날 재발송).
- `templates/`: Jinja2 HTML 템플릿. 직군별 템플릿 파일 분리(`general.html`, `developer.html`, `security.html`).

**`app/models/`** — SQLAlchemy ORM 모델. `users`, `raw_issues`, `reports` 테이블. 스키마 변경은 반드시 Alembic 마이그레이션으로 관리.

**`app/api/`** — FastAPI 라우터. 구독 등록(`POST /subscribe`), 해지(`DELETE /unsubscribe/{token}`), 헬스체크만 노출. 관리 기능은 CLI/스케줄러로 처리.

**`app/scheduler.py`** — APScheduler cron 작업 정의. 크롤링/처리/발송 세 작업이 순서대로 실행.

---

## 중요 규칙

### LLM 사용
- Claude API 모델: `claude-sonnet-4-6`
- 반드시 **프롬프트 캐싱** 적용: 시스템 프롬프트(직군별 지침)는 `cache_control: {"type": "ephemeral"}`로 마킹해 반복 비용 절감
- 보고서 생성은 원문 1건당 API 호출 3회(직군 3종). 배치 처리로 rate limit 주의

### 크롤러
- 중복 수집 방지: `raw_issues.url` UNIQUE 제약으로 처리. INSERT 시 `ON CONFLICT DO NOTHING` 사용
- 각 크롤러는 `published_at`이 어제 이후인 항목만 가져옴(전량 수집 금지)
- KISA는 HTML 파싱(BeautifulSoup4), Reddit은 PRAW 라이브러리, NVD는 RSS 피드 사용

### 이메일
- 구독 해지 링크는 서명된 토큰(`itsdangerous`) 사용. 이메일 본문에 반드시 포함
- SendGrid 발신자 도메인 인증 필요 (`.env`의 `SENDGRID_FROM_EMAIL`)

### DB
- UUID primary key, `gen_random_uuid()` 기본값
- `audience` 컬럼 값: `'general'` | `'developer'` | `'security'` (다른 값 사용 금지)
- 직접 SQL 사용 금지, SQLAlchemy ORM으로만 접근

---

## 환경변수 목록 (`.env.example` 기준)

```
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/haruboan
ANTHROPIC_API_KEY=
SENDGRID_API_KEY=
SENDGRID_FROM_EMAIL=
REDDIT_CLIENT_ID=
REDDIT_CLIENT_SECRET=
REDDIT_USER_AGENT=haruboan/1.0
SECRET_KEY=                    # itsdangerous 토큰 서명용
```
