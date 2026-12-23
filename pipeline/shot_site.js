// Check the built site under its GitHub Pages path (serve the folder above future-climate-explorer/ on port 8140 first).
const {chromium}=require('playwright-core');const U='http://localhost:8140/future-climate-explorer/',O='/home/user/work/data/';
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
const p=await b.newPage({viewport:{width:1280,height:860}});p.on('pageerror',e=>console.log('ERR',e.message));p.on('response',r=>r.status()>=400&&console.log(r.status(),r.url()));
await p.goto(U);await p.waitForTimeout(500);await p.screenshot({path:O+'w_home.png',fullPage:true});
for(const [n,h] of [['UK and Ireland','Newcastle'],['Europe trial','Toulouse']]){await p.click(`nav >> text="${n}"`);await p.waitForSelector('#votes div');console.log(n,p.url(),await p.textContent('#head'));await p.click('.links >> text=Methodology');await p.waitForSelector('#method h1');await p.click('#method a[data-home]');await p.click('#up');console.log('home',p.url())}
await p.click('nav >> text=Methodology');console.log(p.url(),await p.textContent('h1'));await p.click('text=Back to the explorer');await p.waitForSelector('#votes div');console.log(p.url());
const m=await b.newPage({viewport:{width:390,height:844},colorScheme:'dark'});await m.goto(U);await m.waitForTimeout(400);console.log('overflow',await m.evaluate(()=>document.documentElement.scrollWidth-innerWidth));await m.screenshot({path:O+'w_mob.png',fullPage:true});
await b.close()})();
