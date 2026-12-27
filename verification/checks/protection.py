from buses import *
def monitor(v):
 assert v['U8']=='MCP120T-315I/TT'
 return """* U8 MCP120-315 functional model. RC timer crosses 1 after tdhold, discharged in sag.
* Approx. 10 us falling detection from small delay filter. Limits output to 3.2 mA.
* Assumes VDD >1 V for active pull-down. Transient qualification is not modeled.
.param tauval=table(trial,1,.350,2,.150,3,.700,4,.350,5,.150)
.param vtrip=table(trial,1,3.075,2,3,3,3.15,4,3.15,5,3.0)
Bcmp check 0 V=if(V(v33)>vtrip,1,0)
Rdet check filt 14.43k
Cdet filt 0 1n
Ctimer count 0 1u
Rtimer count 0 1T
Btime 0 count I=if(V(filt)>.5,(1.5819767-V(count))*1u/tauval,-V(count)/3)
Breset en 0 I=if(V(v33)>1,if(V(count)<1,limit(V(en)/125,0,.0032),0),0)
Riq v33 0 55k
C24 v33 0 """+v['C24']+""" Rser=.018
"""
def sag(v,name):
 s="""* ESP32 external EN response to brief brownouts on V3v3. Driven-rail fixture.
* RC-only baseline runs alongside the revised open-drain supervisor circuit.
* Power-up is deliberately omitted here. At t=0 both outputs are already high.
* The ESP32 internal brownout detector and pad protection are not part of the test.
.step param trial list 1 2 3 4 5
.param sag=table(trial,1,2.7,2,2.8,3,2.6,4,2.9,5,2.7)
.param dur=table(trial,1,.005,2,.002,3,.003,4,.010,5,.050)
.param cf=table(trial,1,1,2,.9,3,1.1,4,.9,5,1.1)
Vsource v33 0 PWL(0 3.3 5m 3.3 5.5m {sag} {5.5m+dur} {sag} {6m+dur} 3.3)
"""
 for node in ('en','passive'):
  s+=f"R_{node} v33 {node} {v['R1']}\nC_{node} {node} 0 {{{v['C14']}*cf}} Rser=.1\n"
 s+=monitor(v)
 s+=""" .options plotwinsize=0
.tran 0 .8 0 20u
.save V(v33) V(en) V(passive) V(count)
.meas tran passive_min MIN V(passive) FROM 5m TO 64m
.meas tran reset_low MAX V(en) FROM 6.9m TO 64m
.meas tran t_reset WHEN V(en)=.6 FALL=1
.meas tran t_rise WHEN V(en)=2.475 RISE=1
.meas tran hold_time PARAM t_rise-6m-dur
.meas tran en_end FIND V(en) AT=798m
.end
""".lstrip()
 Path(name).write_text(s,encoding='ascii')
def supply(v,name):
 import power
 power.power(v,name)
 p=Path(name)
 s=p.read_text()
 s=s.replace('Vrequest req 0 PWL(0 0 27m 0 27.01m .08 30m .08 30.002m .50 34m .50 34.002m .08 40m .08)',monitor(v)+'''Vrequest req 0 PWL(0 0 {tauval+27m} 0 {tauval+27.01m} .08 .76 .08 .760002 .50 .764 .50 .764002 .08 .78 .08)''')
 s=s.replace('40m 0 2u','.78 0 10u').replace('TO 40m','TO .78').replace('32m TO 33m','.762 TO .763').replace('AT=33m','AT=.763')
 s=s.replace('V(req) I(VUSB)','V(req) V(count) I(VUSB)')
 s=s.replace('.end\n','.meas tran high_before_load FIND V(en) AT=.755\n.meas tran release_delay PARAM en75-start33\n.end\n')
 p.write_text(s,encoding='ascii')
if __name__=='__main__':
 v=getvals(sys.argv[1])
 out=Path(sys.argv[2]) if len(sys.argv)>2 else Path('build')
 out.mkdir(exist_ok=True,parents=True)
 sag(v,out/'CheckReset.cir')
 supply(v,out/'CheckSupply.cir')
