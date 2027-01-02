// Provenance — who/what produced a result, sources, confidence basis.
export default function Provenance({ data }) {
  const p=data?.provenance||data?.metadata; if(!p) return null
  const when=p.generated_at||p.completed_at
  return <p className="muted small">Provenance: {p.provider||'deterministic'}{p.model?` · ${p.model}`:''}
    {when?` · ${new Date(when).toLocaleString()}`:''}
    {p.profile_hash?` · profile ${p.profile_hash}`:''}
    {typeof p.sources_count==='number'?` · ${p.sources_count} source(s)`:''}
    <br/>{p.confidence_basis||'Confidence is a model estimate, not a measured probability.'}</p>
}
