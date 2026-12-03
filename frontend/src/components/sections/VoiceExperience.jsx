import { VoiceStage } from '@/components/voice/VoiceStage'
import { TranscriptPanel } from '@/components/conversations/TranscriptPanel'
import { AppointmentConfirmationCard } from '@/components/appointments/AppointmentConfirmationCard'

export function VoiceExperience({ voiceAgent }) {
  const {
    voiceState,
    messages,
    isMuted,
    errorMessage,
    verifiedAppointment,
    startSession,
    endSession,
    toggleMute,
    selectVoiceState,
    dismissAppointment,
  } = voiceAgent

  return (
    <section id="voice-agent" className="relative overflow-x-clip py-28 sm:py-36">
      <div className="mx-auto max-w-7xl px-5 sm:px-8">
        <header className="mx-auto max-w-2xl text-center">
          <h2 className="text-[clamp(2.25rem,5vw,3.75rem)] font-medium leading-[1.05] tracking-[-0.04em] text-cream">
            Say hello to VoxMate.
          </h2>
          <p className="mx-auto mt-5 max-w-md text-pretty text-base leading-relaxed text-sand">
            Speak naturally, the way you would at the front desk. Your words and VoxMate’s replies are written out beside it.
          </p>
        </header>

        <div className="mt-16 grid gap-16 lg:mt-20 lg:grid-cols-12 lg:gap-0">
          <div className="lg:col-span-7 lg:pr-12">
            <VoiceStage
              voiceState={voiceState}
              isMuted={isMuted}
              errorMessage={errorMessage}
              onStartSession={startSession}
              onEndSession={endSession}
              onToggleMute={toggleMute}
              onSelectVoiceState={selectVoiceState}
            />
          </div>

          <div className="lg:col-span-5 lg:border-l lg:border-line lg:pl-12">
            <TranscriptPanel messages={messages} />
            <AppointmentConfirmationCard
              appointment={verifiedAppointment}
              onDismiss={dismissAppointment}
            />
          </div>
        </div>
      </div>
    </section>
  )
}
