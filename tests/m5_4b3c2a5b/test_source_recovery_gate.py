import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def test_unretrievable_distribution_source_is_not_accepted():
 r=json.loads((ROOT/'reports/m5_4b3c2a5b_source_recovery_failure.json').read_text())
 assert r['status']=='failed_secure_retrieval'
 assert r['archive_accepted'] is False
 assert r['insecure_tls_bypass_used'] is False
 assert r['source_provenance_lock_created'] is False
