(() => {
  const by=id=>document.getElementById(id)
  const panel=by('study'),output=by('studyOutput'),status=by('studyStatus'),files=by('studyFiles')
  const actions=[...panel.querySelectorAll('[data-mode]')]
  let report='', generation=0
  function graph(data){
    const svg=document.createElementNS('http://www.w3.org/2000/svg','svg')
    svg.setAttribute('viewBox','0 0 500 310')
    svg.setAttribute('aria-hidden','true')
    output.append(svg)
    function shape(tag,attrs){
      const node=document.createElementNS(svg.namespaceURI,tag)
      for(const [key,val] of Object.entries(attrs))node.setAttribute(key,val)
      svg.append(node)
      return node
    }
    const coords=data.nodes.map((_,i,all)=>{
      const t=2*Math.PI*i/all.length
      return all.length===1?[250,155]:[250+185*Math.cos(t),155+120*Math.sin(t)]
    })
    for(const e of data.edges){
      const [x1,y1]=coords[e.a],[x2,y2]=coords[e.b]
      shape('line',{x1,y1,x2,y2,stroke:'var(--accent)','stroke-width':1+e.weight*8,opacity:.6})
    }
    coords.forEach(([cx,cy],i)=>{
      shape('circle',{cx,cy,r:24,fill:'var(--tint)',stroke:'var(--accent)'})
      shape('text',{x:cx,y:cy+6,'text-anchor':'middle',fill:'var(--text)'}).textContent=i+1
    })
    const rows=data.nodes.map((n,i)=>(i+1)+'. '+n.name+' · '+n.topics.join(', '))
    rows.push('','Ortak terimler · Metin benzerliği')
    if(!data.edges.length)rows.push('Seçimde ortak terim bağlantısı yok.')
    for(const e of data.edges)rows.push((e.a+1)+' ↔ '+(e.b+1)+'   %'+Math.round(e.weight*100)+' · '+e.terms.join(', '))
    add(output,'pre',rows.join('\n'))
    return rows
  }
  function render(data,mode,title,query){
    const lines=[title,query,'']
    add(output,'h3',title)
    if(mode==='graph') lines.push(...graph(data))
    if(data.answer){
      add(output,'pre',data.answer)
      lines.push(data.answer,'')
    }
    if(data.sources.length){
      add(output,'h3','Kaynak kesitleri')
      lines.push('Kaynak kesitleri')
      data.sources.forEach((r,i)=>{
        const label='['+(i+1)+'] '+r.name+' · '+r.location+' / '+r.part
        const item=add(output,'details','')
        item.open=mode==='search'
        add(item,'summary',label)
        add(item,'p',r.text)
        lines.push(label,r.text,'')
      })
    }
    report=lines.join('\n')
    files.hidden=false
  }
  async function post(path,body){
    const res=await fetch('/research/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
    if(!res.ok){
      const data=await res.json().catch(()=>({}))
      throw Error(typeof data.detail==='string'?data.detail:'İşlem tamamlanamadı.')
    }
    return res
  }
  by('openStudy').onclick=()=>{
    by('studyCount').textContent=selected.size+' belge seçildi · 1–6 belge seç. Karşılaştırma için en az iki belge gerekir.'
    status.textContent='Arama ve kaynaklı yanıt için metin gir. Özet, karşılaştırma ve raporda konu isteğe bağlıdır.'
    actions.forEach(b=>b.disabled=!selected.size||selected.size>6||(b.dataset.mode==='compare'&&selected.size<2))
    panel.showModal()
  }
  by('studyClose').onclick=()=>panel.close()
  panel.onclose=()=>{
    generation++
    report=''
    by('studyQuery').value=''
    output.replaceChildren()
    files.hidden=true
  }
  for(const button of actions)button.onclick=async()=>{
    const token=++generation, mode=button.dataset.mode
    const query=mode==='graph'?'':by('studyQuery').value.trim()
    actions.forEach(b=>b.disabled=true)
    output.replaceChildren()
    files.hidden=true
    status.textContent='Seçilen belgeler yerelde inceleniyor…'
    try{
      const data=await (await post('run',{ids:[...selected],mode,query})).json()
      if(token!==generation)return
      render(data,mode,button.textContent,query)
      status.textContent=mode==='graph'?'Çizgiler ortak terimleri gösterir. Kalınlık benzerlikle artar.':
        'Sonuçlar seçilen kesitlerle sınırlıdır. Kaynak numaralarını aşağıdaki metinlerle karşılaştır.'
    }catch(e){if(token===generation)status.textContent=e.message}
    finally{if(token===generation)actions.forEach(b=>b.disabled=b.dataset.mode==='compare'&&selected.size<2)}
  }
  for(const button of files.querySelectorAll('button'))button.onclick=async()=>{
    const kind=button.dataset.kind
    button.disabled=true
    try{
      const blob=await (await post('export/'+kind,{text:report})).blob()
      const link=document.createElement('a')
      link.href=URL.createObjectURL(blob)
      link.download='LocAI-rapor.'+kind
      link.click()
      setTimeout(()=>URL.revokeObjectURL(link.href),30000)
    }catch(e){status.textContent=e.message}
    finally{button.disabled=false}
  }
})()
