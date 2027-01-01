// From Uiverse.io by Nawsome - https://uiverse.io/Nawsome/slimy-tiger-93
// MIT License, Copyright (c) Nawsome
//
// Loader — StartPilot's shared loading indicator (five orange squares
// chasing each other). Use wherever the app is genuinely waiting:
// cofounder chat replies, report/research/marketing generation, list
// loading and document uploads. Sizes: sm (inline in a card/message),
// md (default, original Uiverse size), lg (full-section waits).
// Styles live in src/styles/loader.css, scoped under .sp-loader so the
// generic Uiverse class/id names cannot collide with existing styles;
// squares are spans (not ids) so several loaders can render at once.
export default function Loader({ label = 'Loading…', size = 'md', className = '' }) {
  return (
    <div
      className={`sp-loader-wrap sp-loader-wrap--${size}${className ? ` ${className}` : ''}`}
      role="status"
      aria-live="polite"
      aria-label={label || 'Loading'}
    >
      <div className="sp-loader" aria-hidden="true">
        {[1, 2, 3, 4, 5].map((n) => (
          <span key={n} className={`sp-loader__square sp-loader__square--${n}`} />
        ))}
      </div>
      {label && <p className="sp-loader__label">{label}</p>}
    </div>
  )
}
