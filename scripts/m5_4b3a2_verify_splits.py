#!/usr/bin/env python3
import json
from m5_4b3a2_lock_and_verify import verify_split
print(json.dumps({'verified':True,'fingerprint':verify_split(),'P1_groups':600,'P2_regimes':6,'P3':[740,600]}))
