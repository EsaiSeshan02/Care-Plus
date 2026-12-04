<<<<<<< HEAD
export function Capabilities() {
  return null
=======
import { Serif } from '@/components/ui/Serif'
import { CAPABILITIES } from '@/lib/site'

function CapabilityCard({ number, title, description }) {
  return (
    <li className="group relative flex min-h-[300px] flex-col sm:min-h-[340px] overflow-hidden rounded-[22px] border border-line bg-surface p-7 transition-colors duration-500 hover:border-ember/40 focus-within:border-ember/40">
      <span
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 bg-linear-to-t from-ember/20 via-ember/[0.04] to-transparent opacity-0 transition-opacity duration-500 group-hover:opacity-100 group-focus-within:opacity-100"
      />
      <span className="relative text-sm tabular-nums text-dust transition-colors duration-500 group-hover:text-ember-soft">
        {number}
      </span>
      <h3 className="relative mt-12 text-balance sm:mt-16 text-[1.75rem] font-medium leading-[1.08] tracking-[-0.035em] text-cream">
        {title}
      </h3>
      <p className="relative mt-auto pt-10 text-sm leading-relaxed text-sand">{description}</p>
    </li>
  )
}

export function Capabilities() {
  return (
    <section id="capabilities" className="border-t border-line py-28 sm:py-36">
      <div className="mx-auto max-w-7xl px-5 sm:px-8">
        <div className="flex flex-col gap-6 md:flex-row md:items-end md:justify-between">
          <h2 className="text-[clamp(2.5rem,5.6vw,4.5rem)] font-medium leading-[1.02] tracking-[-0.045em] text-cream">
            What VoxMate
            <br />
            <Serif gradient className="text-[1.1em] leading-[0.98]">
              handles for you
            </Serif>
          </h2>
          <p className="max-w-xs text-pretty text-[15px] leading-relaxed text-sand md:pb-3">
            Four everyday jobs at the front desk, done by voice.
          </p>
        </div>

        <ul className="mt-16 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {CAPABILITIES.map((item) => (
            <CapabilityCard key={item.number} {...item} />
          ))}
        </ul>
      </div>
    </section>
  )
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
}
