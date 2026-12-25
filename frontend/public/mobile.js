(()=>{
 const get=n=>document.getElementById('mobile'+n)
 const panel=get('Panel'),address=get('Address')
 let timer,busy=false,generation=0
 function display(s){
  const enabled=!!s.url
  get('Open').classList.toggle('linked',enabled)
  get('Open').querySelector('span').textContent=s.peer?'Bağlı':enabled?'Kod hazır':'Telefon'
  get('Live').hidden=!enabled;get('Setup').hidden=enabled
  get('Url').textContent=s.url||''
  get('Hash').textContent=s.sha256||''
  get('Code').textContent=s.code||''
  get('Peer').textContent=s.peer?'Bağlı telefon · '+s.peer:'Telefondan bu adrese git ve kodu gir.'
  get('Time').textContent=enabled?(s.peer?'Oturum':'Kod')+' · '+Math.floor(s.seconds/60)+' dk '+s.seconds%60+' sn':''
  if(!enabled){
   const old=address.value
   address.replaceChildren(...s.interfaces.map(x=>new Option(x.name+' · '+x.ip,x.ip)))
   if(s.interfaces.some(x=>x.ip===old))address.value=old
   get('Start').disabled=!s.interfaces.length
   if(!s.interfaces.length)get('Info').textContent='Uygun özel IPv4 ağı yok.'
  }
  clearTimeout(timer)
  if(enabled)timer=setTimeout(()=>action('status'),panel.open?2500:10000)
 }
 async function action(op){
  if(busy)return
  const id=++generation
  if(op!=='status')busy=true
  clearTimeout(timer);get('Info').textContent=op==='start'?'Yerel HTTPS hazırlanıyor…':''
  try{
   let data
   if(op==='start'){
    get('Start').disabled=true
    const r=await fetch('/mobile/start',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({ip:address.value})})
    data=await r.json();if(!r.ok)throw Error(data.detail)
   }else{
    if(op==='stop')await api('/mobile/stop','POST')
    data=await api('/mobile/status','POST')
   }
   if(id===generation)display(data)
  }catch(e){get('Info').textContent=e.message;get('Start').disabled=false}
  finally{if(id===generation)busy=false}
 }
 get('Open').onclick=()=>{panel.showModal();action('status')}
 get('Close').onclick=()=>panel.close()
 get('Start').onclick=()=>action('start')
 get('Stop').onclick=()=>action('stop')
 action('status')
})()
