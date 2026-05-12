# 하루보안 (HaruBoan) — 프로젝트 기획서

## 1. 서비스 개요

**하루보안**은 매일 아침 보안 이슈를 자동으로 수집·분석·요약하여, 구독자의 직군과 관심사에 맞는 보고서를 이메일로 전송하는 자동화 보안 뉴스레터 서비스입니다.

- 타깃 사용자: 일반인 / 개발자 / 보안 직군
- 핵심 가치: 복잡한 보안 이슈를 읽는 사람의 눈높이에 맞게, 매일 아침 한 번에

---

## 2. 핵심 기능

| 기능 | 설명 |
|---|---|
| 보안 이슈 크롤링 | KISA 보호나라, Reddit, NVD, 공식 벤더 입장문 등에서 최신 보안 소식 수집 |
| LLM 보고서 생성 | Claude API를 사용해 요약 / 해결방안 / 영향 대상 분석 |
| 대상별 필터링 | 직군(일반인·개발자·보안직군)에 따른 보고서 커스터마이징 |
| 이메일 발송 | 매일 오전 8시, 구독자 맞춤 보고서 자동 발송 |
| 구독 관리 | 이메일 등록 / 직군 선택 / 구독 해지 |

---

## 3. 데이터 수집 소스

### 국내
- **KISA 보호나라** (https://www.boho.or.kr) — 취약점 공지, 보안 공지
- **KISA 인터넷 보호나라&KrCERT** — 악성코드 분석 보고서

### 해외
- **Reddit** — r/netsec, r/cybersecurity, r/programming (보안 관련 핫 포스트)
- **NVD (National Vulnerability Database)** — CVE 신규 등록 피드
- **HackerNews** — 보안 관련 상위 게시물
- **vendor 공식 입장문** — GitHub Security Advisories, Microsoft MSRC, Google Project Zero 블로그

---

## 4. 시스템 아키텍처

```
┌─────────────────────────────────────────────────────────┐
│                     Scheduler (APScheduler)              │
│   매일 06:00 크롤링 → 07:00 LLM 처리 → 08:00 메일 발송  │
└────────────┬──────────────────────────────┬─────────────┘
             │                              │
    ┌────────▼────────┐           ┌─────────▼────────┐
    │  Crawler Module  │           │   Email Sender   │
    │  - KISA          │           │   - SendGrid     │
    │  - Reddit API    │           │   - 템플릿 렌더링 │
    │  - NVD RSS       │           └─────────┬────────┘
    │  - HackerNews    │                     │
    └────────┬─────────┘           ┌─────────▼────────┐
             │                     │  User DB (PG)    │
    ┌────────▼─────────┐           │  - 이메일        │
    │  LLM Processor   │           │  - 직군 태그     │
    │  - Claude API    │           │  - 구독 상태     │
    │  - 요약          │           └──────────────────┘
    │  - 해결방안      │
    │  - 대상 분류     │
    └────────┬─────────┘
             │
    ┌────────▼─────────┐
    │  Report DB (PG)  │
    │  - 원문 저장     │
    │  - 보고서 저장   │
    │  - 대상 태그     │
    └──────────────────┘
```

---

## 5. 보고서 포맷

각 보안 이슈는 다음 구조로 생성됩니다.

```
[제목] CVE-2025-XXXX — Apache Log4j 원격 코드 실행 취약점

[요약]
Apache Log4j 라이브러리에서 원격 코드 실행이 가능한 취약점이 발견되었습니다.
공격자는 특수 조작된 문자열을 통해 서버를 제어할 수 있습니다.

[영향 대상]
- Log4j 2.0 ~ 2.14.1 버전 사용 서비스

[해결방안]
1. Log4j 2.15.0 이상으로 업데이트
2. 즉시 적용 불가 시: log4j2.formatMsgNoLookups=true 설정

[심각도] 🔴 치명적 (CVSS 10.0)
[출처] NVD / https://...
[발행일] 2025-01-01
```

### 직군별 커스터마이징

| 항목 | 일반인 | 개발자 | 보안 직군 |
|---|---|---|---|
| 기술 용어 | 풀어서 설명 | 사용 가능 | 전문 용어 포함 |
| 해결방안 | 앱 업데이트 권고 수준 | 코드/패치 수준 | PoC, IOC, 탐지 룰 포함 |
| CVE 상세 | 생략 | 간략 포함 | 전체 포함 |
| 분량 | 3~5줄 | 10~15줄 | 20줄 이상 |

---

## 6. 기술 스택

| 영역 | 선택 기술 | 이유 |
|---|---|---|
| 언어 | Python 3.11+ | 크롤링·LLM·메일 라이브러리 생태계 |
| 웹 프레임워크 | FastAPI | 구독 API 서버, 비동기 처리 |
| 크롤링 | httpx + BeautifulSoup4, PRAW (Reddit) | 정적 페이지 + Reddit API |
| LLM | Anthropic Claude API (claude-sonnet-4-6) | 요약·분류 품질 |
| DB | PostgreSQL + SQLAlchemy | 구독자/보고서 관리 |
| 마이그레이션 | Alembic | DB 스키마 버전 관리 |
| 스케줄러 | APScheduler | 크론 기반 자동화 |
| 이메일 발송 | SendGrid API | 대량 발송, 전달률 보장 |
| 이메일 템플릿 | Jinja2 | HTML 메일 렌더링 |
| 환경변수 | python-dotenv | 비밀키 관리 |
| 컨테이너 | Docker + Docker Compose | 로컬/프로덕션 동일 환경 |

---

## 7. 디렉토리 구조

```
haruboan/
├── app/
│   ├── crawlers/           # 소스별 크롤러
│   │   ├── base.py         # 추상 크롤러 클래스
│   │   ├── kisa.py
│   │   ├── reddit.py
│   │   ├── nvd.py
│   │   └── hackernews.py
│   ├── processor/          # LLM 처리
│   │   ├── claude_client.py
│   │   ├── report_builder.py   # 직군별 보고서 생성
│   │   └── prompts.py          # 프롬프트 템플릿
│   ├── mailer/             # 이메일 발송
│   │   ├── sender.py
│   │   └── templates/
│   │       ├── base.html
│   │       ├── general.html    # 일반인용
│   │       ├── developer.html  # 개발자용
│   │       └── security.html   # 보안직군용
│   ├── models/             # DB 모델
│   │   ├── user.py
│   │   └── report.py
│   ├── api/                # FastAPI 라우터
│   │   ├── subscribe.py    # 구독 등록/해지
│   │   └── health.py
│   ├── scheduler.py        # APScheduler 작업 정의
│   └── config.py           # 설정값 로딩
├── alembic/                # DB 마이그레이션
├── tests/
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
├── .env.example
└── CLAUDE.md
```

---

## 8. 데이터베이스 스키마

### users 테이블
```sql
CREATE TABLE users (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email       VARCHAR(255) UNIQUE NOT NULL,
    audience    VARCHAR(20) NOT NULL CHECK (audience IN ('general', 'developer', 'security')),
    is_active   BOOLEAN DEFAULT TRUE,
    created_at  TIMESTAMP DEFAULT NOW()
);
```

### raw_issues 테이블 (크롤링 원문)
```sql
CREATE TABLE raw_issues (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source      VARCHAR(50) NOT NULL,   -- 'kisa', 'reddit', 'nvd', ...
    url         TEXT UNIQUE NOT NULL,
    title       TEXT NOT NULL,
    content     TEXT,
    published_at TIMESTAMP,
    crawled_at  TIMESTAMP DEFAULT NOW()
);
```

### reports 테이블 (LLM 생성 보고서)
```sql
CREATE TABLE reports (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    raw_issue_id    UUID REFERENCES raw_issues(id),
    audience        VARCHAR(20) NOT NULL,
    title           TEXT NOT NULL,
    summary         TEXT NOT NULL,
    solution        TEXT,
    severity        VARCHAR(20),        -- 'critical', 'high', 'medium', 'low'
    generated_at    TIMESTAMP DEFAULT NOW()
);
```

---

## 9. 스케줄 플로우

```
06:00  [크롤러 실행]
       └─ 각 소스에서 전날 이후 신규 이슈 수집
       └─ raw_issues 테이블에 저장 (중복 URL은 스킵)

07:00  [LLM 처리]
       └─ 미처리 raw_issues 조회
       └─ Claude API로 일반인/개발자/보안직군 보고서 3종 생성
       └─ reports 테이블에 저장

08:00  [이메일 발송]
       └─ 활성 구독자 목록 조회
       └─ 구독자 audience에 맞는 reports 취합
       └─ Jinja2 HTML 템플릿으로 메일 렌더링
       └─ SendGrid API로 발송
```

---

## 10. API 엔드포인트

| Method | Path | 설명 |
|---|---|---|
| POST | `/subscribe` | 이메일 + 직군으로 구독 등록 |
| DELETE | `/unsubscribe/{token}` | 구독 해지 (이메일 내 링크) |
| GET | `/health` | 서버 상태 확인 |
| GET | `/reports/latest` | 최신 보고서 목록 (관리용) |

---

## 11. 향후 확장 계획

- 웹 아카이브 페이지: 과거 보고서 열람
- 키워드 알림: 특정 기술 스택(예: "Spring", "AWS") 언급 시 즉시 알림
- Slack/Discord 웹훅 지원
- 심각도 임계값 설정: CVSS 8.0 이상만 받기
- 다국어 지원 (영문 뉴스레터)
