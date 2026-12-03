import { Menu, Building2 } from 'lucide-react'
import { Avatar, AvatarFallback } from '@/components/ui/avatar'
import { Badge } from '@/components/ui/badge'
import { CLINIC_PROFILE } from '@/services/sampleData'

export function Header({ pageTitle, pageSubtitle, onOpenMobileMenu }) {
  const { name: clinicName, operatorPlaceholder } = CLINIC_PROFILE

  return (
    <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-slate-200/80 bg-white/95 px-4 backdrop-blur-sm sm:px-6 lg:px-8">
      <div className="flex items-center gap-3">
        <button
          type="button"
          onClick={onOpenMobileMenu}
          className="inline-flex h-9 w-9 items-center justify-center rounded-xl border border-slate-200 bg-white text-slate-600 hover:bg-slate-50 hover:text-slate-900 lg:hidden"
          aria-label="Open navigation menu"
        >
          <Menu className="h-5 w-5" />
        </button>

        <div>
          <h1 className="font-display text-base font-semibold text-slate-900 sm:text-lg">
            {pageTitle}
          </h1>
          {pageSubtitle && (
            <p className="hidden text-xs text-slate-500 sm:block">{pageSubtitle}</p>
          )}
        </div>
      </div>

      <div className="flex items-center gap-3 sm:gap-4">
        {/* CarePlus Clinic identity */}
        <div className="hidden items-center gap-2 rounded-full border border-slate-200 bg-slate-50/80 px-3 py-1.5 sm:flex">
          <Building2 className="h-3.5 w-3.5 text-teal-600" />
          <span className="text-xs font-medium text-slate-700">{clinicName}</span>
          <Badge variant="teal" className="px-1.5 py-0 text-[10px]">
            Active
          </Badge>
        </div>

        {/* User avatar placeholder */}
        <div className="flex items-center gap-2.5 pl-1">
          <div className="hidden text-right md:block">
            <p className="text-xs font-medium text-slate-800">
              {operatorPlaceholder.name}
            </p>
            <p className="text-[11px] text-slate-500">
              {operatorPlaceholder.role}
            </p>
          </div>
          <Avatar className="h-9 w-9 border-slate-200">
            <AvatarFallback>{operatorPlaceholder.initials}</AvatarFallback>
          </Avatar>
        </div>
      </div>
    </header>
  )
}
