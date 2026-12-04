# Care-Plus | VoxMate AI

**An AI-powered conversational voice agent for clinic appointment management.**

VoxMate AI is a real-time AI voice receptionist designed for CarePlus Clinic. It enables patients to interact with a virtual receptionist using natural voice conversations instead of navigating traditional booking forms.

The agent is designed to answer clinic-related questions, assist with appointment management, and provide a smooth conversational experience.

## Key Features

- **Real-Time Voice Interaction:** Communicate naturally with the AI receptionist.
- **Speech-to-Text:** Convert patient speech into text.
- **AI-Powered Responses:** Understand patient requests and generate contextual responses.
- **Appointment Booking:** Assist patients with booking appointments.
- **Appointment Management:** Support appointment rescheduling and cancellation.
- **Clinic FAQs:** Answer questions about clinic information, doctors, services, and policies.
- **Conversation Transcripts:** Display conversations between patients and the AI agent.

## Technology Stack

### Frontend
- React
- Vite
- JavaScript
- Tailwind CSS
- LiveKit Client SDK

### Backend & AI
- Python
- Flask
- LiveKit Agents
- Deepgram (Speech-to-Text)
- LLM Integration
- Cartesia (Text-to-Speech)

### Database
- PostgreSQL

## How It Works

1. The patient starts a voice conversation through the web application.
2. The frontend captures microphone audio and connects to a LiveKit room.
3. The backend AI agent processes the audio using speech recognition.
4. The AI understands the patient's request and responds conversationally.
5. For appointment operations, the backend interacts with the database.
6. The agent communicates the result to the patient through voice.

## Project Goals

- Make clinic appointment management more accessible.
- Reduce the need for manual receptionist interactions.
- Provide natural, conversational patient experiences.
- Handle appointment workflows reliably and securely.

## Team

- **Esai Seshan**
- **Akash Nadar**

---

Built as part of the **GDG on Campus VCET Mini Hackathon**.