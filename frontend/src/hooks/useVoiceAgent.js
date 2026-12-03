import { useState, useCallback } from 'react'
import { VOICE_STATES } from '@/services/voiceService'
import { parseVerifiedAppointment } from '@/services/appointmentService'
import { useLiveKit } from '@/hooks/useLiveKit'
import { useTranscript } from '@/hooks/useTranscript'

/**
 * Coordinates the VoxMate AI voice session UI state, LiveKit transport,
 * real-time transcript feed, and verified appointment confirmation visibility.
 */
export function useVoiceAgent() {
  const transcript = useTranscript([])
  const livekit = useLiveKit({
    onTranscriptionReceived: transcript.handleLiveKitTranscription,
    onDataReceived: transcript.handleLiveKitDataMessage,
  })

  // Optional UI preview override when inspecting states offline
  const [previewState, setPreviewState] = useState(null)
  const [previewError, setPreviewError] = useState(null)

  // Initially null so AppointmentConfirmation remains hidden until
  // a verified backend confirmation payload is provided.
  const [verifiedAppointment, setVerifiedAppointment] = useState(null)

  const voiceState = previewState ?? livekit.connectionStatus
  const errorMessage = previewState ? previewError : livekit.connectionError
  const isMuted = livekit.isConnected
    ? !livekit.isMicrophoneEnabled
    : previewState === VOICE_STATES.MUTED

  const startSession = useCallback(
    async (options) => {
      setPreviewState(null)
      setPreviewError(null)

      if (livekit.isConnected) {
        await livekit.toggleMicrophone()
        return
      }

      if (!livekit.isConnecting) {
        const connectOptions = options && !options.nativeEvent ? options : {}
        await livekit.connect(connectOptions)
      }
    },
    [livekit]
  )

  const endSession = useCallback(async () => {
    setPreviewState(null)
    setPreviewError(null)
    await livekit.disconnect()
  }, [livekit])

  const resetToIdle = useCallback(async () => {
    setPreviewState(null)
    setPreviewError(null)
    if (livekit.isConnected || livekit.isConnecting) {
      await livekit.disconnect()
    }
  }, [livekit])

  const toggleMute = useCallback(async () => {
    if (!livekit.isConnected) return
    await livekit.toggleMicrophone()
  }, [livekit])

  const selectVoiceState = useCallback(
    (nextState) => {
      if (livekit.isConnected || livekit.isConnecting) return
      setPreviewState(nextState)
      if (nextState === VOICE_STATES.ERROR) {
        setPreviewError('Voice transport unavailable. Check microphone or connection settings.')
      } else {
        setPreviewError(null)
      }
    },
    [livekit.isConnected, livekit.isConnecting]
  )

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
    messages: transcript.messages,
    isMuted,
    errorMessage,
    verifiedAppointment,
    isConnected: livekit.isConnected,
    isConnecting: livekit.isConnecting,
    isMicrophoneEnabled: livekit.isMicrophoneEnabled,
    isRemoteAudioPlaying: livekit.isRemoteAudioPlaying,
    remoteParticipantCount: livekit.remoteParticipantCount,
    startSession,
    endSession,
    resetToIdle,
    toggleMute,
    selectVoiceState,
    confirmVerifiedAppointment,
    dismissAppointment,
    setMessages: transcript.setMessages,
    clearTranscript: transcript.clearTranscript,
  }
}
