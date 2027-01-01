// StatusPill — member/backend status with a soft pulse for live states.
export default function StatusPill({ status }) {
  const ok = status === 'Ready' || status === 'connected'
  const live = ok || status === 'Working'
  return (
    <span className={`pill ${ok ? 'pill-ok' : ''}`}>
      {live && <span className="pulse-dot" aria-hidden />}
      {status}
    </span>
  )
}
