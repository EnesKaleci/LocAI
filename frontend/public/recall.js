(()=>{
 const panel=$('#mem'),project=$('#projectChoice'),name=$('#projectName'),note=$('#projectNote')
 const status=$('#recallStatus'),hits=$('#recallHits'),ideas=$('#prefIdeas')
 let rows=[]
 async function post(path,data){
  const r=await fetch('/recall/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
  if(!r.ok)throw Error('İşlem tamamlanamadı. Alanları kontrol et.')
  return r.json()
 }
 function fill(){
  name.value=project.value
  note.value=rows.find(x=>x.name===project.value)?.note||''
  hits.replaceChildren()
 }
 async function refresh(value){
  rows=await api('/recall/projects')
  project.replaceChildren(new Option('Genel',''))
  for(const r of rows)project.add(new Option(r.name,r.name))
  project.value=value||''
  fill()
 }
 function switchTo(value){
  if(current&&current.project!==value)select()
  activeProject=value
  memoryBadge()
 }
 $('#memory').addEventListener('click',async()=>{
  status.textContent='';ideas.replaceChildren();hits.replaceChildren()
  $('#recallQuery').value=''
  try{await refresh(activeProject)}catch{status.textContent='Projeler yüklenemedi.'}
 })
 project.onchange=fill
 $('#applyProject').onclick=()=>{
  if(busy)return
  switchTo(project.value)
  panel.close()
 }
 $('#saveProject').onclick=async()=>{
  if(busy)return
  const n=name.value.trim()
  if(!n){status.textContent='Proje adı gir.';return}
  if(rows.some(x=>x.name===n)&&n!==project.value&&!confirm('Bu ad zaten var. Proje notunu değiştirmek istiyor musun?'))return
  try{
   await post('projects',{name:n,note:note.value})
   await refresh(n);switchTo(n);status.textContent='Proje kaydedildi ve seçildi.'
  }catch(e){status.textContent=e.message}
 }
 $('#forgetProject').onclick=async()=>{
  const n=project.value
  if(busy||!n||!confirm('Proje notu silinecek. Bu projenin sohbetleri Genel alanına taşınacak. Devam edilsin mi?'))return
  try{
   await post('forget',{name:n,note:''})
   for(const chat of chats)if(chat.project===n)chat.project=''
   if(activeProject===n)activeProject=''
   memoryBadge();await refresh(activeProject);status.textContent='Proje kaldırıldı.'
  }catch(e){status.textContent=e.message}
 }
 $('#recallEnabled').onchange=memoryBadge
 $('#searchTurns').onclick=async()=>{
  hits.replaceChildren()
  const query=$('#recallQuery').value.trim()
  if(query.length<3){status.textContent='En az üç harfli bir sözcük yaz.';return}
  try{
   const found=await post('search',{query,project:project.value})
   status.textContent=found.length+' sonuç'
   for(const row of found){
    const b=add(hits,'button',(row.role==='question'?'Sen · ':'LocAI · ')+row.text)
    b.onclick=async()=>{
     if(busy)return
     const chat=chats.find(c=>c.id===row.sid)
     if(!chat){status.textContent='Sohbet listesini yenile.';return}
     panel.close();await openChat(chat)
    }
   }
  }catch(e){status.textContent=e.message}
 }
 $('#suggestPrefs').onclick=async()=>{
  ideas.replaceChildren()
  try{
   const found=await api('/recall/suggestions')
   status.textContent=found.length?'Notu incelemek için bir öneriye dokun.':'Yeni tercih önerisi bulunamadı.'
   for(const text of found){
    add(ideas,'button',text).onclick=()=>{editNote();memo.value=text;memo.focus();memo.scrollIntoView({block:'center'})}
   }
  }catch{status.textContent='Öneriler alınamadı.'}
 }
})()
