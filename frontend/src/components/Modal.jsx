// Modal — simple accessible dialog.
export default function Modal({title,onClose,children}){
  return <div className="modal-back" role="dialog" aria-modal="true" aria-label={title} onClick={onClose}>
    <div className="card modal-card" style={{maxWidth:520,width:'100%'}} onClick={e=>e.stopPropagation()}>
      <div style={{display:'flex',justifyContent:'space-between',alignItems:'center'}}><h3>{title}</h3><button className="btn btn-ghost btn-sm" onClick={onClose}>Close</button></div>
      {children}
    </div></div>
}
