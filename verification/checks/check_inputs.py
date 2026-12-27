"""Regenerate the five Rev B test inputs in a private temporary directory and compare."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
from buses import bus,getvals
from protection import sag,supply
from inputs import inputs
from serial import serial
if __name__=='__main__':
    base=Path(__file__).resolve().parent
    xml=Path(sys.argv[1]) if len(sys.argv)>1 else base/'Verified.xml'
    values=getvals(xml)
    with TemporaryDirectory() as scratch:
        for create,stem in [(bus,'BusFinal'),(sag,'CheckReset'),(supply,'CheckSupply'),(inputs,'Sensors'),(serial,'Serial')]:
            tmp=Path(scratch)/(stem+'.cir')
            create(values,tmp)
            ref=base.parent/'ltspice'/tmp.name
            if ref.read_text(encoding='ascii')!=tmp.read_text(encoding='ascii'):
                raise ValueError('Test input differs: '+tmp.name)
            print('PASS',tmp.name)
