// Local interactive check. No background capture or transcript logging.
const {chromium}=require("playwright")
const url='http://127.0.0.1:8000'
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:false,ignoreDefaultArgs:['--mute-audio']})
 let sid
 try{
  const p=await browser.newPage()
  await p.route('**/*',r=>r.request().url().startsWith(url+'/')&&!r.request().url().includes('/automation/')?r.continue():r.abort())
  await p.goto(url)
  await p.evaluate(()=>{
   const el=document.createElement('div')
   el.id="test-instructions"
   el.style.cssText="padding:12px;text-align:center;color:var(--accent);background:var(--side)"
   el.textContent='M10 • Sesli sohbet düğmesine bas, izin ver ve Dinliyorum yazınca “Merhaba, sadece merhaba de” söyle. Yanıtı bekle.'
   document.querySelector('main').prepend(el)
  })
  let chatResponse
  p.on('response',res=>{if(res.url().endsWith('/chat/stream'))chatResponse=res})
  const listen=await p.waitForResponse(r=>r.url().includes('/voice/listen'),{timeout:180000})
  if(!listen.ok())throw Error('Mikrofon sesi çözümlenemedi.')
  const transcript=(await listen.json()).text.toLocaleLowerCase('tr')
  const r=chatResponse||await p.waitForResponse(resp=>resp.url().endsWith('/chat/stream'),{timeout:30000})
  const events=(await r.text()).trim().split('\n').map(JSON.parse)
  sid=events.at(-1).id
  if(!sid||!transcript.trim())throw Error('Sesli mesaj yanıtı doğrulanamadı.')
  await p.waitForFunction(()=>document.querySelector('#voiceStatus').textContent.includes('Dinliyorum'),null,{timeout:60000})
  await p.click('#mic')
  await p.evaluate(()=>{
   const el=document.querySelector('#test-instructions')
   el.textContent='Konuşman yazıya dönüştü mü ve yanıtı sesli duydun mu?'
   for(const label of ['Evet','Hayır']){
    const b=document.createElement('button')
    b.style.display='inline-block'
    b.textContent=label
    b.onclick=()=>el.dataset.answer=label
    el.append(b)
   }
  })
  await p.waitForFunction(()=>document.querySelector('#test-instructions').dataset.answer,null,{timeout:60000})
  if(await p.locator('#test-instructions').getAttribute('data-answer')!=='Evet')throw Error('Ses çıkışı doğrulanamadı.')
 }finally{
  await browser.close()
  if(sid)await fetch(url+'/sessions/'+sid,{method:'DELETE'})
 }
})().catch(e=>{console.error(e.message);process.exitCode=1})


