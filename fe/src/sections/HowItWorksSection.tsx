import { motion } from 'framer-motion'
import HaruCharacter from '../components/HaruCharacter'
import { IconSearch, IconBrain, IconMail } from '../components/Icon3D'

const steps = [
  {
    Icon: IconSearch,
    num: '01',
    title: '보안 뉴스 수집',
    desc: 'KISA, NVD, Reddit 등 신뢰할 수 있는 보안 소스에서 매일 최신 이슈를 자동으로 크롤링합니다.',
  },
  {
    Icon: IconBrain,
    num: '02',
    title: 'AI 분석·요약',
    desc: 'Claude AI가 수집된 원문을 분석해 직군별 맥락에 맞게 재구성하고 핵심 내용을 추출합니다.',
  },
  {
    Icon: IconMail,
    num: '03',
    title: '맞춤 이메일 발송',
    desc: '매일 오전 지정한 시간, 내 직군에 최적화된 보안 브리핑이 이메일로 도착합니다.',
  },
]

export default function HowItWorksSection() {
  return (
    <section
      id="how-it-works"
      className="snap-section flex items-center justify-center bg-off-white"
      aria-label="작동 방식"
    >
      <div className="max-w-6xl mx-auto px-6 md:px-12 w-full py-20">
        <div className="flex flex-col md:flex-row items-center gap-10 mb-16">
          <motion.div
            initial={{ opacity: 0, scale: 0.85 }}
            whileInView={{ opacity: 1, scale: 1 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <HaruCharacter mood="explain" size={100} />
          </motion.div>
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ duration: 0.6 }}
          >
            <p className="text-primary font-semibold text-sm mb-2 uppercase tracking-wider">How It Works</p>
            <h2 className="text-3xl md:text-4xl font-bold text-dark leading-tight">
              3단계로 완성되는<br />나만의 보안 브리핑
            </h2>
          </motion.div>
        </div>

        <div className="flex flex-col md:flex-row gap-0 relative">
          <div
            className="hidden md:block absolute top-[52px] left-0 right-0 h-0.5"
            style={{ background: 'linear-gradient(90deg, transparent 8%, #E8EAED 20%, #E8EAED 80%, transparent 92%)' }}
          />

          {steps.map(({ Icon, num, title, desc }, i) => (
            <motion.div
              key={i}
              className="flex-1 flex flex-col items-center text-center px-6 py-8 relative"
              initial={{ opacity: 0, y: 40 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: i * 0.15, duration: 0.55 }}
            >
              <div className="mb-5 relative z-10">
                <Icon size={64} />
              </div>
              <span className="text-xs font-bold text-primary tracking-widest mb-2">{num}</span>
              <h3 className="text-xl font-bold text-dark mb-3">{title}</h3>
              <p className="text-mid text-sm leading-relaxed max-w-xs">{desc}</p>

              {i < steps.length - 1 && (
                <div className="md:hidden text-light text-2xl mt-4">↓</div>
              )}
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  )
}
