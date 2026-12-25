(() => {
 const el=id=>document.getElementById('dev'+id)
 const panel=el('Panel'),status=el('Status'),editor=el('Editor'),out=el('Result')
 const path=el('Path'),versions=el('Versions'),apply=el('Apply'),use=el('Use')
 let opened='',base='',original='',folder='',pending=null,draft=null
 const selectedFiles=new Set()
 const dirty=()=>editor.value!==original
 function reset(){
   pending=draft=null
   use.hidden=apply.hidden=true
   out.textContent=''
 }
 async function post(op,body){
   const res=await fetch('/developer/'+op,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
   const data=await res.json()
   if(!res.ok)throw Error(typeof data.detail==='string'?data.detail:'Yol, içerik veya uzunluk geçersiz.')
   return data
 }
 async function run(fn){
   if(panel.inert)return
   status.textContent='İşlem sürüyor…'
   panel.inert=true
   try{await fn()}catch(e){status.textContent=e.message}
   finally{panel.inert=false}
 }
 async function scan(){
   const root=el('Root').value.trim().replaceAll('\\','/').replace(/\/+$/,'')
   const data=await post('tree',{folder:root})
   folder=root
   reset()
   const list=el('List')
   list.replaceChildren()
   for(const name of selectedFiles)if(!data.files.includes(name))selectedFiles.delete(name)
   for(const name of data.files){
     const row=add(list,'div','')
     const check=add(row,'input','')
     check.type='checkbox'
     check.checked=selectedFiles.has(name)
     check.setAttribute('aria-label','Bağlama ekle '+name)
     check.onchange=()=>{
       if(check.checked&&selectedFiles.size>=5){check.checked=false;status.textContent='En fazla 5 dosya seç.';return}
       if(check.checked)selectedFiles.add(name)
       else selectedFiles.delete(name)
       reset()
     }
     add(row,'button',name).onclick=()=>run(()=>openFile(name))
   }
   status.textContent=data.files.length+' dosya · '+(data.limited?'Liste sınırına ulaşıldı. Alt klasör seç.':'Model için kutuları işaretle. Yalnızca diskteki içerik kullanılır.')
 }
 async function openFile(name,force=false){
   if(!name)throw Error('Dosya yolunu yaz.')
   if(!force&&dirty()&&!confirm('Kaydedilmemiş taslak değiştirilsin mi?')){status.textContent='Taslak korundu.';return false}
   const data=await post('read',{path:name})
   reset()
   path.value=opened=name
   base=data.base
   editor.disabled=false
   editor.value=data.text
   original=editor.value
   versions.replaceChildren(new Option('Sürüm geçmişi',''))
   for(const v of data.versions)versions.add(new Option('#'+v.id+' · '+v.created+' UTC'+(v.absent?' · dosya yok':''),v.id))
   status.textContent=base==='new'?'Yeni dosya · Henüz diske yazılmadı.':'Düzenleniyor · '+name
   return true
 }
 function target(){
   if(!opened||path.value.trim()!==opened)throw Error('Önce hedefi Aç / Yeni ile aç.')
   return opened
 }
 async function preview(revision){
   reset()
   const body={path:target(),base,revision,text:revision?'':editor.value}
   const data=await post('preview',body)
   pending={...body,ticket:data.ticket}
   status.textContent=data.action+' · '+body.path+' · Değişiklikleri incele.'
   out.textContent=data.diff
   apply.textContent=data.action+' · Onay iste'
   apply.hidden=false
   out.scrollIntoView({block:'nearest'})
 }
 el('Open').onclick=()=>{panel.showModal();if(!dirty())run(scan)}
 el('Close').onclick=()=>panel.close()
 el('Folder').onclick=()=>filesPanel.open('open')
 el('Create').onclick=()=>filesPanel.open('mkdir')
 el('Scan').onclick=()=>run(scan)
 el('Read').onclick=()=>run(()=>openFile(path.value.trim().replaceAll('\\','/')))
 el('Git').onclick=()=>run(async()=>{
   reset()
   out.textContent=(await post('git',{folder:el('Root').value.trim()})).text
   status.textContent='Yerel Git geçmişi · Son 15 commit'
 })
 el('Diff').onclick=()=>run(()=>preview(0))
 el('Undo').onclick=()=>run(()=>{
   if(!versions.value)throw Error('Önceki bir sürüm seç.')
   if(dirty())throw Error('Önce taslağı kaydet veya dosyayı yeniden aç.')
   return preview(Number(versions.value))
 })
 apply.onclick=()=>run(async()=>{
   if(!pending||target()!==pending.path)return
   const approved=pending
   apply.hidden=true
   await post('apply',approved)
   reset()
   await scan()
   await openFile(opened,true)
   status.textContent='Değişiklik uygulandı · '+opened
 })
 el('Ask').onclick=()=>run(async()=>{
   reset()
   if(el('Root').value.trim().replaceAll('\\','/').replace(/\/+$/,'')!==folder)throw Error('Önce proje klasörünü tara.')
   const mode=el('Mode').value
   if(mode==='write'&&dirty())throw Error('Kod üretiminden önce taslağı kaydet veya hedefi yeniden aç.')
   const name=mode==='write'?target():['docs','readme'].includes(mode)?
     (folder?folder+'/':'')+(mode==='readme'?'README.md':'TECHNICAL.md'):''
   const files=[...selectedFiles]
   if(mode==='write'&&base!=='new'&&!files.includes(name))files.unshift(name)
   if(files.length>5)throw Error('Hedef dahil en fazla beş dosya seç.')
   const data=await post('ask',{folder,mode,path:name,files,prompt:el('Prompt').value})
   out.textContent=data.text
   status.textContent=(data.limited?'Bağlam kısaltıldı. ':'')+(data.cut?'Yanıt yarım kaldı. Daha dar bir istek yaz.':'Model önerisi · Dosyalara yazılmadı.')
   if(name&&!data.cut){draft={name,text:data.text};use.hidden=false}
   out.scrollIntoView({block:'nearest'})
 })
 use.onclick=()=>run(async()=>{
   const proposal=draft
   if(proposal&&await openFile(proposal.name)){
     editor.value=proposal.text
     await preview(0)
   }
 })
 for(const control of [editor,path,el('Root'),el('Mode'),el('Prompt'),versions])control.addEventListener('input',reset)
})()
