from barrier import *
def dispatch(case):
 z0=np.load(case+'_bar.npz');k,y=z0['k'],z0['y']
 load=D+P*k
 t=time.time();failed=[];cuts=[]
 out=np.zeros((8760,G+L))
 m=build(np.arange(24),case,fixed=(k,y))
 m.Params.InfUnbdInfo=1;m.Params.Presolve=0;m.Params.DualReductions=0
 v=m.getVars();bc=m.getConstrs()[:24*B]
 for day in range(365):
  s=slice(day*24,(day+1)*24)
  m.setAttr('RHS',bc,load[s].ravel())
  m.setAttr('UB',v[:24*G],A[s].ravel())
  m.optimize()
  if m.Status!=2:
   failed.append(day)
   lam=np.array(m.getAttr('FarkasDual',bc)).reshape(24,B)
   coeff=np.r_[(lam*P[s]).sum(0),np.abs(lam[:,i]-lam[:,j]).sum(0)]
   cuts.append(np.r_[coeff,coeff@np.r_[k,y]+m.FarkasProof]);continue
  out[s]=np.hstack((np.array(m.getAttr('X')[:24*G]).reshape(24,G),np.array(m.getAttr('X')[24*G:]).reshape(24,L)))
 m.dispose()
 print(case,'failed days',len(failed),failed[:15],time.time()-t,flush=True)
 if failed:
  np.save(case+'_cuts.npy',np.array(cuts));return failed
 # join adjacent blocks only when relaxed boundary ramp constraints are violated
 joined=set()
 for iteration in range(365):
  bad=np.flatnonzero((abs(np.diff(out[:,R],axis=0))>r+1e-5).any(1))+1
  if not len(bad):break
  assert (bad%24==0).all()
  joined.update(bad//24)
  boundaries=sorted(set(range(366))-joined)
  for a,e in zip(boundaries,boundaries[1:]):
   if not ((bad>24*a)&(bad<24*e)).any():continue
   s=slice(a*24,e*24);T=24*(e-a)
   m=build(np.arange(a*24,e*24),case,fixed=(k,y))
   m.optimize();assert m.Status==2
   x=np.array(m.getAttr('X'));m.dispose()
   out[s]=np.hstack((x[:T*G].reshape(T,G),x[T*G:].reshape(T,L)))
 gen=out[:,:G];flow=out[:,G:]
 res=-load.copy()
 for a,loc in enumerate(gb):res[:,loc]+=gen[:,a]
 for a in range(L):res[:,i[a]]-=flow[:,a];res[:,j[a]]+=flow[:,a]
 err=max(abs(res).max(),(abs(flow)-cap-y).max(),(gen-A).max(),-gen.min(),(abs(np.diff(gen[:,R],axis=0))-r).max(),abs(k.sum()-10000),abs(k[~z[case]]).max(initial=0),-k.min(),-y.min())
 assert err<1e-4,err
 np.savez_compressed(case+'_year.npz',gen=gen,flow=flow,k=k,y=y,err=err)
 print(case,'verified',err,'cost',gen.sum(0)@c+y@price,'joined',len(joined),flush=True)
 return []
if __name__=='__main__':
 import sys
 for case in sys.argv[1:]:
  bad=dispatch(case)
  np.savetxt(case+'_bad.txt',bad,fmt='%d')



