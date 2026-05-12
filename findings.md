# HaruBoan — 조사 결과 및 발견사항

## 현재 아키텍처 (2026-04-27)

단일 FastAPI 서버 + APScheduler cron (Lambda 버림)

```
haruboan/
├── app/
│   ├── crawlers/kisa_rss.py   # KISA RSS 크롤러 (실제 동작)
│   ├── config.py              # pydantic-settings 환경변수
│   ├── db.py                  # async engine/session
│   ├── models.py              # SQLAlchemy ORM 모델
│   ├── scheduler.py           # APScheduler cron 잡
│   └── main.py                # FastAPI (lifespan → scheduler)
├── llm/
│   ├── client.py              # Anthropic API (httpx 직접)
│   └── pipeline.py            # IssueDigest + DailyBrief
├── tag/classifier.py          # 키워드 분류기
├── alembic/                   # DB 마이그레이션
└── fe/                        # React + Vite + Tailwind
```

레거시 (무시): `lambda_handler.py`, `package/`

---

## DB 설계 (MySQL)

### 테이블 구조

```sql
subscribers
  id INT PK AUTO_INCREMENT
  email VARCHAR(255) UNIQUE NOT NULL
  audience ENUM('general','developer','security') NOT NULL DEFAULT 'general'
  unsubscribe_token VARCHAR(255) UNIQUE NOT NULL
  is_active BOOLEAN NOT NULL DEFAULT TRUE
  created_at DATETIME NOT NULL

raw_issues
  id INT PK AUTO_INCREMENT
  url VARCHAR(2048) UNIQUE NOT NULL   -- 중복 방지 키
  title VARCHAR(500) NOT NULL
  content TEXT
  source VARCHAR(50) NOT NULL         -- 'kisa_rss', 'nvd', ...
  published_at DATETIME
  crawled_at DATETIME NOT NULL

issue_digests
  id INT PK AUTO_INCREMENT
  raw_issue_id INT FK → raw_issues.id
  primary_audience ENUM(...)
  priority_score INT NOT NULL DEFAULT 0
  digest_json JSON NOT NULL           -- LLM 생성 구조화 JSON
  created_at DATETIME NOT NULL

daily_briefs
  id INT PK AUTO_INCREMENT
  brief_date DATE UNIQUE NOT NULL     -- 하루 1개
  brief_json JSON NOT NULL            -- DailyBrief 전체 JSON
  created_at DATETIME NOT NULL
```

### 설계 원칙
- INT PK (UUID 불필요 — 단일 서버, 규모 작음)
- JSON 컬럼으로 복잡한 LLM 결과 저장 (정규화 지양)
- raw_issues.url UNIQUE → INSERT IGNORE로 중복 방지
- daily_briefs.brief_date UNIQUE → 하루 1개 보장

---

## LLM 파이프라인 설계

### IssueDigest 구조
```python
@dataclass
class IssueDigest:
    source: str
    source_title: str
    source_url: str
    published_at: str
    primary_audience: str       # general/developer/security
    audience_tags: list[str]
    confidence: float
    reason: str
    digest: dict                # LLM 생성 JSON → issue_digests.digest_json
    priority_score: int         # → issue_digests.priority_score
```

### 우선순위 점수
- severity: critical=100, high=70, medium=40, low=10
- is_active_exploitation: +40, has_patch: +15, has_cve: +10
- vendor_official: +10, has_user_action: +8
- audience 보너스: security=+8, developer=+5, general=+3

---

## 기술적 주의사항

### 모델 버전 불일치
- `llm/client.py` 기본값: `claude-sonnet-4-5` → `claude-sonnet-4-6` 로 수정 필요

### 프롬프트 캐싱 미적용
- CLAUDE.md: 시스템 프롬프트에 `cache_control: {"type": "ephemeral"}` 필수
- 현재 `llm/client.py`는 캐싱 헤더 없음

### Alembic + async
- `alembic/env.py`: `asyncio.run(run_migrations_online())` 패턴 사용
- `aiomysql` 단일 드라이버 (마이그레이션/런타임 동일)
