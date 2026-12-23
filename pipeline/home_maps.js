// Map pictures for the home page, taken from the two apps (serve the folder above future-climate-explorer/ on port 8140 first).
const {chromium}=require('playwright-core');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});
for(const [d,c] of [['uk','London'],['europe','Paris']]){const p=await b.newPage({viewport:{width:600,height:900},deviceScaleFactor:1.5});await p.goto(`http://localhost:8140/future-climate-explorer/${d}/`);await p.waitForSelector('#votes div');await p.addStyleTag({content:'#loc{display:none}#map{height:640px!important}'});await p.fill('#q1',c);await p.keyboard.press('Enter');await p.waitForTimeout(1800);await p.locator('#map').screenshot({path:`/home/user/future-climate-explorer/images/${d}.png`});}
await b.close()})();
