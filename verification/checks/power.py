from buses import *
def power(v,name):
 deck="""* Robotic Arm glove - coupled supply / ESP32 enable / sensor load
* ADI LTspice library parts. LT1963A-3.3.asy uses the LT1963-3.3 subcircuit.
* U6 SOT-223 internally has SHDN to VIN and SENSE to OUT.
* U3 MSOP: netlist order OUT, SENSE, BYP, GND, SHDN, NC, NC, IN. NC and BYP have 1 Tohm numerical shunts.
.lib LT1963.lib
.lib LT1962-1.8.sub
* 1 nominal, 2 low supply and reduced effective capacitance, 3 high supply,
* 4 slow switch / minimum EN RC, 5 reduced effective bulk, fast switch.
.step param trial list 1 2 3 4 5
.param usb=table(trial,1,5,2,4.75,3,5.25,4,5,5,4.75)
.param rfeed=table(trial,1,.15,2,.35,3,.08,4,.25,5,.35)
.param bulk=table(trial,1,1,2,.5,3,1.2,4,1,5,.40)
.param enscale=table(trial,1,1,2,.90,3,1.1,4,.90,5,1)
.param er=table(trial,1,1,2,.99,3,1.01,4,.99,5,1)
.param cf=table(trial,1,1,2,1,3,1,4,1.05,5,.95)
.param ron=table(trial,1,.08,2,.125,3,.08,4,.1,5,.125)
VUSB source 0 PWL(0 0 100u {usb})
Rfeed source vbus {rfeed}
* Equivalent TPS22917 ramp, typical timing at 5 V. 10-90% tR = 1.8 us/pF.
* VIN=ON, QOD open. CT value sets computed slope. Approximate current mirror.
"""
 deck+=f""".param cptime={v['C23']}*1e12*cf
.param ramp=cptime*1.8u/0.8
.param tdelay=100u+cptime*4u-0.9*ramp
Bsoft rmp 0 V=limit((time-tdelay)*5/ramp,0,V(vbus))
Vsense rmp vinR 0
Fdraw vbus 0 Vsense 1
Rswitch vinR vin {{ron}}
XU6 vin vin 0 v33 v33 LT1963-3.3
XU3 v18 v18 byp 0 v33 nc6 nc7 v33 LT1962-1.8
Rnc6 nc6 0 1T
Rnc7 nc7 0 1T
Rbyp byp 0 1T
R22 v18 0 {v['R22']}
R19 v33 v3pin .01
R1 v33 en {{{v['R1']}*er}}
C14 en 0 {{{v['C14']}*enscale}}
"""
 for node,nums in {'vbus':[21,22],'vin':[12],'v33':[13,3,4,5,6,10,2],'v18':[11,1,7,8]}.items():
  for i in nums:
   c=v['C'+str(i)]
   deck+=f'C{i} {node} 0 {{'+c+('*bulk' if 'uF' in c else '')+'} Rser=.018\n'
 for i,r in enumerate(['7k','10k','25k','50k','100k','150k']):
  deck+=f"Rflex{i+1} v33 A{i+1} {r}\nR{i+6} A{i+1} 0 {v['R'+str(i+6)]}\nC{i+15} A{i+1} 0 {v['C'+str(i+15)]}\n"
 deck+="""* Current sinks stop at low voltage to avoid forcing an unpowered rail negative.
* U1 80 to 500 mA pulse with 2 us edges. U5 20 mA. IMU / pull-up budget 8 mA.
Vrequest req 0 PWL(0 0 27m 0 27.01m .08 30m .08 30.002m .50 34m .50 34.002m .08 40m .08)
Bmcu v33 0 I=V(req)*limit(V(v33)/2.5,0,1)
Baux v3pin 0 I=20m*limit(V(v3pin)/3,0,1)
Bimu v18 0 I=8m*limit(V(v18)/1.7,0,1)
.options plotwinsize=0
.tran 0 40m 0 2u
.save V(vbus) V(vin) V(v33) V(v18) V(en) V(req) I(VUSB) I(Vsense) V(A1) V(A6)
.meas tran min33 MIN V(v33) FROM 14m TO 40m
.meas tran max33 MAX V(v33) FROM 0 TO 40m
.meas tran min18 MIN V(v18) FROM 14m TO 40m
.meas tran max18 MAX V(v18) FROM 0 TO 40m
.meas tran start33 WHEN V(v33)=3.1 RISE=1
.meas tran start18 WHEN V(v18)=1.71 RISE=1
.meas tran en06 WHEN V(en)=.6 RISE=1
.meas tran en75 WHEN V(en)=2.475 RISE=1
.meas tran release_margin PARAM en06-start33
.meas tran ramp18 TRIG V(v18) VAL=.18 RISE=1 TARG V(v18) VAL=1.62 RISE=1
.meas tran peak_in MAX -I(VUSB) FROM 0 TO 40m
.meas tran switch_start MAX I(Vsense) FROM 1m TO 14m
.meas tran vbus_min MIN V(vbus) FROM 14m TO 40m
.meas tran rail33_loaded AVG V(v33) FROM 32m TO 33m
.meas tran rail18_loaded AVG V(v18) FROM 32m TO 33m
.meas tran p6_proxy AVG (V(vin)-V(v33))*I(Vsense) FROM 32m TO 33m
.meas tran adc1 FIND V(A1) AT=33m
.meas tran adc6 FIND V(A6) AT=33m
.end
"""
 Path(name).write_text(deck,encoding='ascii')
if __name__=='__main__':power(getvals(sys.argv[1]),sys.argv[2])
