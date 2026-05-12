import { motion } from 'framer-motion'
import HaruCharacter from '../components/HaruCharacter'
import { IconNewsfeed, IconCode, IconAlert, IconShieldQ } from '../components/Icon3D'

const problems = [
  {
    Icon: IconNewsfeed,
    title: '너무 많은 정보',
    desc: '하루에도 수십 개의 보안 뉴스가 쏟아지지만 무엇이 중요한지 알기 어렵습니다.',
  },
  {
    Icon: IconCode,
    title: '어려운 용어',
    desc: 'CVE, CVSS, APT, IOC… 전문 용어가 가득해 비전공자는 읽기조차 힘듭니다.',
  },
  {
    Icon: IconAlert,
    title: '매일 터지는 보안사고',
    desc: '랜섬웨어, 제로데이 취약점, 데이터 유출… 위협은 매일 새롭게 등장합니다.',
  },
  {
    Icon: IconShieldQ,
    title: '어떻게 대응해야 하지?',
    desc: '사고를 알았다고 해도 내가 무엇을 해야 할지, 우선순위가 어디인지 막막합니다.',
  },
]

export default function ProblemSection() {
  return (
    <section className="snap-section flex items-center justify-center bg-off-white" aria-label="문제점">
      <div className="max-w-6xl mx-auto px-6 md:px-12 w-full py-20">
        <div className="flex flex-col md:flex-row items-center gap-10 mb-16">
          <motion.div
            initial={{ opacity: 0, x: -30 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <HaruCharacter mood="serious" size={100} />
          </motion.div>
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <p className="text-primary font-semibold text-sm mb-2 uppercase tracking-wider">Problem</p>
            <h2 className="text-3xl md:text-4xl font-bold text-dark leading-tight">
              보안 정보,<br />제대로 보고 계신가요?
            </h2>
          </motion.div>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
          {problems.map(({ Icon, title, desc }, i) => (
            <motion.div
              key={i}
              className="bg-white rounded-2xl p-8 border border-light"
              style={{ boxShadow: '0 4px 16px rgba(0,0,0,0.08)' }}
              initial={{ opacity: 0, y: 30 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.1, duration: 0.5 }}
            >
              <div className="mb-5">
                <Icon size={52} />
              </div>
              <h3 className="text-xl font-bold text-dark mb-3">{title}</h3>
              <p className="text-mid leading-relaxed">{desc}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
