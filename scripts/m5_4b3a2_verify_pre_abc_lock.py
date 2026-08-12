#!/usr/bin/env python3
import json
from m5_4b3a2_lock_and_verify import verify_pre
print(json.dumps({'verified':True,'fingerprint':verify_pre(),'formal_ABC_label_count':0,'predictor_training':False,'gradient_run':False}))
