const C=require('../app/core.js'),fs=require('fs'),r=f=>JSON.parse(fs.readFileSync('/home/user/work/app/'+f));
const pool=r('pool.json'),pl=r('places.json'),W=r('world.json'),cells={};for(let s=0;s<48;s++)for(const c of r(`cells/${s}.json`))cells[c.i]=c;
const mn=(c,v,m)=>m.reduce((t,i)=>t+c[v*12+i],0);
for(const n of['Edinburgh','Glasgow','Aberdeen','Inverness','Belfast','Cardiff','Manchester','Birmingham','Norwich','London','Plymouth']){const p=pl.find(x=>x[0]==n),c={...cells[p[4]],clim:cells[p[4]].towns[pl.indexOf(p)]};
 for(const l of C.LEVELS){const u=C.ukcp(c,l),w=C.world(W,c,p[2],p[3],l),m=C.middle(u),wm=C.middle(w),b=C.nearest(m,c.sd,pool),bw=C.nearest(wm,c.sd,pool),t=C.today(c);const s=x=>`tx+${((mn(x,0,[5,6,7])-mn(t,0,[5,6,7]))/3).toFixed(1)} P${((mn(x,2,[5,6,7])/mn(t,2,[5,6,7])-1)*100).toFixed(0)}%`;
 console.log(n,l,'UKCP',b.s.n,b.d.toFixed(2),s(m),'|',u.length,'| CMIP6',bw.s.n,bw.d.toFixed(2),s(wm), '| hot',c.hot.slice([3,6,9,12][C.LEVELS.indexOf(l)]).slice(0,3).join('/'),'top',c.top[1],'->',c.top[[4,7,10,13][C.LEVELS.indexOf(l)]])}
 if(n=='Edinburgh'){const f=C.features(C.today(pool.find(x=>x.n=='Norwich')));console.log('  Norwich gap',[C.today(c),...C.LEVELS.map(l=>C.middle(C.ukcp(c,l)))].map(x=>C.gap(C.features(x),f,c.sd).toFixed(2)))}}
