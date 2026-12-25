const {chromium}=require('playwright'),assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({channel:'chrome'})
 const p=await b.newPage(),base='http://127.0.0.1:8000',outside=[],errors=[]
 let sid
 try{
  p.on('pageerror',e=>errors.push(e.message))
  await p.route('**/*',r=>{
   if(new URL(r.request().url()).origin===base)return r.continue()
   outside.push(new URL(r.request().url()).origin);return r.abort()
  })
  await p.goto(base)
  await p.click('#model')
  assert.equal(await p.inputValue('#route'),'auto')
  assert.equal(await p.inputValue('#voiceEngine'),'piper')
  await p.selectOption('#route','code')
  await p.reload()
  assert.equal(await p.inputValue('#route'),'code')
  await p.click('#model')
  await p.selectOption('#route','auto')
  await p.click('#closeDlg')
  await p.fill('textarea','Python ile bir sayının iki katını döndüren fonksiyon yaz.')
  const reply=p.waitForResponse(r=>r.url().endsWith('/chat/stream'))
  await p.click('#send')
  sid=JSON.parse((await (await reply).text()).trim().split('\n').pop()).id
  assert(sid)
  await p.locator('article small').filter({hasText:'Qwen2.5 Coder'}).waitFor()
  await p.setViewportSize({width:375,height:700})
  await p.click('#model')
  assert(await p.isVisible('#route'))
  assert.deepEqual(errors,[])
  assert.deepEqual(outside,[])
  console.log('Local-only browser, auto code, voice defaults, mobile settings OK')
 }finally{
  await b.close()
  if(sid)await fetch(base+'/sessions/'+sid,{method:'DELETE'})
 }
})()
