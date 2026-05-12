import { motion } from 'framer-motion'
import { IconPerson, IconTerminal, IconShield } from '../components/Icon3D'

const audiences = [
  {
    Icon: IconPerson,
    tag: '일반인',
    tagColor: '#6BB8D4',
    title: '비전공자도 이해하는\n보안 뉴스',
    desc: '어려운 기술 용어 없이, 내 일상과 연결된 보안 이슈를 쉬운 말로 전달합니다.',
    points: ['오늘의 주요 보안 사건 요약', '생활 속 보안 팁', '피싱·사기 주의보'],
  },
  {
    Icon: IconTerminal,
    tag: '개발자',
    tagColor: '#3D4F6E',
    title: 'CVE·패치 정보\n빠르게 파악',
    desc: '내 스택과 관련된 취약점, 최신 패치, 보안 업데이트를 코드 수준으로 안내합니다.',
    points: ['CVE 상세 분석 및 CVSS 점수', '영향받는 패키지·버전 목록', '패치 명령어 바로 제공'],
  },
  {
    Icon: IconShield,
    tag: '보안직군',
    tagColor: '#1E2235',
    title: '위협 인텔리전스\n심층 브리핑',
    desc: '위협 행위자 프로파일, IOC, MITRE ATT&CK 매핑까지 실무에 필요한 정보를 제공합니다.',
    points: ['위협 행위자 TTP 분석', 'IOC 목록 (IP/도메인/해시)', 'MITRE ATT&CK 매핑'],
  },
]

export default function AudienceSection() {
  return (
    <section className="snap-section flex items-center justify-center bg-light" aria-label="직군별 서비스">
      <div className="max-w-6xl mx-auto px-6 md:px-12 w-full py-20">
        <motion.div
          className="text-center mb-14"
          initial={{ opacity: 0, y: 30 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
        >
          <p className="text-primary font-semibold text-sm mb-2 uppercase tracking-wider">For Everyone</p>
          <h2 className="text-3xl md:text-4xl font-bold text-dark">내 직군에 딱 맞는 보고서</h2>
          <p className="text-mid mt-4 text-lg">같은 사건, 다른 시각. 당신의 역할에 맞게 재구성합니다.</p>
        </motion.div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {audiences.map(({ Icon, tag, tagColor, title, desc, points }, i) => (
            <motion.div
              key={i}
              className="bg-white rounded-2xl p-8 border border-light flex flex-col"
              style={{ boxShadow: '0 4px 16px rgba(0,0,0,0.08)' }}
              initial={{ opacity: 0, y: 40 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.12, duration: 0.55 }}
            >
              <div className="flex items-center gap-4 mb-6">
                <Icon size={52} />
                <span
                  className="px-3 py-1 rounded-lg text-sm font-semibold text-white"
                  style={{ background: tagColor }}
                >
                  {tag}
                </span>
              </div>
              <h3 className="text-xl font-bold text-dark mb-3 whitespace-pre-line">{title}</h3>
              <p className="text-mid text-sm leading-relaxed mb-6">{desc}</p>
              <ul className="mt-auto space-y-2">
                {points.map((pt, j) => (
                  <li key={j} className="flex items-center gap-2 text-sm text-mid">
                    <span className="w-1.5 h-1.5 rounded-full bg-primary flex-shrink-0" />
                    {pt}
                  </li>
                ))}
              </ul>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
