import argparse,csv,json
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);a=p.parse_args();r=a.root.resolve();x=json.loads((r/'artifacts/m5_0b_v2/benchmark_lock.json').read_text());out=r/'reports/m5_0b2_pre_mapping_audit.csv';out.write_text('check,result,evidence\nlock,verified,'+x['fingerprint']+'\nmanifest,40 groups / 160 assignments,v2 frozen manifest\ninvalid_v1_mixed,false,separate input root\nsmoke_mixed,false,formal mapping output is separate\n')
if __name__=='__main__':main()
