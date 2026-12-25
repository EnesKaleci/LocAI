(()=>{
 const panel=$('#securityPanel'),options=$('#securityOptions'),log=$('#securityHistory')
 const notice=$('#securityNotice'),backup=$('#backupNow')
 let pending=false
 async function call(path,body){
  const res=await fetch('/security/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})})
  if(!res.ok){
   const data=await res.json().catch(()=>({}))
   throw Error(typeof data.detail==='string'?data.detail:'Güvenlik işlemi tamamlanamadı.')
  }
  return res.json()
 }
 async function refresh(){
  const data=await call('status')
  $('#backupSummary').textContent=data.count+' yedek · backups/vault · Son '+(data.latest||'—')+
    '. Günün ilk kopyası saklanır. Son 7 otomatik yedek korunur. '+(data.warning||'')
  options.replaceChildren();log.replaceChildren()
  for(const item of data.permissions){
   const row=add(options,'label',item.label)
   const check=add(row,'input');check.type='checkbox';check.checked=item.enabled
   check.onchange=()=>{
    const enabled=check.checked;check.checked=item.enabled
    change('permission',{name:item.name,enabled})
   }
  }
  for(const event of data.events)add(log,'div',event.stamp.replace('T',' ')+' · '+event.area+' · '+event.result)
  if(!data.events.length)add(log,'small','Henüz işlem kaydı yok.')
 }
 async function change(path,body){
  if(pending)return
  pending=true;backup.disabled=true
  notice.textContent='Windows onay penceresini kontrol et.'
  try{
   const data=await call(path,body)
   notice.textContent=data.name?'Yedek oluşturuldu · '+data.name:'Modül izni güncellendi.'
   await refresh()
  }catch(e){notice.textContent=e.message}
  finally{pending=false;backup.disabled=false}
 }
 $('#securityOpen').onclick=async()=>{
  panel.showModal();notice.textContent=''
  try{await refresh()}catch(e){notice.textContent=e.message}
 }
 $('#securityClose').onclick=()=>panel.close()
 backup.onclick=()=>change('backup')
})()
