'use strict'
const el=id=>document.getElementById(id)
const statusLine=el('status'),feed=el('feed'),question=el('question'),player=el('player')
let key='',busy=false,session=0,rec=null,timeout,playUrl=null,pendingMic=false
function message(s){statusLine.textContent=s}
function lock(v){
 busy=v
 for(const id of ['clear','send','mic','question'])el(id).disabled=v
}
function stopSound(){
 player.pause();player.removeAttribute('src');player.hidden=true
 if(playUrl)URL.revokeObjectURL(playUrl)
 playUrl=null
}
async function post(path,data=''){
 const headers={}
 if(key)headers.Authorization='Bearer '+key
 const r=await fetch('/'+path,{method:'POST',headers,body:data,cache:'no-store'})
 if(!r.ok){
  const err=await r.json().catch(()=>({}))
  if(r.status===401||r.status===403&&key)closeRoom()
  throw Error(err.detail||'İstek tamamlanamadı.')
 }
 return path==='speak'?r.blob():r.json()
}
function closeRoom(){
 session++;key='';clearTimeout(timeout);stopSound();stopRecording(false)
 el('leave').hidden=el('room').hidden=true;el('pair').hidden=false
 el('badge').textContent='Bağlantı kapalı'
 feed.replaceChildren();question.value='';lock(false)
 message('Bilgisayardan yeniden eşleştir.')
}
el('pairForm').onsubmit=async e=>{
 e.preventDefault()
 const pin=el('pin').value;el('pin').value=''
 try{
  const result=await post('pair',pin)
  key=result.key;session++
  el('pair').hidden=true;el('leave').hidden=el('room').hidden=false
  el('badge').textContent='Yerel · 1 saat'
  timeout=setTimeout(closeRoom,3600000)
  message('Bağlandı. Konuşmayı bitirince Durdur’a dokun.')
 }catch(err){message(err.message)}
}
el('leave').onclick=()=>{
 post('leave').catch(()=>{})
 closeRoom()
}
el('clear').onclick=async()=>{
 if(busy||rec||!confirm('Geçici sohbet temizlensin mi?'))return
 try{await post('clear');stopSound();feed.replaceChildren();message('Temizlendi.')}catch(e){message(e.message)}
}
async function speak(text){
 const id=session
 try{
  stopSound()
  const blob=await post('speak',text.slice(0,3000))
  if(id!==session)return
  player.src=playUrl=URL.createObjectURL(blob);player.hidden=false
  await player.play().catch(()=>message('Ses için oynat düğmesine dokun.'))
 }catch(e){message(e.message)}
}
function bubble(text,model){
 const row=document.createElement('article');window.locMath(row,text)
 if(!model)row.className='mine'
 else{
  const tag=document.createElement('small');tag.textContent=model;row.append(tag)
  const play=document.createElement('button');play.textContent='Sesli oku';play.onclick=()=>{if(!busy&&!rec)speak(text)}
  row.append(play)
 }
 feed.append(row);feed.scrollTop=feed.scrollHeight
}
el('sendForm').onsubmit=async e=>{
 e.preventDefault()
 const text=question.value.trim(),id=session
 if(!text||busy||rec||pendingMic)return
 stopSound();lock(true);message('Bilgisayar yanıt hazırlıyor…')
 try{
  const result=await post('chat',text)
  if(id!==session)return
  bubble(text);bubble(result.answer,result.model);question.value=''
  message(result.truncated?'Yanıt sınırına ulaşıldı.':'')
  if(el('auto').checked)await speak(result.answer)
 }catch(err){message(err.message)}
 finally{lock(false)}
}
async function stopRecording(transcribe){
 const r=rec
 if(!r)return
 rec=null;clearTimeout(r.timer)
 r.input.disconnect();r.node.disconnect();r.stream.getTracks().forEach(t=>t.stop());r.ctx.close()
 el('mic').classList.remove('on');el('mic').textContent='Konuş'
 if(!transcribe||!key){lock(false);return}
 const id=session
 try{
  lock(true);message('Konuşma metne çevriliyor…')
  const answer=await post('listen',new Blob(r.parts,{type:'application/octet-stream'}))
  if(id===session){question.value=(question.value+' '+answer.text).trim().slice(0,3000);message('Metni kontrol edip Gönder’e dokun.')}
 }catch(e){message(e.message)}
 finally{lock(false)}
}
el('mic').onclick=async()=>{
 if(rec)return stopRecording(true)
 if(busy||pendingMic)return
 if(!navigator.mediaDevices?.getUserMedia){message('Bu tarayıcı mikrofon için güvenilir HTTPS gerektiriyor.');return}
 pendingMic=true;stopSound()
 const id=session
 let ctx,stream
 try{
  ctx=new AudioContext()
  await ctx.resume()
  stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true},video:false})
  if(document.hidden||id!==session)throw Error()
  const input=ctx.createMediaStreamSource(stream),node=ctx.createScriptProcessor(4096,1,1)
  const r={stream,ctx,input,node,parts:[],offset:0}
  node.onaudioprocess=e=>{
   if(rec!==r)return
   const src=e.inputBuffer.getChannelData(0),samples=[]
   while(r.offset<src.length){
    samples.push(Math.round(32767*Math.max(-1,Math.min(1,src[Math.floor(r.offset)]))))
    r.offset+=ctx.sampleRate/16000
   }
   r.offset-=src.length
   r.parts.push(new Int16Array(samples))
  }
  input.connect(node);node.connect(ctx.destination);rec=r
  r.timer=setTimeout(()=>stopRecording(true),28000)
  el('mic').classList.add('on');el('mic').textContent='Durdur';message('Dinliyorum · En fazla 28 saniye')
 }catch{
  stream?.getTracks().forEach(t=>t.stop());ctx?.close()
  message('Mikrofon açılamadı. HTTPS güvenini ve izni kontrol et.')
 }finally{pendingMic=false}
}
document.addEventListener('visibilitychange',()=>{if(document.hidden){stopRecording(false);stopSound()}})
window.addEventListener('pagehide',()=>{if(key)fetch('/leave',{method:'POST',headers:{Authorization:'Bearer '+key},keepalive:true}).catch(()=>{});closeRoom()})
