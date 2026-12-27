"""Read the LTspice stepped log tables, check each corner and write the measurement CSV.
Usage: python validate_runs.py [folder containing .log files]"""
from pathlib import Path
import csv,sys,math,re
from results import measures
def check(ok,why):
 if not ok:raise ValueError(why)
def validate(d):
 cases=dict(BusFinal=6,CheckSupply=5,CheckReset=5,Sensors=8,Serial=4)
 rows=[]
 def allok(x,lo,hi):return all(lo<=a<=hi for a in x)
 for name,count in cases.items():
  f=d/(name+'.log')
  raw=f.read_text(encoding='cp1252')
  check('Total elapsed time' in raw and raw.count('.step trial=')==count,name+' incomplete run')
  check(not re.search('warning|error|failed|singular|floating|ignored|shorter than recommended|convergence problem',raw,re.I),name+' log issue')
  v=measures(f)
  requested={line.split()[2].lower() for line in (d/(name+'.cir')).read_text(encoding='ascii').splitlines() if line.strip().lower().startswith('.meas tran ')}
  check(requested==set(v),name+' measurement list differs from .cir file')
  check(v and all(len(nums)==count and all(map(math.isfinite,nums)) for nums in v.values()),name+' missing measurement(s)')
  for i in range(count):
   m={k:a[i] for k,a in v.items()}
   if name=='BusFinal':
    vl=[1.8,1.8,1.8,1.746,1.854,1.854][i];vh=[3.3,3.3,3.3,3.2,3.4,3.4][i]
    check(allok([a for k,a in m.items() if k.startswith(('rise_s','fall_s'))],1e-12,300e-9),'bus edges above 300 ns screening target')
    check(max(m['low_sda_l'],m['low_scl_l'])<.3*vl and m['low_sda_h']<.25*vh and m['sda_high']>.75*vh and m['scl_high']>.7*vl,'I2C levels')
    check(m['sda_current']<.003 and m['irq_current']<.00030 and m['low_int_l']<.1 and m['low_int_h']<.25*vh and m['irq_high']>.75*vh and m['rise_int_h_1']<5e-6,'sink or INT')
   elif name=='CheckSupply':
    check(m['min33']>=3.1 and m['max33']<=3.6 and m['min18']>=1.71 and m['max18']<=1.95,'supply range')
    check(.00001<=m['ramp18']<=.1 and m['release_margin']>=.00005 and m['en75']<.75 and m['high_before_load']>2.475 and m['peak_in']<1.5,'ramp / supervisor / current')
    check(.15<m['adc6']<m['adc1']<2.45,'integrated ADC endpoints')
   elif name=='CheckReset':
    check(m['passive_min']>.6 and m['reset_low']<.6 and m['t_reset']<=.0069 and .14<m['hold_time']<.75 and m['en_end']>2.475,'brownout recovery')
   elif name=='Sensors':
    vh=[3.3,3.1,3.6,3.1,3.6,3.3,3.3,3.3][i]
    for ch in '123456':
     a,b,c=m['flat'+ch],m['bent'+ch],m['settled'+ch]
     check(.15<a<2.45 and abs(c-b)<.005,'ADC startup or settling')
     check((.15<b<a) if i<6 else (b<.01 if i==6 else b>3.29),'ADC envelope / fault')
    check(max(m['boot_low'],m['en_low'],m['cal_low'])<.1 and min(m['boot_high'],m['cal_high'])>.75*vh and .00505<m['en_release']<.026,'controls')
    check(.0005<m['led_on']<.002 and abs(m['led_off'])<.000001,'status LED')
    active,inactive=(m['cc2v'],m['cc1v']) if i%2 else (m['cc1v'],m['cc2v'])
    expected=5*5100/(5100+[22000,22000,10000,10000,56000,56000,22000,22000][i])
    check(abs(active-expected)<.02 and inactive<.001,'CC resistances')
   elif name=='Serial':
    vh=[3.3,3.1,3.4,3.3][i]
    check(m['delay_tx']<.2e-6 and min(m['rx_hi'],m['tx_hi'])>.75*vh and max(m['rx_lo'],m['tx_lo'])<.25*vh,'UART')
    check(min(m['dp_diff'],m['dn_diff'])>.75*vh and m['diff_rise']<20e-9,'USB capacitive load fixture')
   for k,a in m.items():rows.append((name,i+1,k,a))
  print('PASS',name,count,'cases,',len(v),'measurements each')
 with (d/'Measurements.csv').open('w',newline='',encoding='utf-8-sig') as f:
  out=csv.writer(f);out.writerow(['Circuit','Trial','Measurement','Value in SI units']);out.writerows(rows)
 print('PASS',sum(cases.values()),'cases,',len(rows),'logged values. Scope limited to electrical model screens.')
if __name__=='__main__':validate(Path(sys.argv[1] if len(sys.argv)>1 else '.'))
