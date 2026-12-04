export function PillButton({ className, children, ...props }) {
  const Comp = props.href ? 'a' : 'button'
  return (
    <Comp
      className={`inline-flex items-center gap-2 rounded-full bg-primary px-5 py-2.5 text-sm font-semibold text-white hover:bg-primary-dark ${className || ''}`}
      {...props}
    >
      {children}
    </Comp>
  )
}
