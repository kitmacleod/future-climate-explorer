// Coastlines and borders for the Europe map: Mercator, clipped to Europe, North Africa and the Near East.
const R='/home/user/work/node_modules/',t=require(R+'topojson-client'),g=require(R+'d3-geo'),fs=require('fs');
const w=JSON.parse(fs.readFileSync(R+'world-atlas/countries-50m.json')),W=1000,H=1000;
const p=g.geoMercator().fitExtent([[0,0],[W,H]],{type:'MultiPoint',coordinates:[[-25,71],[45,71],[-25,30],[45,30]]}); p.clipExtent([[-600,-500],[1700,1500]]);
const path=g.geoPath(p).digits(1),c=w.objects.countries;
const out={k:p.scale(),tr:p.translate(),land:path(t.feature(w,w.objects.land)),lines:path(t.mesh(w,c,(a,b)=>a!==b)),eu:[p([-24,71]),p([42,33])]};
fs.writeFileSync('/home/user/work/europe/map.json',JSON.stringify(out)); console.log(out.land.length,out.lines.length,out.eu);
