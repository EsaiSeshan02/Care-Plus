import { useState, useCallback } from 'react'
import { VOICE_STATES } from '@/services/voiceService'
import { DEFAULT_ACTIVE_TRANSCRIPT } from '@/services/sampleData'
import { parseVerifiedAppointment } from '@/services/appointmentService'

/**
 * Manages the frontend voice session UI state, transcript buffer,
 * and verified appointment confirmation visibility.
 */
export function useVoiceAgent() {
  const [voiceState, setVoiceState] = useState(VOICE_STATES.IDLE)
  const [messages, setMessages] = useState(DEFAULT_ACTIVE_TRANSCRIPT)
  const [isMuted, setIsMuted] = useState(false)
  const [errorMessage, setErrorMessage] = useState(null)

  // Initially null so AppointmentConfirmation remains hidden until
  // a verified backend confirmation payload is provided.
  const [verifiedAppointment, setVerifiedAppointment] = useState(null)

  const startSession = useCallback(() => {
    setErrorMessage(null)
    if (
      voiceState === VOICE_STATES.IDLE ||
      voiceState === VOICE_STATES.DISCONNECTED ||
      voiceState === VOICE_STATES.ERROR
    ) {
      setVoiceState(VOICE_STATES.CONNECTING)
      return
    }

    if (voiceState === VOICE_STATES.LISTENING) {
      setVoiceState(VOICE_STATES.IDLE)
    }
  }, [voiceState])

  const endSession = useCallback(() => {
    setVoiceState(VOICE_STATES.DISCONNECTED)
    setErrorMessage(null)
  }, [])

  const resetToIdle = useCallback(() => {
    setVoiceState(VOICE_STATES.IDLE)
    setErrorMessage(null)
  }, [])

  const toggleMute = useCallback(() => {
    setIsMuted((prev) => !prev)
  }, [])

  const selectVoiceState = useCallback((nextState) => {
    setVoiceState(nextState)
    if (nextState === VOICE_STATES.ERROR) {
      setErrorMessage('Voice transport unavailable. Check microphone or connection settings.')
    } else {
      setErrorMessage(null)
    }
  }, [])

  const confirmVerifiedAppointment = useCallback((payload) => {
    const parsed = parseVerifiedAppointment(payload)
    if (parsed) {
      setVerifiedAppointment(parsed)
    }
  }, [])

  const dismissAppointment = useCallback(() => {
    setVerifiedAppointment(null)
  }, [])

  return {
    voiceState,
    messages,
    isMuted,
    errorMessage,
    verifiedAppointment,
    startSession,
    endSession,
    resetToIdle,
    toggleMute,
    selectVoiceState,
    confirmVerifiedAppointment,
    dismissAppointment,
    setMessages,
  }
}
