import { useState, useRef, useCallback, useEffect } from 'react'
import { ConnectionState } from 'livekit-client'
import { VOICE_STATES } from '@/services/voiceService'
import {
  ensureMicrophonePermission,
  resolveLiveKitCredentials,
  createLiveKitRoom,
  formatLiveKitError,
} from '@/services/livekitService'

/**
 * Reusable React hook for managing a LiveKit browser voice session.
 *
 * Exposes:
 * - connect(), disconnect(), toggleMicrophone()
 * - isConnected, isConnecting, isMicrophoneEnabled
 * - isRemoteAudioPlaying, remoteParticipantCount
 * - connectionError, connectionStatus
 */
export function useLiveKit({ onTranscriptionReceived, onDataReceived } = {}) {
  const [isConnected, setIsConnected] = useState(false)
  const [isConnecting, setIsConnecting] = useState(false)
  const [isMicrophoneEnabled, setIsMicrophoneEnabled] = useState(false)
  const [isRemoteAudioPlaying, setIsRemoteAudioPlaying] = useState(false)
  const [remoteParticipantCount, setRemoteParticipantCount] = useState(0)
  const [connectionError, setConnectionError] = useState(null)
  const [connectionStatus, setConnectionStatus] = useState(VOICE_STATES.IDLE)

  const roomRef = useRef(null)
  const cleanupRef = useRef(null)
  const audioElementsMapRef = useRef(new Map())
  const connectingLockRef = useRef(false)
  const disconnectOriginRef = useRef(null) // 'user' | 'unmount' | null
  const mountedRef = useRef(true)
  const micEnabledRef = useRef(false)
  const remoteSpeakingRef = useRef(false)

  const transcriptionCallbackRef = useRef(onTranscriptionReceived)
  const dataCallbackRef = useRef(onDataReceived)

  useEffect(() => {
    transcriptionCallbackRef.current = onTranscriptionReceived
  }, [onTranscriptionReceived])

  useEffect(() => {
    dataCallbackRef.current = onDataReceived
  }, [onDataReceived])

  const syncConnectedStatus = useCallback(() => {
    if (!mountedRef.current) return
    if (remoteSpeakingRef.current) {
      setConnectionStatus(VOICE_STATES.SPEAKING)
    } else if (!micEnabledRef.current) {
      setConnectionStatus(VOICE_STATES.MUTED)
    } else {
      setConnectionStatus(VOICE_STATES.LISTENING)
    }
  }, [])

  const teardownRoom = useCallback(async () => {
    const cleanup = cleanupRef.current
    cleanupRef.current = null
    roomRef.current = null
    remoteSpeakingRef.current = false
    micEnabledRef.current = false
    if (cleanup) {
      await cleanup()
    }
  }, [])

  const connect = useCallback(
    async (options = {}) => {
      if (connectingLockRef.current || isConnected) return false

      connectingLockRef.current = true
      disconnectOriginRef.current = null
      setConnectionError(null)
      setIsConnecting(true)
      setConnectionStatus(VOICE_STATES.REQUESTING_MICROPHONE)

      try {
        // 1. Request microphone permission on user click
        await ensureMicrophonePermission()
        if (!mountedRef.current) return false

        // 2. Resolve LiveKit URL & token and open room
        setConnectionStatus(VOICE_STATES.CONNECTING)
        const { url, token } = await resolveLiveKitCredentials(options)
        if (!mountedRef.current) return false

        const { room, cleanup } = createLiveKitRoom({
          audioElementsMap: audioElementsMapRef.current,
          onConnectionStateChanged: (state) => {
            if (!mountedRef.current) return
            if (state === ConnectionState.Connecting || state === ConnectionState.Reconnecting) {
              setIsConnecting(true)
              setConnectionStatus(VOICE_STATES.CONNECTING)
            } else if (state === ConnectionState.Connected) {
              setIsConnecting(false)
              setIsConnected(true)
              syncConnectedStatus()
            }
          },
          onParticipantConnected: () => {
            if (!mountedRef.current) return
            setRemoteParticipantCount(room.remoteParticipants.size)
          },
          onParticipantDisconnected: () => {
            if (!mountedRef.current) return
            setRemoteParticipantCount(room.remoteParticipants.size)
          },
          onLocalTrackMutedChanged: (muted) => {
            if (!mountedRef.current) return
            micEnabledRef.current = !muted
            setIsMicrophoneEnabled(!muted)
            syncConnectedStatus()
          },
          onRemoteAudioPlaybackChanged: (playing) => {
            if (!mountedRef.current) return
            remoteSpeakingRef.current = playing
            setIsRemoteAudioPlaying(playing)
            syncConnectedStatus()
          },
          onAudioPlaybackBlocked: (message) => {
            if (!mountedRef.current) return
            setConnectionError(message)
          },
          onActiveSpeakersChanged: (speakers) => {
            if (!mountedRef.current) return
            const remoteActive = speakers.some((participant) => !participant.isLocal)
            if (remoteActive !== remoteSpeakingRef.current) {
              remoteSpeakingRef.current = remoteActive
              setIsRemoteAudioPlaying(remoteActive)
              syncConnectedStatus()
            }
          },
          onTranscriptionReceived: (segments, participant, publication) => {
            transcriptionCallbackRef.current?.(segments, participant, publication)
          },
          onDataReceived: (payload, participant, kind, topic) => {
            dataCallbackRef.current?.(payload, participant, kind, topic)
          },
          onDisconnected: (reason) => {
            const origin = disconnectOriginRef.current || 'unexpected'
            console.info('[VoxMate LiveKit] Room disconnected', {
              origin,
              reason: reason ?? 'unknown',
            })
            if (!mountedRef.current) return
            remoteSpeakingRef.current = false
            micEnabledRef.current = false
            setIsConnected(false)
            setIsConnecting(false)
            setIsMicrophoneEnabled(false)
            setIsRemoteAudioPlaying(false)
            setRemoteParticipantCount(0)

            if (disconnectOriginRef.current === 'user' || disconnectOriginRef.current === 'unmount') {
              setConnectionStatus(VOICE_STATES.DISCONNECTED)
            } else {
              setConnectionError('Voice session disconnected unexpectedly.')
              setConnectionStatus(VOICE_STATES.ERROR)
            }
            disconnectOriginRef.current = null
          },
        })

        roomRef.current = room
        cleanupRef.current = cleanup

        await room.connect(url, token)
        await room.localParticipant.setMicrophoneEnabled(true)

        if (!mountedRef.current) {
          await cleanup()
          return false
        }

        micEnabledRef.current = true
        setIsConnected(true)
        setIsConnecting(false)
        setIsMicrophoneEnabled(true)
        setRemoteParticipantCount(room.remoteParticipants.size)
        setConnectionStatus(VOICE_STATES.LISTENING)
        return true
      } catch (err) {
        await teardownRoom()
        if (mountedRef.current) {
          setIsConnected(false)
          setIsConnecting(false)
          setIsMicrophoneEnabled(false)
          setIsRemoteAudioPlaying(false)
          setRemoteParticipantCount(0)
          setConnectionError(formatLiveKitError(err))
          setConnectionStatus(VOICE_STATES.ERROR)
        }
        return false
      } finally {
        connectingLockRef.current = false
      }
    },
    [isConnected, syncConnectedStatus, teardownRoom]
  )

  const disconnect = useCallback(async () => {
    disconnectOriginRef.current = 'user'
    await teardownRoom()
    if (mountedRef.current) {
      setIsConnected(false)
      setIsConnecting(false)
      setIsMicrophoneEnabled(false)
      setIsRemoteAudioPlaying(false)
      setRemoteParticipantCount(0)
      setConnectionError(null)
      setConnectionStatus(VOICE_STATES.DISCONNECTED)
    }
  }, [teardownRoom])

  const toggleMicrophone = useCallback(async () => {
    const room = roomRef.current
    if (!room || !isConnected) return false

    const nextEnabled = !micEnabledRef.current
    try {
      await room.localParticipant.setMicrophoneEnabled(nextEnabled)
      if (mountedRef.current) {
        micEnabledRef.current = nextEnabled
        setIsMicrophoneEnabled(nextEnabled)
        syncConnectedStatus()
      }
      return true
    } catch (err) {
      if (mountedRef.current) {
        setConnectionError(err?.message || 'Unable to update microphone state.')
      }
      return false
    }
  }, [isConnected, syncConnectedStatus])

  useEffect(() => {
    mountedRef.current = true
    return () => {
      mountedRef.current = false
      disconnectOriginRef.current = 'unmount'
      teardownRoom()
    }
  }, [teardownRoom])

  return {
    connect,
    disconnect,
    toggleMicrophone,
    isConnected,
    isConnecting,
    isMicrophoneEnabled,
    isRemoteAudioPlaying,
    remoteParticipantCount,
    connectionError,
    connectionStatus,
  }
}
