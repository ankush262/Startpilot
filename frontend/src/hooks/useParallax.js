// useParallax — gentle lerped mouse parallax. Sets CSS vars --px/--py (-1..1)
// on the element; children use transform: translate(calc(var(--px)*10px), ...).
import { useEffect, useRef } from 'react'

export default function useParallax(strength = 1) {
  const ref = useRef(null)
  useEffect(() => {
    const el = ref.current
    if (!el || matchMedia('(prefers-reduced-motion: reduce)').matches) return
    if (matchMedia('(pointer: coarse)').matches) return
    let tx = 0, ty = 0, x = 0, y = 0, raf, running = true
    const onMove = (e) => {
      const r = el.getBoundingClientRect()
      tx = ((e.clientX - r.left) / r.width - 0.5) * 2 * strength
      ty = ((e.clientY - r.top) / r.height - 0.5) * 2 * strength
    }
    const loop = () => {
      x += (tx - x) * 0.06; y += (ty - y) * 0.06
      el.style.setProperty('--px', x.toFixed(3))
      el.style.setProperty('--py', y.toFixed(3))
      if (running) raf = requestAnimationFrame(loop)
    }
    el.addEventListener('pointermove', onMove)
    raf = requestAnimationFrame(loop)
    return () => { running = false; cancelAnimationFrame(raf); el.removeEventListener('pointermove', onMove) }
  }, [strength])
  return ref
}
