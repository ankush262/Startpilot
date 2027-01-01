// Toast — transient confirmation message.
export default function Toast({message}){ return message ? <div className="toast glass" role="status">{message}</div> : null }
