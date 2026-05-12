import HeroSection from './sections/HeroSection'
import ProblemSection from './sections/ProblemSection'
import AudienceSection from './sections/AudienceSection'
import HowItWorksSection from './sections/HowItWorksSection'
import EmailPreviewSection from './sections/EmailPreviewSection'
import CTASection from './sections/CTASection'

export default function App() {
  return (
    <div className="snap-container">
      <HeroSection />
      <ProblemSection />
      <AudienceSection />
      <HowItWorksSection />
      <EmailPreviewSection />
      <CTASection />
    </div>
  )
}
