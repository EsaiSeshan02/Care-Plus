/** Navigation structure and editable default clinic placeholders. */

export const NAV_LINKS = [
  { id: 'home', label: 'Home' },
  { id: 'about', label: 'About Us' },
  { id: 'doctors', label: 'Our Doctors' },
  { id: 'departments', label: 'Departments' },
  { id: 'services', label: 'Services' },
  { id: 'appointments', label: 'Appointments' },
  { id: 'contact', label: 'Contact Us' },
  { id: 'virtual-receptionist', label: 'Virtual Receptionist' },
]

export const DEFAULT_CLINIC_PLACEHOLDERS = {
  name: 'Care Plus',
  tagline: 'Comprehensive Outpatient & Specialist Healthcare',
  introduction:
    'Care Plus is a patient-first medical clinic offering coordinated primary care, specialist consultations, diagnostics support, and an accessible digital reception desk.',
  mission:
    'To deliver attentive, timely, and transparent medical care where every patient feels heard, informed, and supported from check-in to follow-up.',
  vision:
    'A modern community healthcare center combining trusted clinical expertise with seamless digital appointment access for patients, families, and caregivers.',
  philosophy:
    'Clear communication, unhurried consultations, respectful coordination for elderly patients and families, and reliable scheduling without unnecessary waiting.',
  address: '[Editable Clinic Address — Configure in Clinic Admin]',
  phone: '[Editable Reception Phone — Configure in Clinic Admin]',
  emergencyPhone: '[Editable Emergency Helpline — Configure in Clinic Admin]',
  email: '[Editable Clinic Email — Configure in Clinic Admin]',
  openingHours: '[Editable Operating Hours — e.g., Mon–Sat, configure in Clinic Admin]',
  weeklyHolidays: '[Editable Weekly Holiday Schedule — Configure in Clinic Admin]',
  appointmentProcedure:
    'Select a department or consultation service, choose a verified open slot, and confirm your visit online or through the Care Plus Virtual Receptionist.',
  facilities: [
    {
      title: 'Outpatient Consultation Suites',
      description: 'Accessible, calm consultation rooms designed for comfort and privacy.',
    },
    {
      title: 'Diagnostic & Sample Collection',
      description: 'Coordinated laboratory and diagnostic preparation guidance prior to visits.',
    },
    {
      title: 'Accessible Patient Waiting Lounge',
      description: 'Senior-friendly seating, wheelchair access, and clear check-in assistance.',
    },
    {
      title: 'Digital Reception & Follow-Up Desk',
      description: 'Voice and text reception support for booking, rescheduling, and clinic enquiries.',
    },
  ],
}
