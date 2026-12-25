(() => {
  const el = name => document.getElementById(name)
  const panel = el('agentsPanel'), jobs = el('agJobs'), goal = el('agGoal')
  const error = el('agError'), delay = el('agDelay')
  let timer, generation = 0

  function draw(rows) {
    const active = new Set(rows.map(row => row.id))
    for (const node of [...jobs.children]) if (!active.has(node.id)) node.remove()
    if (!rows.length) add(jobs,'p','Görev sırası boş.')
    for (const row of rows.slice().reverse()) {
      let card = el(row.id)
      if (!card) {
        card = document.createElement('div')
        card.id = row.id
        jobs.prepend(card)
        add(card,'strong',row.goal)
        add(card,'p','')
        add(card,'button','')
      }
      card.querySelector('p').textContent = row.state + ' · ' + row.steps.length + '/4' +
        (row.state === 'Bekliyor' ? ' · ' + new Date(row.due*1000).toLocaleString('tr-TR') : '')
      const action = card.querySelector('button')
      action.textContent = row.running ? 'İptal et' : 'Sil'
      action.onclick = async () => {
        action.disabled = true
        try { await api('/agents/remove/'+row.id,'POST'); refresh() }
        catch (e) { error.textContent = e.message }
        finally { action.disabled = false }
      }
      for (const step of row.steps.slice(card.querySelectorAll('details').length)) {
        const details = add(card,'details','')
        details.open = step.label === 'Sonuç'
        add(details,'summary',step.label + (step.clipped ? ' · Uzunluk sınırı' : ''))
        add(details,'pre',step.text)
      }
    }
  }
  async function refresh() {
    const id = ++generation
    clearTimeout(timer)
    if (!panel.open || document.hidden) return
    try {
      const rows = await api('/agents/list','POST')
      if (id === generation) draw(rows)
    } catch (e) { if (id === generation) error.textContent = e.message }
    if (id === generation) timer = setTimeout(refresh,3000)
  }
  el('agRun').onclick = async () => {
    if (!goal.value.trim()) return goal.focus()
    if (!delay.reportValidity()) return
    el('agRun').disabled = true
    error.textContent = ''
    try {
      const response = await fetch('/agents/queue',{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({goal:goal.value.trim(),mode:el('agMode').value,delay:Number(delay.value)})})
      if (!response.ok) {
        const {detail} = await response.json()
        throw Error(typeof detail==='string' ? detail : 'Görev bilgilerini kontrol et.')
      }
      goal.value = ''
      refresh()
    } catch (e) { error.textContent = e.message }
    finally { el('agRun').disabled = false }
  }
  el('agentsOpen').onclick = () => { panel.showModal(); goal.focus(); refresh() }
  el('agClose').onclick = () => panel.close()
  panel.addEventListener('close',() => { refresh(); jobs.replaceChildren(); error.textContent='' })
  document.addEventListener('visibilitychange',refresh)
})()
