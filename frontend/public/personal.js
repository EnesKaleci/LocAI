(() => {
  const el = id => document.getElementById(id)
  const box = el('styleBox'), tone = el('styleTone'), learn = el('styleLearn')
  const save = el('styleSave'), status = el('styleStatus')
  let version = 0, loadedProject = null
  async function sync(write=false){
    if (write && loadedProject !== activeProject) return sync()
    const project = activeProject, token = ++version
    el('styleProject').textContent = 'Proje · ' + (project || 'Genel')
    save.disabled = tone.disabled = learn.disabled = true
    status.textContent = 'Yerel hafıza açılıyor…'
    if (!write) { tone.value=''; learn.checked=false }
    try {
      const res = await fetch('/recall/style?save='+write,{
        method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({project,tone:tone.value,learn:learn.checked})
      })
      if (!res.ok) throw Error()
      const data = await res.json()
      if (version !== token || project !== activeProject) return
      loadedProject = project
      tone.value=data.tone
      learn.checked=data.learn
      status.textContent = (write?'Kaydedildi. ':'') + (data.learn ?
        'Son 80 mesajından öğrenilenler · '+(data.rules.join(' · ') || 'Henüz tekrarlanan tercih yok') :
        'Otomatik öğrenme kapalı.')
      save.disabled = tone.disabled = learn.disabled = false
    } catch {
      if (version === token) {
        status.textContent='Tercihlere erişilemedi. Paneli yeniden aç.'
        if (write) save.disabled = tone.disabled = learn.disabled = false
      }
    }
  }
  box.ontoggle=()=>{ if (box.open) sync() }
  el('mem').addEventListener('close',()=>{box.open=false;version++})
  el('projectChoice').addEventListener('change',()=>{box.open=false;version++})
  save.onclick=()=>sync(true)
})()
