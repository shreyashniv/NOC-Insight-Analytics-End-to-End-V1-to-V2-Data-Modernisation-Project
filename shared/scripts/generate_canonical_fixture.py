"""Regenerate or verify the exact deterministic synthetic ticket fixture."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path


SHARED_DIR = Path(__file__).resolve().parents[1]
DEFAULT_FIXTURE = SHARED_DIR / "data" / "sample" / "canonical_ticket_snapshot.csv"
CONTRACT_PATH = SHARED_DIR / "data" / "contracts" / "tickets_source.schema.json"
EXPECTED_FIXTURE_SHA256 = "2cec29afe3bc63f38d852aefd0f5ab2f3f4c4136837e5ca9c33f3308a5ddb257"
EXPECTED_CONTRACT_SHA256 = "8787d7eee73f80fdde871abf1903cbbd7e22f2089f8be817c84a9b1fb9feae87"

HEADER = "ticket_id,opened_at_utc,resolved_at_utc,region,site,product_area,priority,status,category,root_cause,owning_team,source_channel,customer_tier,downtime_minutes,customers_affected,error_rate_pct,response_minutes,resolution_minutes,sla_target_minutes,customer_sentiment,security_incident_flag,data_loss_flag,source_system"
ROWS = """NOC-000001,2026-01-05T08:00:00Z,2026-01-05T11:30:00Z,North,NTH-01,Core Network,P1,Resolved,Availability,Hardware,Core Ops,Monitoring,Enterprise,48.5,4200,18.4,6,210,240,Negative,true,false,synthetic_noc_lab
NOC-000002,2026-01-05T09:15:00Z,2026-01-05T15:15:00Z,North,NTH-02,Mobile,P2,Closed,Performance,Software,Mobile Ops,Service Desk,Business,22.0,1400,8.2,18,360,480,Negative,false,false,synthetic_noc_lab
NOC-000003,2026-01-05T10:00:00Z,2026-01-06T01:00:00Z,North,NTH-03,Broadband,P3,Resolved,Connectivity,Configuration,Access Ops,Customer Portal,Standard,8.5,350,3.1,42,900,1440,Neutral,false,false,synthetic_noc_lab
NOC-000004,2026-01-05T11:30:00Z,,North,NTH-04,Cloud,P4,Open,Capacity,,Cloud Ops,Monitoring,Standard,0.0,25,1.2,95,,2880,Positive,false,false,synthetic_noc_lab
NOC-000005,2026-01-06T07:00:00Z,2026-01-06T12:50:00Z,South,STH-01,Mobile,P1,Resolved,Availability,Software,Mobile Ops,Monitoring,Enterprise,61.0,5100,21.0,8,350,240,Negative,false,false,synthetic_noc_lab
NOC-000006,2026-01-06T08:30:00Z,2026-01-06T17:10:00Z,South,STH-02,Broadband,P2,Closed,Performance,Configuration,Access Ops,Service Desk,Business,19.5,980,7.5,22,520,480,Neutral,false,false,synthetic_noc_lab
NOC-000007,2026-01-06T09:45:00Z,,South,STH-03,Cloud,P3,In Progress,Connectivity,,Cloud Ops,Customer Portal,Standard,7.0,210,2.8,38,,1440,Neutral,false,false,synthetic_noc_lab
NOC-000008,2026-01-06T11:00:00Z,2026-01-07T10:00:00Z,South,STH-04,Core Network,P4,Resolved,Capacity,Hardware,Core Ops,Field Operations,Standard,1.5,40,0.7,85,1380,2880,Positive,false,false,synthetic_noc_lab
NOC-000009,2026-01-07T06:00:00Z,2026-01-07T09:00:00Z,East,EST-01,Broadband,P1,Closed,Availability,Configuration,Access Ops,Monitoring,Enterprise,52.0,4600,19.7,4,180,240,Negative,false,false,synthetic_noc_lab
NOC-000010,2026-01-07T07:15:00Z,2026-01-07T14:10:00Z,East,EST-02,Cloud,P2,Resolved,Performance,Carrier,Cloud Ops,Service Desk,Business,25.0,1250,9.1,16,415,480,Negative,false,false,synthetic_noc_lab
NOC-000011,2026-01-07T09:00:00Z,2026-01-08T05:00:00Z,East,EST-03,Core Network,P3,Resolved,Connectivity,Hardware,Core Ops,Customer Portal,Standard,9.0,460,3.5,47,1200,1440,Neutral,false,false,synthetic_noc_lab
NOC-000012,2026-01-07T10:30:00Z,,East,EST-04,Mobile,P4,Open,Capacity,,Mobile Ops,Monitoring,Standard,2.0,75,1.0,110,,2880,Positive,false,false,synthetic_noc_lab
NOC-000013,2026-01-08T05:30:00Z,2026-01-08T13:30:00Z,West,WST-01,Cloud,P1,Resolved,Availability,Carrier,Cloud Ops,Monitoring,Enterprise,70.0,6200,24.6,10,480,240,Negative,true,true,synthetic_noc_lab
NOC-000014,2026-01-08T08:00:00Z,2026-01-08T18:00:00Z,West,WST-02,Core Network,P2,Closed,Performance,Hardware,Core Ops,Field Operations,Business,17.0,870,6.8,25,600,480,Neutral,false,false,synthetic_noc_lab
NOC-000015,2026-01-08T09:30:00Z,,West,WST-03,Mobile,P3,In Progress,Connectivity,,Mobile Ops,Customer Portal,Standard,6.5,290,2.5,55,,1440,Neutral,false,false,synthetic_noc_lab
NOC-000016,2026-01-08T10:15:00Z,2026-01-09T22:15:00Z,West,WST-04,Broadband,P4,Resolved,Capacity,Configuration,Access Ops,Service Desk,Standard,0.5,15,0.4,120,2160,2880,Positive,false,false,synthetic_noc_lab
NOC-000017,2026-01-09T08:00:00Z,2026-01-09T11:40:00Z,North,NTH-02,Mobile,P1,Closed,Connectivity,Carrier,Mobile Ops,Monitoring,Enterprise,44.0,3900,17.5,7,220,240,Negative,false,false,synthetic_noc_lab
NOC-000018,2026-01-09T09:00:00Z,2026-01-09T16:30:00Z,North,NTH-03,Broadband,P2,Resolved,Availability,Hardware,Access Ops,Service Desk,Business,21.0,1100,8.0,19,450,480,Negative,false,false,synthetic_noc_lab
NOC-000019,2026-01-09T09:45:00Z,,North,NTH-04,Cloud,P3,Open,Performance,,Cloud Ops,Customer Portal,Standard,11.0,510,4.0,50,,1440,Neutral,false,false,synthetic_noc_lab
NOC-000020,2026-01-09T10:00:00Z,2026-01-10T18:00:00Z,North,NTH-01,Core Network,P4,Resolved,Capacity,Configuration,Core Ops,Field Operations,Standard,2.5,60,1.1,105,1920,2880,Positive,false,false,synthetic_noc_lab
NOC-000021,2026-01-10T07:00:00Z,2026-01-10T11:35:00Z,South,STH-02,Broadband,P1,Resolved,Availability,Hardware,Access Ops,Monitoring,Enterprise,57.5,4800,20.2,9,275,240,Negative,false,false,synthetic_noc_lab
NOC-000022,2026-01-10T08:15:00Z,2026-01-10T14:45:00Z,South,STH-03,Cloud,P2,Closed,Performance,Software,Cloud Ops,Service Desk,Business,23.5,1320,8.7,21,390,480,Negative,false,false,synthetic_noc_lab
NOC-000023,2026-01-10T09:30:00Z,2026-01-11T07:30:00Z,South,STH-04,Core Network,P3,Resolved,Connectivity,Configuration,Core Ops,Customer Portal,Standard,10.0,430,3.8,46,1320,1440,Neutral,false,false,synthetic_noc_lab
NOC-000024,2026-01-10T11:00:00Z,,South,STH-01,Mobile,P4,In Progress,Capacity,,Mobile Ops,Monitoring,Standard,1.0,35,0.8,100,,2880,Positive,false,false,synthetic_noc_lab
NOC-000025,2026-01-11T06:45:00Z,2026-01-11T10:00:00Z,East,EST-02,Cloud,P1,Closed,Availability,Software,Cloud Ops,Monitoring,Enterprise,66.0,5700,22.5,5,195,240,Negative,false,false,synthetic_noc_lab
NOC-000026,2026-01-11T08:00:00Z,2026-01-11T16:30:00Z,East,EST-03,Core Network,P2,Resolved,Performance,Configuration,Core Ops,Field Operations,Business,18.5,920,7.1,24,510,480,Neutral,false,false,synthetic_noc_lab
NOC-000027,2026-01-11T09:15:00Z,,East,EST-04,Mobile,P3,Open,Connectivity,,Mobile Ops,Customer Portal,Standard,5.5,260,2.2,60,,1440,Neutral,false,false,synthetic_noc_lab
NOC-000028,2026-01-11T10:45:00Z,2026-01-12T13:45:00Z,East,EST-01,Broadband,P4,Resolved,Capacity,Hardware,Access Ops,Service Desk,Standard,0.0,10,0.3,115,1620,2880,Positive,false,false,synthetic_noc_lab
NOC-000029,2026-01-12T07:30:00Z,2026-01-12T11:50:00Z,West,WST-02,Core Network,P1,Resolved,Availability,Configuration,Core Ops,Monitoring,Enterprise,49.5,4400,18.9,11,260,240,Negative,true,false,synthetic_noc_lab
NOC-000030,2026-01-12T09:00:00Z,2026-01-12T16:50:00Z,West,WST-03,Mobile,P2,Closed,Performance,Carrier,Mobile Ops,Service Desk,Business,20.0,1050,7.8,20,470,480,Negative,false,false,synthetic_noc_lab
NOC-000031,2026-01-12T10:00:00Z,2026-01-13T11:30:00Z,West,WST-04,Broadband,P3,Resolved,Connectivity,Hardware,Access Ops,Customer Portal,Standard,7.5,330,2.9,52,1530,1440,Neutral,false,false,synthetic_noc_lab
NOC-000032,2026-01-12T11:15:00Z,,West,WST-01,Cloud,P4,In Progress,Capacity,,Cloud Ops,Monitoring,Standard,1.0,20,0.6,108,,2880,Positive,false,false,synthetic_noc_lab"""


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def render_fixture() -> bytes:
    lines = ROWS.splitlines()
    expected_columns = len(HEADER.split(","))
    if len(lines) != 32 or any(len(line.split(",")) != expected_columns for line in lines):
        raise ValueError("Embedded synthetic fixture definition is malformed")
    return (HEADER + "\n" + "\n".join(lines) + "\n\n").encode("utf-8")


def verify_contract() -> None:
    contract_bytes = CONTRACT_PATH.read_bytes()
    if sha256_bytes(contract_bytes) != EXPECTED_CONTRACT_SHA256:
        raise ValueError("Source contract hash changed; review the generator and fixture together")
    contract = json.loads(contract_bytes.decode("utf-8"))
    if contract["required"] != HEADER.split(","):
        raise ValueError("Generator field order no longer matches the source contract")
    if contract["x-data-classification"] != "SYNTHETIC_PUBLIC_TRAINING":
        raise ValueError("Contract no longer declares synthetic training data")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--output", type=Path, help="Write a new fixture; an existing file is never overwritten.")
    modes.add_argument("--verify", nargs="?", type=Path, const=DEFAULT_FIXTURE, help="Verify a fixture, defaulting to the committed canonical file.")
    args = parser.parse_args()
    verify_contract()
    expected = render_fixture()
    if sha256_bytes(expected) != EXPECTED_FIXTURE_SHA256:
        raise ValueError("Generated fixture bytes no longer match the reviewed fixture hash")
    if args.verify is not None:
        candidate = args.verify.resolve()
        if not candidate.is_file() or candidate.read_bytes() != expected:
            print(f"FAIL: {candidate.name} does not match the deterministic synthetic fixture")
            return 1
        print(f"PASS: 32 deterministic synthetic rows; sha256={EXPECTED_FIXTURE_SHA256}")
        return 0
    output = args.output.resolve()
    if output.exists():
        parser.error(f"Refusing to overwrite existing file: {output.name}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(expected)
    print(f"WROTE: {output.name}; sha256={EXPECTED_FIXTURE_SHA256}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

