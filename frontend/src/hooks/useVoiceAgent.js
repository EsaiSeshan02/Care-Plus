import { useState, useCallback, useRef, useEffect } from 'react'
import {
  VOICE_STATES,
  getSpeechRecognitionConstructor,
  isBrowserVoiceSupported,
  isSpeechSynthesisSupported,
} from '@/services/voiceService'
import { parseVerifiedAppointment } from '@/services/appointmentService'

/**
 * Manages browser-native voice capture/playback (when supported),
 * LiveKit status awareness, unified transcript buffer, and verified booking card.
 */
export function useVoiceAgent() {
  const [voiceState, setVoiceState] = useState(VOICE_STATES.IDLE)
  const [messages, setMessages] = useState([])
  const [isMuted, setIsMuted] = useState(false)
  const [errorMessage, setErrorMessage] = useState(null)
  const [verifiedAppointment, setVerifiedAppointment] = useState(null)
  const [backendVoiceStatus, setBackendVoiceStatus] = useState(null)

  const recognitionRef = useRef(null)
  const transcriptCallbackRef = useRef(null)
  const isMutedRef = useRef(false)
  isMutedRef.current = isMuted

  const setOnTranscript = useCallback((fn) => {
    transcriptCallbackRef.current = fn
  }, [])

  const stopSpeechOutput = useCallback(() => {
    if (isSpeechSynthesisSupported()) {
      window.speechSynthesis.cancel()
    }
  }, [])

  const speakResponse = useCallback(
    (text) => {
      if (isMutedRef.current || !isSpeechSynthesisSupported() || !text) {
        setVoiceState((curr) => (curr === VOICE_STATES.SPEAKING ? VOICE_STATES.IDLE : curr))
        return
      }
      try {
        window.speechSynthesis.cancel()
        const utterance = new SpeechSynthesisUtterance(text)
        utterance.rate = 0.98
        utterance.onstart = () => setVoiceState(VOICE_STATES.SPEAKING)
        utterance.onend = () => setVoiceState(VOICE_STATES.IDLE)
        utterance.onerror = () => setVoiceState(VOICE_STATES.IDLE)
        window.speechSynthesis.speak(utterance)
      } catch {
        setVoiceState(VOICE_STATES.IDLE)
      }
    },
    []
  )

  const stopRecognition = useCallback(() => {
    if (recognitionRef.current) {
      try {
        recognitionRef.current.onresult = null
        recognitionRef.current.onerror = null
        recognitionRef.current.onend = null
        recognitionRef.current.stop()
      } catch {
        // Ignore already-stopped recognition instances
      }
      recognitionRef.current = null
    }
  }, [])

  useEffect(() => {
    return () => {
      stopRecognition()
      stopSpeechOutput()
    }
  }, [stopRecognition, stopSpeechOutput])

  const startSession = useCallback(async () => {
    setErrorMessage(null)

    if (voiceState === VOICE_STATES.LISTENING) {
      stopRecognition()
      setVoiceState(VOICE_STATES.IDLE)
      return
    }

    const SpeechRecognition = getSpeechRecognitionConstructor()
    if (!SpeechRecognition) {
      setVoiceState(VOICE_STATES.ERROR)
      setErrorMessage(
        backendVoiceStatus?.livekit_configured
          ? 'This browser does not support Web Speech input. Please use the text receptionist below.'
          : 'LiveKit transport is pending configuration and this browser does not support voice capture. Please use the unified Text Receptionist right beside this panel.'
      )
      return
    }

    stopSpeechOutput()
    setVoiceState(VOICE_STATES.CONNECTING)

    try {
      const recognition = new SpeechRecognition()
      recognition.lang = 'en-US'
      recognition.interimResults = false
      recognition.maxAlternatives = 1

      recognition.onstart = () => {
        setVoiceState(VOICE_STATES.LISTENING)
      }

      recognition.onresult = async (event) => {
        const spoken = event.results?.[0]?.[0]?.transcript?.trim()
        stopRecognition()
        if (!spoken) {
          setVoiceState(VOICE_STATES.IDLE)
          return
        }
        setVoiceState(VOICE_STATES.THINKING)
        if (transcriptCallbackRef.current) {
          const replyText = await transcriptCallbackRef.current(spoken)
          if (replyText) {
            speakResponse(replyText)
            return
          }
        }
        setVoiceState(VOICE_STATES.IDLE)
      }

      recognition.onerror = (event) => {
        stopRecognition()
        setVoiceState(VOICE_STATES.ERROR)
        if (event.error === 'not-allowed' || event.error === 'service-not-allowed') {
          setErrorMessage(
            'Microphone access was denied. Allow microphone access or continue using Text Chat — your conversation stays intact.'
          )
        } else if (event.error === 'no-speech') {
          setVoiceState(VOICE_STATES.IDLE)
          setErrorMessage('No speech detected. Tap the microphone again or type in the chat panel.')
        } else {
          setErrorMessage(
            `Voice capture interrupted (${event.error || 'unavailable'}). Continue seamlessly in Text Chat.`
          )
        }
      }

      recognition.onend = () => {
        recognitionRef.current = null
        setVoiceState((curr) => (curr === VOICE_STATES.LISTENING ? VOICE_STATES.IDLE : curr))
      }

      recognitionRef.current = recognition
      recognition.start()
    } catch {
      setVoiceState(VOICE_STATES.ERROR)
      setErrorMessage('Could not start browser microphone input. Text Chat remains available.')
    }
  }, [voiceState, backendVoiceStatus, stopRecognition, stopSpeechOutput, speakResponse])

  const endSession = useCallback(() => {
    stopRecognition()
    stopSpeechOutput()
    setVoiceState(VOICE_STATES.DISCONNECTED)
    setErrorMessage(null)
  }, [stopRecognition, stopSpeechOutput])

  const resetToIdle = useCallback(() => {
    stopRecognition()
    stopSpeechOutput()
    setVoiceState(VOICE_STATES.IDLE)
    setErrorMessage(null)
  }, [stopRecognition, stopSpeechOutput])

  const toggleMute = useCallback(() => {
    setIsMuted((prev) => {
      const next = !prev
      if (next) stopSpeechOutput()
      return next
    })
  }, [stopSpeechOutput])

  const selectVoiceState = useCallback((nextState) => {
    setVoiceState(nextState)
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
    browserVoiceSupported: isBrowserVoiceSupported(),
    backendVoiceStatus,
    setBackendVoiceStatus,
    setOnTranscript,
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
