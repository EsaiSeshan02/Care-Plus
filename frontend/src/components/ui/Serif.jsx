export function Serif({ className, children }) {
  return <em className={`font-serif font-normal italic ${className || ''}`}>{children}</em>
}
