"""Swap the European half of the app's pool for well-known towns on the E-OBS_EU grid. UK towns keep HadUK-Grid 1 km."""
import json,subprocess,sys,numpy as np; sys.path.insert(0,'/home/user/work/src')
from eobs_check import at
A='/home/user/work/app/'
NAME=dict(zip('IE FR BE NL LU DE ES PT IT CH DK NO SE AT HR SI GR PL CZ SK HU RO BG EE LV LT FI IS CY MT'.split(),'Ireland,France,Belgium,Netherlands,Luxembourg,Germany,Spain,Portugal,Italy,Switzerland,Denmark,Norway,Sweden,Austria,Croatia,Slovenia,Greece,Poland,Czechia,Slovakia,Hungary,Romania,Bulgaria,Estonia,Latvia,Lithuania,Finland,Iceland,Cyprus,Malta'.split(',')))
EN={'Köln':'Cologne','Sevilla':'Seville','Frankfurt am Main':'Frankfurt','Göteborg':'Gothenburg','Hannover':'Hanover','Nürnberg':'Nuremberg','Gasteiz / Vitoria':'Vitoria-Gasteiz','Halle (Saale)':'Halle','Donostia / San Sebastián':'San Sebastián','Genève':'Geneva','Castelló de la Plana':'Castellón de la Plana','Cadiz':'Cádiz','Irákleion':'Heraklion','Padova':'Padua','Lárisa':'Larissa','Ludwigshafen am Rhein':'Ludwigshafen','Antwerpen':'Antwerp','Gent':'Ghent','Brugge':'Bruges','Århus':'Aarhus','Mestre':'Venice','Ostend':'Ostend','Pátra':'Patras','Luimneach':'Limerick','Gaillimh':'Galway','Loch Garman':'Wexford','Cluain Meala':'Clonmel','An Muileann gCearr':'Mullingar','Droichead Nua':'Newbridge'}
SKIP={'Terrassa','Badalona','Sabadell','Torrevieja','Acilia-Castel Fusano-Ostia Antica','Saint-Quentin-en-Yvelines','Cergy-Pontoise','Villeurbanne'}
def cities():
    c=json.loads(subprocess.check_output(['node','-e',"console.log(JSON.stringify(require('/home/user/work/node_modules/all-the-cities').filter(x=>x.population>=15000&&!/^PPLX/.test(x.featureCode)&&'"+' '.join(NAME)+"'.split(' ').includes(x.country)).map(x=>[x.name,x.country,x.loc.coordinates[1],x.loc.coordinates[0],x.population])))"]))
    return sorted((a for a in c if a[0] not in SKIP and 34<=a[2]<=72 and -26<=a[3]<=36),key=lambda a:-a[4])
def thin(c):
    """Largest first: 100,000+ people at least 20 km apart, 30,000+ at least 40 km apart, 15,000+ at least 70 km apart."""
    P=[]
    for a in c:
        g=min([np.hypot(a[2]-b[2],(a[3]-b[3])*np.cos(np.radians(a[2])))*111.2 for b in P] or [999])
        if g>=(20 if a[4]>=1e5 else 40 if a[4]>=3e4 else 70): P.append(a)
    return P
def record(a,r=12):
    e,d=at(a[2],a[3],r)
    return e is not None and dict(n=EN.get(a[0],a[0]),c=NAME[a[1]],lat=round(a[2],3),lon=round(a[3],3),clim=(e*100).round().astype(int).ravel().tolist())
if __name__=='__main__':
    F=json.load(open(A+'pool.json')); uk=[f for f in F if f['c']=='UK']; eu=[r for r in map(record,thin(cities())) if r]
    open(A+'pool.json','w').write('[\n'+',\n'.join(json.dumps(x,separators=(',',':'),ensure_ascii=False) for x in uk+eu)+'\n]\n')
    import collections; print(len(uk),len(eu),collections.Counter(r['c'] for r in eu))
