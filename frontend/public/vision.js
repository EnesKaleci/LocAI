(()=>{
 const by=id=>document.getElementById(id)
 const panel=by('vision'), preview=panel.querySelector('.preview'), video=panel.querySelector('video')
 const canvas=panel.querySelector('canvas'), mode=by('visionMode'), question=by('visionQuestion')
 const state=by('visionState'), answer=by('visionAnswer'), run=by('visionRun'), input=by('imageInput')
 let generation=0, stream, request, timer
 const stop=s=>s?.getTracks().forEach(track=>track.stop())
 function release(){
  clearTimeout(timer)
  stop(stream);stream=null;video.srcObject=null;video.hidden=true;by('takeFrame').hidden=true
 }
 function reset(message=''){
  generation++
  request?.abort();request=null;release()
  preview.hidden=canvas.hidden=run.disabled=answer.hidden=true
  canvas.width=canvas.height=1;answer.querySelector('pre').textContent=''
  state.textContent=message;question.value='';input.value=''
  mode.disabled=question.disabled=false
  mode.value='photo';question.hidden=false
  panel.querySelectorAll('.sources button').forEach(b=>b.disabled=false)
 }
 function draw(source,w,h){
  if(!w||!h||Math.min(w,h)<16)throw Error()
  const scale=Math.min(1,1920/Math.max(w,h))
  canvas.width=Math.round(w*scale);canvas.height=Math.round(h*scale)
  const ctx=canvas.getContext('2d')
  ctx.fillStyle='white';ctx.fillRect(0,0,canvas.width,canvas.height)
  ctx.drawImage(source,0,0,canvas.width,canvas.height)
  release()
  preview.hidden=canvas.hidden=run.disabled=false
  state.textContent='Önizlemeyi kontrol et. Hassas bilgi varsa görüntüyü kaldır.'
 }
 by('visionOpen').onclick=()=>{
  voice.end();reset();panel.showModal()
 }
 by('visionClose').onclick=()=>panel.close()
 panel.addEventListener('close',()=>reset())
 window.addEventListener('pagehide',()=>reset())
 document.addEventListener('visibilitychange',()=>{if(document.hidden&&stream&&mode.value!=='screen')reset('Kamera kapandı.')})
 by('discardFrame').onclick=()=>reset()
 by('pickImage').onclick=()=>input.click()
 input.onchange=async()=>{
  const file=input.files[0];if(!file)return
  reset()
  if(file.size>24*1024*1024||!['image/png','image/jpeg','image/webp'].includes(file.type)){
   state.textContent='En fazla 24 MB boyutunda PNG, JPEG veya WebP seç.';return
  }
  const g=generation
  let bitmap
  try{
   bitmap=await createImageBitmap(file)
   if(g===generation&&panel.open)draw(bitmap,bitmap.width,bitmap.height)
  }catch{if(g===generation)reset('Fotoğraf açılamadı. Başka bir dosya seç.')}
  finally{bitmap?.close()}
 }
 async function capture(screen){
  reset()
  const g=generation
  mode.value=screen?'screen':'photo';mode.disabled=true
  state.textContent=screen?'Bir pencere veya sekme seç. Yalnızca bir kare alınır.':'Kamera izni bekleniyor…'
  try{
   const s=screen?await navigator.mediaDevices.getDisplayMedia({video:true,audio:false}):
     await navigator.mediaDevices.getUserMedia({video:{width:{ideal:1920},height:{ideal:1080}},audio:false})
   if(g!==generation||!panel.open){stop(s);return}
   if(!screen&&document.hidden){stop(s);reset('Kamera kapandı.');return}
   stream=s
   s.getVideoTracks()[0].onended=()=>{if(stream===s)reset('Görüntü kaynağı kapandı.')}
   timer=setTimeout(()=>{if(stream===s)reset('Görüntü kaynağı zaman aşımında kapatıldı.')},screen?10000:60000)
   preview.hidden=video.hidden=false;video.srcObject=s
   await video.play()
   if(g!==generation||stream!==s)return
   if(screen){
    draw(video,video.videoWidth,video.videoHeight)
    mode.disabled=false
   }else{
    by('takeFrame').hidden=false
    state.textContent='Kamera açık. Kareyi aldığında veya 60 saniye sonra kapanır.'
   }
  }catch(e){
   if(g===generation)reset(e.name==='NotAllowedError'?'İzin verilmedi veya seçim iptal edildi.':'Görüntü kaynağı açılamadı. Tarayıcı izinlerini ve cihazı kontrol et.')
  }
 }
 by('useCamera').onclick=()=>capture(false)
 by('useScreen').onclick=()=>capture(true)
 by('takeFrame').onclick=()=>{
  try{draw(video,video.videoWidth,video.videoHeight);mode.disabled=false}
  catch{reset('Kare alınamadı.')}
 }
 mode.onchange=()=>{question.hidden=mode.value==='ocr';answer.hidden=true}
 run.onclick=async()=>{
  if(canvas.hidden||run.disabled)return
  const g=generation
  request=new AbortController()
  run.disabled=answer.hidden=mode.disabled=question.disabled=true
  panel.querySelectorAll('.sources button').forEach(b=>b.disabled=true)
  state.textContent='Qwen3-VL görüntüyü bu bilgisayarda inceliyor…'
  try{
   const res=await fetch('/vision/'+mode.value,{method:'POST',signal:request.signal,
    headers:{'Content-Type':'application/json'},body:JSON.stringify({
     image:canvas.toDataURL('image/jpeg',.95).split(',')[1],question:question.hidden?'':question.value
    })})
   const data=await res.json()
   if(g!==generation)return
   if(!res.ok)throw Error(data.detail||'İşlem tamamlanamadı.')
   answer.querySelector('pre').textContent=data.text;answer.hidden=false
   state.textContent=data.truncated?'Yanıt sınırına ulaşıldı. Daha küçük bir alan seç.':'Analiz tamamlandı.'
   answer.scrollIntoView({block:'nearest'})
  }catch(e){if(g===generation)state.textContent=e.message}
  finally{
   if(g===generation){
    run.disabled=mode.disabled=question.disabled=false;request=null
    panel.querySelectorAll('.sources button').forEach(b=>b.disabled=false)
   }
  }
 }
 by('visionCopy').onclick=async()=>{
  try{await navigator.clipboard.writeText(answer.querySelector('pre').textContent);state.textContent='Kopyalandı.'}
  catch{state.textContent='Metni seçip Ctrl+C ile kopyalayabilirsin.'}
 }
})()
