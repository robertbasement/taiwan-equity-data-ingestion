"""Extract private inputs to a local directory. Requires BigQuery and GCS read access."""
import argparse
import csv
import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

from google.cloud import bigquery, storage
from google.oauth2.credentials import Credentials

parser = argparse.ArgumentParser()
for name in ("project", "dataset", "bucket", "output", "as-of"):
    parser.add_argument("--" + name, required=True)
parser.add_argument("--gcloud-account", action="store_true", help="Use the active gcloud CLI account")
args = parser.parse_args()
credentials = None
if args.gcloud_account:
    token = subprocess.check_output(["gcloud", "auth", "print-access-token"], text=True)
    credentials = Credentials(token.strip())
out = Path(args.output)
out.mkdir(parents=True, exist_ok=True)
query = Path(__file__).with_name("panel.sql").read_text().format(dataset=args.dataset)
config = bigquery.QueryJobConfig(query_parameters=[
    bigquery.ScalarQueryParameter("as_of", "DATE", date.fromisoformat(args.as_of))
])
job = bigquery.Client(project=args.project, credentials=credentials).query(query, job_config=config)
rows = job.result(page_size=16000)
days = set()
with (out / "panel.csv").open("w") as f:
    writer = csv.writer(f)
    writer.writerow([field.name for field in rows.schema])
    for row in rows:
        writer.writerow(row.values())
        days.add(row.signal_date)

bucket = storage.Client(project=args.project, credentials=credentials).bucket(args.bucket)
def load_roster(day):
    path = day.strftime("twse_raw/%Y/%m/MI_INDEX_%Y%m%d.json")
    raw = json.loads(bucket.blob(path).download_as_bytes())
    assert str(raw["date"]) == day.strftime("%Y%m%d"), path
    table, = [t for t in raw["tables"] if "證券代號" in t.get("fields", [])
              and "收盤價" in t["fields"]]
    col = table["fields"].index("證券代號")
    codes = [r[col].strip() for r in table["data"]]
    roster = [code for code in codes if re.fullmatch(r"[1-9][0-9]{3}", code)
              and not code.startswith("91")]
    assert len(roster) > 500 and len(set(roster)) == len(roster), path
    return [(day, code) for code in roster]

with (out / "roster.csv").open("w") as f, ThreadPoolExecutor(max_workers=6) as pool:
    writer = csv.writer(f)
    writer.writerow(["signal_date", "ticker"])
    for group in pool.map(load_roster, sorted(days)):
        writer.writerows(group)
