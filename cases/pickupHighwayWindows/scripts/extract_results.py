"""Write results/ from the two window runs' monitors.

    python3 scripts/extract_results.py runs results [--driverWindow DIR] [--fourWindows DIR]

Reads each run's postProcessing/diagnostics92/diagnostics.csv (one row every time step) and
postProcessing/earProbes/*/p, and writes

  results/<run>/history.csv  every 0.0125 s from 0 to the end: the cab's and the head boxes' air
                             temperature (F) and outside-air share, the back seat's temperature
                             averaged over the last 0.25 s (each panel's number in the clip), the
                             gross flow each way through each window's outer face averaged over
                             the 0.0125 s before, and the heat the hot surfaces give the air;
  results/summary.json       the tables, the budgets and the cab's pressure, and
  results/summary.txt        the same, readable.

The budgets are over the cab with its window reveals, bounded by the windows' outer faces, from
0.1 s to the end. Energy: the change in the air's sensible enthalpy against the hot surfaces' heat
plus the enthalpy carried and diffused through the outer faces, plus the pressure-volume storage,
less the kinetic energy stored, plus the kinetic energy carried in (the complete compressible
balance; each flux is summed at every step by the monitor). Outside air: the tracer mass stored
against the net tracer mass carried in. Mixing line: outside air mixing into the cab can bring its
mean no lower than T_out + (1 - share)(T_cab0 - T_out); the hot surfaces only push it higher.
"""
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd,warnings
warnings.simplefilter('ignore',pd.errors.PerformanceWarning)
F=lambda K:np.asarray(K)*1.8-459.67
T_OUT=310.93
OUTER=['frontLeftOuter','rearLeftOuter','frontRightOuter','rearRightOuter']

def load(run):
 d=pd.read_csv(Path(run)/'postProcessing/diagnostics92/diagnostics.csv').dropna()
 return d.sort_values('time').drop_duplicates('time',keep='last').reset_index(drop=True)
def probes(run):
 files=sorted(Path(run).glob('postProcessing/earProbes/*/p'),key=lambda f:float(f.parent.name))
 a=np.vstack([np.loadtxt(f,comments='#',ndmin=2) for f in files])
 t,i=np.unique(a[:,0],return_index=True)
 return t,a[i,1:]
def window_mean(d,col,a,b):
 """deltaT-weighted mean over the steps ending in (a, b]: each row holds its step's end state."""
 m=(d.time>a+1e-9)&(d.time<=b+1e-9);w=d.deltaT[m]
 return float(np.sum(d[col][m]*w)/w.sum()) if w.sum()>0 else float('nan')

def analyse(name,run):
 d=load(run);end=float(d.time.iloc[-1])
 for r in ['cabin','cabinWithReveals','row1','row2','head1','head2','head3','head4']:
  d[r+'_T']=d[r+'_TV']/d[r+'_V'];d[r+'_share']=d[r+'_outdoorMass']/d[r+'_mass']
 # the clip's number: the back seat's temperature averaged over [t - 0.25, t], steps weighted by deltaT
 w=d.deltaT.values;K=d.row2_T.values;cw=np.r_[0,np.cumsum(w)];ckw=np.r_[0,np.cumsum(w*K)]
 def back_mean(s):
  hi=int(np.searchsorted(d.time.values,s+1e-9));lo=int(np.searchsorted(d.time.values,max(s-.25,0)+1e-9))
  return float((ckw[hi]-ckw[lo])/max(cw[hi]-cw[lo],1e-12)) if hi>lo else float(K[0])
 grid=np.round(np.arange(0,end+1e-9,.0125),4)
 at=lambda col,t:float(np.interp(t,d.time,d[col]))
 h=pd.DataFrame({'time_s':grid})
 for col,lab in [('cabin_T','cab_T_F'),('row2_T','back_T_F'),('row1_T','front_T_F')]+[(f'head{j}_T',f'head{j}_T_F') for j in range(1,5)]:
  h[lab]=[round(float(F(at(col,t))),3) for t in grid]
 h['back_T_F_last025s']=[round(float(F(back_mean(t))),3) for t in grid]
 for col,lab in [('cabin_share','cab_outside_share'),('row2_share','back_outside_share'),('row1_share','front_outside_share')]:
  h[lab]=[round(at(col,t),5) for t in grid]
 for o in OUTER:
  for q in ['Qin','Qout']:
   h[f'{o[:-5]}_{q}_m3s']=[round(window_mean(d,f'{o}_{q}',max(t-.0125,0),t),5) if t>0 else 0.0 for t in grid]
 d['surfaces_W']=d.dashboard_W+d.seats_W+d.cabinInterior_W
 h['surfaces_W']=[round(at('surfaces_W',t),2) for t in grid]
 # budgets, 0.1 s to the end
 delta=lambda k:at(k,end)-at(k,.1);r='cabinWithReveals'
 parts=dict(surfaces=delta('cumulative_surfaces_J'),advection=delta('cumulative_outer_adv_J'),diffusion=delta('cumulative_outer_diff_J'),pV=delta(r+'_pV'),kinetic_storage=delta(r+'_KE'),kinetic_advection=delta('cumulative_outer_kinetic_adv_J'))
 full=parts['surfaces']+parts['advection']+parts['diffusion']+parts['pV']-parts['kinetic_storage']+parts['kinetic_advection'];dh=delta(r+'_H')
 net=sum(d[o+'_outdoorIn']-d[o+'_outdoorOut'] for o in OUTER);carried=float(np.sum(net.values*d.deltaT.values));stored=float(d[r+'_outdoorMass'].iloc[-1]-d[r+'_outdoorMass'].iloc[0])
 Tm=d[r+'_T'];share=d[r+'_share'];T0=float(Tm.iloc[0]);margin=Tm-(T_OUT+(1-share)*(T0-T_OUT));late=d.time>.25
 budget=dict(energy=dict(interval_s=[.1,end],enthalpy_change_J=dh,complete_balance_J=full,miss=abs(dh-full)/abs(full),parts_J=parts),
  outside_air=dict(stored_kg=stored,carried_in_kg=carried,miss=abs(stored-carried)/abs(carried)),
  mixing_line=dict(lowest_margin_after_025s_K=float(margin[late].min()),at_s=float(d.time[late].iloc[int(margin[late].values.argmin())]),end_cab_F=float(F(Tm.iloc[-1])),end_line_F=float(F(Tm.iloc[-1]-margin.iloc[-1]))))
 times=[t for t in [.25,.5,1,2,3,4,5,6,8] if t<=end+1e-9]
 table={f'{t:g}':dict(back_F=F(at('row2_T',t)),back_F_last025s=F(back_mean(t)),front_F=F(at('row1_T',t)),cab_F=F(at('cabin_T',t)),cab_outside_share=at('cabin_share',t),back_outside_share=at('row2_share',t)) for t in times}
 flows={f'{a:g}-{b:g}':{o[:-5]:dict(in_m3s=window_mean(d,o+'_Qin',a,b),out_m3s=window_mean(d,o+'_Qout',a,b)) for o in OUTER} for a,b in [(.5,1.25),(.5,2),(1,3),(2,end)]}
 # the cab's pressure: the largest standard deviation over the five in-cab probes in 0.25 s windows,
 # and the driver's-ear spectrum over 2 s to the end (uniformly resampled at 2 kHz, Hann window)
 t,P=probes(run);P=P[:,:5];std={}
 for w0 in np.arange(0,end-1e-9,.25):
  m=(t>=w0)&(t<w0+.25);std[f'{w0:.2f}']=round(float(P[m].std(0).max()),1)
 tu=np.arange(2.0,end,5e-4);pu=np.interp(tu,t,P[:,0]);pu-=pu.mean();win=np.hanning(len(pu))
 f=np.fft.rfftfreq(len(pu),5e-4);A=np.abs(np.fft.rfft(pu*win))*2/win.sum();band=(f>3)&(f<60);fb,Ab=f[band],A[band];peaks=[]
 for j in np.argsort(Ab)[::-1]:
  if all(abs(fb[j]-q[0])>2 for q in peaks):peaks.append((round(float(fb[j]),2),round(float(Ab[j]),1)))
  if len(peaks)==5:break
 m15=(f>15)&(f<25)
 pressure=dict(ear_std_Pa_per_025s=std,driver_ear_peaks_3_60Hz=[dict(Hz=a,amplitude_Pa=b) for a,b in peaks],driver_ear_rms_3_60Hz_Pa=round(float(np.sqrt(np.sum((Ab/np.sqrt(2))**2))),1),
  driver_ear_largest_15_25Hz=dict(Hz=round(float(f[m15][A[m15].argmax()]),2),amplitude_Pa=round(float(A[m15].max()),1)))
 cost=dict(steps=int(d.step.iloc[-1]),end_s=end,solver_wall_s=float(d.wall_s.iloc[-1]),deltaT_median_s=float(d.deltaT.median()),acoustic_courant_cab_max=float(d.acousticCoCabin.max()),acoustic_courant_windows_max=float(d.acousticCoOpenings.max()))
 return h,dict(at_times=table,gross_flow_outer_faces=flows,budgets=budget,cab_pressure=pressure,cost=cost)

if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('runs');ap.add_argument('out');ap.add_argument('--driverWindow');ap.add_argument('--fourWindows');a=ap.parse_args()
 out=Path(a.out);summary={}
 for name in ['driverWindow','fourWindows']:
  h,s=analyse(name,getattr(a,name) or Path(a.runs)/name)
  (out/name).mkdir(parents=True,exist_ok=True);h.to_csv(out/name/'history.csv',index=False);summary[name]=s
 (out/'summary.json').write_text(json.dumps(summary,indent=1)+'\n')
 L=[]
 L.append('Back seat (the two rear head boxes), F: instantaneous / mean over the last 0.25 s (the clip\'s number)')
 L.append('time s   driverWindow        fourWindows')
 for t in summary['driverWindow']['at_times']:
  a_,b_=summary['driverWindow']['at_times'][t],summary['fourWindows']['at_times'].get(t)
  L.append(f'{t:>6}   {a_["back_F"]:6.1f} / {a_["back_F_last025s"]:6.1f}     {b_["back_F"]:6.1f} / {b_["back_F_last025s"]:6.1f}')
 L.append('');L.append('Cab mean F and outside-air share of the cab / of the back seat')
 for t in summary['driverWindow']['at_times']:
  a_,b_=summary['driverWindow']['at_times'][t],summary['fourWindows']['at_times'].get(t)
  L.append(f'{t:>6}   {a_["cab_F"]:6.1f} {a_["cab_outside_share"]:.3f}/{a_["back_outside_share"]:.3f}   {b_["cab_F"]:6.1f} {b_["cab_outside_share"]:.3f}/{b_["back_outside_share"]:.3f}')
 for name in ['driverWindow','fourWindows']:
  s=summary[name];L.append('');L.append(f'== {name}')
  for span,fl in s['gross_flow_outer_faces'].items():
   L.append(f'gross flow {span} s, m3/s in/out: '+', '.join(f'{o} {v["in_m3s"]:.3f}/{v["out_m3s"]:.3f}' for o,v in fl.items()))
  b=s['budgets'];L.append(f'energy 0.1-{b["energy"]["interval_s"][1]:g} s: change {b["energy"]["enthalpy_change_J"]:.0f} J against {b["energy"]["complete_balance_J"]:.0f} J, miss {100*b["energy"]["miss"]:.2f}%')
  L.append(f'outside air: stored {b["outside_air"]["stored_kg"]:.3f} kg against {b["outside_air"]["carried_in_kg"]:.3f} kg carried in, miss {100*b["outside_air"]["miss"]:.2f}%')
  m=b['mixing_line'];L.append(f'mixing line: lowest margin after 0.25 s {m["lowest_margin_after_025s_K"]:+.3f} K at {m["at_s"]:.3f} s; at the end the cab {m["end_cab_F"]:.1f} F against the line\'s {m["end_line_F"]:.1f} F')
  p=s['cab_pressure'];v=list(p['ear_std_Pa_per_025s'].values())
  L.append(f'in-cab pressure std over 0.25 s windows: {min(v):.0f}-{max(v):.0f} Pa; driver\'s ear 3-60 Hz rms {p["driver_ear_rms_3_60Hz_Pa"]} Pa, peaks '+', '.join(f'{q["Hz"]:g} Hz {q["amplitude_Pa"]:g} Pa' for q in p['driver_ear_peaks_3_60Hz']))
  c=s['cost'];L.append(f'{c["steps"]} steps to {c["end_s"]:g} s, median step {1e3*c["deltaT_median_s"]:.3f} ms, acoustic Courant number at most {c["acoustic_courant_cab_max"]:.1f} in the cab and {c["acoustic_courant_windows_max"]:.1f} at the windows')
 (out/'summary.txt').write_text('\n'.join(L)+'\n');print('\n'.join(L))
