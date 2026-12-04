<<<<<<< HEAD
import { useCallback, useEffect, useState } from 'react'
=======
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
import { MotionConfig } from 'motion/react'
import { SiteNav } from '@/components/layout/SiteNav'
import { SiteFooter } from '@/components/layout/SiteFooter'
import { Hero } from '@/components/sections/Hero'
<<<<<<< HEAD
import { About } from '@/components/sections/About'
import { DoctorsSection } from '@/components/sections/DoctorsSection'
import { DepartmentsAndServices } from '@/components/sections/DepartmentsAndServices'
import { AppointmentsSection } from '@/components/sections/AppointmentsSection'
import { FacilitiesAndFaqSection } from '@/components/sections/FacilitiesAndFaqSection'
import { VoiceExperience } from '@/components/sections/VoiceExperience'
import { ContactAndEmergencySection } from '@/components/sections/ContactAndEmergencySection'
import { PatientPortalModal } from '@/components/portal/PatientPortalModal'
import { AdminDashboard } from '@/components/admin/AdminDashboard'
import { useVoiceAgent } from '@/hooks/useVoiceAgent'
import { getMyProfile, getServices, safeGetOptional, setAuthToken } from '@/services/api'

function todayInputValue() {
  const now = new Date()
  const local = new Date(now.getTime() - now.getTimezoneOffset() * 60_000)
  return local.toISOString().slice(0, 10)
}

const TOKEN_STORAGE_KEY = 'care_plus_auth_token'

export function App() {
  const voiceAgent = useVoiceAgent()
  const [services, setServices] = useState([])
  const [loadingServices, setLoadingServices] = useState(true)
  const [doctors, setDoctors] = useState([])
  const [loadingDoctors, setLoadingDoctors] = useState(true)
  const [departments, setDepartments] = useState([])
  const [clinicInfo, setClinicInfo] = useState(null)
  const [faqs, setFaqs] = useState([])

  const [selectedServiceId, setSelectedServiceId] = useState('')
  const [selectedDoctorId, setSelectedDoctorId] = useState('')
  const [selectedSlotId, setSelectedSlotId] = useState('')
  const [selectedDate, setSelectedDate] = useState(todayInputValue)
  const [refreshCounter, setRefreshCounter] = useState(0)

  const [currentUser, setCurrentUser] = useState(null)
  const [portalOpen, setPortalOpen] = useState(false)
  const [adminOpen, setAdminOpen] = useState(false)

  useEffect(() => {
    const saved = window.sessionStorage?.getItem(TOKEN_STORAGE_KEY)
    if (!saved) return
    setAuthToken(saved)
    getMyProfile()
      .then((user) => setCurrentUser(user))
      .catch(() => {
        setAuthToken(null)
        window.sessionStorage?.removeItem(TOKEN_STORAGE_KEY)
      })
  }, [])

  function handleUserAuthenticated(user, token) {
    setCurrentUser(user)
    if (token) {
      setAuthToken(token)
      window.sessionStorage?.setItem(TOKEN_STORAGE_KEY, token)
    }
  }

  function handleLogout() {
    setCurrentUser(null)
    setAuthToken(null)
    window.sessionStorage?.removeItem(TOKEN_STORAGE_KEY)
    setPortalOpen(false)
    setAdminOpen(false)
  }

  const loadCatalog = useCallback(() => {
    const controller = new AbortController()
    setLoadingServices(true)
    setLoadingDoctors(true)

    getServices({ signal: controller.signal })
      .then((items) => {
        setServices(items || [])
        setSelectedServiceId((curr) => curr || items?.[0]?.id || '')
      })
      .catch(() => {})
      .finally(() => {
        if (!controller.signal.aborted) setLoadingServices(false)
      })

    safeGetOptional('/clinic', { signal: controller.signal }).then((data) => {
      if (data) setClinicInfo(data)
    })
    safeGetOptional('/departments', { signal: controller.signal }).then((data) => {
      if (Array.isArray(data)) setDepartments(data)
    })
    safeGetOptional('/doctors', { signal: controller.signal })
      .then((data) => {
        if (Array.isArray(data)) setDoctors(data)
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoadingDoctors(false)
      })
    safeGetOptional('/faqs', { signal: controller.signal }).then((data) => {
      if (Array.isArray(data)) setFaqs(data)
    })

    return () => controller.abort()
  }, [refreshCounter])

  useEffect(() => loadCatalog(), [loadCatalog])

  return (
    <MotionConfig reducedMotion="user">
      <SiteNav
        clinicInfo={clinicInfo}
        currentUser={currentUser}
        onOpenPortal={() => setPortalOpen(true)}
        onOpenAdmin={() => setAdminOpen(true)}
      />
      <main id="main">
        <Hero
          clinicInfo={clinicInfo}
          doctorCount={doctors.length}
          serviceCount={services.length}
        />
        <About clinicInfo={clinicInfo} />
        <DoctorsSection
          doctors={doctors}
          loadingDoctors={loadingDoctors}
          onBookDoctor={(doctor) => {
            setSelectedDoctorId(doctor.id)
            if (doctor.service_ids?.length > 0) {
              setSelectedServiceId(doctor.service_ids[0])
            }
          }}
        />
        <DepartmentsAndServices
          departments={departments}
          services={services}
          loadingServices={loadingServices}
          onSelectService={(serviceId) => setSelectedServiceId(serviceId)}
        />
        <AppointmentsSection
          services={services}
          doctors={doctors}
          selectedServiceId={selectedServiceId}
          onServiceChange={setSelectedServiceId}
          selectedDoctorId={selectedDoctorId}
          onDoctorChange={setSelectedDoctorId}
          selectedSlotId={selectedSlotId}
          onSlotChange={setSelectedSlotId}
          selectedDate={selectedDate}
          onDateChange={setSelectedDate}
          currentUser={currentUser}
          onAppointmentMutated={() => setRefreshCounter((c) => c + 1)}
        />
        <FacilitiesAndFaqSection clinicInfo={clinicInfo} faqs={faqs} />
        <VoiceExperience
          voiceAgent={voiceAgent}
          services={services}
          selectedServiceId={selectedServiceId}
          selectedSlotId={selectedSlotId}
          currentUser={currentUser}
          onAppointmentMutated={() => setRefreshCounter((c) => c + 1)}
        />
        <ContactAndEmergencySection clinicInfo={clinicInfo} />
      </main>
      <SiteFooter clinicInfo={clinicInfo} />
      <PatientPortalModal
        open={portalOpen}
        onClose={() => setPortalOpen(false)}
        currentUser={currentUser}
        onUserAuthenticated={handleUserAuthenticated}
        onLogout={handleLogout}
        onAppointmentMutated={() => setRefreshCounter((c) => c + 1)}
      />
      <AdminDashboard
        open={adminOpen}
        onClose={() => setAdminOpen(false)}
        currentUser={currentUser}
        services={services}
        departments={departments}
        clinicInfo={clinicInfo}
        onUserAuthenticated={handleUserAuthenticated}
        onCatalogMutated={() => setRefreshCounter((c) => c + 1)}
      />
=======
import { VoiceExperience } from '@/components/sections/VoiceExperience'
import { About } from '@/components/sections/About'
import { Capabilities } from '@/components/sections/Capabilities'
import { useVoiceAgent } from '@/hooks/useVoiceAgent'

export function App() {
  const voiceAgent = useVoiceAgent()

  return (
    // Respect the visitor's reduced-motion setting for every animation below.
    <MotionConfig reducedMotion="user">
      <SiteNav voiceState={voiceAgent.voiceState} />
      <main id="main">
        <Hero />
        <VoiceExperience voiceAgent={voiceAgent} />
        <About />
        <Capabilities />
      </main>
      <SiteFooter />
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
    </MotionConfig>
  )
}

export default App
