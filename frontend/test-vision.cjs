const {chromium}=require('playwright'),assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome'})
 try{
  const p=await browser.newPage()
  const errors=[],requests=[]
  p.on('pageerror',err=>errors.push(err.message))
  await p.route('**/*',r=>{
    const url=new URL(r.request().url())
    if(url.origin!=='http://127.0.0.1:8000'){errors.push(url.origin);return r.abort()}
    if(url.pathname.startsWith('/vision/'))requests.push(url.pathname)
    return r.continue()
  })
  await p.addInitScript(()=>{
    window.testTracks=[]
    window.makeImage=()=>{
     const c=document.createElement('canvas')
     c.width=960;c.height=420
     const g=c.getContext('2d')
     g.fillStyle='white';g.fillRect(0,0,960,420)
     g.fillStyle='black';g.font='bold 56px Arial'
     g.fillText('Türkçe ışık 7429',70,95)
     g.fillStyle='red';g.fillRect(100,160,180,180)
     g.fillStyle='blue';g.beginPath();g.arc(550,250,98,0,Math.PI*2);g.fill()
     return c
    }
    async function fake(opts){
     if(opts.audio!==false)throw Error('audio')
     if(window.deny)throw new DOMException('deny','NotAllowedError')
     const c=window.makeImage(),s=c.captureStream(10)
     const t=s.getVideoTracks()[0];window.testTracks.push(t)
     const tick=setInterval(()=>{if(t.readyState==='ended')clearInterval(tick);else t.requestFrame()},100)
     return s
    }
    navigator.mediaDevices.getUserMedia=fake
    navigator.mediaDevices.getDisplayMedia=fake
  })
  p.setDefaultTimeout(8000)
  await p.goto('http://127.0.0.1:8000/')
  await p.click('#visionOpen')
  assert.equal(await p.evaluate(()=>testTracks.length),0)
  await p.evaluate(()=>window.deny=true)
  await p.click('#useCamera')
  await p.waitForFunction(()=>document.querySelector('#visionState').textContent.includes('İzin'))
  await p.evaluate(()=>window.deny=false)
  await p.click('#useCamera');await p.click('#takeFrame')
  await p.waitForSelector('#vision canvas')
  assert.equal(await p.evaluate(()=>testTracks[0].readyState),'ended')
  await p.click('#useCamera');await p.waitForSelector('#takeFrame')
  await p.keyboard.press('Escape')
  await p.waitForFunction(()=>testTracks[1].readyState==='ended')
  await p.click('#visionOpen');await p.click('#useScreen')
  await p.waitForFunction(()=>testTracks[2]?.readyState==='ended')
  assert.equal(await p.inputValue('#visionMode'),'screen')
  assert.equal(requests.length,0)
  async function run(){
    await p.click('#visionRun')
    await p.waitForSelector('#visionRun:enabled',{timeout:180000})
    if(!await p.isVisible('#visionAnswer')) throw Error(await p.innerText('#visionState'))
    return p.innerText('#visionAnswer pre')
  }
  if(process.argv.includes('--live')){
   await p.fill('#visionQuestion','Ekrandaki dört basamaklı sayı nedir?')
   const screen=await run()
   console.log('screen',screen.slice(0,100))
   assert(screen.includes('7429'))
  }
  const data=await p.evaluate(()=>makeImage().toDataURL().split(',')[1])
  await p.setInputFiles('#imageInput',{name:'test.png',mimeType:'image/png',buffer:Buffer.from(data,'base64')})
  await p.waitForSelector('#visionRun:enabled')
  if(process.argv.includes('--live')){
   await p.selectOption('#visionMode','ocr')
   const ocr=await run()
   console.log('ocr',ocr.slice(0,100));assert(ocr.includes('7429'))
   await p.selectOption('#visionMode','photo')
   await p.fill('#visionQuestion','İki şeklin rengini Türkçe söyle.')
   const desc=await run()
   console.log('photo',desc.slice(0,160))
   assert(/kırmızı/i.test(desc.toLocaleLowerCase('tr'))&&/mavi/i.test(desc))
  }
  await p.click('#visionClose');await p.setViewportSize({width:375,height:690})
  await p.click('#visionOpen')
  assert.equal(await p.isVisible('#vision canvas'),false)
  assert.equal(await p.innerText('#visionAnswer pre'),'')
  assert(await p.evaluate(()=>document.querySelector('#vision').scrollWidth<=document.querySelector('#vision').clientWidth))
  assert.deepEqual(errors,[])
  console.log('local UI, capture, denial, teardown, small screen OK',requests)
 }finally{await browser.close()}
})()
