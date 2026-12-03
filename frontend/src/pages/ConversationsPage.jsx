import { RecentConversationsList } from '@/components/conversations/RecentConversationsList'
import { TranscriptPanel } from '@/components/conversations/TranscriptPanel'
import { SAMPLE_CONVERSATIONS } from '@/services/sampleData'

export function ConversationsPage({ selectedConversationId, onSelectConversation }) {
  const activeConversation =
    SAMPLE_CONVERSATIONS.find((c) => c.id === selectedConversationId) ||
    SAMPLE_CONVERSATIONS[0]

  return (
    <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
      <div className="lg:col-span-5">
        <RecentConversationsList
          conversations={SAMPLE_CONVERSATIONS}
          selectedId={activeConversation?.id}
          onSelectConversation={(conv) => onSelectConversation(conv.id)}
        />
      </div>

      <div className="lg:col-span-7">
        <TranscriptPanel
          title={
            activeConversation
              ? `${activeConversation.patientName} — ${activeConversation.intent}`
              : 'Conversation Transcript'
          }
          subtitle={
            activeConversation
              ? `${activeConversation.dateLabel} at ${activeConversation.timestamp} · ${activeConversation.doctor}`
              : 'Select a conversation to view transcript'
          }
          messages={activeConversation ? activeConversation.messages : []}
          badgeLabel="Sample Transcript"
        />
      </div>
    </div>
  )
}
