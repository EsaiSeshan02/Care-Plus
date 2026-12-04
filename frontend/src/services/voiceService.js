/**
<<<<<<< HEAD
 * Voice Receptionist state definitions and capability detection.
=======
 * Voice Agent state definitions and frontend service boundary.
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
 */

export const VOICE_STATES = {
  IDLE: 'idle',
<<<<<<< HEAD
=======
  REQUESTING_MICROPHONE: 'requesting_microphone',
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
  CONNECTING: 'connecting',
  LISTENING: 'listening',
  THINKING: 'thinking',
  SPEAKING: 'speaking',
<<<<<<< HEAD
=======
  MUTED: 'muted',
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
  DISCONNECTED: 'disconnected',
  ERROR: 'error',
}

<<<<<<< HEAD
export const VOICE_STATE_META = {
  [VOICE_STATES.IDLE]: {
    label: 'Ready',
    description: 'Press the microphone button to speak, or type directly in the chat panel anytime.',
    status: 'Text & Voice Ready',
    tone: 'idle',
  },
  [VOICE_STATES.CONNECTING]: {
    label: 'Connecting',
    description: 'Checking microphone permissions and connecting to the Care Plus receptionist.',
=======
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
  [VOICE_STATES.REQUESTING_MICROPHONE]: {
    label: 'Microphone',
    description: 'Requesting microphone permission in your browser.',
    status: 'Allow mic',
    tone: 'busy',
  },
  [VOICE_STATES.CONNECTING]: {
    label: 'Connecting',
    description: 'Opening a secure voice channel.',
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    status: 'Connecting',
    tone: 'busy',
  },
  [VOICE_STATES.LISTENING]: {
    label: 'Listening',
<<<<<<< HEAD
    description: 'Speak clearly — the Care Plus receptionist is listening.',
    status: 'Listening',
    tone: 'live',
  },
  [VOICE_STATES.THINKING]: {
    label: 'Checking',
    description: 'Checking clinic information and live appointment availability.',
    status: 'Processing',
    tone: 'busy',
  },
  [VOICE_STATES.SPEAKING]: {
    label: 'Speaking',
    description: 'Care Plus receptionist is responding.',
    status: 'Speaking',
    tone: 'live',
  },
  [VOICE_STATES.DISCONNECTED]: {
    label: 'Ended',
    description: 'Voice session ended. Your conversation continues smoothly in text chat.',
=======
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
  [VOICE_STATES.MUTED]: {
    label: 'Muted',
    description: 'Your microphone is muted. Tap Unmute to speak.',
    status: 'Muted',
    tone: 'idle',
  },
  [VOICE_STATES.DISCONNECTED]: {
    label: 'Disconnected',
    description: 'The conversation has ended. Tap the microphone to start again.',
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    status: 'Disconnected',
    tone: 'off',
  },
  [VOICE_STATES.ERROR]: {
<<<<<<< HEAD
    label: 'Voice Fallback',
    description: 'Voice could not start on this browser or microphone. Please type below — the same receptionist answers.',
    status: 'Text Fallback Active',
=======
    label: 'Error',
    description: 'The voice connection failed. Check your microphone and network, then try again.',
    status: 'Connection error',
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    tone: 'error',
  },
}

<<<<<<< HEAD
export function getSpeechRecognitionConstructor() {
  if (typeof window === 'undefined') return null
  return window.SpeechRecognition || window.webkitSpeechRecognition || null
}

export function isBrowserVoiceSupported() {
  return Boolean(getSpeechRecognitionConstructor())
}

export function isSpeechSynthesisSupported() {
  return typeof window !== 'undefined' && 'speechSynthesis' in window
=======
/**
 * Placeholder boundary for future voice session initialization.
 */
export async function initializeVoiceSession() {
  return {
    connected: false,
    reason: 'Use useLiveKit / livekitService for LiveKit room connections.',
  }
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
}
