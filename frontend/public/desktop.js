const groups=[
 ['Uygulamalar',{chrome:'Chrome',spotify:'Spotify',discord:'Discord',steam:'Steam',epic:'Epic Games',calculator:'Hesap makinesi',notepad:'Not defteri',folder:'Proje klasörü'}],
 ['Oyunlar',{cs2:'Counter-Strike 2',fortnite:'Fortnite',ready:'Ready or Not',construction:'Construction Simulator'}],
 ['Sistem',{stats:'Donanım durumu',shot:'Ekran görüntüsü al',up:'Sesi artır',down:'Sesi azalt',mute:'Sesi kapat',unmute:'Sesi aç'}]
]
const normalizeCmd=s=>s.toLocaleLowerCase('tr').replaceAll('ı','i').replace(/[’']/g,'').replace(/[.!?]+$/,'').replace(/\s+/g,' ').trim()
const names=new Map()
for(const [header,items] of groups){
 add($('#groups'),'h4',header.toLocaleUpperCase('tr'))
 const group=add($('#groups'),'section')
 for(const [key,label] of Object.entries(items)){
  const b=add(group,'button',label);b.dataset.action=key
  if(header!=='Sistem')names.set(normalizeCmd(label),key)
 }
}
for(const [key,aliases] of Object.entries({calculator:['esap makinesi'],chrome:['google chrome','krom'],cs2:['cs2','cs 2','cs iki','counter strike 2','counter strike iki'],discord:['diskord'],spotify:['spotifay'],folder:['locai proje klasörü'],epic:['epic games launcher'],ready:['redi or not']})){
 for(const alias of aliases)names.set(alias,key)
}
const singles=new Map([
 ['up',/^(?:sesi|ses seviyesini) (?:artir|arttir|yükselt)$/],
 ['down',/^(?:sesi|ses seviyesini) (?:azalt|kis|düşür)$/],
 ['mute',/^(?:sesi kapat|sessize al)$/],['unmute',/^(?:sesi aç|sessizden çikar)$/],
 ['shot',/^(?:ekran görüntüsü al|ekran resmi çek|ekran görüntüsünü al)$/],
 ['stats',/^(?:donanim|sistem|bilgisayar)(?:in)? (?:durumu|durumunu|bilgilerini)(?: söyle| oku| göster| nedir)?$/],
 ['shutdown',/^bilgisayari kapat$/],['restart',/^bilgisayari yeniden başlat$/],
 ['cancel',/^(?:(?:geri sayimi|kapatmayi|yeniden başlatmayi) )?iptal et$/]
])
function numberTR(s){
 if(/^\d{1,3}$/.test(s))return Number(s)
 if(s==='yüz')return 100
 const units='sifir bir iki üç dört beş alti yedi sekiz dokuz'.split(' ')
 const tens='- on yirmi otuz kirk elli altmiş yetmiş seksen doksan'.split(' ')
 if(units.includes(s))return units.indexOf(s)
 const parts=s.split(' '),t=tens.indexOf(parts[0]),u=parts[1]?units.indexOf(parts[1]):0
 return parts.length<=2&&t>0&&u>=0?t*10+u:NaN
}
function parseStep(s){
 s=s.replace(/^lütfen | lütfen$/g,'')
 for(const [action,re] of singles)if(re.test(s))return {action}
 const open=s.match(/^(.+?) (?:aç|başlat|açar misin)$/)
 if(open){
  const name=open[1],key=names.get(name)||names.get(name.replace(/(?:n|y)?[iuü]$/,''))
  if(key)return {action:key}
 }
 const level=s.match(/^(?:sesi|ses seviyesini) (?:yüzde |% ?)?(.+?) (?:yap|ayarla)$/)
 if(level){
  const value=numberTR(level[1]);if(value>=0&&value<=100)return {action:'volume',value}
  return {error:'Ses düzeyi 0 ile 100 arasında olmalı.'}
 }
 const find=s.match(/^(?:dosya|klasör) ara[: ]+(.+)$/)||s.match(/^(.+?) (?:dosyasini|klasörünü) (?:bul|ara)$/)
 if(find)return {action:'search',value:find[1]}
 return null
}
function shortcut(message,spoken=false){
 const raw=normalizeCmd(message).replace(/, (ve sonra|ardindan|sonra|ve) /g,' ve ')
 const steps=raw.split(/(?:,? (?:ve sonra|ardindan|sonra|ve) |, ?)/).map(parseStep)
 if(!steps.some(Boolean))return null
 if(spoken&&steps.some(s=>s&&[...names.values()].includes(s.action))){
  return {blocked:true}
 }
 if(steps.some(s=>!s)||steps.length>5)return {error:'Komutun tüm adımları tanınmadı veya beş adım aşıldı. İşlem yapılmadı.'}
 if(steps.some(s=>s.error))return steps.find(s=>s.error)
 if(steps.length>1&&steps.some(s=>['shutdown','restart','cancel'].includes(s.action)))return {error:'Güç komutlarını tek başına söyle.'}
 return steps
}
const notice=$('#voiceStatus')
let awaitingApproval=false,powerTimer
async function checkPower(){
 clearTimeout(powerTimer)
 try{
  const info=await api('/automation/power')
  $('#powerAlert').hidden=!info.action
  if(info.action){
   $('#powerAlert span').textContent=(info.action==='restart'?'Yeniden başlatma':'Kapanış')+' · '+info.seconds+' sn'
   powerTimer=setTimeout(checkPower,800)
  }
 }catch{if(!$('#powerAlert').hidden)powerTimer=setTimeout(checkPower,1200)}
}
async function runShortcut(steps){
 if(steps[0]?.action==='cancel'){try{notice.textContent=(await api('/automation/cancel','POST')).message;checkPower()}catch{notice.textContent='İptal doğrulanamadı.'}return}
 if(awaitingApproval||busy)return
 const spoken=!!voice.turn
 voice.end()
 if(steps.error){notice.textContent=steps.error;return}
 awaitingApproval=true
 notice.textContent='Windows onay penceresini kontrol et.'
 try{
  const cancel=steps[0].action==='cancel'
  const r=await fetch('/automation/'+(cancel?'cancel':'run'),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({steps})})
  const result=await r.json()
  const text=result.message||(typeof result.detail==='string'?result.detail:'Komut geçersiz. İşlem yapılmadı.')
  if(r.ok&&(spoken||steps.some(s=>s.action==='stats'))&&!steps.some(s=>['mute','volume','up','unmute','shutdown','restart'].includes(s.action)))voice.announce(text.split('\nC:')[0])
  notice.textContent=text
  checkPower()
 }catch{notice.textContent='Çekirdeğe erişilemiyor.'}
 finally{awaitingApproval=false}
}
function perform(step){$('#computer').close();runShortcut([step])}
$('#shortcuts').onclick=()=>{if(innerWidth<=750)panel(false);$('#computer').showModal()}
$('#closeComputer').onclick=()=>$('#computer').close()
for(const btn of document.querySelectorAll('#computer [data-action]'))btn.onclick=()=>perform({action:btn.dataset.action})
$('#level').oninput=e=>$('#levelText').textContent='%'+e.target.value
$('#setLevel').onclick=()=>perform({action:'volume',value:Number($('#level').value)})
$('#findFile').onclick=()=>perform({action:'search',value:$('#fileName').value.trim()})
$('#cancelPower').onclick=()=>runShortcut([{action:'cancel'}])
checkPower()



