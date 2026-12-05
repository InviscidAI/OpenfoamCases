#!/usr/bin/env python3
"""Write results/ from the two runs' monitors (postProcessing/metrics/history.csv, a row every 2.5 s of flow).

    python3 scripts/extract_results.py [CONTRAFLOW_HISTORY BELL_HISTORY]

By default it reads runs/<heater>/postProcessing/metrics/history.csv. A restart appends to the monitor, so repeated
times keep their last row. Writes results/<heater>/history.csv (every 10 s), results/exit_windows.csv (the 300 s
mass-weighted means of the gas leaving the firebox and going into the chimney), results/comparison.csv (both heaters
at set minutes) and results/summary.txt. Heat is per metre of section depth (multiply by 0.40 for the heaters'
0.40 m inner depth). Needs pandas and NumPy.
"""
import pathlib,sys
import numpy as np,pandas as pd
R=pathlib.Path(__file__).resolve().parents[1]
K=273.15
def load(p):
 a=pd.read_csv(p);a=a.dropna(subset=['t_s']).drop_duplicates('t_s',keep='last').sort_values('t_s').reset_index(drop=True).copy()
 a['exits_mass_kg_s']=a.exit_left_kg_s+a.exit_right_kg_s
 return a
def average(a,key,t0,t1,weight=None):
 # The study's own window mean: trapezoidal in time over the monitor rows, mass-weighted where asked.
 x=a[(a.t_s>=t0-1e-7)&(a.t_s<=t1+1e-7)]
 if len(x)<2:return float('nan')
 w=x[weight].to_numpy() if weight else np.ones(len(x));return float(np.trapezoid(x[key]*w,x.t_s)/np.trapezoid(w,x.t_s))
WALLS={'contraflow':{'firebox':'firebox','upper chamber':'upper_chamber','inner walls (crossovers)':['crossover_left','crossover_right'],'side channels':['channel_left','channel_right']},
       'bell':{'firebox':'firebox','bell top':'bell_top','side spaces':['bell_side_left','bell_side_right']}}
def derived(a,heater):
 d=pd.DataFrame({'t_s':a.t_s})
 d['fire_W_m']=a.fire_gas_W_m+a.fire_lining_W_m
 d['firebox_exit_C']=a.slot_T_K-K
 d['chimney_C']=a.exits_T_K-K
 d['chimney_F']=d.chimney_C*9/5+32
 d['exit_left_kg_s_m']=a.exit_left_kg_s;d['exit_right_kg_s_m']=a.exit_right_kg_s
 rec=a.integral_conv_J+a.integral_rad_J+a.integral_fire_lining_J
 d['masonry_received_kWh_m']=rec/3.6e6
 d['received_above_roof_kWh_m']=a.integral_above_J/3.6e6
 d['above_roof_share_of_received']=np.where(rec>0,a.integral_above_J/rec.where(rec>0,1),np.nan)
 d['masonry_stored_kWh_m']=(a.masonry_H_J-a.masonry_H_J.iloc[0])/3.6e6
 d['outer_loss_W_m']=a.outer_loss_W
 d['masonry_mean_C']=a.masonry_mean_K-K;d['masonry_max_C']=a.masonry_max_K-K
 d['gas_max_C']=a.gas_max_K-K
 d['gas_top_25mm_C']=a.layer_29_T_K-K
 for name,keys in WALLS[heater].items():
  keys=[keys] if isinstance(keys,str) else keys
  d[name.split(' (')[0].replace(' ','_')+'_wall_mean_C']=sum(a[k+'_wall_mean_K'] for k in keys)/len(keys)-K
 return d
def main():
 paths=sys.argv[1:3] if len(sys.argv)==3 else [R/f'runs/{h}/postProcessing/metrics/history.csv' for h in ('contraflow','bell')]
 hist={h:load(p) for h,p in zip(('contraflow','bell'),paths)}
 out=R/'results';rows=[];win=[];lines=[]
 for h,a in hist.items():
  d=derived(a,h);grid=d[np.abs(d.t_s/10-np.round(d.t_s/10))<1e-6]
  (out/h).mkdir(parents=True,exist_ok=True);grid.to_csv(out/h/'history.csv',index=False,float_format='%.6g')
  end=float(a.t_s.iloc[-1])
  for t1 in range(300,int(end+1e-6)+1,300):
   win.append(dict(heater=h,start_s=t1-300,end_s=t1,firebox_exit_C=average(a,'slot_T_K',t1-300,t1,'slot_kg_s')-K,chimney_C=average(a,'exits_T_K',t1-300,t1,'exits_mass_kg_s')-K))
  for m in (5,10,15,20,30,40,45,60):
   if m*60>end+1e-6:continue
   r=d.iloc[(d.t_s-m*60).abs().argsort().iloc[0]]
   rows.append(dict(heater=h,minute=m,**{k:float(v) for k,v in r.items() if k!='t_s'}))
  lines.append(f'{h}: solved 0-{end:.0f} s, {len(a)} monitor rows')
 win=pd.DataFrame(win);win.to_csv(out/'exit_windows.csv',index=False,float_format='%.6g')
 cmp=pd.DataFrame(rows);cmp.to_csv(out/'comparison.csv',index=False,float_format='%.6g')
 for h,a in hist.items():
  w=win[win.heater==h]
  lines.append(f'{h}: 1,800-2,700 s mass-weighted chimney gas {average(a,"exits_T_K",1800,2700,"exits_mass_kg_s")-K:.1f} C; '
               f'first 300 s window above 350 C ends at {int(w[w.chimney_C>350].end_s.min())} s; '
               f'chimney gas above 350 C from {float(a.t_s[(a.exits_T_K-K>350)&(a.t_s>0)].min()):.1f} s on every row: {bool(((a.exits_T_K-K)[a.t_s>=a.t_s[(a.exits_T_K-K>350)].min()]>350).all())}')
 lines.append('')
 cols=['firebox_exit_C','chimney_C','chimney_F','masonry_received_kWh_m','above_roof_share_of_received','masonry_stored_kWh_m','outer_loss_W_m','masonry_mean_C','gas_top_25mm_C']
 for m in sorted(set(cmp.minute)):
  for h in ('contraflow','bell'):
   r=cmp[(cmp.heater==h)&(cmp.minute==m)]
   if len(r):lines.append(f'{m:3d} min {h:10s} '+'  '.join(f'{c} {float(r[c].iloc[0]):.4g}' for c in cols))
 (out/'summary.txt').write_text('\n'.join(lines)+'\n');print('\n'.join(lines))
if __name__=='__main__':main()
