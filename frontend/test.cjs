const {chromium}=require('playwright');
(async()=>{
const b=await chromium.launch({channel:'chrome',headless:true});
try{
const p=await b.newPage({viewport:{width:1280,height:800}})
p.on('pageerror',console.error);p.on('console',m=>{if(m.type()==='error')console.log(m.text())})
await p.route('**/*',route=>route.request().url().startsWith('http://127.0.0.1:8000/')?route.continue():route.abort())
await p.goto('http://127.0.0.1:8000');await p.waitForTimeout(700)

const prompt='Test '+Date.now()+'. Sadece merhaba yaz.';await p.fill('form textarea',prompt);await p.keyboard.press('Enter')
await p.waitForSelector('article .listen',{timeout:90000}); console.log(await p.locator('article').innerText())
await p.reload();await p.getByText(prompt,{exact:true}).click();await p.waitForSelector('article section',{timeout:3000})
await p.click('#theme'); await p.click('#prefs');await p.click('#closeDlg')
await p.setViewportSize({width:390,height:760});
p.on('dialog',d=>d.accept());await p.click('#expand');await p.locator('nav div.active').filter({hasText:prompt}).locator('button:last-child').click({timeout:2000});await p.waitForSelector('#welcome',{timeout:3000});console.log('delete OK');await p.click('#ideas button');console.log(await p.inputValue('textarea'))
}finally{await b.close()}
})()




