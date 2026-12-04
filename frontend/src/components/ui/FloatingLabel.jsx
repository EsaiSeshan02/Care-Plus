export function FloatingLabel({ className, children }) {
  return (
    <span className={className}>
      <span className="rounded-full bg-sky-100 px-3 py-1 text-xs font-semibold text-secondary">
        {children}
      </span>
    </span>
  )
}
