import * as React from 'react'
import { Slot } from '@radix-ui/react-slot'
import { cva } from 'class-variance-authority'
import { cn } from '@/lib/utils'

const buttonVariants = cva(
<<<<<<< HEAD
  'inline-flex items-center justify-center gap-2 whitespace-nowrap rounded-lg text-sm font-semibold transition-colors duration-150 outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2 focus-visible:ring-offset-white disabled:pointer-events-none disabled:opacity-45 cursor-pointer select-none',
  {
    variants: {
      variant: {
        default: 'bg-primary text-white shadow-sm hover:bg-primary-dark active:scale-[0.99]',
        secondary: 'bg-secondary text-white shadow-sm hover:bg-slate-800 active:scale-[0.99]',
        teal: 'bg-teal text-white shadow-sm hover:bg-teal-dark active:scale-[0.99]',
        emergency: 'bg-emergency text-white shadow-sm hover:bg-red-700 active:scale-[0.99]',
        outline:
          'border border-slate-300 bg-white text-slate-800 hover:border-primary hover:bg-sky-50 hover:text-secondary active:scale-[0.99]',
        ghost: 'text-slate-700 hover:bg-slate-100 hover:text-secondary',
      },
      size: {
        default: 'h-10 px-4',
        sm: 'h-8 px-3 text-xs',
        lg: 'h-12 px-6 text-base',
        icon: 'size-10',
=======
  'inline-flex items-center justify-center gap-2.5 whitespace-nowrap rounded-full text-sm font-medium transition-all duration-200 outline-none focus-visible:ring-2 focus-visible:ring-ember focus-visible:ring-offset-2 focus-visible:ring-offset-obsidian disabled:pointer-events-none disabled:opacity-40 cursor-pointer select-none',
  {
    variants: {
      variant: {
        default: 'bg-cream text-obsidian hover:bg-white active:scale-[0.98]',
        accent: 'bg-ember text-obsidian font-semibold hover:bg-ember-soft active:scale-[0.98]',
        outline:
          'border border-white/15 bg-transparent text-cream hover:border-ember/60 hover:bg-white/[0.04] active:scale-[0.98]',
        ghost: 'text-sand hover:bg-white/5 hover:text-cream',
      },
      size: {
        default: 'h-10 px-5',
        sm: 'h-8 px-3.5 text-xs',
        lg: 'h-12 px-6',
        icon: 'size-11',
>>>>>>> 4a6854183914f1b88009528af2b7f36a04f0a6a6e1948a95671d4ce2848cb4fd
      },
    },
    defaultVariants: { variant: 'default', size: 'default' },
  }
)

const Button = React.forwardRef(function Button(
  { className, variant, size, asChild = false, ...props },
  ref
) {
  const Comp = asChild ? Slot : 'button'
  return <Comp ref={ref} className={cn(buttonVariants({ variant, size }), className)} {...props} />
})

export { Button, buttonVariants }
