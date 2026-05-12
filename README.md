# 하루보안 (HaruBoan)

매일 아침 보안 이슈를 자동 수집·분석하여 구독자 직군(일반인 / 개발자 / 보안 직군)에 맞는 보고서를 이메일로 발송하는 자동화 보안 뉴스레터 서비스.

상세 기획은 [`PROJECT_PLAN.md`](./PROJECT_PLAN.md), AWS 아키텍처 정의는 [`md/AWS_ARCHITECTURE_DIAGRAM_BRIEF.md`](./md/AWS_ARCHITECTURE_DIAGRAM_BRIEF.md), 개발 가이드라인은 [`CLAUDE.md`](./CLAUDE.md) 참조.

> **현재 상태:** 단일 FastAPI + APScheduler 구성에서 **AWS Lambda 서버리스 구조로 롤백·재설계 진행 중**. 코드는 일부 전환 단계에 있다.

---

## 목표 아키텍처 (AWS Lambda + EventBridge)

EventBridge Scheduler 가 cron 으로 4 개의 Lambda 를 순차 트리거. 상태는 RDS for MySQL 에 저장하고, 발송은 Amazon SES, 시크릿은 Secrets Manager, 로그/알람은 CloudWatch.

```
EventBridge ──┬─ 06:00 ─→ Lambda: Crawler       ─→ RDS: raw_issues
              ├─ 07:00 ─→ Lambda: Tagger        ─→ RDS: tagging metadata
              ├─ 07:30 ─→ Lambda: Report Builder ─→ Anthropic API
              │                                    RDS: reports
              └─ 08:00 ─→ Lambda: Mailer         ─→ Amazon SES → 구독자

Secrets Manager → (Anthropic API key / DB 자격증명) → 모든 Lambda
모든 Lambda    → CloudWatch (로그·메트릭·알람)

구독 API (FastAPI)
  POST /subscribe       │
  DELETE /unsubscribe   │ ── API Gateway + Lambda (또는 컨테이너 호스팅)
  GET /health           │
```

### 구성 요소

| 컴포넌트               | 역할                                                                   |
| ---------------------- | ---------------------------------------------------------------------- |
| EventBridge Scheduler  | 각 단계의 cron 트리거 (KST 06/07/07:30/08:00)                          |
| Lambda: Crawler        | KISA RSS 등 소스 크롤링 → `raw_issues` upsert                          |
| Lambda: Tagger         | `tag/classifier.py` 로 직군 분류 → `tagging` 저장                      |
| Lambda: Report Builder | `llm/` 로 IssueDigest + DailyBrief 생성 → `reports` 저장               |
| Lambda: Mailer         | `reports` + 구독자 매칭 후 SES 발송                                    |
| RDS for MySQL          | `raw_issues`, `tagging`, `reports`, `subscribers`                      |
| Amazon SES             | 이메일 발송 (도메인 인증 필요)                                         |
| Secrets Manager        | Anthropic API key, DB 자격증명, 발신 자격증명                          |
| CloudWatch             | Lambda 로그, 알람                                                      |
| FastAPI (구독 API)     | `/subscribe`, `/unsubscribe/{token}`, `/health` — 스케줄러 책임은 없음 |

### 로컬 코드 → Lambda 매핑

| 로컬 모듈               | 대응 Lambda                                  |
| ----------------------- | -------------------------------------------- |
| `app/crawlers/`         | Lambda: Crawler                              |
| `tag/`                  | Lambda: Tagger                               |
| `llm/`                  | Lambda: Report Builder                       |
| `app/mailer/` _(예정)_  | Lambda: Mailer                               |
| `app/main.py` (FastAPI) | 구독 API — APScheduler 호출 부분은 제거 예정 |

---

## 디렉토리 구조

```
haruboan/
├── app/
│   ├── main.py              # FastAPI — 구독 API (APScheduler 호출 제거 예정)
│   ├── scheduler.py         # APScheduler cron (제거 예정 — EventBridge 가 대체)
│   ├── config.py            # pydantic-settings 환경변수
│   ├── db.py                # async engine/session 팩토리 (aiomysql)
│   ├── models.py            # SQLAlchemy ORM
│   └── crawlers/
│       ├── kisa_rss.py      # KISA RSS 크롤러 (메인)
│       ├── kisa.py          # KISA HTML 파서 (참고용)
│       └── crawl.py         # 디버그 실행 스크립트
├── llm/
│   ├── client.py            # Anthropic API 클라이언트 (httpx)
│   ├── openai_compat.py     # OpenAI 호환 엔드포인트 (로컬 LLM 테스트용)
│   ├── pipeline.py          # IssueDigest + DailyBrief 빌더
│   ├── digest_prompts.py
│   ├── report_builder.py
│   └── prompts.py
├── tag/
│   └── classifier.py        # 키워드 기반 직군 분류기
├── handlers/                # (예정) Lambda 엔트리포인트 모음
│   ├── crawler.py           # (예정)
│   ├── tagger.py            # (예정)
│   ├── report_builder.py    # (예정)
│   └── mailer.py            # (예정)
├── alembic/                 # DB 마이그레이션
├── tests/
├── fe/                      # 프론트엔드 (React + Vite + Tailwind)
├── md/                      # 참고 문서 (AWS 아키텍처 정의 포함)
├── _legacy/                 # 이전 Lambda 시도 잔재 (재설계 시 참고용)
├── PROJECT_PLAN.md
├── CLAUDE.md
├── task_plan.md
├── progress.md
└── findings.md
```

`_legacy/` 에 보관된 `lambda_handler.py`, `crawler.zip`, `crawler-rss.zip`, `package/`, `requirements-lambda.txt` 는 이전 Lambda 시도의 결과물. 새 핸들러 작성 시 참고만 하고 그대로 재사용하지 않는다.

---

## 로컬 개발 환경

### 1. 의존성 설치

```bash
pip install -e ".[dev]"
```

### 2. 환경변수

```bash
cp .env.example .env
```

`.env` 에 다음 값을 채울 것 (`app/config.py` 참조).

```
DATABASE_URL=mysql+aiomysql://root:password@localhost:3306/haruboan
ANTHROPIC_API_KEY=
AWS_REGION=ap-northeast-2
SES_FROM_EMAIL=
SECRET_KEY=change-me-to-random-string
```

운영 환경에서는 `ANTHROPIC_API_KEY` / DB 자격증명 / SES 자격증명을 **Secrets Manager** 에서 로드한다. `.env` 는 로컬 개발용.

### 3. DB 준비

로컬 MySQL 을 띄운 뒤:

```bash
alembic upgrade head
```

### 4. 구독 API 로컬 실행

```bash
uvicorn app.main:app --reload
```

`http://localhost:8000/health` 로 상태 확인.

---

## Lambda 배포 (예정)

- **빌드:** 각 Lambda 별 의존성을 정리해 zip 패키징 (`_legacy/crawler.zip` 가 단일 Lambda 시도의 예시).
- **트리거:** EventBridge Scheduler 룰 4 개 — KST 06:00 / 07:00 / 07:30 / 08:00.
- **시크릿:** Anthropic API key, DB 자격증명, SES 자격증명은 Secrets Manager 에 등록 후 Lambda 에서 로드. 환경변수에 평문 저장 금지.
- **VPC:** RDS 접근이 필요한 Lambda 는 동일 VPC/서브넷 + 보안그룹.
- **인프라 정의 도구:** Terraform / AWS CDK / SAM 중 택1 (미정).

---

## 주요 명령어

```bash
# 테스트
pytest
pytest tests/test_pipeline.py

# 린트 / 포맷
ruff check .
ruff format .

# Alembic 마이그레이션
alembic revision --autogenerate -m "설명"
alembic upgrade head

# KISA RSS 크롤러 단독 디버그
python -m app.crawlers.crawl
```

---

## 재설계 진행 상황

- [ ] `app/scheduler.py` (APScheduler) 제거 후 FastAPI 는 구독 API 전용으로 단순화
- [ ] `handlers/` 폴더에 Lambda 4 종 엔트리포인트 작성
- [ ] EventBridge Scheduler cron 룰 정의 (Terraform / CDK / 콘솔)
- [ ] RDS for MySQL 프로비저닝 + Lambda VPC 연결
- [ ] SES 발신자 도메인 인증
- [ ] Secrets Manager 에 자격증명 등록 + Lambda 로딩 코드
- [ ] CloudWatch 로그 그룹 / 알람 / 메트릭 설정
- [ ] 구독 API 호스팅 결정 (API Gateway + Lambda Web Adapter vs 컨테이너)

상세 항목은 [`task_plan.md`](./task_plan.md), [`progress.md`](./progress.md) 참조.

### 알려진 이슈

- `llm/client.py` 기본 모델이 `claude-sonnet-4-5` 인 항목이 있으면 `claude-sonnet-4-6` 으로 수정 필요
- 프롬프트 캐싱 (`cache_control: ephemeral`) 미적용 — 시스템 프롬프트에 마킹할 것

---

## 참고 문서

- [`md/AWS_ARCHITECTURE_DIAGRAM_BRIEF.md`](./md/AWS_ARCHITECTURE_DIAGRAM_BRIEF.md) — **AWS 아키텍처 진실 소스**
- [`PROJECT_PLAN.md`](./PROJECT_PLAN.md) — 서비스 기획서, DB 스키마, 보고서 포맷
- [`CLAUDE.md`](./CLAUDE.md) — LLM / 크롤러 / DB 작업 규칙
- [`findings.md`](./findings.md) — 설계 결정 사항 및 기술 노트
