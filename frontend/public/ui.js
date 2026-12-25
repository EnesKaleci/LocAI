const $=s=>document.querySelector(s),body=document.body,box=$('textarea'),nav=$('nav'),feed=$('#feed'),article=$('article')
const icon=name=>'<i data-lucide="'+name+'"></i>',icons=()=>lucide.createIcons()
function wave(){
 const c=$('canvas'),g=c.getContext('2d')
 c.width=1200;c.height=296
 for(let j=0;j<60;j++){
  const t=j/60,grad=g.createLinearGradient(0,0,1200,0)
  for(const [x,col] of [[0,'#66ffdd00'],[.3,'#53f4ba'],[.52,'#79ffed'],[.74,'#599cff'],[1,'#797fff00']])grad.addColorStop(x,col)
  g.strokeStyle=grad;g.globalAlpha=.32+.35*Math.cos(6*t);g.lineWidth=1.45;g.beginPath()
  for(let x=0;x<=1200;x+=3){
   let u=x/1200,a=Math.sin(Math.PI*u)**2
   g.lineTo(x,151+a*(84*Math.sin(u*12+3.6*t-2.1)+35*Math.cos(u*18-2*t)+48*(t-.5)))
  }
  g.stroke()
 }
}
wave()
const chats=[];let selected=new Set()
async function api(path,method='GET',text){
 const r=await fetch(path,{method,headers:{'Content-Type':'application/json'},body:text===undefined?undefined:JSON.stringify({text})})
 const data=await r.json()
 if(!r.ok)throw Error(typeof data.detail==='string'?data.detail:'Geçersiz kayıt. < ve > işaretlerini kullanma.')
 return data
}
async function restore(){
 try{
  const rows=await api('/sessions')
  for(const row of rows)if(!chats.some(c=>c.id===row.id))chats.push(row)
  list()
 }catch{nav.textContent='Geçmiş yüklenemedi. Sayfayı yenile.'}
}
async function openChat(chat){
 if(busy)return
 try{
  if(chat.id)chat.messages=(await api('/sessions/'+chat.id)).map(m=>({mine:m.role==='user',text:m.content,model:modelNames[m.model_key]}))
  select(chat)
 }catch{alert('Sohbet yüklenemedi. Sayfayı yenile.')}
}
let current,busy=false,controller,activeProject=''
function memoryBadge(){
 const b=$('#memoryBadge'),enabled=$('#recallEnabled').checked
 b.hidden=!enabled&&!activeProject
 b.textContent=(activeProject||'Genel')+(enabled?' · Hafıza':'')
 b.title=b.textContent
}
$('#memoryBadge').onclick=()=>$('#memory').click()
function panel(open){body.classList.toggle('open',open);body.classList.toggle('closed',!open)}
$('#collapse').onclick=$('#shade').onclick=()=>panel(false)
$('#expand').onclick=()=>panel(true)
function theme(v){
 body.classList.toggle('light',v==='light');$('#mode').value=localStorage.mode=v
 $('#theme').innerHTML=icon(v==='light'?'moon':'sun');icons()
}
theme(localStorage.mode||'dark')
$('#mode').onchange=e=>theme(e.target.value)
$('#theme').onclick=()=>theme(body.classList.contains('light')?'dark':'light')
const modelNames={general:'Qwen3 8B',code:'Qwen2.5 Coder 7B',reason:'DeepSeek R1 · Qwen 7B'}
for(const el of [$('#route'),$('#voiceEngine')]){
 const stored=localStorage.getItem('locai.'+el.id)
 if([...el.options].some(o=>o.value===stored))el.value=stored
 el.onchange=()=>{
  localStorage.setItem('locai.'+el.id,el.value)
  $('#modeName').textContent=({auto:'Otomatik',general:'Qwen3',code:'Coder',reason:'DeepSeek'})[$('#route').value]
 }
 el.onchange()
}
$('#prefs').onclick=$('#model').onclick=()=>$('dialog').showModal()
$('#closeDlg').onclick=()=>$('dialog').close()
$('#enter').checked=localStorage.enter!=='false'
$('#enter').onchange=e=>localStorage.enter=e.target.checked
async function health(){
 let state='offline'
 try{state=(await (await fetch('/health')).json()).model}catch{}
 $('#status').textContent=({ok:'Yerel model aktif',sleeping:'Uykuda · Mesajla uyanır',starting:'Model yükleniyor…',unavailable:'Model açılamadı'})[state]||'Bağlantı yok'
 $('#status').classList.toggle('ok',state==='ok')
 if(state==='offline'&&voice.turn)voice.end('LocAI kapandı.')
}
health();setInterval(health,4000)
function add(parent,tag,text){
 const el=document.createElement(tag);parent.append(el);if(text)el.textContent=text;return el
}
function list(){
 nav.replaceChildren()
 for(const chat of chats){
  const title=chat.title||chat.messages[0].text
  if(!title.toLocaleLowerCase('tr').includes($('#query').value.toLocaleLowerCase('tr')))continue
  const row=add(nav,'div');if(chat===current)row.className='active'
  add(row,'button',title).onclick=()=>openChat(chat)
  const del=add(row,'button');del.innerHTML=icon('trash-2');del.title='Sohbeti sil'
  del.onclick=async()=>{
   if(busy||!confirm('Bu sohbet silinsin mi?'))return
   try{
    if(chat.id){const r=await fetch('/sessions/'+chat.id,{method:'DELETE'});if(!r.ok&&r.status!==404)throw Error()}
    chats.splice(chats.indexOf(chat),1);if(current===chat)select();else list()
   }catch{alert('Sohbet silinemedi.')}
  }
 }
 if(!nav.children.length)add(nav,'p',chats.length?'Eşleşme bulunamadı.':'Henüz sohbet yok.')
 icons()
}
$('#query').oninput=list
function markdown(el,source){
 window.locMath(el,source,s=>{
 el.innerHTML=DOMPurify.sanitize(marked.parse(s),{ALLOWED_TAGS:'p br h1 h2 h3 h4 ul ol li strong em del blockquote code pre hr table thead tbody th tr td'.split(' '),ALLOWED_ATTR:[]})
 })
}
function copy(parent,text){
 const btn=add(parent,'button','Kopyala')
 btn.onclick=async()=>{try{await navigator.clipboard.writeText(text);btn.textContent='Kopyalandı'}catch{btn.textContent='Kopyalanamadı'}}
}
function show(m){
 const d=add(article,'div')
 if(m.mine){d.className='mine';window.locMath(d,m.text);return}
 add(d,'header').innerHTML='<img width="22" src="logo.svg" alt="">LocAI'
 const content=add(d,'section');markdown(content,m.text)
 if(m.model)add(d,'small',m.model)
 if(m.note)add(d,'small',m.note)
 if(m.text){const controls=add(d,"div");controls.className="voiceActions";copy(controls,m.text);add(controls,'button','Belgeye aktar').onclick=()=>filesPanel.open('write','Yanıt.docx',m.text);voice.button(controls,content);content.querySelectorAll('pre').forEach(p=>copy(p,p.textContent))}
 return content
}
function select(chat){
 if(busy)return
 voice.end();selected=new Set(chat?.selected||[]);updateScope();current=chat;if(chat)activeProject=chat.project||"";memoryBadge();article.replaceChildren();body.classList.toggle('chat',!!chat)
 chat?.messages.forEach(show);list();if(innerWidth<=750)panel(false)
 box.value='';resize();feed.scrollTop=feed.scrollHeight
}
select(current);restore()
$('#fresh').onclick=()=>{if(!busy){$('#query').value='';select();box.focus()}}
document.onkeydown=e=>{if(e.ctrlKey&&e.key==='k'){e.preventDefault();$('#fresh').click()}}
function resize(){box.style.height='auto';box.style.height=box.scrollHeight+2+'px';$('#count').textContent=box.value.length?box.value.length+' / 12000':''}
box.oninput=resize
for(const [name,i,color,prompt] of [
 ['Fikir üret','lightbulb','#e6b464','Şu konuda yaratıcı fikirler üret: '],
 ['Kod yaz','code-xml','#62d7b9','Şu işlev için örnek kod yaz: '],
 ['Metni özetle','file-text','#a796ef','Bu metni kısaca özetle:\n'],
 ['Plan yap','calendar-days','#70adf4','Şu hedef için adım adım plan hazırla: ']]){
 const b=add($('#ideas'),'button');b.innerHTML=icon(i)+name;b.style.setProperty('--icon',color)
 b.onclick=()=>{if(voice.turn)return;box.value=prompt+box.value;resize();box.focus()}
}
icons()
box.onkeydown=e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing&&($('#enter').checked||e.ctrlKey)){e.preventDefault();if(!busy)$('form').requestSubmit()}}
$('form').onsubmit=async e=>{
 e.preventDefault()
 if(busy){controller.abort();return}if(voice.recording)return;voice.stop()
 const message=box.value.trim();if(!message||message.length>12000)return
 if(!voice.turn&&filesPanel.command(message)){box.value='';resize();return}
 const task=shortcut(message,!!voice.turn)
 if(task?.blocked){
  box.value='';resize()
  voice.resumeAfterNotice('Sesle başlatma kapalı. İşlem yapılmadı.')
  return
 }
 if(task){box.value='';resize();runShortcut(task);return}
 const voiceTurn=voice.turn;controller=new AbortController();busy=true
 if(!current){current={messages:[],project:activeProject};chats.unshift(current)}
 const m={text:message,mine:true},a={text:''}
 current.selected=[...selected];current.messages.push(m,a);body.classList.add('chat');show(m)
 const out=show(a);out.textContent=$('#status').textContent.includes('Uykuda')?'Model uyanıyor…':'Yazıyor…';box.value='';resize();list()
 $('#send').innerHTML=icon('square');$('#send').ariaLabel='Durdur';icons();feed.scrollTop=feed.scrollHeight
 try{
  const r=await fetch('/chat/stream',{method:'POST',signal:controller.signal,headers:{'Content-Type':'application/json'},body:JSON.stringify({message,model:$("#route").value,documents:[...selected],session_id:current.id,project:activeProject,recall:$("#recallEnabled").checked})})
  if(!r.ok)throw Error('İstek kabul edilmedi.')
  let buf='',done=false
  for await(const part of r.body.pipeThrough(new TextDecoderStream())){
   const lines=(buf+part).split('\n');buf=lines.pop()
   for(const line of lines){
    const data=JSON.parse(line)
    if(data.error)throw Error(data.error)
    if(data.model_name){
     const label=data.task+' · '+data.model_name+(data.manual?' (elle)':'')+(data.recalled?' · '+data.recalled+' eski mesaj':'')
     a.model=a.model?a.model+' → '+label:label
     const info=out.parentNode.querySelector('.taskStatus')||add(out.parentNode,'small','')
     info.className='taskStatus'
     info.textContent=(data.total>1?data.index+'/'+data.total+' · ':'')+label+' · Hazırlanıyor…'
     if(!a.text)out.textContent='Yanıt hazırlanıyor…'
    }
    if(data.text){
     const follow=feed.scrollHeight-feed.clientHeight-feed.scrollTop<100
     const status=out.parentNode.querySelector('.taskStatus')
     if(status)status.textContent=a.model
     a.text+=data.text;markdown(out,a.text);if(follow)feed.scrollTop=feed.scrollHeight
    }
    if(data.id){current.id=data.id;chats.splice(chats.indexOf(current),1);chats.unshift(current);done=true;a.note=[data.truncated?'Yanıt sınırına ulaşıldı.':'',data.removed?data.removed+' eski tur bağlamdan çıkarıldı.':''].join(' ').trim()}
   }
  }
  if(!done)throw Error('Akış kesildi.');a.read=true
 }catch(err){a.note=controller.signal.aborted?'Yanıt durduruldu.':err instanceof TypeError?'Çekirdeğe bağlanılamadı.':err.message;if(!box.value)box.value=message}
 finally{
  busy=false;health();out.parentNode.remove();const reply=show(a);voice.reply(reply,a.read,voiceTurn);resize();$('#send').innerHTML=icon('arrow-up');$('#send').ariaLabel='Gönder';icons();feed.scrollTop=feed.scrollHeight;box.focus()
  list()
 }
}


let editing=null
const memo=$('#memo'),warning=$('#warning')
function editNote(note){
 editing=note?.id??null
 memo.value=note?.text??''
 $('#remember').textContent=editing?'Güncelle':'Not ekle'
 $('#cancelEdit').hidden=!editing
 warning.textContent=''
 memo.focus()
}
async function refreshNotes(){
 const entries=$('#entries')
 entries.replaceChildren()
 try{
  const notes=await api('/memories')
  $('#budget').textContent=notes.reduce((n,row)=>n+[...row.text].length+5,0)+' / 1000'
  if(!notes.length)add(entries,'p','Henüz kayıtlı not yok.')
  for(const note of notes){
   const row=add(entries,'div')
   add(row,'span',note.text)
   add(row,'button','Düzenle').onclick=()=>editNote(note)
   add(row,'button','Sil').onclick=async()=>{
    if(!confirm('Notu silmek istiyor musun? Önceki mesajlar değişmez.'))return
    try{await api('/memories/'+note.id,'DELETE');if(editing===note.id)editNote();await refreshNotes()}
    catch(e){warning.textContent=e.message}
   }
  }
 }catch(e){warning.textContent=e.message}
}
$('#memory').onclick=()=>{$('#mem').showModal();editNote();refreshNotes()}
$('#dismiss').onclick=()=>$('#mem').close()
$('#cancelEdit').onclick=()=>editNote()
$('#remember').onclick=async e=>{
 if(!memo.value.trim()){warning.textContent='Bir not yaz.';return}
 e.target.disabled=true
 try{
  await api(editing?'/memories/'+editing:'/memories',editing?'PUT':'POST',memo.value.trim())
  editNote();await refreshNotes()
 }catch(err){warning.textContent=err.message}
 finally{e.target.disabled=false}
}

function updateScope(){
 const b=$('#scope')
 b.textContent=selected.size?selected.size+' belge etkin':'Belgeler'
 b.classList.toggle('chosen',!!selected.size)
}
const kb=$('#kb'),feedback=$('#feedback')
async function loadDocs(){
 const docs=$('#docs')
 docs.replaceChildren()
 try{
  const rows=await api('/documents')
  if(!rows.length)add(docs,'p','Henüz belge eklenmedi.')
  for(const doc of rows){
   const row=add(docs,'div'),label=add(row,'label'),check=add(label,'input')
   check.type='checkbox';check.checked=selected.has(doc.id)
   const name=add(label,'span',doc.name);add(name,'small',doc.count+' metin bölümü')
   check.onchange=()=>{
    if(check.checked&&selected.size>=10){check.checked=false;feedback.textContent='En çok 10 belge seçebilirsin.';return}
    if(check.checked)selected.add(doc.id);else selected.delete(doc.id)
    updateScope()
   }
   add(row,'button','Sil').onclick=async()=>{
    if(!confirm(doc.name+' bilgi tabanından silinsin mi? Önceki sohbet yanıtları korunur.'))return
    try{
     await api('/documents/'+doc.id,'DELETE')
     selected.delete(doc.id)
     for(const chat of chats)chat.selected=chat.selected?.filter(id=>id!==doc.id)
     updateScope();await loadDocs()
    }catch(e){feedback.textContent=e.message}
   }
  }
 }catch(e){feedback.textContent=e.message}
}
function library(){
 if(busy)return
 if(innerWidth<=750)panel(false)
 feedback.textContent=''
 kb.showModal();loadDocs()
}
$('#library').onclick=$('#scope').onclick=library
$('#attach').onclick=()=>{if(!busy){library();$('#file').click()}}
$('#upload').onclick=()=>$('#file').click()
$('#ready').onclick=$('#kbClose').onclick=()=>{if(current)current.selected=[...selected];kb.close();box.focus()}
$('#resetDocs').onclick=()=>{selected.clear();updateScope();loadDocs()}
$('#file').onchange=async e=>{
 const files=Array.from(e.target.files);e.target.value=''
 $('#upload').disabled=true
 const results=[]
 for(const file of files){
  feedback.textContent=file.name+' okunuyor…'
  try{
   if(file.size>15*1024*1024)throw Error('15 MB sınırı aşıldı.')
   const r=await fetch('/documents?name='+encodeURIComponent(file.name),{method:'POST',body:file})
   const data=await r.json()
   if(!r.ok)throw Error(data.detail)
   if(selected.size<10)selected.add(data.id)
   results.push(file.name+' eklendi.')
  }catch(err){results.push(file.name+': '+err.message)}
 }
 feedback.textContent=results.join(' ')
 $('#upload').disabled=false;updateScope();await loadDocs()
}






