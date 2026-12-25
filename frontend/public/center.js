(() => {
  const by = id => document.getElementById(id)
  const panel = by('center'), sleep = by('ccSleep')
  const size = bytes => (bytes / 2**30).toLocaleString('tr-TR',{maximumFractionDigits:1}) + ' GiB'
  const capacity = pair => pair ? pair.map(size).join(' / ') : 'Veri yok'
  const duration = seconds => Math.floor(seconds/60) + ':' + String(seconds%60).padStart(2,'0')
  const metrics = [
    ['cpu','İşlemci','CPU'], ['ram','Bellek','RAM'],
    ['gpu','Grafik','GPU'], ['vram','Video belleği','VRAM']
  ].map(([key,title,unit]) => {
    const card = add(by('ccMetrics'),'div','')
    add(card,'small',title + ' · ' + unit)
    const value = add(card,'strong','—')
    const svg = document.createElementNS('http://www.w3.org/2000/svg','svg')
    svg.setAttribute('viewBox','0 0 200 44')
    svg.setAttribute('preserveAspectRatio','none')
    svg.setAttribute('aria-hidden','true')
    const line = document.createElementNS(svg.namespaceURI,'polyline')
    svg.append(line)
    card.append(svg)
    const note = add(card,'small','')
    const points = []
    return data => {
      if (!data) {
        points.length = 0
        line.removeAttribute('points')
        value.textContent = '—'
        note.textContent = ''
        return
      }
      const n = data[key]
      note.textContent = {cpu:'Tüm çekirdekler',ram:capacity(data.memory),gpu:data.card,vram:capacity(data.video)}[key]
      value.textContent = n == null ? '—' : '%' + Math.round(n)
      if (n == null) points.length = 0
      else points.push(n)
      if (points.length > 26) points.shift()
      line.setAttribute('points',points.map((x,i) => (199-(points.length-1-i)*7.9)+','+(42-x*.4)).join(' '))
    }
  })
  function row(parent,title,status,on){
    const el = add(parent,'div','')
    el.className = 'ccLine'
    add(el,'span',title)
    add(el,'small',status).classList.toggle('ccOn',on)
  }
  let timer, revision = 0, pending = false
  function refresh(){
    clearTimeout(timer)
    const token = ++revision
    if (!panel.open || document.hidden || pending) return
    async function poll(){
      try {
        const data = await api('/center/state','POST')
        if (token !== revision) return
        const {resources:r,status,busy} = data
        by('ccTime').textContent = new Date().toLocaleTimeString('tr-TR')
        by('ccModel').textContent = data.model || 'Yerel model motoru'
        by('ccState').textContent = busy ? 'İşlem sürüyor' : ({
          sleeping:'Uykuda · Mesaj gönderince uyanır', starting:'Başlatılıyor',
          ok:'Hazır · Uykuya kalan ' + duration(data.idle)
        }[status] || 'Motor kullanılamıyor')
        sleep.disabled = busy || status !== 'ok'
        by('ccDisk').textContent = size(r.free) + ' boş alan'
        metrics.forEach(draw => draw(r))
        const tasks = by('ccTasks'), modules = by('ccModules')
        tasks.replaceChildren()
        modules.replaceChildren()
        if (!data.tasks.length) add(tasks,'p','Henüz işlem yok. Sohbet ve görsel işlemleri burada görünecek.')
        for (const [name,time,state] of data.tasks)
          row(tasks,name,state+' · '+time.toFixed(1)+' sn',state==='İşleniyor')
        for (const [name,on] of data.modules) row(modules,name,on?'Açık':'Kapalı',on)
      } catch {
        if (token !== revision) return
        by('ccTime').textContent = 'Bağlantı kesildi'
        by('ccState').textContent = 'Son değerler gösteriliyor · Yeniden bağlanılıyor…'
        sleep.disabled = true
      }
      if (revision === token) timer = setTimeout(poll,2500)
    }
    poll()
  }
  sleep.onclick = async () => {
    pending = sleep.disabled = true
    refresh()
    by('ccError').textContent = ''
    try { await api('/center/sleep','POST') }
    catch (e) { by('ccError').textContent = e.message }
    finally { pending = false; refresh() }
  }
  function openCenter(){
    if (document.querySelector('dialog[open]')) return
    by('ccError').textContent = ''
    sleep.disabled = true
    metrics.forEach(draw => draw(null))
    for (const id of ['ccTime','ccState','ccTasks','ccModules','ccDisk']) by(id).replaceChildren()
    by('ccModel').textContent = 'Motor durumu alınıyor…'
    panel.showModal()
    refresh()
  }
  by('centerOpen').onclick = by('centerQuick').onclick = openCenter
  by('ccClose').onclick = () => panel.close()
  panel.addEventListener('close',refresh)
  document.addEventListener('visibilitychange',refresh)
  document.addEventListener('keydown',e => {
    if (e.ctrlKey && e.shiftKey && e.code === 'KeyL'){
      e.preventDefault()
      openCenter()
    }
  })
  panel.querySelectorAll('[data-target]').forEach(button => {
    button.onclick = () => { panel.close(); by(button.dataset.target).click() }
  })
})()
