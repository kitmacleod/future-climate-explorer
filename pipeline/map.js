const t=require('/home/user/work/node_modules/topojson-client'),g=require('/home/user/work/node_modules/d3-geo'),fs=require('fs');
const w=JSON.parse(fs.readFileSync('/home/user/work/node_modules/world-atlas/countries-50m.json'));
const W=700,H=900,box={type:'MultiPoint',coordinates:[[-10.8,60.9],[10.2,60.9],[-10.8,42],[10.2,42]]};
const p=g.geoMercator().fitExtent([[0,0],[W,H]],box); p.clipExtent([[-1200,-500],[W+900,H+500]]);
const path=g.geoPath(p).digits(1), f=t.feature(w,w.objects.countries).features;
const uk=['United Kingdom','Isle of Man','Jersey','Guernsey'];
const out={k:p.scale(),tr:p.translate(),W,H,uk:f.filter(x=>uk.includes(x.properties.name)).map(path).join(''),land:f.filter(x=>!uk.includes(x.properties.name)).map(x=>path(x)).filter(Boolean)};
fs.writeFileSync('/home/user/work/app/map.json',JSON.stringify(out)); console.log(out.k,out.tr,out.uk.length,out.land.join('').length,p([-3.2,55.95]));
