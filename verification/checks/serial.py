from buses import *
def serial(v,name):
 s="""* Robotic Arm glove - point-to-point UART edge model, USB D+/- continuity loading
* UART drives 1 Mbaud test pattern either way. No packet, USB PHY, cable or enumeration model.
* Source R and lumped C are assumed. U7 each channel has 3.5 pF to ground.
* Test D- and D+ in separate phases through pad pairs 1/6 and 3/4 of a single U7.
.step param trial list 1 2 3 4
.param vh=table(trial,1,3.3,2,3.1,3,3.4,4,3.3)
.param cap=table(trial,1,15p,2,50p,3,100p,4,150p)
.param Rdriver=table(trial,1,35,2,65,3,45,4,65)
.param wire=table(trial,1,5p,2,10p,3,15p,4,25p)
Vtx1 tx1 0 PULSE(0 {vh} 100n 5n 5n 995n 2u)
Vtx5 tx5 0 PULSE({vh} 0 100n 5n 5n 995n 2u)
Rtx1 tx1 utxd0 {Rdriver}
Rtx5 tx5 urxd0 {Rdriver}
"""
 s+=f"R20 utxd0 crx {v['R20']}\n"
 s+="""Cin1 urxd0 0 {cap}
Cin5 crx 0 {cap}
Vpt pd 0 PULSE(0 {vh} 150n 6n 6n 77.33n 166.66n)
Vnt nd 0 PULSE({vh} 0 150n 6n 6n 77.33n 166.66n)
Rp pd dp 40
Rn nd dn 40
Cup dp 0 3.5p
Cun dn 0 3.5p
Cwp dp 0 {wire}
Cwn dn 0 {wire}
Cm dp dn 1p
.options plotwinsize=0
.tran 0 2.2u 0 .25n
.save V(urxd0) V(crx) V(dp) V(dn)
.meas tran delay_tx TRIG V(tx1) VAL={.5*vh} RISE=1 TARG V(crx) VAL={.75*vh} RISE=1
.meas tran tx_hi FIND V(crx) AT=600n
.meas tran tx_lo FIND V(crx) AT=1.6u
.meas tran rx_hi FIND V(urxd0) AT=1.6u
.meas tran rx_lo FIND V(urxd0) AT=600n
.meas tran dp_diff FIND V(dp,dn) AT=192n
.meas tran dn_diff FIND V(dn,dp) AT=275n
.meas tran diff_rise TRIG V(dp) VAL={.1*vh} RISE=1 TARG V(dp) VAL={.9*vh} RISE=1
.end
"""
 Path(name).write_text(s.replace('.save V(urxd0)', '.save V(tx1) V(urxd0)'),encoding='ascii')
if __name__=='__main__': serial(getvals(sys.argv[1]),sys.argv[2])
