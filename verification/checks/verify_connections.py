"""Verify KiCad XML connectivity, assigned footprint pad numbers and values against glove rev B.
Run with Python 3.10+ and a kicadxml export. Second argument is the KiCad footprint root.
"""
from pathlib import Path
from collections import defaultdict
import csv,os,re,sys,xml.etree.ElementTree as ET
def check(test,msg):
 if not test:raise ValueError(msg)
def natural(s):return re.sub(r'\d+',lambda m:m[0].zfill(5),s)
def audit(xml,library,folder):
 root=ET.parse(xml)
 check(len(root.findall('design/sheet'))==7,'Sheet count changed')
 actual={}
 pinsets=defaultdict(set)
 padnets={}
 for net in root.findall('nets/net'):
  nodes=frozenset(node.get('ref')+'.'+node.get('pin') for node in net.findall('node'))
  check(nodes and nodes not in actual,'Empty or repeated net')
  actual[nodes]=net.get('name')
  for x in nodes:
   ref,pin=x.split('.')
   check(pin not in pinsets[ref],f'Duplicate {x}')
   pinsets[ref].add(pin)
   padnets[x]=net.get('name')
 expected={}
 def n(name,pins):
  pins=frozenset(pins.split())
  check(pins not in expected and len(pins)>0,'Duplicate expectation')
  expected[pins]=name
 def members(prefix,nums,pin):return ' '+' '.join(f'{prefix}{i}.{pin}' for i in nums)
 n('V3v3','U1.2 U3.5 U3.8 U5.16 U6.3 U8.2 R19.2'+members('R',[1,2,5,13,15,17],1)+members('C',[2,3,4,5,6,10,13,24],1)+members('J',range(4,10),1))
 n('V1v8','U2.8 U2.13 U2.22 U3.1 U3.2 R12.1 R14.1 R16.1 R22.1 Q1.1 Q2.1 Q3.1 C1.1 C7.1 C8.1 C11.1')
 n('GNDREF','U1.1 U1.15 U1.38 U1.39 U2.11 U2.18 U2.20 U3.4 U4.2 U5.1 U5.15 U6.2 U7.2 U8.3 D2.1 J3.A1 J3.A12 J3.B1 J3.B12 J3.SH R3.2 R4.2 R21.1 R22.2 SW1.2 SW2.2 SW3.2'+members('J',range(4,10),3)+members('R',range(6,12),2)+members('C',[i for i in range(1,25) if i!=23],2))
 n('VBUS','J3.A4 J3.A9 J3.B4 J3.B9 C21.1 C22.1 C23.2 U4.1 U4.3 U7.5')
 n('VIN_LDO','U4.6 C12.1 U6.1')
 n('CT','U4.4 C23.1')
 n('CC1','J3.A5 R4.1')
 n('CC2','J3.B5 R3.1')
 n('USB_DP','J3.A6 J3.B6 U7.3 U7.4 U5.5')
 n('USB_DN','J3.A7 J3.B7 U7.1 U7.6 U5.6')
 n('EN','U1.3 U8.1 R1.2 C14.1 SW1.1')
 n('BOOT_N','U1.25 R2.2 SW2.1')
 n('CAL_N','U1.27 R5.2 SW3.1')
 n('LED_STATUS','U1.24 R18.1')
 n('LED anode','R18.2 D2.2')
 n('CH340C V3','U5.4 R19.1')
 n('RXD0','U1.34 U5.2')
 n('TXD0','U1.35 R20.1')
 n('TXD0_UART','U5.3 R20.2')
 n('AD0','U2.9 R21.2')
 n('REGOUT','U2.10 C9.1')
 for i,pin in enumerate([6,7,8,9,4,5]):
  n('FLEX'+(str(i+1) if i!=5 else '_WRIST'),f'J{i+4}.2 R{i+6}.1 C{i+15}.1 U1.{pin}')
 for i,(low,high,pin2,pin1) in enumerate([('SDA_L','I2C_SDA',24,33),('SCL_L','I2C_SCL',23,36),('INT_L','IMU_INT',12,26)]):
  n(low,f'U2.{pin2} Q{i+1}.2 R{12+2*i}.2')
  n(high,f'U1.{pin1} Q{i+1}.3 R{13+2*i}.2')
 for ref,numbers in {'J3':['A8','B8'],'U1':[10,11,12,13,14,16,17,18,19,20,21,22,23,28,29,30,31,32,37],'U2':[1,2,3,4,5,6,7,14,15,16,17,19,21],'U3':[3,6,7],'U4':[5],'U5':range(7,15)}.items():
  for pad in numbers:n('NC',ref+'.'+str(pad))
 for group,label in expected.items():
  check(group in actual,f'Wrong topology at {label}: {sorted(group)}')
  observed=actual[group]
  if label=='NC':check(observed.startswith('unconnected-'),f'Unexpected singleton {group}')
  elif label not in ('CT','AD0','REGOUT','LED anode','TXD0','CH340C V3','CC1','CC2'):
   check(observed.split('/')[-1]==label,'Net label mismatch '+observed)
 check(actual.keys()==expected.keys(),'Unexpected additional nets')
 parts={x.get('ref'):x for x in root.findall('components/comp')}
 expvalues=dict(U1='ESP32-WROOM-32E-N4',U2='ICM-20948',U3='LT1962EMS8-1.8',U4='TPS22917DBV',U5='CH340C',U6='LT1963AEST-3.3',U7='USBLC6-2SC6',U8='MCP120T-315I/TT',J3='USB4105-GF-A',D2='Green',SW1='RESET',SW2='BOOT',SW3='CAL')
 for i,s in enumerate(['Thumb','Index','Middle','Ring','Pinky','Wrist']):expvalues[f'J{i+4}']=s
 for i in range(1,4):expvalues[f'Q{i}']='DMG1012T'
 for i in range(1,25):expvalues[f'C{i}']={3:'10uF',5:'10uF',10:'10uF',11:'10uF',12:'4.7uF',13:'22uF',14:'1uF',21:'4.7uF',23:'2.2nF'}.get(i,'100nF')
 for i,z in enumerate(['10k','10k','5.1k','5.1k','10k']+['12k']*6+['2.2k']*4+['22k']*2+['1k','0','499','10k','1.5k'],1):expvalues['R'+str(i)]=z
 check(set(parts)==set(expvalues)==set(pinsets),'Part inventory mismatch')
 bom=[];nets=[]
 for ref in sorted(parts,key=natural):
  c=parts[ref]
  value=c.findtext('value')
  check(value==expvalues[ref],f'Check {ref} value {value}')
  fp=c.findtext('footprint')
  lib,foot=fp.split(':')
  padfile=library/(lib+'.pretty')/(foot+'.kicad_mod')
  pads=set(re.findall(r'\(pad "([^"]+)"',padfile.read_text(encoding='utf-8')))
  check(pinsets[ref]==pads,f'{ref} pin/pad mismatch {pinsets[ref]^pads}')
  attrs={f.get('name'):f.text for f in c.findall('fields/field')}
  bom.append((ref,value,attrs.get('Tolerance') or attrs.get('Specification') or '',fp,c.find('sheetpath').get('names'),c.findtext('datasheet','')))
  for pad in sorted(pads,key=natural):nets.append((ref,pad,padnets[ref+'.'+pad],'matched'))
 for name,header,rows in [('BOM',['Reference','Value','Specification','Footprint','Sheet','Datasheet'],bom),('PinMap',['Reference','Pad','Net','Mapping'],nets)]:
  with (folder/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
   out=csv.writer(f);out.writerow(header);out.writerows(rows)
 sing=sum(len(n)==1 for n in actual)
 print(f'PASS. {len(parts)} parts and assigned footprints, {len(nets)} distinct component pins, {len(expected)-sing} connected nets, {sing} deliberate singletons. All seven sheets loaded.')
if __name__=='__main__':
 xml=Path(sys.argv[1])
 root=sys.argv[2] if len(sys.argv)>2 else os.environ.get('KICAD10_FOOTPRINT_DIR')
 if not root or not Path(root).is_dir():
  raise SystemExit('Pass the KiCad 10 footprint folder as the second argument or set KICAD10_FOOTPRINT_DIR.')
 library=Path(root)
 audit(xml,library,xml.parent)
