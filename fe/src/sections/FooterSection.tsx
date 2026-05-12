import { motion } from 'framer-motion'
import HaruCharacter from '../components/HaruCharacter'

export default function FooterSection() {
  return (
    <section
      className="snap-section flex items-center justify-center bg-light"
      aria-label="푸터"
    >
      <div className="max-w-6xl mx-auto px-6 md:px-12 w-full py-16">
        <motion.div
          className="flex flex-col md:flex-row items-center justify-between gap-10"
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          transition={{ duration: 0.6 }}
        >
          {/* 로고 + 설명 */}
          <div className="flex items-center gap-5">
            <HaruCharacter mood="shy" size={60} />
            <div>
              <p className="text-xl font-black text-dark">하루보안</p>
              <p className="text-sm text-mid mt-1">매일 아침, 나에게 맞는 보안 브리핑</p>
            </div>
          </div>

          {/* 링크 */}
          <div className="flex flex-wrap gap-6 justify-center text-sm text-mid">
            <a href="#" className="hover:text-primary transition-colors">서비스 소개</a>
            <a href="#" className="hover:text-primary transition-colors">개인정보 처리방침</a>
            <a href="#" className="hover:text-primary transition-colors">이용약관</a>
            <a href="/unsubscribe" className="hover:text-primary transition-colors">구독 해지</a>
          </div>
        </motion.div>

        <div className="border-t border-light mt-10 pt-8 text-center text-xs text-mid">
          © {new Date().getFullYear()} 하루보안. All rights reserved.
        </div>
      </div>
    </section>
  )
}
