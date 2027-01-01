// StatusPill — member/backend status label.
export default function StatusPill({status}){ const ok=status==='Ready'||status==='connected'; return <span className={`pill ${ok?'pill-ok':''}`}>{status}</span> }
