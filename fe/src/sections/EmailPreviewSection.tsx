import { useState } from 'react'
import { motion } from 'framer-motion'
import { IconInfo, IconPackage, IconClipboard } from '../components/Icon3D'

const emails = [
  {
    tag: '일반인',
    tagBg: '#6BB8D4',
    tagText: '#1E2235',
    subject: '[하루보안] 오늘의 보안 브리핑 — 4월 19일',
    headline: '국내 대형 쇼핑몰 개인정보 유출',
    headlineBadge: { label: '위협', color: '#FF6B6B' },
    body: '오늘 오전, 국내 대형 온라인 쇼핑몰에서 약 230만 명의 개인정보가 유출된 것으로 확인됐습니다. 이름, 전화번호, 배송지 주소가 포함되어 있으니 비밀번호를 즉시 변경하고 스팸 전화에 주의하세요.',
    extra: '보안 팁: 동일한 비밀번호를 여러 사이트에 사용하지 마세요.',
    ExtraIcon: IconInfo,
  },
  {
    tag: '개발자',
    tagBg: '#3D4F6E',
    tagText: '#fff',
    subject: '[하루보안] CVE 브리핑 — 2026-04-19',
    headline: 'CVE-2026-1234 · CVSS 9.8 Critical',
    headlineBadge: { label: 'Critical', color: '#EF4444' },
    body: 'Apache Log4j2 ≤ 2.20 원격코드 실행 취약점이 발견되었습니다. log4j-core를 포함하는 모든 Java 서비스에 영향을 줍니다. 2.21.0 즉시 업그레이드를 권장합니다.',
    extra: '$ mvn versions:use-latest-versions -Dincludes=org.apache.logging.log4j:log4j-core',
    ExtraIcon: IconPackage,
  },
  {
    tag: '보안직군',
    tagBg: '#1E2235',
    tagText: '#E8EAED',
    subject: '[하루보안] 위협 인텔리전스 — 2026-04-19',
    headline: 'Lazarus Group 신규 캠페인 탐지',
    headlineBadge: { label: 'APT', color: '#8B5CF6' },
    body: 'MITRE ATT&CK T1566.001 (Spearphishing). IOC — IP: 103.45.67.89 | 도메인: cdn-update[.]net. 한국 금융권 대상 워터링홀 공격이 확인되었습니다.',
    extra: '관련 컴플라이언스: ISMS-P 2.9.1 | Firewall 차단 및 EDR 룰 업데이트 권장',
    ExtraIcon: IconClipboard,
  },
]

type EmailData = typeof emails[0]

export default function EmailPreviewSection() {
  const [active, setActive] = useState(0)

  return (
    <section className="snap-section flex items-center justify-center bg-light" aria-label="이메일 예시">
      <div className="max-w-6xl mx-auto px-6 md:px-12 w-full py-20">
        <motion.div
          className="text-center mb-14"
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
        >
          <p className="text-primary font-semibold text-sm mb-2 uppercase tracking-wider">Email Preview</p>
          <h2 className="text-3xl md:text-4xl font-bold text-dark">이런 보고서를 받게 돼요</h2>
          <p className="text-mid mt-4">직군에 따라 다른 시각으로 같은 보안 이슈를 전달합니다</p>
        </motion.div>

        {/* 탭 (모바일) */}
        <div className="flex gap-3 justify-center mb-8 md:hidden">
          {emails.map((e, i) => (
            <button
              key={i}
              onClick={() => setActive(i)}
              className="px-4 py-2 rounded-xl text-sm font-semibold transition-all"
              style={
                active === i
                  ? { background: '#1E2235', color: '#fff' }
                  : { background: '#fff', color: '#3D4F6E', border: '1px solid #E8EAED' }
              }
            >
              {e.tag}
            </button>
          ))}
        </div>

        <div className="hidden md:grid grid-cols-3 gap-6">
          {emails.map((e, i) => (
            <EmailCard key={i} data={e} delay={i * 0.1} />
          ))}
        </div>
        <div className="md:hidden">
          <EmailCard data={emails[active]} delay={0} />
        </div>
      </div>
    </section>
  )
}

function EmailCard({ data, delay }: { data: EmailData; delay: number }) {
  const { ExtraIcon } = data
  return (
    <motion.div
      className="bg-white rounded-2xl overflow-hidden"
      style={{ boxShadow: '0 4px 24px rgba(0,0,0,0.10)', border: '1px solid #E8EAED' }}
      initial={{ opacity: 0, y: 30 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true }}
      transition={{ delay, duration: 0.55 }}
    >
      {/* 이메일 헤더 바 */}
      <div className="flex items-center justify-between px-5 py-4 bg-dark">
        <span className="text-white font-bold text-sm">하루보안</span>
        <span
          className="px-3 py-1 rounded-lg text-xs font-bold"
          style={{ background: data.tagBg, color: data.tagText }}
        >
          {data.tag}
        </span>
      </div>

      {/* 본문 */}
      <div className="p-6 space-y-3">
        <p className="text-xs text-mid">{data.subject}</p>
        <div className="h-px bg-light" />
        <div className="flex items-center gap-2">
          <h3 className="font-bold text-dark text-sm leading-snug">{data.headline}</h3>
          <span
            className="text-white text-xs px-2 py-0.5 rounded-md font-semibold flex-shrink-0"
            style={{ background: data.headlineBadge.color }}
          >
            {data.headlineBadge.label}
          </span>
        </div>
        <p className="text-xs text-mid leading-relaxed">{data.body}</p>
        <div className="h-px bg-light" />
        <div className="flex items-start gap-3 pt-1">
          <ExtraIcon size={32} />
          <p className="text-xs font-medium leading-relaxed text-primary pt-1">{data.extra}</p>
        </div>
      </div>
    </motion.div>
  )
}
