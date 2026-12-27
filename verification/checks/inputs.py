from buses import *
def inputs(v,name):
 s="""* Glove - six flex channels, manual flash controls, LED, both CC orientations
* ADC attenuation 3 design window 0.150 to 2.450 V. Passive flex elements from pin 1 to 2.
* First six cases span divider and supply corners. Cases 7/8 use open/short faults at 11 ms.
.step param trial list 1 2 3 4 5 6 7 8
.param vh=table(trial,1,3.3,2,3.1,3,3.6,4,3.1,5,3.6,6,3.3,7,3.3,8,3.3)
.param kR=table(trial,1,1,2,.99,3,1.01,4,1.01,5,.99,6,1,7,1,8,1)
.param kC=table(trial,1,1,2,.9,3,1.1,4,1.1,5,.9,6,1.1,7,1,8,1)
.param sensor=table(trial,1,150k,2,150k,3,150k,4,150k,5,150k,6,150k,7,1e11,8,1)
.param Rp=table(trial,1,22k,2,22k,3,10k,4,10k,5,56k,6,56k,7,22k,8,22k)
.param flip=table(trial,1,0,2,1,3,0,4,1,5,0,6,1,7,0,8,1)
Vcc v33 0 {vh}
Vusb vbus 0 5
RpA vbus cc1 {if(flip,1T,Rp)}
RpB vbus cc2 {if(flip,Rp,1T)}
"""
 s+=f"""R4 cc1 0 {{{v['R4']}*kR}}
R3 cc2 0 {{{v['R3']}*kR}}
R1 v33 en {{{v['R1']}*kR}}
C14 en 0 {{{v['C14']}*kC}} Rser=.10
R2 v33 boot {{{v['R2']}*kR}}
R5 v33 cal {{{v['R5']}*kR}}
"""
 s+="""* BOOT low while reset is held for 2 ms. Release BOOT after EN is high.
V1 rs 0 PULSE(0 1 3m 1u 1u 2m 80m)
V2 bo 0 PULSE(0 1 1m 1u 1u 26m 80m)
V3 ca 0 PULSE(0 1 29m 1u 1u 2m 80m)
S1 en 0 rs 0 key
S2 boot 0 bo 0 key
S3 cal 0 ca 0 key
.model key sw(Ron=.5 Roff=1T Vt=.5 Vh=.05)
Vout led 0 PULSE(0 {vh} 28m 1u 1u 4m 80m)
* Generic green 0805 approximation with ~2.1 V at 1 mA
.model green D(Is=3e-21 N=2 Rs=12)
D2 anode 0 green
"""
 s+=f"R18 led anode {{{v['R18']}*kR}}\n"
 for i,label in enumerate(['FLEX1','FLEX2','FLEX3','FLEX4','FLEX5','FLEX_WRIST']):
  s+=f"""* J{i+4} - {v['J'+str(i+4)]}
Rflex{i+1} v33 {label} R=if(time<11m,7k,sensor)
R{i+6} {label} 0 {{{v['R'+str(i+6)]}*kR}}
C{i+15} {label} 0 {{{v['C'+str(i+15)]}*kC}}
.meas tran flat{i+1} FIND V({label}) AT=10m
.meas tran bent{i+1} FIND V({label}) AT=28m
.meas tran settled{i+1} FIND V({label}) AT=19m
"""
 s+=""" .options plotwinsize=0
.tran 0 35m 0 2u
.save V(FLEX1) V(FLEX2) V(FLEX3) V(FLEX4) V(FLEX5) V(FLEX_WRIST) V(en) V(boot) V(cal) V(cc1) V(cc2) I(D2)
.meas tran en_low MAX V(en) FROM 3.2m TO 4.8m
.meas tran en_release WHEN V(en)={.75*vh} RISE=1
.meas tran boot_low MAX V(boot) FROM 2m TO 26m
.meas tran boot_high MIN V(boot) FROM 28m TO 34m
.meas tran cal_low MAX V(cal) FROM 29.2m TO 30.8m
.meas tran cal_high MIN V(cal) FROM 32m TO 34m
.meas tran led_on AVG I(D2) FROM 29m TO 31m
.meas tran led_off MAX I(D2) FROM 1m TO 23m
.meas tran cc1v FIND V(cc1) AT=22m
.meas tran cc2v FIND V(cc2) AT=22m
.end
""".lstrip()
 Path(name).write_text(s,encoding='ascii')
if __name__=='__main__':inputs(getvals(sys.argv[1]),sys.argv[2])
