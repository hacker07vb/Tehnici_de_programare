# Laborator: funcții, metode și importuri pe web
# Student: Botnarenco Vlad

import argparse
import csv
from datetime import datetime
from webtools import (
    DEFAULT_HEADERS,
    fetch,
    get_title,
    security_headers,
    check_paths,
    site_report,
)

# Observație Ex 45: Dacă `main.py` ar defini o funcție proprie numită `get_title`, aceasta ar suprascrie (ascunde) funcția `get_title` importată din `webtools`, producând un conflict de nume.

# Exercițiul 48. Argumente din linia de comandă.
parser = argparse.ArgumentParser(description="Generează raportul unui site web.")
parser.add_argument(
    "url",
    nargs="?",
    default="https://cybercor.org",
    help="URL-ul site-ului de analizat",
)
args = parser.parse_args()
target_url = args.url

# Exercițiul 47. Afișarea constantei de modul.
print("DEFAULT_HEADERS:", DEFAULT_HEADERS)
print("-" * 30)


# Exercițiul 49. Un raport CSV.
rezultate_cai = check_paths(target_url, ["/", "/robots.txt", "/sitemap.xml"])
with open("report.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["path", "status", "checked_at"])
    for path, status in rezultate_cai.items():
        writer.writerow([path, status, datetime.now().isoformat()])
print("Salvat în report.csv")
print("-" * 30)


# Am utilizat modulul `csv` și `datetime.now().isoformat()` pentru a salva rezultatele funcției `check_paths()` în fișierul `report.csv` cu coloanele `path`, `status` și `checked_at`.

# Exercițiul 50. Rularea raportului final.
site_report(target_url)



