import { useCallback, useEffect, useState } from 'react'
import { AlertCircle, ShieldCheck, Trash2, X } from 'lucide-react'
import { Button } from '@/components/ui/button'
import {
  adminDeleteResource,
  adminGetResource,
  adminPostResource,
  adminPutResource,
  loginAccount,
  setAuthToken,
} from '@/services/api'

const TABS = [
  { id: 'doctors', label: 'Doctors & Slots' },
  { id: 'appointments', label: 'Appointments' },
  { id: 'clinic', label: 'Clinic Info' },
  { id: 'knowledge', label: 'KB & FAQs' },
  { id: 'handoffs', label: 'Handoffs' },
  { id: 'ops', label: 'Reminders & Privacy' },
]

export function AdminDashboard({
  open,
  onClose,
  currentUser,
  services = [],
  departments = [],
  clinicInfo,
  onUserAuthenticated,
  onCatalogMutated,
}) {
  const [tab, setTab] = useState('doctors')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [statusMsg, setStatusMsg] = useState('')
  const [busy, setBusy] = useState(false)

  const [doctors, setDoctors] = useState([])
  const [appointments, setAppointments] = useState([])
  const [knowledgeDocs, setKnowledgeDocs] = useState([])
  const [faqs, setFaqs] = useState([])
  const [handoffs, setHandoffs] = useState([])
  const [reminders, setReminders] = useState([])
  const [auditLogs, setAuditLogs] = useState([])

  const [newDoc, setNewDoc] = useState({
    full_name: '',
    qualification: 'MBBS, MD',
    specialization: 'General Medicine',
    start_time: '09:00',
    end_time: '17:00',
    available_days: 'Monday,Tuesday,Wednesday,Thursday,Friday',
    department_id: '',
    service_id: '',
  })
  const [slotGen, setSlotGen] = useState({
    doctor_id: '',
    service_id: '',
    start_date: new Date().toISOString().slice(0, 10),
    days: 7,
  })
  const [clinicForm, setClinicForm] = useState({
    opening_hours: '',
    phone: '',
    emergency_phone: '',
    address: '',
  })
  const [kbForm, setKbForm] = useState({
    title: '',
    source_key: '',
    category: 'policy',
    content: '',
  })

  const isStaff = Boolean(currentUser && ['staff', 'admin'].includes(currentUser.role))

  const loadAdminData = useCallback(async () => {
    if (!isStaff) return
    setError('')
    try {
      const [docs, appts, kb, faqList, hoff, rems, audits] = await Promise.all([
        adminGetResource('doctors'),
        adminGetResource('appointments'),
        adminGetResource('knowledge'),
        adminGetResource('faqs'),
        adminGetResource('handoffs'),
        adminGetResource('reminders'),
        adminGetResource('audit-logs'),
      ])
      setDoctors(docs || [])
      setAppointments(appts || [])
      setKnowledgeDocs(kb || [])
      setFaqs(faqList || [])
      setHandoffs(hoff || [])
      setReminders(rems || [])
      setAuditLogs(audits || [])
      if (docs?.[0]?.id) {
        setSlotGen((s) => ({
          ...s,
          doctor_id: s.doctor_id || docs[0].id,
          service_id: s.service_id || docs[0].service_ids?.[0] || services[0]?.id || '',
        }))
      }
    } catch (cause) {
      setError(cause.message)
    }
  }, [isStaff, services])

  useEffect(() => {
    if (open && clinicInfo) {
      setClinicForm({
        opening_hours: clinicInfo.opening_hours || '',
        phone: clinicInfo.phone || '',
        emergency_phone: clinicInfo.emergency_phone || '',
        address: clinicInfo.address || '',
      })
    }
    if (open && isStaff) {
      loadAdminData()
    }
  }, [open, isStaff, clinicInfo, loadAdminData])

  if (!open) return null

  async function handleStaffLogin(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      const data = await loginAccount({ email, password })
      if (!['staff', 'admin'].includes(data.user.role)) {
        setError('This account has patient permissions. Staff or Admin credentials are required.')
        return
      }
      setAuthToken(data.access_token)
      onUserAuthenticated(data.user, data.access_token)
      setPassword('')
    } catch (cause) {
      setError(cause.message)
    } finally {
      setBusy(false)
    }
  }

  async function handleAddDoctor(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setStatusMsg('')
    try {
      await adminPostResource('doctors', {
        full_name: newDoc.full_name,
        qualification: newDoc.qualification,
        specialization: newDoc.specialization,
        start_time: newDoc.start_time,
        end_time: newDoc.end_time,
        available_days: newDoc.available_days
          .split(',')
          .map((d) => d.trim())
          .filter(Boolean),
        ...(newDoc.department_id ? { department_id: newDoc.department_id } : {}),
        service_ids: newDoc.service_id ? [newDoc.service_id] : [],
      })
      setNewDoc((d) => ({ ...d, full_name: '' }))
      setStatusMsg('Doctor profile created.')
      await loadAdminData()
      if (onCatalogMutated) onCatalogMutated()
    } catch (cause) {
      setError(cause.message)
    } finally {
      setBusy(false)
    }
  }

  async function handleGenerateSlots(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setStatusMsg('')
    try {
      const res = await adminPostResource('time-slots/generate', {
        doctor_id: slotGen.doctor_id,
        service_id: slotGen.service_id,
        start_date: slotGen.start_date,
        days: Number(slotGen.days),
        timezone_offset: '+00:00',
        capacity: 1,
      })
      setStatusMsg(`Generated ${res.created} time slot(s).`)
      if (onCatalogMutated) onCatalogMutated()
    } catch (cause) {
      setError(cause.message)
    } finally {
      setBusy(false)
    }
  }

  async function handleSaveClinic(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setStatusMsg('')
    try {
      await adminPutResource('clinic', clinicForm)
      setStatusMsg('Clinic profile updated.')
      if (onCatalogMutated) onCatalogMutated()
    } catch (cause) {
      setError(cause.message)
    } finally {
      setBusy(false)
    }
  }

  async function handleAddKnowledge(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    setStatusMsg('')
    try {
      await adminPostResource('knowledge', kbForm)
      setKbForm({ title: '', source_key: '', category: 'policy', content: '' })
      setStatusMsg('Approved knowledge document added.')
      await loadAdminData()
    } catch (cause) {
      setError(cause.message)
    } finally {
      setBusy(false)
    }
  }

  async function handleTriggerReminders() {
    setBusy(true)
    setError('')
    try {
      const counts = await adminPostResource('reminders/process')
      setStatusMsg(`Processed ${counts.processed} due reminders (sent: ${counts.sent}, failed_unconfigured: ${counts.failed_unconfigured}).`)
      await loadAdminData()
    } catch (cause) {
      setError(cause.message)
    } finally {
      setBusy(false)
    }
  }

  async function handleRetentionPurge() {
    setBusy(true)
    setError('')
    try {
      const res = await adminPostResource('retention/purge')
      setStatusMsg(`Retention purge complete: ${res.conversations_deleted} expired conversations deleted.`)
      await loadAdminData()
    } catch (cause) {
      setError(cause.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Care Plus Staff Administration"
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 p-4 backdrop-blur-xs"
    >
      <div className="max-h-[90vh] w-full max-w-5xl overflow-y-auto rounded-2xl border border-slate-200 bg-white p-6 shadow-xl">
        <div className="flex items-center justify-between border-b border-slate-200 pb-4">
          <div className="flex items-center gap-2.5">
            <ShieldCheck className="size-5 text-primary" aria-hidden="true" />
            <div>
              <h2 className="font-display text-xl font-bold text-secondary">Care Plus Staff Administration</h2>
              <p className="text-xs text-slate-500">
                Role-gated management console for doctors, schedules, clinic KB, handoffs, and privacy logs
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close staff admin"
            className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100"
          >
            <X className="size-5" />
          </button>
        </div>

        {error && (
          <p role="alert" className="mt-4 flex items-center gap-2 rounded-lg bg-red-50 p-3 text-sm text-emergency">
            <AlertCircle className="size-4 shrink-0" aria-hidden="true" />
            <span>{error}</span>
          </p>
        )}
        {statusMsg && (
          <p role="status" className="mt-4 rounded-lg bg-emerald-50 p-3 text-sm font-medium text-teal-dark">
            {statusMsg}
          </p>
        )}

        {!isStaff ? (
          <form onSubmit={handleStaffLogin} className="mt-6 max-w-md space-y-4">
            <p className="text-sm text-slate-600">
              Sign in with a verified clinic staff or administrator account to access administrative controls.
            </p>
            <label className="block text-sm font-medium text-slate-700">
              Staff Email
              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </label>
            <label className="block text-sm font-medium text-slate-700">
              Password
              <input
                type="password"
                required
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
              />
            </label>
            <Button type="submit" disabled={busy}>
              {busy ? 'Authenticating…' : 'Sign In to Staff Admin'}
            </Button>
          </form>
        ) : (
          <div className="mt-5">
            <div className="flex flex-wrap gap-2 border-b border-slate-200 pb-3">
              {TABS.map((item) => (
                <Button
                  key={item.id}
                  type="button"
                  size="sm"
                  variant={tab === item.id ? 'default' : 'outline'}
                  onClick={() => setTab(item.id)}
                >
                  {item.label}
                </Button>
              ))}
            </div>

            {tab === 'doctors' && (
              <div className="mt-5 grid gap-6 lg:grid-cols-2">
                <form onSubmit={handleAddDoctor} className="space-y-3 rounded-xl border border-slate-200 bg-surface p-4">
                  <h3 className="text-sm font-bold text-secondary">Add Doctor Profile</h3>
                  <input
                    required
                    placeholder="Full Name (e.g. Dr. Asha Patel)"
                    value={newDoc.full_name}
                    onChange={(e) => setNewDoc((d) => ({ ...d, full_name: e.target.value }))}
                    className="block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                  />
                  <div className="grid grid-cols-2 gap-2">
                    <input
                      required
                      placeholder="Qualification"
                      value={newDoc.qualification}
                      onChange={(e) => setNewDoc((d) => ({ ...d, qualification: e.target.value }))}
                      className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                    />
                    <input
                      required
                      placeholder="Specialization"
                      value={newDoc.specialization}
                      onChange={(e) => setNewDoc((d) => ({ ...d, specialization: e.target.value }))}
                      className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-2">
                    <select
                      value={newDoc.department_id}
                      onChange={(e) => setNewDoc((d) => ({ ...d, department_id: e.target.value }))}
                      className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                    >
                      <option value="">Select Department</option>
                      {departments.map((dept) => (
                        <option key={dept.id} value={dept.id}>{dept.name}</option>
                      ))}
                    </select>
                    <select
                      value={newDoc.service_id}
                      onChange={(e) => setNewDoc((d) => ({ ...d, service_id: e.target.value }))}
                      className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                    >
                      <option value="">Link Service</option>
                      {services.map((svc) => (
                        <option key={svc.id} value={svc.id}>{svc.name}</option>
                      ))}
                    </select>
                  </div>
                  <Button type="submit" size="sm" disabled={busy}>Add Doctor</Button>
                </form>

                <form onSubmit={handleGenerateSlots} className="space-y-3 rounded-xl border border-slate-200 bg-surface p-4">
                  <h3 className="text-sm font-bold text-secondary">Generate Schedule Slots</h3>
                  <select
                    required
                    value={slotGen.doctor_id}
                    onChange={(e) => setSlotGen((s) => ({ ...s, doctor_id: e.target.value }))}
                    className="block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                  >
                    <option value="">Select Doctor</option>
                    {doctors.map((d) => (
                      <option key={d.id} value={d.id}>{d.full_name}</option>
                    ))}
                  </select>
                  <select
                    required
                    value={slotGen.service_id}
                    onChange={(e) => setSlotGen((s) => ({ ...s, service_id: e.target.value }))}
                    className="block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                  >
                    <option value="">Select Service</option>
                    {services.map((svc) => (
                      <option key={svc.id} value={svc.id}>{svc.name}</option>
                    ))}
                  </select>
                  <div className="grid grid-cols-2 gap-2">
                    <input
                      type="date"
                      value={slotGen.start_date}
                      onChange={(e) => setSlotGen((s) => ({ ...s, start_date: e.target.value }))}
                      className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                    />
                    <input
                      type="number"
                      min={1}
                      max={60}
                      value={slotGen.days}
                      onChange={(e) => setSlotGen((s) => ({ ...s, days: e.target.value }))}
                      className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                    />
                  </div>
                  <Button type="submit" size="sm" disabled={busy || !slotGen.doctor_id || !slotGen.service_id}>
                    Generate Slots
                  </Button>
                </form>

                <div className="lg:col-span-2 space-y-2">
                  <h3 className="text-sm font-bold text-secondary">Doctor Directory ({doctors.length})</h3>
                  {doctors.map((doc) => (
                    <div key={doc.id} className="flex items-center justify-between rounded-lg border border-slate-200 p-3 text-sm">
                      <div>
                        <span className="font-semibold text-secondary">{doc.full_name}</span> · {doc.specialization} ·{' '}
                        <span className="text-xs text-slate-600">{doc.start_time}–{doc.end_time} ({doc.availability_status})</span>
                      </div>
                      <Button
                        type="button"
                        size="sm"
                        variant="outline"
                        disabled={busy || !doc.is_active}
                        onClick={async () => {
                          await adminDeleteResource(`doctors/${doc.id}`)
                          await loadAdminData()
                          if (onCatalogMutated) onCatalogMutated()
                        }}
                      >
                        {doc.is_active ? 'Deactivate' : 'Inactive'}
                      </Button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {tab === 'appointments' && (
              <div className="mt-5 space-y-2">
                {appointments.map((appt) => (
                  <div key={appt.id} className="flex items-center justify-between rounded-lg border border-slate-200 p-3 text-sm">
                    <div>
                      <p className="font-semibold text-secondary">{appt.patient_name} — {appt.service_name || 'Consultation'}</p>
                      <p className="text-xs text-slate-600">{new Date(appt.starts_at).toLocaleString()} · {appt.status}</p>
                    </div>
                    {appt.status === 'confirmed' && (
                      <Button
                        type="button"
                        size="sm"
                        variant="emergency"
                        disabled={busy}
                        onClick={async () => {
                          await adminPostResource(`appointments/${appt.id}/cancel`)
                          await loadAdminData()
                          if (onCatalogMutated) onCatalogMutated()
                        }}
                      >
                        Cancel
                      </Button>
                    )}
                  </div>
                ))}
              </div>
            )}

            {tab === 'clinic' && (
              <form onSubmit={handleSaveClinic} className="mt-5 grid gap-4 sm:grid-cols-2">
                <label className="block text-sm font-medium text-slate-700">
                  Opening Hours
                  <input
                    value={clinicForm.opening_hours}
                    onChange={(e) => setClinicForm((f) => ({ ...f, opening_hours: e.target.value }))}
                    className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </label>
                <label className="block text-sm font-medium text-slate-700">
                  Reception Phone
                  <input
                    value={clinicForm.phone}
                    onChange={(e) => setClinicForm((f) => ({ ...f, phone: e.target.value }))}
                    className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </label>
                <label className="block text-sm font-medium text-slate-700">
                  Emergency Desk
                  <input
                    value={clinicForm.emergency_phone}
                    onChange={(e) => setClinicForm((f) => ({ ...f, emergency_phone: e.target.value }))}
                    className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </label>
                <label className="block text-sm font-medium text-slate-700">
                  Clinic Address
                  <input
                    value={clinicForm.address}
                    onChange={(e) => setClinicForm((f) => ({ ...f, address: e.target.value }))}
                    className="mt-1 block w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
                  />
                </label>
                <div className="sm:col-span-2">
                  <Button type="submit" disabled={busy}>Save Clinic Details</Button>
                </div>
              </form>
            )}

            {tab === 'knowledge' && (
              <div className="mt-5 grid gap-6 lg:grid-cols-2">
                <form onSubmit={handleAddKnowledge} className="space-y-3 rounded-xl border border-slate-200 bg-surface p-4">
                  <h3 className="text-sm font-bold text-secondary">Add Approved Knowledge Document</h3>
                  <input
                    required
                    placeholder="Document Title"
                    value={kbForm.title}
                    onChange={(e) => setKbForm((k) => ({ ...k, title: e.target.value }))}
                    className="block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                  />
                  <input
                    required
                    placeholder="Source Key (e.g. lab-prep)"
                    value={kbForm.source_key}
                    onChange={(e) => setKbForm((k) => ({ ...k, source_key: e.target.value }))}
                    className="block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                  />
                  <textarea
                    required
                    rows={4}
                    placeholder="Approved clinic policy or guide content..."
                    value={kbForm.content}
                    onChange={(e) => setKbForm((k) => ({ ...k, content: e.target.value }))}
                    className="block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
                  />
                  <Button type="submit" size="sm" disabled={busy}>Publish Approved Document</Button>
                </form>

                <div className="space-y-2">
                  <h3 className="text-sm font-bold text-secondary">
                    Published Knowledge ({knowledgeDocs.length} docs, {faqs.length} FAQs)
                  </h3>
                  {knowledgeDocs.map((doc) => (
                    <div key={doc.id} className="flex items-start justify-between rounded-lg border border-slate-200 p-3 text-xs">
                      <div>
                        <p className="font-bold text-secondary">{doc.title} ({doc.source_key})</p>
                        <p className="mt-1 text-slate-600 line-clamp-2">{doc.content}</p>
                      </div>
                      <button
                        type="button"
                        onClick={async () => {
                          await adminDeleteResource(`knowledge/${doc.id}`)
                          await loadAdminData()
                        }}
                        aria-label="Delete document"
                        className="ml-2 text-slate-400 hover:text-emergency"
                      >
                        <Trash2 className="size-4" />
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {tab === 'handoffs' && (
              <div className="mt-5 space-y-2">
                {handoffs.length === 0 ? (
                  <p className="text-sm text-slate-500">No patient handoff requests recorded.</p>
                ) : (
                  handoffs.map((h) => (
                    <div key={h.id} className="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 p-3 text-sm">
                      <div>
                        <p className="font-semibold text-secondary">{h.patient_name || 'Visitor'} · {h.status}</p>
                        <p className="text-xs text-slate-600">{h.reason}</p>
                      </div>
                      {h.status !== 'resolved' && (
                        <Button
                          type="button"
                          size="sm"
                          variant="outline"
                          disabled={busy}
                          onClick={async () => {
                            await adminPutResource(`handoffs/${h.id}`, { status: 'resolved' })
                            await loadAdminData()
                          }}
                        >
                          Mark Resolved
                        </Button>
                      )}
                    </div>
                  ))
                )}
              </div>
            )}

            {tab === 'ops' && (
              <div className="mt-5 space-y-4">
                <div className="flex flex-wrap gap-3">
                  <Button type="button" size="sm" onClick={handleTriggerReminders} disabled={busy}>
                    Process Due Reminders ({reminders.length})
                  </Button>
                  <Button type="button" size="sm" variant="outline" onClick={handleRetentionPurge} disabled={busy}>
                    Run Conversation Retention Purge
                  </Button>
                </div>
                <div className="space-y-1.5">
                  <h3 className="text-sm font-bold text-secondary">Recent Audit Trail</h3>
                  {auditLogs.slice(0, 12).map((log) => (
                    <div key={log.id} className="rounded-lg border border-slate-200 bg-surface px-3 py-2 text-xs text-slate-700">
                      <span className="font-semibold text-secondary">{log.action}</span> ({log.actor_role}) — {log.summary}{' '}
                      <span className="text-slate-400">· {new Date(log.created_at).toLocaleString()}</span>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
