import pandas as pd,numpy as np,json,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import Polygon
b=pd.read_csv('bus_inputs.csv')
rows=b.to_dict('records')
# Nearest bus in an equirectangular projection at latitude 31 degrees.
k=np.cos(np.deg2rad(31))
def project(lon,lat):return ((float(lon)+100)*k,float(lat))
xy=np.array([project(r['longitude'],r['latitude']) for r in rows])
state=np.array([project(*p) for p in json.load(open('Texas.geojson'))['geometry']['coordinates'][0]])
mask=MPath(state)
def cell(p):
 v=np.array([[-8.,24],[7,24],[7,38],[-8,38]])
 for q in xy:
  if (p==q).all():continue
  d=(v-(p+q)/2)@(q-p)
  if max(d)<=0:continue
  u=[]
  for i,a in enumerate(v):
   j=(i+1)%len(v)
   if d[i]<=0:u.append(a)
   if (d[i]<=0)!=(d[j]<=0):u.append(a+d[i]/(d[i]-d[j])*(v[j]-a))
  v=np.array(u)
 return v
cells=[cell(p) for p in xy]
assert all(MPath(v).contains_point(p) for v,p in zip(cells,xy))
assert all(mask.contains_point(p) or mask.contains_point(v.mean(0)) or mask.contains_points(v).any() for p,v in zip(xy,cells))
