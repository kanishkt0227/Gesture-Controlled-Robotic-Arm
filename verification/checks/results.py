from pathlib import Path
import re,sys
def measures(file):
 s=Path(file).read_text(encoding='cp1252')
 if s.startswith('\xff\xfe'):s=Path(file).read_text(encoding='utf-16')
 groups=re.split(r'(?mi)^Measurement: +',s)
 return {grp.splitlines()[0].lower().strip():[float(m.group(1)) for m in re.finditer(r'(?m)^\s*\d+\s+([-+0-9.eE]+)(?:\s|$)',grp)] for grp in groups[1:]}
if __name__=='__main__':
 for f in sys.argv[1:]:
  print(f)
  print('\n'.join(l[:110] for l in Path(f).read_text(encoding='cp1252').splitlines() if re.search('recommended|warning|error|failed|elapsed|converg|no simulation|trouble|ignored|no dc path|singular|missing',l,re.I)))
  for k,v in measures(f).items():print(k,' '.join(f'{i:.6g}' for i in v))
