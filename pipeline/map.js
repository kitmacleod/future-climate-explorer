// Coastlines for the UK and Ireland map: detailed (1:10m) for the UK, Isle of Man, Channel Islands and Ireland, 1:50m elsewhere.
const R='/home/user/work/node_modules/',t=require(R+'topojson-client'),g=require(R+'d3-geo'),fs=require('fs');
const read=n=>JSON.parse(fs.readFileSync(R+`world-atlas/countries-${n}m.json`)),a=read(10),b=read(50),W=700,H=900;
const p=g.geoMercator().fitExtent([[0,0],[W,H]],{type:'MultiPoint',coordinates:[[-10.8,60.9],[10.2,60.9],[-10.8,42],[10.2,42]]}); p.clipExtent([[-1200,-500],[W+900,H+500]]);
const path=g.geoPath(p).digits(1),home=['United Kingdom','Isle of Man','Jersey','Guernsey','Ireland'],is=x=>home.includes(x.properties.name),fa=t.feature(a,a.objects.countries).features.filter(is),fb=t.feature(b,b.objects.countries).features;
const thin=s=>s.replace(/M[^MZ]*Z?/g,r=>{const q=r.slice(1).replace('Z','').split('L').map(c=>c.split(',').map(Number)),o=[q[0]];for(const c of q.slice(1,-1)){const l=o[o.length-1];if(Math.hypot(c[0]-l[0],c[1]-l[1])>=.35)o.push(c)}o.push(q[q.length-1]);return o.length<4?'':'M'+o.join('L')+'Z'});
const border=path(t.mesh(a,a.objects.countries,(x,y)=>x!==y&&is(x)&&is(y)));
const out={k:p.scale(),tr:p.translate(),W,H,uk:fa.map(x=>thin(path(x))).join(''),border,land:fb.filter(x=>!is(x)).map(x=>path(x)).filter(Boolean),box:[p([-10.7,60.95]),p([1.9,49.85])]};
fs.writeFileSync('/home/user/work/app/map.json',JSON.stringify(out)); console.log(out.uk.length,out.border.length,out.land.join('').length,out.box);
