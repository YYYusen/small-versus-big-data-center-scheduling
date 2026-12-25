from mapbase import *
import re
g=pd.read_csv('fleet.csv');l=pd.read_csv('corridors.csv')
l['i']=l[['from_bus','to_bus']].min(axis=1);l['j']=l[['from_bus','to_bus']].max(axis=1)
l=l.groupby(['i','j'],as_index=False).agg(existing_MW=('capacity_MW','sum'),price=('annual_USD_per_MW','min'))
z=np.load('inputs_1h.npz')
df=pd.DataFrame({'weather_hour':pd.date_range('2019-01-01',periods=8760,freq='h'),'base_MW':z['D_MW'].sum(1)})
econ=[]
sites=pd.read_csv('site_evidence.csv').query('in_primary == True')
b['existing_sample_MW']=b.bus_id.map(sites.groupby('bus').MW.sum()).fillna(0)
b['site_proxy']=b.bus_id.map(sites.set_index('bus').site)
for case in ['BAU','FLEX']:
 a=np.load(case+'_year.npz');plan=np.load(case+'_bar.npz')
 assert np.allclose(a['k'],plan['k']) and np.allclose(plan['y'],a['y'])
 K=a['k'];Y=a['y'];gen=a['gen'];flow=a['flow']
 assert np.max(abs(gen.sum(1)-z['D_MW'].sum(1)-z['IT_to_grid']@K))<.001
 assert (abs(flow)-l.existing_MW.values-Y).max()<1e-4
 assert abs(K.sum()-1e4)<1e-4 and a['err']<1e-4
 if case=='BAU':assert np.allclose(K,1e4*b.existing_sample_MW/b.existing_sample_MW.sum(),rtol=0,atol=1e-5)
 b[case+'_IT_MW']=K;l[case+'_added_MW']=Y
 perhour=gen@g.cost_c1_USD_per_MWh.values
 line=Y@l.price.values
 df[case+'_DC_MW']=z['IT_to_grid']@K
 df[case+'_operating_USD']=perhour
 total=perhour.sum()+line
 obj=float(re.findall(r'Optimal objective\s+([\d.Ee+-]+)',Path(case+'.log').read_text())[-1])
 econ.append(dict(strategy=case,planning_objective_USD=obj,annual_generation_USD=perhour.sum(),annual_lines_USD=line,annual_total_USD=total,
  DC_grid_TWh=df[case+'_DC_MW'].sum()/1e6,weighted_PUE=b.PUE@K/1e4,IT_MW=K.sum(),buses_above_1MW=(K>1).sum(),largest_pct=K.max()/100,HHI=((K/1e4)**2).sum(),max_error_MW=float(a['err']),sample_days=len(plan['days'])))
 if case=='BAU':sample=plan['days'];w=plan['weights']
 else:assert (sample==plan['days']).all() and (w==plan['weights']).all() and sum(w)==365
 print(case,b.loc[K>1,['bus_id','name',case+'_IT_MW']].round(2).to_string(index=False))
pd.DataFrame({'day_index_zero':sample,'weight':w}).sort_values('day_index_zero').to_csv('days.csv',index=False)
for table in (df,l,b):table.columns=table.columns.str.replace('FLEX','FLE')
df.to_csv('hourly.csv',index=False);l.to_csv('upgrades.csv',index=False);b.to_csv('siting.csv',index=False)
e=pd.DataFrame(econ).set_index('strategy')
e['non_IT_TWh']=e.DC_grid_TWh-74.46
e['non_IT_pct']=100*e.non_IT_TWh/e.DC_grid_TWh
e['savings_vs_BAU_USD']=e.annual_total_USD.iloc[0]-e.annual_total_USD
e['savings_vs_BAU_pct']=100*e.savings_vs_BAU_USD/e.annual_total_USD.iloc[0]
e.rename(index={'FLEX':'FLE'}).to_csv('economics.csv')
print(e.T.to_string(float_format=lambda x:f'{x:,.5f}'))
print('Savings',e.annual_total_USD.iloc[0]-e.annual_total_USD.iloc[1],1-e.annual_total_USD.iloc[1]/e.annual_total_USD.iloc[0])


