// Local storage helpers — single place for keys.
const PREFIX = 'startpilot:'
export const store = {
  get(key, fallback=null){ try{ const v=localStorage.getItem(PREFIX+key); return v?JSON.parse(v):fallback }catch{ return fallback } },
  set(key,value){ try{ localStorage.setItem(PREFIX+key, JSON.stringify(value)) }catch{} },
  remove(key){ try{ localStorage.removeItem(PREFIX+key) }catch{} },
  clearAll(){ try{ Object.keys(localStorage).filter(k=>k.startsWith(PREFIX)).forEach(k=>localStorage.removeItem(k)) }catch{} },
  exportAll(){ const out={}; try{ Object.keys(localStorage).filter(k=>k.startsWith(PREFIX)).forEach(k=>{try{out[k]=JSON.parse(localStorage.getItem(k))}catch{out[k]=localStorage.getItem(k)}}) }catch{} return out },
}
export const getProjectId = () => store.get('projectId','demo-project')
export const setProjectId = (id) => store.set('projectId', id || 'demo-project')
