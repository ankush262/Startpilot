// Logo — StartPilot rocket lockup recoloured to Warm Editorial
// (charcoal #1C1B19 + terracotta gradient). Assets in frontend/public/.
// variant: "full" (rocket + wordmark) | "mark" (rocket only).
export default function Logo({ variant = 'full', height = 34, className = '' }) {
  const src = variant === 'mark' ? '/logo-mark.png' : '/logo.png'
  return (
    <img
      src={src}
      alt="StartPilot"
      className={`sp-logo ${variant === 'mark' ? 'sp-logo-mark' : ''} ${className}`}
      style={{ height }}
      width={variant === 'mark' ? Math.round(height * 1.1) : Math.round(height * 4.24)}
      draggable="false"
    />
  )
}
