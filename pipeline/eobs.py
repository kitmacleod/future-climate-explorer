"""Download E-OBS_EU (CC BY 4.0) daily high, low and rainfall from the Copernicus Climate Data Store.
Needs the PRIVATE-TOKEN header, which the network proxy adds; no key is read or stored here."""
import json,sys,time,urllib.request,os
B='https://cds.climate.copernicus.eu/api/retrieve/v1/';O='/home/user/work/dl/eobs/';os.makedirs(O,exist_ok=True)
def call(u,d=None):
    r=urllib.request.Request(u,json.dumps(d).encode() if d else None,{'Content-Type':'application/json'})
    try: return json.load(urllib.request.urlopen(r,timeout=60))
    except urllib.error.HTTPError as e: sys.exit(f'{e.code} {e.read()[:600]}')
def get(var,product,version,res='0_1deg'):
    p=f'{O}{var}.zip'
    if os.path.exists(p): return
    q=dict(licence_type='open_data_licence',product_type=product,variable=[var],grid_resolution=res,version=[version])
    j=call(B+'processes/insitu-gridded-observations-europe/execution',dict(inputs=q)); i=j['jobID']; print(var,i,flush=True)
    while (s:=call(B+'jobs/'+i)['status']) not in('successful','failed','rejected'): time.sleep(10)
    a=call(B+'jobs/'+i+'/results')['asset']['value']; print(var,s,a['file:size']/1e9,'GB',flush=True)
    urllib.request.urlretrieve(a['href'],p+'.part'); assert os.path.getsize(p+'.part')==a['file:size']; os.rename(p+'.part',p)
if __name__=='__main__': get(sys.argv[1],sys.argv[2],sys.argv[3])
