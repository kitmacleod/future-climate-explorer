"""Towns in Ireland: names in English, Dublin suburbs thinned out, climate from E-OBS_EU (HadUK-Grid covers only the UK)."""
import json,subprocess,numpy as np
NAME={'Luimneach':'Limerick','Gaillimh':'Galway','Loch Garman':'Wexford','Droichead Nua':'Newbridge','Cluain Meala':'Clonmel','An Muileann gCearr':'Mullingar','An Ros':'Rush','Trá Mhór':'Tramore','Cill Airne':'Killarney','Ráth Luirc':'Charleville'}
SKIP={'Nenagh Bridge','Cherryville','Old Kilcullen','Dunlewy','Moyross','Kilquade','Eadestown','Confey','Derry','Knocklyon','Hartstown'}
KEEP={'Dublin','Dún Laoghaire','Swords','Tallaght','Malahide','Howth','Blanchardstown','Clondalkin','Lucan','Dundrum'}   # within 14 km of central Dublin
def towns():
    """-> name, region, lat, lon, population; largest first"""
    c=json.loads(subprocess.check_output(['node','-e',"console.log(JSON.stringify(require('/home/user/work/node_modules/all-the-cities').filter(x=>x.country=='IE'&&x.population>=2000&&!/^PPLX/.test(x.featureCode)).map(x=>[x.name,'Ireland',x.loc.coordinates[1],x.loc.coordinates[0],x.population])))"]))
    o=[]
    for n,r,y,x,p in sorted(c,key=lambda a:-a[4]):
        n=NAME.get(n,n)
        if n in SKIP or any(q[0]==n for q in o) or (n not in KEEP and np.hypot(y-53.349,(x+6.26)*.597)*111.2<14): continue
        o.append((n,r,y,x,p))
    return o
