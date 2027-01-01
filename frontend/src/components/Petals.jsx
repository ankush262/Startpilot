// Petals — blossom airflow, landing hero only. Pure CSS animation.
const PETALS=[{l:'8%',t:'18%',s:16,d:'0s'},{l:'16%',t:'62%',s:11,d:'1.6s'},{l:'84%',t:'22%',s:18,d:'.8s'},{l:'90%',t:'58%',s:12,d:'2.4s'},{l:'70%',t:'12%',s:9,d:'3s'},{l:'28%',t:'10%',s:10,d:'2s'}]
export default function Petals(){ return <>{PETALS.map((p,i)=><span key={i} className="petal" aria-hidden style={{left:p.l,top:p.t,width:p.s,height:p.s,animationDelay:p.d}}/>)}</> }
