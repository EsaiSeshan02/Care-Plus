import { Room, RoomEvent, Track } from 'livekit-client'

/**
 * LiveKit browser transport service for VoxMate AI.
 *
 * Environment variables:
 * - VITE_LIVEKIT_URL
 * - VITE_LIVEKIT_TOKEN_ENDPOINT
 * - VITE_LIVEKIT_TEST_TOKEN (development-only, read strictly when import.meta.env.DEV is true)
 */

export function getLiveKitConfig() {
  return {
    url: import.meta.env.VITE_LIVEKIT_URL || '',
    tokenEndpoint: import.meta.env.VITE_LIVEKIT_TOKEN_ENDPOINT || '',
    testToken: import.meta.env.DEV ? import.meta.env.VITE_LIVEKIT_TEST_TOKEN || '' : '',
  }
}

/**
 * Requests browser microphone permission via getUserMedia({ audio: true })
 * and immediately stops the temporary probe tracks.
 */
export async function ensureMicrophonePermission() {
  if (typeof navigator === 'undefined' || !navigator.mediaDevices?.getUserMedia) {
    throw new Error(
      'Microphone access is unavailable in this browser or requires a secure HTTPS context.'
    )
  }

  let stream = null
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true })
  } catch (err) {
    if (err?.name === 'NotAllowedError' || err?.name === 'PermissionDeniedError') {
      throw new Error(
        'Microphone permission was denied. Please allow microphone access in your browser settings and try again.'
      )
    }
    if (err?.name === 'NotFoundError' || err?.name === 'DevicesNotFoundError') {
      throw new Error(
        'No microphone device was detected. Connect a microphone and try again.'
      )
    }
    throw new Error(err?.message || 'Unable to access microphone.')
  } finally {
    if (stream) {
      stream.getTracks().forEach((track) => track.stop())
    }
  }
}

/**
 * Resolves a LiveKit access token and server URL from:
 * 1. Explicit `token` / `url` overrides,
 * 2. `import.meta.env.VITE_LIVEKIT_TEST_TOKEN` (development-only, takes priority over backend endpoint),
 * 3. A custom configurable `tokenProvider` function, or
 * 4. `VITE_LIVEKIT_TOKEN_ENDPOINT` (when supplied by the Flask backend).
 */
export async function resolveLiveKitCredentials({ url, token, tokenProvider } = {}) {
  const config = getLiveKitConfig()
  let resolvedUrl = url || config.url
  let resolvedToken = token || ''

  const devTestToken = import.meta.env.DEV ? import.meta.env.VITE_LIVEKIT_TEST_TOKEN : ''

  if (!resolvedToken && devTestToken) {
    if (!resolvedUrl) {
      throw new Error(
        'LiveKit server URL is not configured. Set VITE_LIVEKIT_URL in your environment.'
      )
    }
    return { url: resolvedUrl, token: devTestToken }
  }

  if (!resolvedToken && typeof tokenProvider === 'function') {
    const result = await tokenProvider()
    if (typeof result === 'string') {
      resolvedToken = result
    } else if (result && typeof result === 'object') {
      resolvedToken = result.token || ''
      resolvedUrl = result.url || resolvedUrl
    }
  } else if (!resolvedToken && config.tokenEndpoint) {
    const response = await fetch(config.tokenEndpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
    })
    if (!response.ok) {
      throw new Error(`Unable to obtain session token (HTTP ${response.status}).`)
    }
    const data = await response.json()
    resolvedToken = data?.token || ''
    resolvedUrl = data?.url || resolvedUrl
  }

  if (!resolvedUrl) {
    throw new Error(
      'LiveKit server URL is not configured. Set VITE_LIVEKIT_URL in your environment.'
    )
  }

  if (!resolvedToken) {
    throw new Error(
      'LiveKit access token is unavailable. Configure VITE_LIVEKIT_TOKEN_ENDPOINT or provide a dev test token.'
    )
  }

  return { url: resolvedUrl, token: resolvedToken }
}

/**
 * Maps LiveKit connection errors to user-friendly messages.
 */
export function formatLiveKitError(err) {
  const raw = err?.message || ''
  const lower = raw.toLowerCase()

  if (lower.includes('401') || lower.includes('unauthorized') || lower.includes('expired') || lower.includes('invalid token')) {
    return 'Session token is invalid or expired. Please start a new conversation.'
  }
  if (lower.includes('failed to fetch') || lower.includes('network') || lower.includes('websocket')) {
    return 'Network error while connecting to the voice service. Check your connection and try again.'
  }
  return raw || 'Unable to connect to the LiveKit voice session.'
}

/**
 * Attaches a subscribed remote audio track to a DOM <audio> element,
 * monitors playback state, and tracks the node for deterministic cleanup.
 */
export function attachRemoteAudioTrack(
  track,
  participantIdentity,
  audioElementsMap,
  { onPlaybackStateChanged, onAudioPlaybackBlocked } = {}
) {
  if (!track || track.kind !== Track.Kind.Audio) return null

  const audioEl = track.attach()
  audioEl.autoplay = true
  audioEl.playsInline = true
  audioEl.dataset.voxmateRemoteAudio = participantIdentity || 'remote'

  const handlePlaying = () => onPlaybackStateChanged?.(true)
  const handleEndedOrPaused = () => onPlaybackStateChanged?.(false)

  audioEl.addEventListener('playing', handlePlaying)
  audioEl.addEventListener('pause', handleEndedOrPaused)
  audioEl.addEventListener('ended', handleEndedOrPaused)

  document.body.appendChild(audioEl)

  if (audioElementsMap) {
    audioElementsMap.set(audioEl, {
      participantIdentity,
      cleanupListeners: () => {
        audioEl.removeEventListener('playing', handlePlaying)
        audioEl.removeEventListener('pause', handleEndedOrPaused)
        audioEl.removeEventListener('ended', handleEndedOrPaused)
      },
    })
  }

  const playPromise = audioEl.play()
  if (playPromise && typeof playPromise.catch === 'function') {
    playPromise.catch((err) => {
      onPlaybackStateChanged?.(false)
      if (err?.name === 'NotAllowedError') {
        onAudioPlaybackBlocked?.(
          'Browser blocked automatic audio playback. Click anywhere on the page or retry.'
        )
      }
    })
  }

  return audioEl
}

/**
 * Detaches a remote audio track and removes its DOM <audio> elements.
 */
export function detachRemoteAudioTrack(track, audioElementsMap) {
  if (!track || track.kind !== Track.Kind.Audio) return
  const detached = track.detach()
  detached.forEach((el) => {
    const entry = audioElementsMap?.get(el)
    entry?.cleanupListeners?.()
    audioElementsMap?.delete(el)
    el.pause()
    el.srcObject = null
    el.remove()
  })
}

/**
 * Removes all tracked remote <audio> elements from the DOM.
 */
export function cleanupAllRemoteAudio(audioElementsMap) {
  if (!audioElementsMap) return
  audioElementsMap.forEach((entry, el) => {
    try {
      entry?.cleanupListeners?.()
      el.pause()
      el.srcObject = null
      el.remove()
    } catch {
      // Ignore cleanup errors on already-removed nodes
    }
  })
  audioElementsMap.clear()
}

/**
 * Creates a configured LiveKit Room instance and registers lifecycle callbacks.
 * Returns `{ room, cleanup }`.
 */
export function createLiveKitRoom({
  audioElementsMap,
  onConnectionStateChanged,
  onParticipantConnected,
  onParticipantDisconnected,
  onTrackSubscribed,
  onTrackUnsubscribed,
  onLocalTrackMutedChanged,
  onRemoteAudioPlaybackChanged,
  onAudioPlaybackBlocked,
  onActiveSpeakersChanged,
  onTranscriptionReceived,
  onDataReceived,
  onDisconnected,
} = {}) {
  const room = new Room({
    adaptiveStream: true,
    dynacast: true,
  })

  const handleConnectionStateChanged = (state) => {
    onConnectionStateChanged?.(state)
  }

  const handleParticipantConnected = (participant) => {
    onParticipantConnected?.(participant)
  }

  const handleParticipantDisconnected = (participant) => {
    if (audioElementsMap && participant?.identity) {
      audioElementsMap.forEach((entry, el) => {
        if (entry?.participantIdentity === participant.identity) {
          entry.cleanupListeners?.()
          el.pause()
          el.srcObject = null
          el.remove()
          audioElementsMap.delete(el)
        }
      })
    }
    onRemoteAudioPlaybackChanged?.(false)
    onParticipantDisconnected?.(participant)
  }

  const handleTrackSubscribed = (track, publication, participant) => {
    if (track.kind === Track.Kind.Audio) {
      attachRemoteAudioTrack(track, participant?.identity, audioElementsMap, {
        onPlaybackStateChanged: onRemoteAudioPlaybackChanged,
        onAudioPlaybackBlocked,
      })
    }
    onTrackSubscribed?.(track, publication, participant)
  }

  const handleTrackUnsubscribed = (track, publication, participant) => {
    if (track.kind === Track.Kind.Audio) {
      detachRemoteAudioTrack(track, audioElementsMap)
      if (!audioElementsMap || audioElementsMap.size === 0) {
        onRemoteAudioPlaybackChanged?.(false)
      }
    }
    onTrackUnsubscribed?.(track, publication, participant)
  }

  const handleTrackMuted = (publication, participant) => {
    if (participant?.isLocal && publication?.kind === Track.Kind.Audio) {
      onLocalTrackMutedChanged?.(true)
    }
  }

  const handleTrackUnmuted = (publication, participant) => {
    if (participant?.isLocal && publication?.kind === Track.Kind.Audio) {
      onLocalTrackMutedChanged?.(false)
    }
  }

  const handleActiveSpeakersChanged = (speakers) => {
    onActiveSpeakersChanged?.(speakers)
  }

  const handleTranscriptionReceived = (segments, participant, publication) => {
    onTranscriptionReceived?.(segments, participant, publication)
  }

  const handleDataReceived = (payload, participant, kind, topic) => {
    onDataReceived?.(payload, participant, kind, topic)
  }

  const handleDisconnected = (reason) => {
    cleanupAllRemoteAudio(audioElementsMap)
    onRemoteAudioPlaybackChanged?.(false)
    onDisconnected?.(reason)
  }

  room.on(RoomEvent.ConnectionStateChanged, handleConnectionStateChanged)
  room.on(RoomEvent.ParticipantConnected, handleParticipantConnected)
  room.on(RoomEvent.ParticipantDisconnected, handleParticipantDisconnected)
  room.on(RoomEvent.TrackSubscribed, handleTrackSubscribed)
  room.on(RoomEvent.TrackUnsubscribed, handleTrackUnsubscribed)
  room.on(RoomEvent.TrackMuted, handleTrackMuted)
  room.on(RoomEvent.TrackUnmuted, handleTrackUnmuted)
  room.on(RoomEvent.ActiveSpeakersChanged, handleActiveSpeakersChanged)
  room.on(RoomEvent.TranscriptionReceived, handleTranscriptionReceived)
  room.on(RoomEvent.DataReceived, handleDataReceived)
  room.on(RoomEvent.Disconnected, handleDisconnected)

  const cleanup = async () => {
    room.off(RoomEvent.ConnectionStateChanged, handleConnectionStateChanged)
    room.off(RoomEvent.ParticipantConnected, handleParticipantConnected)
    room.off(RoomEvent.ParticipantDisconnected, handleParticipantDisconnected)
    room.off(RoomEvent.TrackSubscribed, handleTrackSubscribed)
    room.off(RoomEvent.TrackUnsubscribed, handleTrackUnsubscribed)
    room.off(RoomEvent.TrackMuted, handleTrackMuted)
    room.off(RoomEvent.TrackUnmuted, handleTrackUnmuted)
    room.off(RoomEvent.ActiveSpeakersChanged, handleActiveSpeakersChanged)
    room.off(RoomEvent.TranscriptionReceived, handleTranscriptionReceived)
    room.off(RoomEvent.DataReceived, handleDataReceived)
    room.off(RoomEvent.Disconnected, handleDisconnected)
    cleanupAllRemoteAudio(audioElementsMap)
    await room.disconnect()
  }

  return { room, cleanup }
}
