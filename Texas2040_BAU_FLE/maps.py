from mapbase import *
from matplotlib.patches import Patch
import sys
e=pd.read_csv('site_evidence.csv').query('in_primary==True')
existing=e.groupby('bus').MW.sum().reindex(range(1,124),fill_value=0).to_numpy()
ks=[existing]+[np.load(Path('.')/(case+'_bar.npz'))['k'] for case in ['BAU','FLEX']]
assert np.allclose(ks[1],existing*10000/1728)
fig=plt.figure(figsize=(18,7.1))
ink='#132e43'; muted='#415d70'
colors=['#e6edf0','#9eddd6','#47b6b3','#2179a0','#153b70']
old={121:('Afton',.5,35.95),34:('Abilene',-3.65,33.2),101:('Denton',3.35,35.22),13:('Red Oak',4.35,34.32),117:('Midlothian',1.45,30.7),99:('Temple',3.05,29.5),47:('San Antonio',-.65,28.2)}
new={16:('Adrian',.1,35.85),14:("O'Donnell",-3.32,34.12),74:('Snyder',.68,33.7),50:('Crane',.75,32.16),26:('McCamey',-.35,30.05),3:('Alpine',-3.51,29.08)}
for u,(K,title,sub) in enumerate(zip(ks,['(a)  Existing data center sample','(b)  BAU in 2040','(c)  FLE in 2040'],['1,728 MW of estimated IT power at 7 sites','10,000 MW added in existing proportions','10,000 MW added at 6 of 123 eligible buses'])):
 x=(u+.5)/3
 fig.text(x,.926,title,fontsize=18,ha='center',weight='bold',color=ink)
 fig.text(x,.875,sub,fontsize=12,ha='center',color=muted)
 ax=fig.add_axes([u/3+.003,.148,.327,.693]);ax.set_aspect('equal');ax.set_xlim(-6.4,6.45);ax.set_ylim(25.45,36.8);ax.axis('off')
 labels=old if u<2 else new
 assert set(np.where(K>1)[0]+1)==set(labels)
 for v,val in zip(cells,K):
  col=colors[np.searchsorted([1e-5,5,10,20],100*val/K.sum(),side='right')]
  p=Polygon(v,fc=col,ec='white',lw=.65)
  ax.add_patch(p);p.set_clip_path(mask,ax.transData)
 ax.plot(*state.T,color='#688193',lw=.85)
 for idx,(label,tx,ty) in labels.items():
  pt=xy[idx-1]
  ax.scatter(*pt,s=24,zorder=5,c=ink,ec='white',lw=.9)
  ax.annotate(label+'  '+format(K[idx-1],',.0f'),pt,(tx,ty),ha='right' if tx<pt[0] else 'left',va='center',fontsize=10.6,color=ink,weight='medium',arrowprops=dict(arrowstyle='-',lw=.85,color=muted,shrinkB=2),bbox=dict(fc='white',alpha=.93,pad=.8,ec='none'))
fig.text(.5,.111,'Share of each panel’s IT total by bus region',ha='center',color=ink,fontsize=12,weight='bold')
fig.legend(handles=[Patch(fc=c,label=l) for c,l in zip(colors,['0%','Below 5%','5 to <10%','10 to <20%','20% or more'])],loc='lower center',bbox_to_anchor=(.5,.043),ncol=5,frameon=False,fontsize=11.5,labelcolor=ink)
fig.text(.5,.019,'Labels show rounded MW at the nearest synthetic bus.  Regions indicate geographic proximity to buses in the Texas 123-bus network.',ha='center',color=muted,fontsize=10.6)

fig.savefig('Texas_BAU_FLE.png',dpi=300)


