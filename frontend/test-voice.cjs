const {chromium}=require('playwright'),fs=require('fs'),path=require('path')
const url='http://127.0.0.1:8000'
;(async()=>{
 const wav=path.resolve('../logs/voice-'+Date.now()+'.wav')
 const resp=await fetch(url+'/voice/speak',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:'Merhaba, sadece merhaba diye cevap ver.'})})
 if(!resp.ok)throw Error(await resp.text())
 fs.writeFileSync(wav,Buffer.from(await resp.arrayBuffer()))
 let browser,sid
 try{
 browser=await chromium.launch({channel:'chrome',args:['--mute-audio','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-audio-capture='+wav+'%noloop']})
 const p=await browser.newPage()
 p.setDefaultTimeout(13000)
 p.on('pageerror',console.error)
 p.on('console',m=>{if(m.type()==='error')console.log(m.text())})
 await p.route('**/*',r=>r.request().url().startsWith(url+'/')?r.continue():r.abort())
 await p.addInitScript(()=>{document.addEventListener('playing',()=>window.played=true,true);const A=window.Audio;window.Audio=class extends A{constructor(){super();this.onplaying=()=>window.played=true}}})
 await p.goto(url)
 const wait=p.waitForResponse(r=>r.url().endsWith('/chat/stream'),{timeout:24000})
 await p.click('#mic')
 sid=JSON.parse((await (await wait).text()).trim().split('\n').pop()).id
 console.log(await p.locator('article').innerText())
 await p.waitForFunction(()=>window.played===true)
 await p.waitForFunction(()=>document.querySelector('#voiceStatus').textContent.includes('Dinliyorum'),null,{timeout:25000})
 console.log('automatic playback and return OK')
 await p.click('#mic')
 console.log(await p.locator('#voiceStatus').innerText())
 }finally{
 if(browser)await browser.close()
 if(sid)await fetch(url+'/sessions/'+sid,{method:'DELETE'})
 fs.unlinkSync(wav)
 }
})()

