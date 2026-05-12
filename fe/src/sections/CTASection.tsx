import { useState } from 'react'
import { motion } from 'framer-motion'
import HaruCharacter from '../components/HaruCharacter'

const audiences = ['일반인', '개발자', '보안직군']
const times = ['오전 7시', '오전 8시', '오전 9시']

export default function CTASection() {
  const [selectedAudience, setSelectedAudience] = useState('개발자')
  const [selectedTime, setSelectedTime] = useState('오전 8시')
  const [email, setEmail] = useState('')
  const [submitted, setSubmitted] = useState(false)

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!email) return
    setSubmitted(true)
  }

  return (
    <section
      id="subscribe"
      className="snap-section flex flex-col bg-dark relative overflow-hidden"
      aria-label="구독 신청"
    >
      <div
        className="absolute inset-0 pointer-events-none"
        style={{
          background:
            'radial-gradient(ellipse 50% 60% at 20% 60%, rgba(107,184,212,0.12) 0%, transparent 70%)',
        }}
      />

      <div className="flex-1 flex items-center justify-center">
      <div className="max-w-2xl mx-auto px-6 md:px-12 w-full py-16 text-center">
        <motion.div
          className="flex justify-center mb-8"
          initial={{ opacity: 0, scale: 0.8 }}
          whileInView={{ opacity: 1, scale: 1 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
        >
          <HaruCharacter mood={submitted ? 'wink' : 'happy'} size={120} />
        </motion.div>

        {!submitted ? (
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ delay: 0.15, duration: 0.6 }}
          >
            <p className="text-primary font-semibold text-sm mb-2 uppercase tracking-wider">무료 구독</p>
            <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
              오늘부터 하루보안 받아보기
            </h2>
            <p className="mb-10" style={{ color: '#8A9BBD' }}>
              매일 아침, 나에게 맞는 보안 브리핑을 무료로 받으세요.
            </p>

            <form onSubmit={handleSubmit} className="space-y-6">
              {/* 이메일 입력 */}
              <div>
                <input
                  type="email"
                  value={email}
                  onChange={e => setEmail(e.target.value)}
                  placeholder="이메일 주소를 입력하세요"
                  required
                  className="w-full px-5 py-4 rounded-xl text-dark placeholder-mid bg-white border-2 border-transparent focus:border-primary focus:outline-none text-base transition-all"
                  style={{ boxShadow: '0 4px 16px rgba(0,0,0,0.15)' }}
                />
              </div>

              {/* 직군 선택 */}
              <div>
                <p className="text-sm mb-3" style={{ color: '#8A9BBD' }}>직군 선택</p>
                <div className="flex gap-3 justify-center flex-wrap">
                  {audiences.map(a => (
                    <button
                      key={a}
                      type="button"
                      onClick={() => setSelectedAudience(a)}
                      className="px-5 py-2.5 rounded-xl font-semibold text-sm transition-all"
                      style={
                        selectedAudience === a
                          ? { background: '#6BB8D4', color: '#1E2235' }
                          : { background: 'rgba(255,255,255,0.08)', color: '#8A9BBD', border: '1px solid rgba(255,255,255,0.12)' }
                      }
                    >
                      {a}
                    </button>
                  ))}
                </div>
              </div>

              {/* 수신 시간 선택 */}
              <div>
                <p className="text-sm mb-3" style={{ color: '#8A9BBD' }}>수신 시간</p>
                <div className="flex gap-3 justify-center flex-wrap">
                  {times.map(t => (
                    <button
                      key={t}
                      type="button"
                      onClick={() => setSelectedTime(t)}
                      className="px-5 py-2.5 rounded-xl font-semibold text-sm transition-all"
                      style={
                        selectedTime === t
                          ? { background: '#6BB8D4', color: '#1E2235' }
                          : { background: 'rgba(255,255,255,0.08)', color: '#8A9BBD', border: '1px solid rgba(255,255,255,0.12)' }
                      }
                    >
                      {t}
                    </button>
                  ))}
                </div>
              </div>

              {/* 구독 버튼 */}
              <button
                type="submit"
                className="w-full py-4 rounded-xl font-bold text-base text-dark transition-all hover:brightness-110 active:scale-95"
                style={{ background: '#6BB8D4', boxShadow: '0 4px 20px rgba(107,184,212,0.35)' }}
              >
                무료로 구독 시작하기
              </button>

              <p className="text-xs" style={{ color: '#8A9BBD' }}>
                언제든 구독을 해지할 수 있습니다. 스팸 없음.
              </p>
            </form>
          </motion.div>
        ) : (
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5 }}
          >
            <h2 className="text-3xl font-bold text-white mb-4">구독 완료! 🎉</h2>
            <p style={{ color: '#8A9BBD' }}>
              <span className="text-primary font-semibold">{selectedTime}</span>에
              <span className="text-primary font-semibold"> {selectedAudience}</span> 맞춤 보고서를 보내드릴게요.
            </p>
          </motion.div>
        )}
      </div>
      </div>

      {/* 푸터 */}
      <footer className="w-full px-6 md:px-12 py-6" style={{ borderTop: '1px solid rgba(255,255,255,0.08)' }}>
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <span className="text-white font-black text-lg">하루보안</span>
            <span className="text-xs" style={{ color: '#8A9BBD' }}>매일 아침 보안 브리핑</span>
          </div>
          <div className="flex flex-wrap gap-5 justify-center text-xs" style={{ color: '#8A9BBD' }}>
            <a href="#" className="hover:text-primary transition-colors">서비스 소개</a>
            <a href="#" className="hover:text-primary transition-colors">개인정보 처리방침</a>
            <a href="#" className="hover:text-primary transition-colors">이용약관</a>
            <a href="/unsubscribe" className="hover:text-primary transition-colors">구독 해지</a>
            <span>© {new Date().getFullYear()} 하루보안</span>
          </div>
        </div>
      </footer>
    </section>
  )
}
