"""Add each pool place's population (GeoNames), used to choose the better-known of two places that are almost level."""
import json,subprocess
c=json.loads(subprocess.check_output(['node','-e',"console.log(JSON.stringify(require('/home/user/work/node_modules/all-the-cities').filter(x=>x.loc.coordinates[1]>25&&x.loc.coordinates[1]<73&&x.loc.coordinates[0]>-30&&x.loc.coordinates[0]<45).map(x=>[x.loc.coordinates[1],x.loc.coordinates[0],x.population])))"]))
P={}
for y,x,p in c: k=(round(y,3),round(x,3)); P[k]=max(P.get(k,0),p)
for d in('app','europe'):
    f=f'/home/user/work/{d}/pool.json'; F=json.load(open(f)); miss=[q['n'] for q in F if (q['lat'],q['lon']) not in P]; print(d,len(F),'no population',miss)
    F=[{**{k:v for k,v in q.items() if k!='clim'},'pop':P.get((q['lat'],q['lon']),0),'clim':q['clim']} for q in F]
    open(f,'w').write('[\n'+',\n'.join(json.dumps(q,separators=(',',':'),ensure_ascii=False) for q in F)+'\n]\n')
