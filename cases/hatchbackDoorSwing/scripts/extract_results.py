"""Write results/ from the two runs' monitors.

    python3 scripts/extract_results.py <runs dir> <results dir>

Reads <runs>/<run>/postProcessing/diagnostics89/diagnostics.csv (scripts/diagnostics.template,
a row every 0.125 s of flow, at each swing's start every 2.4 s, at the first step and at the
last). Files an earlier segment left in diagnostics89.before_<t>/ (run_case.py --resume) are
joined in front, their running sums carried on. Writes <results>/<run>/history.csv (every
monitor row), <results>/<run>/per_swing.csv (the gross volume each way through each opening in
each swing and each phase of it) and <results>/summary.txt. NumPy only.
"""
import sys,csv,argparse
from pathlib import Path
import numpy as np

RUNS=['evenSwing','fastSlow']
OPENINGS=['rearLeft','doorAperture']
PHASES={'evenSwing':[('whole',0,2.4),('opening',0,1.2),('closing',1.2,2.4)],
        'fastSlow':[('whole',0,2.4),('opening',0,.4),('hold',.4,.8),('closing',.8,2.4)]}
REPORT=[0.5,1,2.4,4.8,7.2,12,24,30,36,48,60]
RUNNING=['cumulative_surfaces_J','cumulative_adv_J','cumulative_diff_J','wall_s']
F=lambda K:(K-273.15)*1.8+32
trapz=np.trapezoid if hasattr(np,'trapezoid') else np.trapz

def read(path):
    with open(path) as f:
        rows=[r for r in csv.reader(f) if r]
    return {n:np.array([float(r[i]) for r in rows[1:]]) for i,n in enumerate(rows[0])}

def load(run):
    pp=run/'postProcessing'
    parts=sorted(pp.glob('diagnostics89.before_*'),key=lambda p:float(p.name.split('_',1)[1]))+[pp/'diagnostics89']
    d=None
    for part in parts:
        s=read(part/'diagnostics.csv')
        if d is not None:
            keep=s['time']>d['time'][-1]+1e-9
            for k in RUNNING:s[k]=s[k]+d[k][-1]
            d={k:np.concatenate([d[k],s[k][keep]]) for k in d}
        else:d=s
    return d

def at(d,c,t):return float(np.interp(t,d['time'],d[c]))
def mean(d,reg,q='T',t=None):
    if q=='T':return F(d[reg+'_TV']/d[reg+'_V']) if t is None else F(at(d,reg+'_TV',t)/at(d,reg+'_V',t))
    return 100*(d[reg+'_outdoorMass']/d[reg+'_mass'] if t is None else at(d,reg+'_outdoorMass',t)/at(d,reg+'_mass',t))
def integral(d,c,a,b):
    """Trapezoidal integral of column c over [a, b] through the monitor rows."""
    t=d['time'];m=(t>a)&(t<b);tt=np.r_[a,t[m],b];return float(trapz(np.interp(tt,t,d[c]),tt))
def swing_mean(d,t):
    """The heads' mean, K, averaged over the 2.4 s swing that ends at t."""
    return integral(d,'heads_TV',t-2.4,t)/integral(d,'heads_V',t-2.4,t)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('runs');ap.add_argument('results');a=ap.parse_args()
    runs=Path(a.runs);res=Path(a.results)
    D={k:load(runs/k) for k in RUNS}
    out=[];swings={}
    for k,d in D.items():
        t=d['time'];H0=d['cabin_H'][0]
        cols={'time_s':t,'heads_F':mean(d,'heads'),'row1_F':mean(d,'row1'),'row2_F':mean(d,'row2')}
        for h in range(1,6):cols['head%d_F'%h]=mean(d,'head%d'%h)
        cols.update({'cabin_F':mean(d,'cabin'),'heads_outdoor_pct':mean(d,'heads','o'),'cabin_outdoor_pct':mean(d,'cabin','o'),
                     'excess_heat_J':d['cabin_H'],'excess_removed_pct':100*(1-d['cabin_H']/H0),
                     'dashboard_W':d['dashboard_W'],'seats_W':d['seats_W'],'cabinInterior_W':d['cabinInterior_W']})
        for o in OPENINGS:cols[o+'_in_Ls']=1000*d[o+'_Qin'];cols[o+'_out_Ls']=1000*d[o+'_Qout']
        cols['door_angle_deg']=np.degrees(d['theta_rad']);cols['door_maskVolume_m3']=d['door_maskVolume']
        cols['door_diffusion_into_cabin_W']=d['doorAperture_diffusionInto_W'];cols['deltaT_s']=d['deltaT']
        (res/k).mkdir(parents=True,exist_ok=True)
        with open(res/k/'history.csv','w',newline='') as f:
            w=csv.writer(f,lineterminator='\n');w.writerow(list(cols))
            for i in range(len(t)):w.writerow(['%.6g'%cols[c][i] for c in cols])
        rows=[]
        for j in range(int((t[-1]+1e-7)/2.4)):
            for phase,a0,b0 in PHASES[k]:
                rows.append([j+1,phase]+[integral(d,o+'_Q'+q,j*2.4+a0,j*2.4+b0) for o in OPENINGS for q in ['in','out']])
        swings[k]=rows
        with open(res/k/'per_swing.csv','w',newline='') as f:
            w=csv.writer(f,lineterminator='\n');w.writerow(['swing','phase']+[o+'_'+q+'_m3' for o in OPENINGS for q in ['in','out']])
            for r in rows:w.writerow(r[:2]+['%.6g'%v for v in r[2:]])
        out.append(f'{k}: {len(t)} monitor rows, {t[0]:g} to {t[-1]:g} s, {int(d["step"][-1])} time steps, '
                   f'{d["wall_s"][-1]:.0f} s of wall time; the cabin starts with {H0:.1f} J above 310.93 K')
    out.append('')
    out.append('Head-height air, the mean of the five head boxes (20 x 24 x 20 cm at z 1.04-1.24 m), F; rows 1/2; the cabin\'s volume mean, F')
    out.append('  t, s | '+' | '.join(f'{k:34s}' for k in D))
    for t in REPORT:
        out.append(f'{t:6g} | '+' | '.join(f'{mean(d,"heads",t=t):6.2f}  {mean(d,"row1",t=t):6.2f}/{mean(d,"row2",t=t):6.2f}  cabin {mean(d,"cabin",t=t):6.2f}' for d in D.values()))
    de,df=D['evenSwing'],D['fastSlow'];tt=np.union1d(de['time'],df['time']);tt=tt[tt>=.125]
    diff=np.interp(tt,de['time'],mean(de,'heads'))-np.interp(tt,df['time'],mean(df,'heads'))
    cross=[tt[i]-diff[i]*(tt[i+1]-tt[i])/(diff[i+1]-diff[i]) for i in range(len(tt)-1) if diff[i]*diff[i+1]<0]
    out.append(f'the heads\' means (evenSwing - fastSlow, F) range from {diff.min():+.2f} to {diff.max():+.2f} from 0.125 s on, evenSwing the cooler at '
               f'{100*(diff<0).mean():.0f}% of the monitor times; they cross {len(cross)} times, first at {cross[0]:.3f} s and last at {cross[-1]:.3f} s')
    grid=np.arange(2.4,60+1e-9,.125);sm=np.array([F(swing_mean(de,t))-F(swing_mean(df,t)) for t in grid])
    last=grid[np.where(sm>=0)[0][-1]] if (sm>=0).any() else None
    out.append('averaged over the last 2.4 s swing, evenSwing - fastSlow: '+', '.join(f'{sm[np.argmin(abs(grid-t))]:+.2f} F at {t:g} s' for t in [2.4,7.2,12,30,60])+
               (f'; evenSwing is the cooler at every 0.125 s from {last+.125:g} s to 60 s' if last is not None else '; evenSwing is the cooler throughout'))
    out.append('')
    out.append('Each head box, F (1 front driver, 2 front passenger, 3 rear driver side, 4 rear middle, 5 rear passenger side)')
    for t in [3,10,30,60]:
        out.append(f'{t:6g} | '+' | '.join(k+' '+'/'.join('%.1f'%mean(d,'head%d'%h,t=t) for h in range(1,6)) for k,d in D.items()))
    out.append('')
    out.append('Outside air (the tracer) at the heads and in the cabin, % of the mass; the starting excess heat gone, %')
    for t in [0.5,3,10,30,60]:
        out.append(f'{t:6g} | '+' | '.join(f'{k:10s} heads {mean(d,"heads","o",t):5.1f}  cabin {mean(d,"cabin","o",t):5.1f}  gone {100*(1-at(d,"cabin_H",t)/d["cabin_H"][0]):5.1f}' for k,d in D.items()))
    out.append('')
    out.append('Gross volume each way through the openings, m3 a swing (trapezoidal over the monitor rows, every 0.125 s and at each swing\'s start)')
    hdr=['%-16s'%(o+' in/out') for o in OPENINGS]
    out.append('  run        swings phase    '+' '.join(hdr))
    for k,rows in swings.items():
        for label,sel in [('1',lambda r:r[0]==1),('2-%d'%max(r[0] for r in rows),lambda r:r[0]>=2)]:
            for phase,_,_ in PHASES[k]:
                v=np.array([r[2:] for r in rows if sel(r) and r[1]==phase]).mean(axis=0)
                out.append(f'  {k:10s} {label:6s} {phase:8s} '+' '.join(f'{v[2*i]:.4f}/{v[2*i+1]:.4f}  ' for i in range(len(OPENINGS))))
    out.append('')
    out.append('Gross flow each way, L/s (in / out), the mean over each period')
    for k,d in D.items():
        for t0,t1 in [(0,30),(0,60),(30,60)]:
            V=d['cabin_V'][0];q=lambda c:integral(d,c,t0,t1)/(t1-t0)
            qin=sum(q(o+'_Qin') for o in OPENINGS)
            out.append(f'  {k:10s} {t0:4g}-{t1:<4g} s  '+', '.join(f'{o} {1000*q(o+"_Qin"):.0f}/{1000*q(o+"_Qout"):.0f}' for o in OPENINGS)+
                       f'; in all {1000*qin:.1f} L/s, {60*qin/V:.2f} cabin volumes a minute')
    out.append('')
    out.append('Heat the hot surfaces gave the air over 0-60 s, kJ (dashboard, seats, the rest of the inside)')
    for k,d in D.items():
        e=[integral(d,c,0,d['time'][-1])/1e3 for c in ['dashboard_W','seats_W','cabinInterior_W']]
        out.append(f'  {k:10s} {e[0]:.2f}, {e[1]:.2f}, {e[2]:.2f}; dashboard and seats {e[0]+e[1]:.2f}; in all {sum(e):.2f}')
    out.append('')
    out.append('The cabin\'s energy budget from the monitor\'s running sums: the change in the cabin air\'s enthalpy above 310.93 K against the hot surfaces\' heat,')
    out.append('the enthalpy advected through the openings and the heat diffused through their planes, kJ (pressure work and kinetic energy are not in it)')
    for k,d in D.items():
        for t0,t1 in [(1,60),(1,30)]:
            c={n:at(d,n,t1)-at(d,n,t0) for n in RUNNING[:3]};dH=at(d,'cabin_H',t1)-at(d,'cabin_H',t0);pred=sum(c.values());thr=sum(abs(v) for v in c.values())
            out.append(f'  {k:10s} {t0:g}-{t1:g} s: surfaces {c[RUNNING[0]]/1e3:+.2f}, advected {c[RUNNING[1]]/1e3:+.2f}, diffused {c[RUNNING[2]]/1e3:+.2f}; '
                       f'change in the air {dH/1e3:+.2f}; residual {dH-pred:+.1f} J, {100*(dH-pred)/abs(pred):+.2f}% of the net change, {100*(dH-pred)/thr:+.3f}% of the throughput')
    out.append('')
    for k,d in D.items():
        sw=(d['time']>1)&(d['time']<59.9)
        out.append(f'{k}: the door\'s masked volume from 1 s {d["door_maskVolume"][sw].min():.4f} to {d["door_maskVolume"][sw].max():.4f} m3 (0.2160 shut); '
                   f'its largest angle {np.degrees(d["theta_rad"]).max():.2f} degrees, at 60 s {np.degrees(d["theta_rad"][-1]):.2f}; the time step at the monitor rows {d["deltaT"][1:].min()*1e3:.2f} to {d["deltaT"].max()*1e3:.2f} ms')
        out.append(f'{k}: hottest cabin air {d["Tmax"].max():.2f} K, coolest {d["Tmin"].min():.2f} K; the dashboard, seats and trim give '
                   f'{d["dashboard_W"][-1]:.1f}, {d["seats_W"][-1]:.1f} and {d["cabinInterior_W"][-1]:.1f} W at 60 s; the fastest air {d["Umax_allSteps"][-1]:.2f} m/s')
    (res/'summary.txt').write_text('\n'.join(out)+'\n');print('\n'.join(out))

main()
