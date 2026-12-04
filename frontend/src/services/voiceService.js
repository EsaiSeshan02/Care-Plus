/**
 * Voice Receptionist state definitions and capability detection.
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
    label: 'Ready',
    description: 'Press the microphone button to speak, or type directly in the chat panel anytime.',
    status: 'Text & Voice Ready',
    tone: 'idle',
  },
  [VOICE_STATES.CONNECTING]: {
    label: 'Connecting',
    description: 'Checking microphone permissions and connecting to the Care Plus receptionist.',
    status: 'Connecting',
    tone: 'busy',
  },
  [VOICE_STATES.LISTENING]: {
    label: 'Listening',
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
    status: 'Disconnected',
    tone: 'off',
  },
  [VOICE_STATES.ERROR]: {
    label: 'Voice Fallback',
    description: 'Voice could not start on this browser or microphone. Please type below — the same receptionist answers.',
    status: 'Text Fallback Active',
    tone: 'error',
  },
}

export function getSpeechRecognitionConstructor() {
  if (typeof window === 'undefined') return null
  return window.SpeechRecognition || window.webkitSpeechRecognition || null
}

export function isBrowserVoiceSupported() {
  return Boolean(getSpeechRecognitionConstructor())
}

export function isSpeechSynthesisSupported() {
  return typeof window !== 'undefined' && 'speechSynthesis' in window
}
