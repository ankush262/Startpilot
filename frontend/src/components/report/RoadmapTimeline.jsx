// RoadmapTimeline — 30 / 60 / 90 day steps as a visual timeline at the
// top of the roadmap card; the detailed table stays in the markdown below.
const STEPS = [
  { days: '30', title: 'Validate', detail: '30 interviews + priced offer' },
  { days: '60', title: 'Pilot', detail: 'One community live, repeat use' },
  { days: '90', title: 'Decide', detail: 'Scale, pivot, or kill on evidence' },
]

export default function RoadmapTimeline() {
  return (
    <div className="roadmap" aria-label="30 60 90 day roadmap">
      {STEPS.map((s) => (
        <div className="road-step" key={s.days}>
          <div className="road-dot">{s.days}</div>
          <b>Days {s.days === '30' ? '1–30' : s.days === '60' ? '31–60' : '61–90'} · {s.title}</b>
          <span>{s.detail}</span>
        </div>
      ))}
    </div>
  )
}
