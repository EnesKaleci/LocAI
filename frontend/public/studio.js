(()=>{
 const get=name=>document.getElementById('studio'+name)
 const panel=get(''),canvas=get('Canvas'),run=get('Run'),state=get('State'),file=get('File')
 const sliders=['Light','Contrast','Color']
 let source=null,undo=null,turn=0,flip=false,job=null,serial=0,dirty=false
 function paint(){
  canvas.hidden=get('Edit').hidden=get('StrengthRow').hidden=!source
  get('Stage').querySelector('span').hidden=!!source
  get('Undo').disabled=!undo
  run.textContent=job?'Durdur':source?'Tarifle yeniden işle':'Görsel üret'
  if(!source){canvas.width=canvas.height=1;return}
  const w=source.width,h=source.height
  canvas.width=turn%2?h:w;canvas.height=turn%2?w:h
  const ctx=canvas.getContext('2d')
  ctx.translate(canvas.width/2,canvas.height/2)
  ctx.scale(flip?-1:1,1)
  ctx.rotate(turn*Math.PI/2)
  ctx.filter='brightness('+get('Light').value+'%) contrast('+get('Contrast').value+'%) saturate('+get('Color').value+'%)'
  ctx.drawImage(source,-w/2,-h/2)
 }
 function defaults(){
  turn=0;flip=false
  for(const id of sliders){get(id).value=100;get(id).nextElementSibling.value='100%'}
  paint()
 }
 function freeze(active){
  for(const field of panel.querySelectorAll('button,input,select,textarea'))
   if(field!==run&&field!==get('Close'))field.disabled=active
  paint()
 }
 function clear(){
  serial++;job?.abort();job=null;source?.close();undo?.close()
  source=undo=null;dirty=false;file.value='';state.textContent=''
  for(const id of ['Prompt','Negative'])get(id).value=''
  get('Seed').value=-1;defaults();freeze(false)
 }
 function mayDiscard(){return !dirty||confirm('İndirilmemiş görseli bırakmak istiyor musun?')}
 get('Open').onclick=()=>{voice.end();panel.showModal();paint()}
 get('Close').onclick=()=>{if(mayDiscard())panel.close()}
 panel.oncancel=e=>{if(!mayDiscard())e.preventDefault()}
 panel.onclose=clear
 get('Clear').onclick=()=>{if(mayDiscard())clear()}
 get('Pick').onclick=()=>file.click()
 file.onchange=async()=>{
  const f=file.files[0];file.value=''
  if(!f||!mayDiscard())return
  if(f.size>20*1024*1024||!['image/png','image/jpeg','image/webp'].includes(f.type)){state.textContent='En fazla 20 MB PNG, JPEG veya WebP seç.';return}
  const id=++serial
  try{
   const pic=await createImageBitmap(f)
   if(id!==serial||!panel.open){pic.close();return}
   if(pic.width*pic.height>20000000||Math.min(pic.width,pic.height)<16||Math.max(pic.width,pic.height)>8192){
    pic.close();state.textContent='Görsel boyutu uygun değil. En fazla 20 megapiksel ve 8192 piksel kenar kullan.';return
   }
   source?.close();undo?.close();source=pic;undo=null;dirty=false;defaults()
   state.textContent='Görsel açıldı. Ayarları elle değiştirip indirebilir veya yeni bir tarif yazabilirsin.'
  }catch{if(id===serial)state.textContent='Dosya açılamadı.'}
 }
 for(const id of [...sliders,'Steps','Strength'])get(id).oninput=()=>{
  get(id).nextElementSibling.value=get(id).value+(id==='Steps'?'':'%')
  if(sliders.includes(id)){dirty=true;paint()}
 }
 get('Rotate').onclick=()=>{turn=(turn+1)%4;dirty=true;paint()}
 get('Flip').onclick=()=>{flip=!flip;dirty=true;paint()}
 get('Reset').onclick=defaults
 get('Undo').onclick=()=>{if(undo){source.close();source=undo;undo=null;dirty=true;defaults()}}
 get('Download').onclick=()=>{
  const link=document.createElement('a')
  link.download='LocAI-'+Date.now()+'.png';link.href=canvas.toDataURL('image/png');link.click();dirty=false
 }
 function inputFrame(size){
  const [w,h]={square:[512,512],landscape:[640,448],portrait:[448,640]}[size]
  const c=document.createElement('canvas');c.width=w;c.height=h
  const ctx=c.getContext('2d'),ratio=Math.max(w/canvas.width,h/canvas.height)
  const dw=canvas.width*ratio,dh=canvas.height*ratio
  ctx.fillStyle='white';ctx.fillRect(0,0,w,h)
  ctx.drawImage(canvas,(w-dw)/2,(h-dh)/2,dw,dh)
  return c.toDataURL('image/png').split(',')[1]
 }
 run.onclick=async()=>{
  if(job){job.abort();return}
  const prompt=get('Prompt').value.trim(),size=get('Size').value
  if(!prompt){state.textContent='Önce bir görsel tarifi yaz.';return}
  if(!get('Seed').reportValidity())return
  const id=++serial
  job=new AbortController();freeze(true)
  state.textContent='Yerel motor çalışıyor. Bu sırada sohbet modeli beklemeye alınır.'
  let previous=null
  try{
   if(source)previous=await createImageBitmap(canvas)
   if(id!==serial)return
   const response=await fetch('/studio/render',{method:'POST',signal:job.signal,headers:{'Content-Type':'application/json'},
    body:JSON.stringify({prompt,negative:get('Negative').value.trim(),size,steps:Number(get('Steps').value),
     seed:Number(get('Seed').value),strength:Number(get('Strength').value)/100,image:source?inputFrame(size):''})})
   if(!response.ok)throw Error((await response.json()).detail||'Görsel oluşturulamadı.')
   const pic=await createImageBitmap(await response.blob())
   if(id!==serial){pic.close();return}
   undo?.close();undo=previous;previous=null;source?.close();source=pic;dirty=true
   defaults();state.textContent='Hazır · Tohum '+response.headers.get('X-Seed')+' · PNG indir ile kaydet.'
   canvas.scrollIntoView({block:'nearest'})
  }catch(e){if(id===serial)state.textContent=e.name==='AbortError'?'İşlem durduruldu.':e.message}
  finally{previous?.close();if(id===serial){job=null;freeze(false)}}
 }
})()
