import { useState } from 'react'
import { AppShell } from '@/components/layout/AppShell'
import { OverviewPage } from '@/pages/OverviewPage'
import { VoiceAgentPage } from '@/pages/VoiceAgentPage'
import { ConversationsPage } from '@/pages/ConversationsPage'
import { SettingsPage } from '@/pages/SettingsPage'
import { useVoiceAgent } from '@/hooks/useVoiceAgent'
import { SAMPLE_CONVERSATIONS } from '@/services/sampleData'
import './App.css'

const PAGE_METADATA = {
  overview: {
    title: 'Overview',
    subtitle: 'AI receptionist status, active voice desk, and recent clinic calls',
  },
  'voice-agent': {
    title: 'Voice Agent',
    subtitle: 'Interactive voice session console and live transcript',
  },
  conversations: {
    title: 'Conversations',
    subtitle: 'Review sample patient call logs and transcripts',
  },
  settings: {
    title: 'Settings',
    subtitle: 'CarePlus Clinic workspace and receptionist interface preferences',
  },
}

export function App() {
  const [activePage, setActivePage] = useState('overview')
  const [selectedConversationId, setSelectedConversationId] = useState(
    SAMPLE_CONVERSATIONS[0]?.id || null
  )

  const voiceAgent = useVoiceAgent()
  const currentMeta = PAGE_METADATA[activePage] || PAGE_METADATA.overview

  const handleInspectConversation = (conversation) => {
    setSelectedConversationId(conversation.id)
    setActivePage('conversations')
  }

  return (
    <AppShell
      activePage={activePage}
      onNavigate={setActivePage}
      pageTitle={currentMeta.title}
      pageSubtitle={currentMeta.subtitle}
    >
      {activePage === 'overview' && (
        <OverviewPage
          voiceAgent={voiceAgent}
          onInspectConversation={handleInspectConversation}
        />
      )}

      {activePage === 'voice-agent' && (
        <VoiceAgentPage voiceAgent={voiceAgent} />
      )}

      {activePage === 'conversations' && (
        <ConversationsPage
          selectedConversationId={selectedConversationId}
          onSelectConversation={setSelectedConversationId}
        />
      )}

      {activePage === 'settings' && <SettingsPage />}
    </AppShell>
  )
}

export default App
