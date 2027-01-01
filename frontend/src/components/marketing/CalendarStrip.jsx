// CalendarStrip — 7-day LinkedIn content ideas; click a day to load its hook.
export default function CalendarStrip({ ideas, onPick }) {
  return (
    <div className="cal-strip" role="list">
      {ideas.map((d) => (
        <button key={d.day} className="card cal-day" onClick={() => onPick(d)} role="listitem">
          <strong>{d.day}</strong>
          <span className="pill">{d.theme}</span>
          <p className="small">{d.hook}</p>
          <p className="muted small">{d.format} · {d.best_time_ist}</p>
        </button>
      ))}
    </div>
  )
}
