const filesPanel=(()=>{
 const panel=$('#files'),op=$('#fileOp'),target=$('#fileTarget'),src=$('#fileSource'),text=$('#fileText')
 const note=$('#fileNote'),queue=$('#fileQueue'),filter=$('#fileFilter'),results=$('#fileResults')
 const labels={mkdir:'Klasör oluştur',write:'Belge oluştur',copy:'Kopyala',move:'Taşı / yeniden adlandır',open:'Klasörü aç'}
 let steps=[],entries=[],pending=false
 function refresh(){
  const file=['copy','move'].includes(op.value)
  src.hidden=!file;text.hidden=op.value!=='write'
  target.hidden=op.value==='open'
  target.placeholder=op.value==='mkdir'?'Örn. Projeler':'Hedef · Örn. Projeler/Notlar.docx'
  queue.replaceChildren()
  steps.forEach((s,i)=>{
   const row=add(queue,'li')
   add(row,'span',[labels[s.action],s.source,s.path].filter(Boolean).join(' → '))
   const remove=add(row,'button','Kaldır')
   remove.disabled=pending
   remove.onclick=()=>{steps.splice(i,1);refresh()}
   if(s.text){const d=add(row,'details');add(d,'summary','İçeriği gör');add(d,'pre',s.text)}
  })
  $('#fileApply').disabled=pending||!steps.length
  $('#fileAdd').disabled=pending||steps.length>=5
  $('#fileClose').disabled=pending
 }
 function list(){
  const q=filter.value.toLocaleLowerCase('tr')
  results.replaceChildren()
  for(const item of entries.filter(x=>x.path.toLocaleLowerCase('tr').includes(q))){
   const b=add(results,'button',(item.folder?'▸ ':'')+item.path)
   b.onclick=()=>{
    if(item.folder){
     if(op.value==='open')op.value='write'
     target.value=item.path+'/';refresh();target.focus()
    }else{
     if(!['move','copy'].includes(op.value))op.value='copy'
     src.value=item.path;refresh();target.focus()
    }
   }
  }
  if(!results.childElementCount)add(results,'small','Eşleşen dosya veya klasör yok.')
 }
 async function load(){
  try{const data=await api('/workspace/list','POST');entries=data.items;list()
   $('#fileCount').textContent=data.limited?'İlk 500 kayıt':entries.length+' kayıt'
  }catch{note.textContent='Dosya listesi alınamadı.'}
 }
 function open(action='write',name='',content=''){
  voice.end()
  if($('#computer').open)$('#computer').close()
  steps=[];filter.value=src.value=note.textContent=''
  op.value=action;target.value=name;text.value=content
  panel.showModal();refresh();load()
 }
 op.onchange=refresh;filter.oninput=list
 $('#fileReload').onclick=load
 $('#fileClose').onclick=()=>panel.close()
 panel.oncancel=e=>{if(pending)e.preventDefault()}
 panel.onclose=()=>{steps=[];entries=[];queue.replaceChildren();results.replaceChildren();text.value=''}
 $('#filesOpen').onclick=()=>open()
 $('#fileAdd').onclick=()=>{
  const s={action:op.value}
  if(!target.hidden)s.path=target.value.trim()
  if(!src.hidden)s.source=src.value.trim()
  if(!text.hidden)s.text=text.value
  if((!target.hidden&&!s.path)||(!src.hidden&&!s.source)||(!text.hidden&&(!s.text.trim()||s.text.length>32000))){
   note.textContent='Alanları doldur. Metin sınırı 32.000 karakter.';return
  }
  if(s.path&&s.action!=='mkdir'&&!/\.(txt|md|docx)$/i.test(s.path)){note.textContent='Hedef .txt, .md veya .docx ile bitmeli.';return}
  steps.push(s);target.value=src.value=text.value=''
  note.textContent='Adım eklendi. Henüz uygulanmadı.';refresh()
 }
 $('#fileApply').onclick=async()=>{
  if(pending||!steps.length)return
  pending=true;refresh();note.textContent='Windows onay penceresini kontrol et.'
  try{
   const r=await fetch('/workspace/run',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({steps})})
   const data=await r.json()
   if(!r.ok)throw Error(typeof data.detail==='string'?data.detail:'Adları, uzantıları ve klasör yollarını kontrol et.')
   steps.splice(0,data.done.length)
   note.textContent=[...data.done,data.message].join('\n')
   await load()
  }catch(e){note.textContent=e.message}
  finally{pending=false;refresh()}
 }
 function command(message){
  const m=message.match(/^(klasör oluştur|belge oluştur|dosya kopyala|dosya taşı)\s*:\s*(.+)$/isu)
  if(!m)return false
  const action=({'klasör oluştur':'mkdir','belge oluştur':'write','dosya kopyala':'copy','dosya taşı':'move'})[m[1].toLocaleLowerCase('tr')]
  const [a,...rest]=m[2].split(' | ')
  const from=action==='copy'||action==='move'
  open(action,from?rest.join(' | '):a,action==='write'?rest.join(' | '):'')
  if(from)src.value=a
  return true
 }
 return {open,command}
})()
