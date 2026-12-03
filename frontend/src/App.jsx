import { MotionConfig } from 'motion/react'
import { SiteNav } from '@/components/layout/SiteNav'
import { SiteFooter } from '@/components/layout/SiteFooter'
import { Hero } from '@/components/sections/Hero'
import { VoiceExperience } from '@/components/sections/VoiceExperience'
import { About } from '@/components/sections/About'
import { Capabilities } from '@/components/sections/Capabilities'
import { useVoiceAgent } from '@/hooks/useVoiceAgent'

export function App() {
  const voiceAgent = useVoiceAgent()

  return (
    // Respect the visitor's reduced-motion setting for every animation below.
    <MotionConfig reducedMotion="user">
      <SiteNav voiceState={voiceAgent.voiceState} />
      <main id="main">
        <Hero />
        <VoiceExperience voiceAgent={voiceAgent} />
        <About />
        <Capabilities />
      </main>
      <SiteFooter />
    </MotionConfig>
  )
}

export default App
