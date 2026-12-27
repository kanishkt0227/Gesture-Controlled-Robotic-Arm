import xml.etree.ElementTree as ET
from pathlib import Path
import sys
def getvals(net):
 tree=ET.parse(net)
 return {c.get('ref'):c.findtext('value') for c in tree.findall('components/comp')}
def bus(v,name):
 deck="""* Glove - translated sensor bus and active-low interrupt (transient)
* 100 kHz push-low / release. Six corners include wiring load, rail and threshold spread.
* DMG1012T approximation: LEVEL1, unity aspect ratio, forward body diode, fixed capacitors.
* This is a screening model, not a vendor characterization. Cpar is per side in addition to Q.
* Case 1 nominal, 2 medium, 3 heavy, 4 high threshold, 5 low threshold, 6 maximum sink.
.step param trial list 1 2 3 4 5 6
.param cpar=table(trial,1,25p,2,60p,3,100p,4,100p,5,100p,6,25p)
.param vlow=table(trial,1,1.8,2,1.8,3,1.8,4,1.746,5,1.854,6,1.854)
.param vhigh=table(trial,1,3.3,2,3.3,3,3.3,4,3.2,5,3.4,6,3.4)
.param vtq=table(trial,1,.75,2,.75,3,.75,4,1,5,.5,6,.5)
.param rf=table(trial,1,1,2,1,3,1,4,1.01,5,1.01,6,.99)
VLo VL 0 {vlow}
VHi VH 0 {vhigh}
.model Ntran NMOS (LEVEL=1 VTO={vtq} KP=2.1 RD=.08 RS=.08 IS=2e-14)
* Finite slew open-drain test sources. SDA is pulled by U1 first and U2 second.
* SCL is driven by U1. 50 us low pulse at U2 INT1. Static sink checks use driver resistances.
Vmaster M 0 PULSE(0 1 1u 120n 120n 4.8u 30u)
Vslave S 0 PULSE(0 1 11u 120n 120n 4.8u 30u)
Vclock K 0 PULSE(0 1 3u 120n 120n 4.8u 10u)
Vinterrupt IRQ 0 PULSE(0 1 2u 100n 100n 50u 100u)
Bmaster SDA_H 0 I=V(SDA_H)*V(M)/45
Bslave SDA_L 0 I=V(SDA_L)*V(S)/133
Bclock SCL_H 0 I=V(SCL_H)*V(K)/45
Binterrupt INT_L 0 I=V(INT_L)*V(IRQ)/330
"""
 for i,n in enumerate(['SDA','SCL','INT']):
  lo=n+'_L';hi=n+'_H'; r=12+2*i
  deck+=f"""* Q{i+1} {v['Q'+str(i+1)]}   G=1 S=2 D=3
R{r} VL {lo} {{{v['R'+str(r)]}*rf}}
R{r+1} VH {hi} {{{v['R'+str(r+1)]}*rf}}
MQ{i+1} {hi} VL {lo} {lo} Ntran L=100u W=100u
Cgs{i+1} VL {lo} 56p
Cgd{i+1} VL {hi} 6p
Cds{i+1} {hi} {lo} 8p
CbusL{i+1} {lo} 0 {{cpar}}
CbusH{i+1} {hi} 0 {{cpar}}
"""
 deck+=".options plotwinsize=0\n.tran 0 65u 0 2n\n.save V(SDA_L) V(SDA_H) V(SCL_L) V(SCL_H) V(INT_L) V(INT_H) I(Bslave) I(Binterrupt) I(Bmaster) I(Bclock)\n"
 for net,rail in [('SDA_L','vlow'),('SDA_H','vhigh'),('SCL_L','vlow'),('SCL_H','vhigh'),('INT_H','vhigh')]:
  for i in ([1,2] if 'SDA' in net else [1]):
   deck+=f'.meas tran rise_{net}_{i} TRIG V({net}) VAL={{.3*{rail}}} RISE={i} TARG V({net}) VAL={{.7*{rail}}} RISE={i}\n'
   if 'INT' not in net:
    deck+=f'.meas tran fall_{net}_{i} TRIG V({net}) VAL={{.7*{rail}}} FALL={i} TARG V({net}) VAL={{.3*{rail}}} FALL={i}\n'
 for net,window in [('SDA_L','FROM 2u TO 5u'),('SDA_H','FROM 12u TO 15u'),('SCL_L','FROM 4u TO 7u'),('INT_H','FROM 4u TO 50u'),('INT_L','FROM 4u TO 50u')]:
  deck+=f'.meas tran low_{net} MAX V({net}) {window}\n'
 deck+=""" .meas tran sda_current MAX I(Bslave) FROM 12u TO 15u
.meas tran irq_current MAX I(Binterrupt) FROM 4u TO 50u
.meas tran irq_high FIND V(INT_H) AT=64u
.meas tran scl_high FIND V(SCL_L) AT=12u
.meas tran sda_high FIND V(SDA_H) AT=20u
.end
""".lstrip()
 Path(name).write_text(deck,encoding="ascii")
if __name__=='__main__': bus(getvals(sys.argv[1]),sys.argv[2])
