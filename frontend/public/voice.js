const voice=(()=>{
 const mic=document.querySelector('#mic'),status=document.querySelector('#voiceStatus')
 const auto=document.querySelector('#autoSpeak'),send=document.querySelector('#send')
 const recognizer=document.querySelector('#recognizer')
 recognizer.value=localStorage.recognizer||'small'
 recognizer.onchange=()=>localStorage.recognizer=recognizer.value
 const input=document.querySelector('#audioInput'),pauseTime=document.querySelector('#pauseTime')
 pauseTime.value=localStorage.pauseTime||'1500'
 pauseTime.onchange=()=>localStorage.pauseTime=pauseTime.value
 input.onchange=()=>localStorage.audioInput=input.value
 async function devices(){
  try{
   const all=await navigator.mediaDevices.enumerateDevices()
   input.length=1
   for(const d of all)if(d.kind==='audioinput'&&d.deviceId&&d.deviceId!=='default'&&d.label)input.add(new Option(d.label,d.deviceId))
   input.value=localStorage.audioInput||''
   if(!input.value)input.selectedIndex=0
  }catch{}
 }
 devices()
 navigator.mediaDevices?.addEventListener('devicechange',devices)
 let call=null,play=null
 auto.checked=localStorage.autoSpeak==='true'
 auto.onchange=()=>{localStorage.autoSpeak=auto.checked;if(!auto.checked&&!call)stop()}
 function stop(){
  if(!play)return
  play.abort.abort()
  play.audio.pause()
  if(play.url)URL.revokeObjectURL(play.url)
  play.btn.textContent='Sesli oku'
  play=null
 }
 function end(message=''){
  const c=call
  call=null
  stop()
  if(c){
   c.abort.abort()
   clearTimeout(c.timer)
   c.stream?.getTracks().forEach(t=>t.stop())
   c.node?.disconnect()
   c.ctx?.close()
   mic.setAttribute('aria-pressed','false')
   mic.innerHTML=icon('audio-lines')+'Sesli sohbet';icons()
   box.readOnly=false
   send.disabled=false
  }
  status.textContent=message
 }
 function button(row,content){
  const btn=document.createElement('button')
  btn.className='listen';btn.textContent='Sesli oku';row.append(btn)
  btn.onclick=()=>{if(call||play?.btn===btn)end();else speak(btn,content,null)}
 }
 async function speak(btn,content,c){
  stop()
  const node=content.cloneNode(true)
  node.querySelectorAll('.katex-mathml').forEach(n=>n.remove())
  node.querySelectorAll('pre').forEach(n=>n.replaceWith(' Kod bloğu. '))
  const text=node.textContent.split('Belge kaynakları')[0].trim()
  if(!text){end();return}
  const job={btn,abort:new AbortController(),audio:new Audio()}
  play=job;btn.textContent='Durdur';status.textContent=c?'Yanıt seslendiriliyor…':''
  try{
   for(const chunk of text.match(/[\s\S]{1,2800}(?:\s|$)|[\s\S]{1,2800}/g)){
    const r=await fetch('/voice/speak',{method:'POST',signal:job.abort.signal,headers:{'Content-Type':'application/json'},body:JSON.stringify({text:chunk,engine:document.querySelector("#voiceEngine").value})})
    if(!r.ok)throw Error()
    const blob=await r.blob()
    if(play!==job)return
    job.url=URL.createObjectURL(blob)
    job.audio.src=job.url
    await new Promise((resolve,reject)=>{
     job.audio.onended=resolve;job.audio.onerror=reject
     job.abort.signal.addEventListener('abort',reject,{once:true})
     job.audio.play().catch(reject)
    })
    if(play!==job)return
    URL.revokeObjectURL(job.url)
   }
   stop()
   if(c&&call===c)listen(c)
  }catch{if(play===job)end('Ses oynatılamadı. Sesli oku düğmesiyle tekrar dene.')}
 }
 function listen(c){
  if(call!==c)return
  c.samples.fill(0,0,3840);c.n=3840;c.ready=false;c.voiced=0;c.last=0;c.noise=.002;c.listening=true
  c.stream.getAudioTracks()[0].enabled=true
  status.textContent='Mikrofon hazırlanıyor…'
 }
 function frame(c,data){
  if(call!==c||!c.listening)return
  // Buffer from the first frame, before displaying the ready indicator.
  if(!c.ready&&c.n>=5120){
   c.ready=true
   status.textContent='Dinliyorum · Konuşman bitince otomatik göndereceğim'
  }
  let power=0
  for(const s of data)power+=s*s
  const rms=Math.sqrt(power/data.length)
  const loud=rms>Math.max(c.talking ? .0035 : .005,Math.min(.018,c.noise*(c.talking?1.65:2.4)))
  if(!loud&&!c.voiced)c.noise=c.noise*.985+rms*.015
  // Keep a short pre-roll while waiting for speech.
  if(!c.voiced&&c.n>28800){c.samples.copyWithin(0,c.n-25600,c.n);c.n=25600}
  for(const s of data){
   if(c.n>=c.samples.length)break
   c.samples[c.n++]=Math.max(-1,Math.min(1,s))*32767
  }
  if(loud){c.voiced+=data.length;c.last=c.n}
  const pause=c.n-c.last
  if(c.voiced<2880&&pause>8800)c.voiced=0
  if(c.voiced>=2880){
   if(!c.talking){c.talking=true;status.textContent='Seni dinliyorum…'}
   if(pause>=Number(pauseTime.value)*16||c.n===c.samples.length)finish(c)
  }
 }
 async function finish(c){
  c.listening=false;c.talking=false
  c.stream.getAudioTracks()[0].enabled=false
  status.textContent='Konuşman yazıya çevriliyor…'
  try{
   const r=await fetch('/voice/listen?model='+recognizer.value,{method:'POST',signal:c.abort.signal,body:c.samples.subarray(0,c.n)})
   const data=await r.json()
   if(c!==call)return
   if(r.status===422){listen(c);return}
   if(!r.ok)throw Error(data.detail)
   if(!/[\p{L}\p{N}]/u.test(data.text)){listen(c);return}
   box.value=data.text.trim();resize()
   c.sending=true
   status.textContent='Yanıt hazırlanıyor…'
   document.querySelector('form').requestSubmit()
   c.sending=false
  }catch(e){if(call===c)end(e.message)}
 }
 mic.onclick=async()=>{
  if(call){end('Sesli sohbet sona erdi.');return}
  if(busy){status.textContent='Önce yanıtın bitmesini bekle.';return}
  if(box.value.trim()){status.textContent='Önce yazdığın mesajı gönder veya temizle.';return}
  stop()
  const c={samples:new Int16Array(480000),abort:new AbortController()}
  call=c;send.disabled=true;box.readOnly=true
  mic.setAttribute('aria-pressed','true');mic.innerHTML=icon('square')+'Bitir';icons()
  status.textContent='Mikrofon bekleniyor…'
  try{
   c.ctx=new AudioContext({sampleRate:16000})
   const ready=Promise.all([c.ctx.resume(),c.ctx.audioWorklet.addModule('/capture.js')])
   ready.catch(()=>{})
   if(c!==call)return
   c.stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true,noiseSuppression:true,autoGainControl:true,deviceId:{ideal:input.value||localStorage.audioInput||"default"}}})
   if(call!==c){c.stream.getTracks().forEach(t=>t.stop());return}
   await ready
   if(call!==c)return
   devices()
   c.stream.getAudioTracks()[0].onended=()=>{if(call===c)end('Mikrofon bağlantısı kesildi.')}
   c.node=new AudioWorkletNode(c.ctx,'capture')
   c.node.port.onmessage=({data})=>frame(c,data)
   c.ctx.createMediaStreamSource(c.stream).connect(c.node).connect(c.ctx.destination)
   listen(c)
  }catch(e){
   if(call===c)end(e.name==='NotAllowedError'?'Mikrofon izni verilmedi. Site ayarlarından izin ver.':'Mikrofon açılamadı. Giriş aygıtını kontrol et.')
  }
 }
 document.addEventListener('keydown',e=>{if(e.key==='Escape')end()})
 document.addEventListener('visibilitychange',()=>{if(document.hidden)end()})
 window.addEventListener('pagehide',()=>end())
 function resumeAfterNotice(text){
  const node=document.createElement('span')
  node.textContent=text
  speak(document.createElement('button'),node,call)
  status.textContent=text
 }
 return {resumeAfterNotice,announce(text){const node=document.createElement("span");node.textContent=text;speak(document.createElement("button"),node,null)},stop,end,button,get recording(){return call&&!call.sending},get turn(){return call},
  reply(content,ok,c){
   if(c&&c!==call)return
   if(!ok){if(c)end('Yanıt alınamadı. Sesli sohbet durdu.');return}
   if(c||auto.checked)speak(content.parentNode.querySelector('.listen'),content,c)
  }}
})()





