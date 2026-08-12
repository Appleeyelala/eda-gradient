from __future__ import annotations
import hashlib,json,random
from pathlib import Path
from m5_4b3a1_generator_v3 import minterm,digest,sha
def emit(gid,candidate,minterms):
 terms=[minterm(x) for x in minterms]; source=' | '.join(terms); a,b=terms[0],terms[1]
 # All alternatives equal q because a and b are implicants of q. They differ
 # in reachable shared divisors and root reconvergence, which strash preserves.
 alternatives=['q',f'(q | {a})',f'(q | {b})',f'(q | ({a} | {b}))']
 return f'module v4src_{gid}(pi0,pi1,pi2,pi3,y); input pi0,pi1,pi2,pi3; output y; assign y = {source}; endmodule\nmodule {gid}_c{candidate}(pi0,pi1,pi2,pi3,y); input pi0,pi1,pi2,pi3; output y; wire q; v4src_{gid} u_source(pi0,pi1,pi2,pi3,q); assign y = {alternatives[candidate]}; endmodule\n'
def schedule():return [(i,j) for i in range(8) for j in range(6) for _ in range(2+(1 if (i+j)%2==0 else 0))][:120]
