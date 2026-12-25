const {chromium}=require("playwright"),fs=require("fs"),path=require("path")
;(async()=>{
const url="http://127.0.0.1:8000",wav=path.resolve('../logs/m9-'+Date.now()+'.wav')
const r=await fetch(url+'/voice/speak',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text:'Hesap makinesini aç ve sonra not defterini aç.'})})
fs.writeFileSync(wav,Buffer.from(await r.arrayBuffer()))
const b=await chromium.launch({channel:'chrome',args:['--mute-audio','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--use-file-for-fake-audio-capture='+wav+'%noloop']})
try{
const p=await b.newPage();let actions=[]
await p.route('**/automation/run',async r=>{actions=r.request().postDataJSON().steps.map(s=>s.action);console.log(actions);await r.fulfill({json:{message:'test'}})})
await p.route('**/chat/stream',r=>r.abort())
p.on('response',async r=>{if(r.url().includes('/voice/listen'))console.log(await r.text())})
await p.goto(url)
await p.click('#mic')
await p.getByText('Sesle başlatma kapalı. İşlem yapılmadı.',{exact:true}).waitFor({timeout:25000})
await p.waitForFunction(()=>document.querySelector('#voiceStatus').textContent.includes('Dinliyorum'),null,{timeout:15000})
await p.click('#mic')
require('node:assert/strict').deepEqual(actions,[])
console.log('No launch, listening resumed')
}finally{await b.close();fs.unlinkSync(wav)}
})()
