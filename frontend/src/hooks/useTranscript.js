import { useState, useCallback } from 'react'

function formatTimestamp(date = new Date()) {
  return date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

/**
 * Centralized transcript state and LiveKit event handler for VoxMate AI.
 *
 * Starts empty before a conversation begins and supports:
 * - Partial & final transcript updates (deduplicated by segmentKey)
 * - LiveKit RoomEvent.TranscriptionReceived
 * - LiveKit RoomEvent.DataReceived JSON transcript payloads
 */
export function useTranscript(initialMessages = []) {
  const [messages, setMessages] = useState(initialMessages)

  const upsertMessage = useCallback(
    ({ segmentKey, speaker, speakerIdentity, text, timestamp, status = 'final' }) => {
      const trimmed = text?.trim()
      if (!trimmed) return

      setMessages((prev) => {
        if (segmentKey) {
          const existingIndex = prev.findIndex((msg) => msg.segmentKey === segmentKey)
          if (existingIndex !== -1) {
            const existing = prev[existingIndex]
            if (existing.text === trimmed && existing.status === status) {
              return prev
            }
            const next = [...prev]
            next[existingIndex] = {
              ...existing,
              text: trimmed,
              status,
              timestamp: timestamp || existing.timestamp,
            }
            return next
          }
        } else if (prev.length > 0) {
          const last = prev[prev.length - 1]
          if (last.speaker === speaker && last.text === trimmed && last.status === 'final') {
            return prev
          }
        }

        return [
          ...prev,
          {
            id: segmentKey || `msg-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
            segmentKey: segmentKey || null,
            speaker,
            speakerIdentity: speakerIdentity || (speaker === 'ai' ? 'voxmate-agent' : 'patient'),
            text: trimmed,
            timestamp: timestamp || formatTimestamp(),
            status,
          },
        ]
      })
    },
    []
  )

  /**
   * Handles LiveKit RoomEvent.TranscriptionReceived segments.
   * Supports both partial (interim) and finalized transcripts without duplicates.
   */
  const handleLiveKitTranscription = useCallback(
    (segments = [], participant) => {
      if (!Array.isArray(segments) || segments.length === 0) return

      const isLocal = Boolean(participant?.isLocal)
      const speaker = isLocal ? 'patient' : 'ai'
      const speakerIdentity =
        participant?.identity || (isLocal ? 'patient' : 'voxmate-agent')

      segments.forEach((seg) => {
        if (!seg?.text) return
        const segmentKey = seg.id ? `${speakerIdentity}:${seg.id}` : null
        upsertMessage({
          segmentKey,
          speaker,
          speakerIdentity,
          text: seg.text,
          status: seg.final === false ? 'partial' : 'final',
        })
      })
    },
    [upsertMessage]
  )

  /**
   * Handles LiveKit RoomEvent.DataReceived JSON transcript events
   * published by the Python backend agent:
   * { type: 'transcript', id?, speaker: 'patient' | 'ai', text, final?: boolean, timestamp? }
   */
  const handleLiveKitDataMessage = useCallback(
    (payload, participant) => {
      try {
        const raw =
          payload instanceof Uint8Array
            ? new TextDecoder().decode(payload)
            : typeof payload === 'string'
              ? payload
              : ''
        if (!raw) return

        const data = JSON.parse(raw)
        if (data?.type !== 'transcript' || !data?.text) return

        const speaker = data.speaker === 'patient' ? 'patient' : 'ai'
        const speakerIdentity =
          data.speakerIdentity || participant?.identity || (speaker === 'ai' ? 'voxmate-agent' : 'patient')
        const segmentKey = data.id ? `${speakerIdentity}:${data.id}` : null

        upsertMessage({
          segmentKey,
          speaker,
          speakerIdentity,
          text: data.text,
          timestamp: data.timestamp,
          status: data.final === false ? 'partial' : 'final',
        })
      } catch {
        // Ignore non-JSON or unrelated data-channel payloads
      }
    },
    [upsertMessage]
  )

  const clearTranscript = useCallback(() => {
    setMessages([])
  }, [])

  return {
    messages,
    setMessages,
    upsertMessage,
    handleLiveKitTranscription,
    handleLiveKitDataMessage,
    clearTranscript,
  }
}
