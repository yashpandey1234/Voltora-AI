"""Run from ~/project/workspace/Project (same folder as tests.py).

 

    python3 submit_week.py 3        # wipes and pulls the Week 3 standalone snapshot

    python3 submit_week.py 5        # wipes and pulls the Week 5 standalone snapshot

    python3 submit_week.py 8        # wipes and pulls the full, current codebase (latest.zip)

 

After this runs and you've clicked Submit, restore the full codebase with:

    python3 sync.py

"""

 

import os

import shutil

import subprocess

import sys

import urllib.request

 

BASE_URL = "https://metermind-delivery.onrender.com"

 

if len(sys.argv) != 2 or not sys.argv[1].isdigit():

    print("usage: python3 submit_week.py ")

    raise SystemExit(1)

 

week = int(sys.argv[1])

if not 3 <= week <= 8:

    print("only weeks 3 through 8 have a standalone snapshot")

    raise SystemExit(1)

 

zip_name = "latest.zip" if week == 8 else f"week{week}-submission.zip"

zip_url = f"{BASE_URL}/{zip_name}"

 

print("wiping metermind/ and scripts/ ...")

shutil.rmtree("metermind", ignore_errors=True)

shutil.rmtree("scripts", ignore_errors=True)

 

print(f"downloading {zip_url} ...")

try:

    urllib.request.urlretrieve(zip_url, zip_name)

except Exception as failed:

    print(f"download failed: {failed}")

    raise SystemExit(1)

 

print("extracting ...")

import zipfile

with zipfile.ZipFile(zip_name, "r") as zip_file:

    zip_file.extractall(".")

 

print(f"running pytest for weeks 1 through {week} ...\n")

filter_expr = " or ".join(f"week{n}_" for n in range(1, week + 1))

os.system(f'python3 -m pytest tests.py -v -k "{filter_expr}"')

 

print(

    f"\n\nThis is the Week {week} snapshot only - Week {week + 1} onward is not present.\n"

    "After submitting, restore the full codebase with: python3 sync.py"

)


















# // [
# //   {
# //     "order_id": "FY2024-25-LT1",
# //     "title": "Retail Supply Tariff Order FY2024-25 Domestic",
# //     "consumer_category": "domestic",
# //     "effective_from": "2024-04-01",
# //     "effective_to": "2025-03-31",
# //     "sections": [
# //       "ENERGY CHARGE",
# //       "FIXED CHARGE"
# //     ]
# //   },
# //   {
# //     "order_id": "FY2024-25-LT2",
# //     "title": "Retail Supply Tariff Order FY2024-25 Commercial",
# //     "consumer_category": "commercial",
# //     "effective_from": "2024-04-01",
# //     "effective_to": "2025-03-31",
# //     "sections": [
# //       "ENERGY CHARGE",
# //       "FIXED CHARGE"
# //     ]
# //   },
# //   {
# //     "order_id": "FY2024-25-LT5",
# //     "title": "Retail Supply Tariff Order FY2024-25 Agricultural",
# //     "consumer_category": "agricultural",
# //     "effective_from": "2024-04-01",
# //     "effective_to": "2025-03-31",
# //     "sections": [
# //       "ENERGY CHARGE",
# //       "FIXED CHARGE"
# //     ]
# //   },
# //   {
# //     "order_id": "FY2025-26-AM-LT1",
# //     "title": "Retail Supply Tariff Amendment Order FY2025-26 Domestic",
# //     "consumer_category": "domestic",
# //     "effective_from": "2025-10-01",
# //     "effective_to": "2026-03-31",
# //     "sections": [
# //       "ENERGY CHARGE",
# //       "FIXED CHARGE"
# //     ]
# //   },
# //   {
# //     "order_id": "FY2025-26-AM-LT2",
# //     "title": "Retail Supply Tariff Amendment Order FY2025-26 Commercial",
# //     "consumer_category": "commercial",
# //     "effective_from": "2025-10-01",
# //     "effective_to": "2026-03-31",
# //     "sections": [
# //       "ENERGY CHARGE",
# //       "FIXED CHARGE"
# //     ]
# //   },
# //   {
# //     "order_id": "FY2025-26-AM-LT5",
# //     "title": "Retail Supply Tariff Amendment Order FY2025-26 Agricultural",
# //     "consumer_category": "agricultural",
# //     "effective_from": "2025-10-01",
# //     "effective_to": "2026-03-31",
# //     "sections": [
# //       "ENERGY CHARGE",
# //       "FIXED CHARGE"
# //     ]
# //   },
# //   {
# //     "order_id": "FY2025-26-LT1",
# //     "title": "Retail Supply Tariff Order FY2025-26 Domestic",
# //     "consumer_category": "domestic",
# //     "effective_from": "2025-04-01",
# //     "effective_to": "2025-09-30",
# //     "sections": [
# //       "ENERGY CHARGE",
# //       "FIXED CHARGE"
# //     ]
# //   },
# //   {
# //     "order_id": "FY2025-26-LT2",
# //     "title": "Retail Supply Tariff Order FY2025-26 Commercial",
# //     "consumer_category": "commercial",
# //     "effective_from": "2025-04-01",
# //     "effective_to": "2025-09-30",
# //     "sections": [
# //       "ENERGY CHARGE",
# //       "FIXED CHARGE"
# //     ]
# //   },
# //   {
# //     "order_id": "FY2025-26-LT5",
# //     "title": "Retail Supply Tariff Order FY2025-26 Agricultural",
# //     "consumer_category": "agricultural",
# //     "effective_from": "2025-04-01",
# //     "effective_to": "2025-09-30",
# //     "sections": [
# //       "ENERGY CHARGE",
# //       "FIXED CHARGE"
# //     ]
# //   },
# //   {
# //     "order_id": "FY2026-27-LT1",
# //     "title": "Retail Supply Tariff Order FY2026-27 Domestic",
# //     "consumer_category": "domestic",
# //     "effective_from": "2026-04-01",
# //     "effective_to": "2027-03-31",
# //     "sections": [
# //       "ENERGY CHARGE",
# //       "FIXED CHARGE"
# //     ]
# //   },
# //   {
# //     "order_id": "FY2026-27-LT2",
# //     "title": "Retail Supply Tariff Order FY2026-27 Commercial",
# //     "consumer_category": "commercial",
# //     "effective_from": "2026-04-01",
# //     "effective_to": "2027-03-31",
# //     "sections": [
# //       "ENERGY CHARGE",
# //       "FIXED CHARGE"
# //     ]
# //   },
# //   {
# //     "order_id": "FY2026-27-LT5",
# //     "title": "Retail Supply Tariff Order FY2026-27 Agricultural",
# //     "consumer_category": "agricultural",
# //     "effective_from": "2026-04-01",
# //     "effective_to": "2027-03-31",
# //     "sections": [
# //       "ENERGY CHARGE",
# //       "FIXED CHARGE"
# //     ]
# //   }
# // ]