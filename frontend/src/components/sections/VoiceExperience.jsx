<<<<<<< HEAD
import { useCallback, useEffect, useState } from 'react'
import { AlertCircle, Mic, Send, Volume2 } from 'lucide-react'
import { VoiceStage } from '@/components/voice/VoiceStage'
import { TranscriptPanel } from '@/components/conversations/TranscriptPanel'
import { AppointmentConfirmationCard } from '@/components/appointments/AppointmentConfirmationCard'
import { Button } from '@/components/ui/button'
import { getVoiceStatus, sendAgentTurn } from '@/services/api'

function asUtcTimestamp(timestamp) {
  return /(?:Z|[+-]\d{2}:\d{2})$/i.test(timestamp) ? timestamp : `${timestamp}Z`
}

export function VoiceExperience({
  voiceAgent,
  services = [],
  selectedServiceId,
  selectedSlotId,
  currentUser,
  onAppointmentMutated,
}) {
  const {
    voiceState,
    messages,
    setMessages,
    isMuted,
    errorMessage,
    verifiedAppointment,
    browserVoiceSupported,
    backendVoiceStatus,
    setBackendVoiceStatus,
    setOnTranscript,
    startSession,
    endSession,
    toggleMute,
    dismissAppointment,
    confirmVerifiedAppointment,
  } = voiceAgent

  const [sessionId] = useState(() => globalThis.crypto.randomUUID())
  const [draft, setDraft] = useState('')
  const [sending, setSending] = useState(false)
  const [chatError, setChatError] = useState('')
  const [pendingSelection, setPendingSelection] = useState(null)

  const activeServiceId = selectedServiceId || services[0]?.id || ''

  useEffect(() => {
    const controller = new AbortController()
    getVoiceStatus({ signal: controller.signal }).then((status) => {
      if (status) setBackendVoiceStatus(status)
    })
    return () => controller.abort()
  }, [setBackendVoiceStatus])

  const submitMessageText = useCallback(
    async (rawText) => {
      const message = rawText.trim()
      if (!message || sending) return null

      setChatError('')
      const nowLabel = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
      setMessages((curr) => [
        ...curr,
        { id: globalThis.crypto.randomUUID(), speaker: 'patient', text: message, timestamp: nowLabel },
      ])
      setSending(true)

      const activeSelection = pendingSelection || {
        serviceId: activeServiceId,
        slotId: selectedSlotId || '',
      }

      try {
        const turn = await sendAgentTurn({
          sessionId,
          message,
          userId: currentUser?.id,
          metadata: {
            ...(activeSelection.serviceId ? { service_id: activeSelection.serviceId } : {}),
            ...(activeSelection.slotId ? { time_slot_id: activeSelection.slotId } : {}),
            timezone_offset: '+00:00',
          },
        })

        if (turn.needs_confirmation) {
          setPendingSelection({ ...activeSelection, intent: turn.intent })
        } else {
          setPendingSelection(null)
        }

        setMessages((curr) => [
          ...curr,
          {
            id: globalThis.crypto.randomUUID(),
            speaker: 'ai',
            text: turn.message,
            timestamp: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
            data: turn.data,
            errorCode: turn.error_code,
          },
        ])

        if (
          turn.success === true &&
          turn.data?.appointment_id &&
          ['BOOK_APPOINTMENT', 'RESCHEDULE_APPOINTMENT', 'CANCEL_APPOINTMENT'].includes(turn.intent)
        ) {
          if (turn.data.service_name && turn.data.starts_at && turn.data.ends_at) {
            confirmVerifiedAppointment({
              verified: true,
              id: turn.data.appointment_id,
              status: turn.data.status,
              serviceName: turn.data.service_name,
              doctorName: turn.data.doctor_name,
              startsAt: asUtcTimestamp(turn.data.starts_at),
              endsAt: asUtcTimestamp(turn.data.ends_at),
            })
          }
          if (onAppointmentMutated) onAppointmentMutated()
        }
        return turn.message
      } catch (cause) {
        setChatError(cause.message)
        return null
      } finally {
        setSending(false)
      }
    },
    [
      activeServiceId,
      confirmVerifiedAppointment,
      currentUser?.id,
      onAppointmentMutated,
      pendingSelection,
      selectedSlotId,
      sending,
      sessionId,
      setMessages,
    ]
  )

  useEffect(() => {
    setOnTranscript(submitMessageText)
    return () => setOnTranscript(null)
  }, [setOnTranscript, submitMessageText])

  async function handleFormSubmit(event) {
    event.preventDefault()
    const text = draft.trim()
    if (!text || sending) return
    setDraft('')
    await submitMessageText(text)
  }

  const livekitReady = Boolean(
    backendVoiceStatus?.livekit_configured &&
      backendVoiceStatus?.stt_configured &&
      backendVoiceStatus?.tts_configured
  )
  const voiceInteractive = livekitReady || browserVoiceSupported
  const modeLabel = livekitReady
    ? 'LiveKit Voice Ready'
    : browserVoiceSupported
      ? 'Browser Voice + Text'
      : 'Text Receptionist Ready'

  return (
    <section
      id="virtual-receptionist"
      className="border-b border-slate-200 bg-surface py-16 sm:py-20"
    >
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-3xl text-center">
          <p className="text-xs font-bold uppercase tracking-wider text-primary">
            Care Plus Digital Reception
          </p>
          <h2 className="mt-2 font-display text-3xl font-bold tracking-tight text-secondary sm:text-4xl">
            Virtual Receptionist — Voice &amp; Text Assistance
          </h2>
          <p className="mt-3 text-sm leading-relaxed text-slate-600 sm:text-base">
            Speak naturally or type your question. Both voice and chat share the exact same Care Plus
            receptionist session, doctor directory, and live appointment schedule.
          </p>
        </div>

        <div className="mt-10 grid gap-8 lg:grid-cols-12">
          {/* Voice Mode Panel */}
          <div className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-6 shadow-xs lg:col-span-5">
            <div>
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <div className="flex items-center gap-2">
                  <Volume2 className="size-4 text-primary" aria-hidden="true" />
                  <h3 className="text-base font-bold text-secondary">Voice Receptionist</h3>
                </div>
                <span className="rounded-full bg-sky-50 px-2.5 py-0.5 text-[11px] font-semibold text-secondary">
                  {modeLabel}
                </span>
              </div>

              <div className="mt-4">
                <VoiceStage
                  voiceState={voiceState}
                  isAvailable={voiceInteractive}
                  isMuted={isMuted}
                  errorMessage={errorMessage}
                  statusLabelOverride={browserVoiceSupported && voiceState === 'idle' ? 'Mic & Text Ready' : undefined}
                  onStartSession={startSession}
                  onEndSession={endSession}
                  onToggleMute={toggleMute}
                />
              </div>
            </div>

            {!livekitReady && (
              <div className="mt-4 rounded-xl border border-sky-200 bg-sky-50 p-4 text-xs leading-relaxed text-secondary">
                <strong>Voice Transport Status:</strong>{' '}
                {browserVoiceSupported
                  ? 'LiveKit server STT/TTS is pending external credentials, so microphone input runs using your browser’s speech engine and connects directly to the Care Plus backend agent.'
                  : 'LiveKit voice transport and browser speech recognition are unavailable here. Use the unified Text Receptionist beside this panel.'}
              </div>
            )}
          </div>

          {/* Unified Text Chat & Transcript Panel */}
          <div className="flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-6 shadow-xs lg:col-span-7">
            <TranscriptPanel messages={messages} />

            {pendingSelection && (
              <div
                role="status"
                className="mt-4 rounded-xl border border-sky-200 bg-sky-50 p-3 text-xs leading-relaxed text-secondary"
              >
                <strong>Confirmation pending:</strong> Reply &ldquo;yes&rdquo; to confirm or &ldquo;no&rdquo; to cancel.
              </div>
            )}

=======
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
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
            <AppointmentConfirmationCard
              appointment={verifiedAppointment}
              onDismiss={dismissAppointment}
            />
<<<<<<< HEAD

            {chatError && (
              <p role="alert" className="mt-3 flex items-start gap-2 rounded-lg bg-red-50 p-3 text-xs text-emergency">
                <AlertCircle className="mt-0.5 size-4 shrink-0" aria-hidden="true" />
                <span>{chatError}</span>
              </p>
            )}

            <form onSubmit={handleFormSubmit} className="mt-4 flex gap-2 border-t border-slate-200 pt-4">
              <label className="sr-only" htmlFor="reception-chat-input">
                Message the Care Plus receptionist
              </label>
              <input
                id="reception-chat-input"
                value={draft}
                onChange={(e) => setDraft(e.target.value)}
                placeholder="Ask about doctors, hours, availability, or book an appointment…"
                maxLength={10000}
                className="min-w-0 flex-1 rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
              />
              {browserVoiceSupported && (
                <Button
                  type="button"
                  variant="outline"
                  onClick={startSession}
                  disabled={sending}
                  aria-label="Speak a message"
                  title="Speak using browser microphone"
                >
                  <Mic className="size-4 text-primary" aria-hidden="true" />
                </Button>
              )}
              <Button type="submit" disabled={sending || !draft.trim()} aria-label="Send message">
                <Send className="size-4" aria-hidden="true" />
                <span className="hidden sm:inline">{sending ? 'Sending…' : 'Send'}</span>
              </Button>
            </form>
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
          </div>
        </div>
      </div>
    </section>
  )
}
