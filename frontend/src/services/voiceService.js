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

export const VOICE_STATE_META = {
  [VOICE_STATES.IDLE]: {
    label: 'Idle',
    description: 'Ready to start a voice reception session',
    badgeVariant: 'slate',
    dotClass: 'bg-slate-400',
  },
  [VOICE_STATES.CONNECTING]: {
    label: 'Connecting',
    description: 'Establishing secure session channel...',
    badgeVariant: 'blue',
    dotClass: 'bg-sky-500',
  },
  [VOICE_STATES.LISTENING]: {
    label: 'Listening',
    description: 'Receiving patient voice input',
    badgeVariant: 'teal',
    dotClass: 'bg-teal-500',
  },
  [VOICE_STATES.THINKING]: {
    label: 'Thinking',
    description: 'Processing clinic availability & intent...',
    badgeVariant: 'amber',
    dotClass: 'bg-amber-500',
  },
  [VOICE_STATES.SPEAKING]: {
    label: 'Speaking',
    description: 'VoxMate AI is responding',
    badgeVariant: 'teal',
    dotClass: 'bg-emerald-500',
  },
  [VOICE_STATES.DISCONNECTED]: {
    label: 'Disconnected',
    description: 'Session ended or transport unavailable',
    badgeVariant: 'slate',
    dotClass: 'bg-slate-400',
  },
  [VOICE_STATES.ERROR]: {
    label: 'Error',
    description: 'Unable to reach voice session service',
    badgeVariant: 'rose',
    dotClass: 'bg-rose-500',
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
