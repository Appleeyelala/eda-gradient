#!/usr/bin/env python3
def verify(cut_bits,cell_bits,n,perm,input_phases,output_phase):
 if len(perm)!=n or len(input_phases)!=n or sorted(perm)!=list(range(n)): return False
 for a in range(1<<n):
  ca=0
  for pin,leaf in enumerate(perm): ca|=(((a>>leaf)&1)^int(input_phases[pin]))<<pin
  got=((cell_bits>>ca)&1)^int(output_phase)
  if got!=((cut_bits>>a)&1): return False
 return True
