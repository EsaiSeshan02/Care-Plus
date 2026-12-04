/**
<<<<<<< HEAD
 * Default editable placeholder content shown only when database records
 * have not yet been populated by clinic administration.
 */

export const CLINIC_PROFILE = {
  name: 'Care Plus',
  department: 'Outpatient & Multi-Specialty Care',
  agentName: 'Care Plus Receptionist',
  agentSubtitle: 'Digital Reception & Appointment Desk',
}
=======
 * Clearly identified sample data for UI preview and layout development.
 * Kept separate from future backend/API service integrations.
 */

export const CLINIC_PROFILE = {
  name: 'CarePlus Clinic',
  department: 'Outpatient & Primary Care',
  agentName: 'VoxMate Receptionist',
  agentSubtitle: '24/7 Patient Triage & Appointment Desk',
  operatorPlaceholder: {
    name: 'Dr. Elena Vance',
    role: 'Clinic Coordinator',
    initials: 'EV',
  },
}

export const SAMPLE_CONVERSATIONS = [
  {
    id: 'sample-conv-101',
    isSample: true,
    patientName: 'Maya Lin',
    patientPhone: '(555) 234-8910',
    intent: 'Appointment Scheduling',
    doctor: 'Dr. Marcus Chen',
    timestamp: '10:24 AM',
    dateLabel: 'Today',
    duration: '02:18',
    outcome: 'Appointment Confirmed',
    messages: [
      {
        id: 'm-1',
        speaker: 'ai',
        text: 'Good morning, thank you for calling CarePlus Clinic. I am VoxMate, your virtual receptionist. How can I assist you today?',
        timestamp: '10:24 AM',
      },
      {
        id: 'm-2',
        speaker: 'patient',
        text: 'Hi, I would like to book a follow-up visit with Dr. Marcus Chen sometime this Thursday morning.',
        timestamp: '10:24 AM',
      },
      {
        id: 'm-3',
        speaker: 'ai',
        text: 'I can help with that. Dr. Chen has availability this Thursday at 9:30 AM and 11:15 AM. Which time works better for you?',
        timestamp: '10:25 AM',
      },
      {
        id: 'm-4',
        speaker: 'patient',
        text: '9:30 AM works great, thank you.',
        timestamp: '10:25 AM',
      },
      {
        id: 'm-5',
        speaker: 'ai',
        text: 'You are all set for Thursday at 9:30 AM with Dr. Marcus Chen. Your booking reference is CP-4821.',
        timestamp: '10:26 AM',
      },
    ],
  },
  {
    id: 'sample-conv-102',
    isSample: true,
    patientName: 'David Alvarez',
    patientPhone: '(555) 871-4402',
    intent: 'Prescription Refill Inquiry',
    doctor: 'Dr. Priya Nair',
    timestamp: '09:45 AM',
    dateLabel: 'Today',
    duration: '01:52',
    outcome: 'Routed to Pharmacy Desk',
    messages: [
      {
        id: 'm-201',
        speaker: 'ai',
        text: 'Hello, you have reached CarePlus Clinic. How may I direct your call?',
        timestamp: '09:45 AM',
      },
      {
        id: 'm-202',
        speaker: 'patient',
        text: 'I need to check if my blood pressure prescription refill was sent to Oakwood Pharmacy.',
        timestamp: '09:45 AM',
      },
      {
        id: 'm-203',
        speaker: 'ai',
        text: 'I will note your refill request for Dr. Priya Nair’s care team and transfer you to our pharmacy coordination desk.',
        timestamp: '09:46 AM',
      },
    ],
  },
  {
    id: 'sample-conv-103',
    isSample: true,
    patientName: 'Hannah Brooks',
    patientPhone: '(555) 603-1194',
    intent: 'Clinic Hours & Lab Prep',
    doctor: 'General Reception',
    timestamp: 'Yesterday',
    dateLabel: 'Yesterday',
    duration: '01:14',
    outcome: 'Information Provided',
    messages: [
      {
        id: 'm-301',
        speaker: 'ai',
        text: 'Welcome to CarePlus Clinic. How can I help you today?',
        timestamp: '4:12 PM',
      },
      {
        id: 'm-302',
        speaker: 'patient',
        text: 'Do I need to fast before my 8:00 AM blood panel tomorrow?',
        timestamp: '4:12 PM',
      },
      {
        id: 'm-303',
        speaker: 'ai',
        text: 'For a standard fasting lipid and glucose panel, please avoid food and beverages other than water for 8 to 12 hours prior to your visit.',
        timestamp: '4:13 PM',
      },
    ],
  },
]

export const DEFAULT_ACTIVE_TRANSCRIPT = [
  {
    id: 'live-1',
    speaker: 'ai',
    text: 'Hello! I am VoxMate, the AI voice receptionist for CarePlus Clinic. Tap the microphone when you are ready to begin.',
    timestamp: 'Just now',
  },
]
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
