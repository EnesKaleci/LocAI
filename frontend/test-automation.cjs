const {chromium}=require('playwright')
const assert=require('node:assert/strict')
;(async()=>{
 const b=await chromium.launch({channel:'chrome'})
 try{
 const p=await b.newPage({viewport:{width:1200,height:800}})
 p.setDefaultTimeout(3500)
 const commands=[]
 await p.route('**/automation/run',async route=>{
  commands.push(...route.request().postDataJSON().steps.map(s=>s.action))
  await route.fulfill({json:{message:'Test '+commands.length}})
 })
 await p.goto('http://127.0.0.1:8000/')
 await p.click('#shortcuts')
 await p.click('[data-action="calculator"]')
 await p.getByText('Test 1',{exact:true}).waitFor()
 for(const text of ['Not defterini aç.','Proje klasörünü aç']){
  const n=commands.length+1
  await p.fill('form textarea',text)
  await p.click('#send')
  await p.getByText('Test '+n,{exact:true}).waitFor()
 }
 assert.deepEqual(commands,['calculator','notepad','folder'])
  await p.fill('form textarea','Chrome’u aç ve sonra sesi yüzde otuz yap ve Discord’u aç')
 await p.click('#send')
 await p.getByText('Test 6',{exact:true}).waitFor()
 assert.deepEqual(commands.slice(-3),['chrome','volume','discord'])
 await p.fill('form textarea','Spotify aç ve bilgisayarı kapat')
 await p.click('#send')
 await p.getByText('Güç komutlarını tek başına söyle.').waitFor()
 assert.equal(commands.length,6)
 console.log('UI OK',commands)
 }finally{await b.close()}
})()

