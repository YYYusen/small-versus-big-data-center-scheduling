import numpy as np,pandas as pd,gurobipy as gp,os,time
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
env=gp.Env(empty=True);env.setParam('OutputFlag',0);env.start()
z=dict(np.load('inputs_1h.npz'))
sites=pd.read_csv('site_evidence.csv').query('in_primary == True')
existing=sites.groupby('bus').MW.sum().reindex(range(1,124),fill_value=0).to_numpy()
bau=10000*existing/existing.sum()
z['BAU']=existing>0
assert np.array_equal(z['BAU'],z['ELS'])
D=z['D_MW'];A=z['available_MW'];P=z['IT_to_grid']
b=pd.read_csv('bus_inputs.csv');g=pd.read_csv('fleet.csv');l=pd.read_csv('corridors.csv')
l['i']=l[['from_bus','to_bus']].min(axis=1)-1;l['j']=l[['from_bus','to_bus']].max(axis=1)-1
l=l.groupby(['i','j'],as_index=False).agg(cap=('capacity_MW','sum'),price=('annual_USD_per_MW','min'))
i,j,cap,price=[l[k].values for k in l]
gb=g.bus_id.values-1;c=g.cost_c1_USD_per_MWh.values
R=np.flatnonzero(g.ramp_MW_h<g.nameplate_2040_MW)
r=g.ramp_MW_h.values[R]
B=len(b);G=len(g);L=len(l)
def build(hr,case,weights=None,fixed=None):
 # COO triplets, numbered in new-build, generation and signed-flow blocks
 T=len(hr);plan=fixed is None
 n=B+L if plan else 0
 gen=np.arange(T*G).reshape(T,G)+n
 flow=np.arange(T*L).reshape(T,L)+n+T*G
 nv=n+T*(G+L)
 rows=[];cols=[];vals=[];rhs=[];sense=[]
 def block(x,s):
  a=np.asarray(x);v=np.arange(len(rhs),len(rhs)+a.size).reshape(a.shape)
  rhs.extend(a.ravel());sense.extend([s]*a.size);return v
 def term(row,col,val):
  a,d,e=np.broadcast_arrays(row,col,val)
  rows.append(a.ravel());cols.append(d.ravel());vals.append(e.ravel())
 bal=block(D[hr] if plan else D[hr]+P[hr]*fixed[0],'=')
 term(bal[:,gb],gen,1)
 term(bal[:,i],flow,-1);term(bal[:,j],flow,1)
 if plan:
  term(bal,np.arange(B),-P[hr]);term(block(10000.,'='),np.arange(B),1)
  for sign in (1,-1):
   limit=block(np.tile(cap,(T,1)),'<')
   term(limit,flow,sign);term(limit,B+np.arange(L),-1)
 q=np.where(np.diff(hr)==1)[0]
 for sign in (1,-1):
  ramp=block(np.tile(r,(len(q),1)),'<')
  term(ramp,gen[q+1][:,R],sign);term(ramp,gen[q][:,R],-sign)
 col=np.concatenate(cols);ix=col.argsort(kind='stable')
 mat=(np.concatenate(vals)[ix].astype(float),np.concatenate(rows)[ix].astype(np.int32),np.r_[0,np.cumsum(np.bincount(col,minlength=nv))].astype(np.int32))
 mx=1e100
 lim=np.full(T*L,mx) if plan else np.tile(cap+fixed[1],T)
 lb=np.r_[np.zeros(n+T*G),-lim]
 ub=np.r_[np.where(z[case],mx,0.),np.full(L,mx),A[hr].ravel(),lim] if plan else np.r_[A[hr].ravel(),lim]
 obj=np.r_[np.zeros(B),price,np.outer(weights,c).ravel(),np.zeros(T*L)] if plan else np.r_[np.tile(c,T),np.zeros(T*L)]
 if plan and case=='BAU':
  lb[:B]=bau;ub[:B]=bau
 m=gp.loadModel(env=env,numvars=nv,numconstrs=len(rhs),obj=obj,lb=lb,ub=ub,constr_csc=mat,sense=sense,rhs=rhs)
 m.Params.Threads=4;m.Params.Method=2 if plan else 1
 if plan:
  m.Params.Crossover=0;m.Params.BarConvTol=1e-8;m.Params.OutputFlag=1;m.Params.LogFile=case+".log"
 return m
def sample():
 # pair each month's highest residual load day with the day closest to monthly average profiles
 net=D.sum(1)-A[:,c==0].sum(1)
 f=np.stack([net,D.sum(1),P.mean(1)],1)
 f=(f/f.std(0)).reshape(365,-1)
 days=[];weights=[]
 for month in range(1,13):
  a=np.where(pd.date_range('2019-01-01',periods=365).month==month)[0]
  peak=a[net.reshape(365,24)[a].max(1).argmax()]
  rest=a[a!=peak]
  typ=rest[((f[rest]-f[rest].mean(0))**2).sum(1).argmin()]
  days.extend([typ,peak]);weights.extend([len(rest),1])
 return np.array(days),np.array(weights)
def solve(case,extra=[]):
 days,w=sample()
 for day in sorted(set(extra)-set(days)):
  month=pd.Timestamp('2019-01-01')+pd.Timedelta(days=int(day))
  w[2*(month.month-1)]-=1;days=np.append(days,day);w=np.append(w,1)
 idx=days.argsort();hr=(24*days[idx,None]+np.arange(24)).ravel()
 start=time.time()
 m=build(hr,case,w[idx].repeat(24))
 print(case,'built',len(hr),time.time()-start,flush=True)
 m.optimize();assert m.Status==2,m.Status
 x=np.array(m.getAttr('X')[:B+L]);m.dispose()
 print(case,'plan',time.time()-start,x[B:]@price,np.round(x[:B][x[:B]>.01],2),flush=True)
 np.savez(case+'_bar.npz',k=x[:B],y=x[B:],days=days,weights=w)
if __name__=='__main__':
 for case in ['ELS','FLEX']:solve(case)


