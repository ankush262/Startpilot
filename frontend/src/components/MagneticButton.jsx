// MagneticButton — primary CTA with a tiny magnetic pull toward the pointer.
// Renders an <a> when href is given, else a <button>. Pull is subtle (max ~6px).
import { useRef } from 'react'

export default function MagneticButton({ href, children, className = '', ...props }) {
  const ref = useRef(null)
  const onMove = (e) => {
    const el = ref.current; if (!el) return
    if (matchMedia('(pointer: coarse)').matches || matchMedia('(prefers-reduced-motion: reduce)').matches) return
    const r = el.getBoundingClientRect()
    el.style.setProperty('--mag-x', `${((e.clientX - r.left) / r.width - .5) * 10}px`)
    el.style.setProperty('--mag-y', `${((e.clientY - r.top) / r.height - .5) * 7 - 1}px`)
  }
  const reset = () => { const el = ref.current; if (el) { el.style.setProperty('--mag-x', '0px'); el.style.setProperty('--mag-y', '0px') } }
  const shared = { ref, className: `btn ${className}`, onPointerMove: onMove, onPointerLeave: reset, ...props }
  return href ? <a href={href} {...shared}>{children}</a> : <button {...shared}>{children}</button>
}
