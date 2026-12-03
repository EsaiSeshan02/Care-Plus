/**
 * Voice Agent state definitions and frontend service boundary.
 *
 * NOTE: LiveKit, speech recognition (STT), and text-to-speech (TTS)
 * are intentionally deferred. Replace these stub helpers when integrating
 * the real-time voice transport layer.
 */

export const VOICE_STATES = {
  IDLE: 'idle',
  CONNECTING: 'connecting',
  LISTENING: 'listening',
  THINKING: 'thinking',
  SPEAKING: 'speaking',
  DISCONNECTED: 'disconnected',
  ERROR: 'error',
}

/**
 * `status` is the short connection label shown in the navigation and stage.
 * `tone` drives the status dot colour: idle | busy | live | off | error.
 */
export const VOICE_STATE_META = {
  [VOICE_STATES.IDLE]: {
    label: 'Idle',
    description: 'Tap the microphone to start a conversation.',
    status: 'Ready',
    tone: 'idle',
  },
  [VOICE_STATES.CONNECTING]: {
    label: 'Connecting',
    description: 'Opening a secure voice channel.',
    status: 'Connecting',
    tone: 'busy',
  },
  [VOICE_STATES.LISTENING]: {
    label: 'Listening',
    description: 'Go ahead, VoxMate is listening.',
    status: 'Connected',
    tone: 'live',
  },
  [VOICE_STATES.THINKING]: {
    label: 'Thinking',
    description: 'Working out the best answer.',
    status: 'Connected',
    tone: 'live',
  },
  [VOICE_STATES.SPEAKING]: {
    label: 'Speaking',
    description: 'VoxMate is replying.',
    status: 'Connected',
    tone: 'live',
  },
  [VOICE_STATES.DISCONNECTED]: {
    label: 'Disconnected',
    description: 'The conversation has ended. Tap the microphone to start again.',
    status: 'Disconnected',
    tone: 'off',
  },
  [VOICE_STATES.ERROR]: {
    label: 'Error',
    description: 'The voice connection failed. Check your microphone and network, then try again.',
    status: 'Connection error',
    tone: 'error',
  },
}

/**
 * Placeholder boundary for future voice session initialization.
 * Does not call any backend endpoint yet.
 */
export async function initializeVoiceSession() {
  return {
    connected: false,
    reason: 'Voice transport integration is deferred for this foundation build.',
  }
}
