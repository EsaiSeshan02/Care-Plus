import { useState } from 'react'
import { ChevronDown, HelpCircle, Hospital } from 'lucide-react'
import { DEFAULT_CLINIC_PLACEHOLDERS } from '@/lib/site'

export function FacilitiesAndFaqSection({ clinicInfo, faqs = [] }) {
  const [openId, setOpenId] = useState(null)
  const facilities =
    clinicInfo?.facilities?.length > 0
      ? clinicInfo.facilities
      : DEFAULT_CLINIC_PLACEHOLDERS.facilities

  return (
    <section id="guidance" className="border-b border-slate-200 bg-surface py-16 sm:py-20">
      <div className="mx-auto grid max-w-7xl gap-12 px-4 sm:px-6 lg:grid-cols-12 lg:px-8">
        <div className="lg:col-span-5">
          <p className="text-xs font-bold uppercase tracking-wider text-primary">Clinic Facilities</p>
          <h2 className="mt-2 font-display text-3xl font-bold tracking-tight text-secondary">
            Patient comfort &amp; clinic amenities
          </h2>
          <p className="mt-3 text-sm leading-relaxed text-slate-600">
            Designed for smooth patient flow, accessibility for elderly visitors, and clear guidance before every visit.
          </p>

          <ul className="mt-6 space-y-3.5">
            {facilities.map((facility, idx) => (
              <li
                key={facility.title || idx}
                className="flex items-start gap-3 rounded-xl border border-slate-200 bg-white p-4"
              >
                <span className="grid size-9 shrink-0 place-items-center rounded-lg bg-sky-50 text-primary">
                  <Hospital className="size-4" aria-hidden="true" />
                </span>
                <div>
                  <h3 className="text-sm font-bold text-secondary">
                    {typeof facility === 'string' ? facility : facility.title}
                  </h3>
                  {typeof facility === 'object' && facility.description && (
                    <p className="mt-1 text-xs leading-relaxed text-slate-600">{facility.description}</p>
                  )}
                </div>
              </li>
            ))}
          </ul>
        </div>

        <div className="lg:col-span-7">
          <div className="flex items-center gap-2 text-primary">
            <HelpCircle className="size-4" aria-hidden="true" />
            <p className="text-xs font-bold uppercase tracking-wider">Patient Guidance &amp; FAQs</p>
          </div>
          <h2 className="mt-2 font-display text-3xl font-bold tracking-tight text-secondary">
            Frequently asked questions
          </h2>

          {faqs.length === 0 ? (
            <div className="mt-6 rounded-2xl border border-dashed border-slate-300 bg-white p-6 text-sm text-slate-600">
              Approved patient FAQs have not yet been configured in the clinic knowledge base. You can ask the Care Plus Virtual Receptionist for live doctor and appointment information.
            </div>
          ) : (
            <div className="mt-6 space-y-3">
              {faqs.map((faq) => {
                const expanded = openId === faq.id
                return (
                  <div
                    key={faq.id}
                    className="overflow-hidden rounded-xl border border-slate-200 bg-white"
                  >
                    <button
                      type="button"
                      onClick={() => setOpenId(expanded ? null : faq.id)}
                      aria-expanded={expanded}
                      className="flex w-full cursor-pointer items-center justify-between gap-4 px-5 py-4 text-left text-sm font-semibold text-secondary hover:bg-slate-50"
                    >
                      <span>{faq.question}</span>
                      <ChevronDown
                        className={`size-4 shrink-0 text-slate-400 transition-transform ${
                          expanded ? 'rotate-180' : ''
                        }`}
                        aria-hidden="true"
                      />
                    </button>
                    {expanded && (
                      <div className="border-t border-slate-100 px-5 py-4 text-sm leading-relaxed text-slate-600">
                        {faq.answer}
                      </div>
                    )}
                  </div>
                )
              })}
            </div>
          )}
        </div>
      </div>
    </section>
  )
}
