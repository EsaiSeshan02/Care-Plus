import test from 'node:test'
import assert from 'node:assert/strict'
import {
  parseTokenResponse,
  resolveLiveKitCredentials,
} from './livekitService.js'

test('parseTokenResponse extracts FastAPI Envelope fields', () => {
  const futureIso = new Date(Date.now() + 600_000).toISOString()
  const parsed = parseTokenResponse({
    success: true,
    message: 'LiveKit session token generated',
    data: {
      server_url: 'wss://clinic.livekit.cloud',
      participant_token: 'fake.jwt.token',
      room_name: 'careplus-room-1',
      participant_identity: 'patient-abc',
      expires_at: futureIso,
    },
  })

  assert.equal(parsed.url, 'wss://clinic.livekit.cloud')
  assert.equal(parsed.token, 'fake.jwt.token')
  assert.equal(parsed.roomName, 'careplus-room-1')
  assert.equal(parsed.participantIdentity, 'patient-abc')
})

test('parseTokenResponse rejects expired tokens', () => {
  const pastIso = new Date(Date.now() - 60_000).toISOString()
  assert.throws(
    () =>
      parseTokenResponse({
        success: true,
        data: {
          server_url: 'wss://clinic.livekit.cloud',
          participant_token: 'expired.jwt',
          expires_at: pastIso,
        },
      }),
    /expired/i
  )
})

test('resolveLiveKitCredentials fetches token from backend endpoint', async () => {
  const mockFetch = async (endpoint, init) => {
    assert.equal(endpoint, '/api/v1/livekit/token')
    assert.equal(init.method, 'POST')
    return {
      ok: true,
      status: 200,
      async json() {
        return {
          success: true,
          data: {
            server_url: 'wss://clinic.livekit.cloud',
            participant_token: 'backend.jwt.token',
          },
        }
      },
    }
  }

  const creds = await resolveLiveKitCredentials({
    fetchImpl: mockFetch,
    configOverride: {
      url: '',
      tokenEndpoint: '/api/v1/livekit/token',
      hasExplicitTokenEndpoint: true,
      testToken: '',
      isDev: false,
    },
  })

  assert.equal(creds.url, 'wss://clinic.livekit.cloud')
  assert.equal(creds.token, 'backend.jwt.token')
})

test('resolveLiveKitCredentials surfaces authorization and server errors', async () => {
  const unauthFetch = async () => ({
    ok: false,
    status: 401,
    async json() {
      return { success: false, message: 'A valid API key is required' }
    },
  })

  await assert.rejects(
    () =>
      resolveLiveKitCredentials({
        fetchImpl: unauthFetch,
        configOverride: {
          url: '',
          tokenEndpoint: '/api/v1/livekit/token',
          hasExplicitTokenEndpoint: true,
          testToken: '',
          isDev: false,
        },
      }),
    /authorization failed/i
  )
})
