# Laborator: funcții, metode și importuri pe web
# Student: Botnarenco Vlad

import requests
import time
import urllib.parse
import re
from html.parser import HTMLParser
import hashlib
import json
import socket
import ssl
from datetime import datetime, timezone

BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10  # secunde

# Exercițiul 35. Descompunerea unui URL.
def parse_example_url(url):
    """Descompune un URL și afișează componentele sale principale."""
    parsed = urllib.parse.urlparse(url)
    print("Scheme:", parsed.scheme)
    print("Netloc:", parsed.netloc)
    print("Path:", parsed.path)
    print("Query:", parsed.query)
    print("Fragment:", parsed.fragment)

parse_example_url("https://cybercor.org/path?x=1#top")
print("-" * 30)

# Exercițiul 36. Compunerea URL-urilor.
def join_relative_urls(base, relative_paths):
    """Transformă o listă de căi relative în URL-uri complete."""
    return [urllib.parse.urljoin(base, p) for p in relative_paths]

cai_relative = ["/about", "contact.html", "../index.html"]
url_uri_complete = join_relative_urls(BASE_URL, cai_relative)
for u in url_uri_complete:
    print("URL complet:", u)
print("-" * 30)

# Exercițiul 37. Extragerea legăturilor.
def extract_links(html):
    """Extrage toate legăturile (href) dintr-un șir HTML, fără duplicate."""
    links = re.findall(r'href="([^"]+)"', html)
    return list(dict.fromkeys(links))

response = requests.get(BASE_URL, timeout=TIMEOUT)
legaturi = extract_links(response.text)
print(f"Total legături unice găsite: {len(legaturi)}")
print("Primele 5 legături:", legaturi[:5])
print("-" * 30)

# Exercițiul 38. Interne sau externe?
def split_links(links, domain):
    """Împarte legăturile în două liste: interne (același domeniu) și externe."""
    interne = []
    externe = []
    base = f"https://{domain}"
    for link in links:
        full_url = urllib.parse.urljoin(base, link)
        parsed = urllib.parse.urlparse(full_url)
        if parsed.netloc == domain or parsed.netloc.endswith("." + domain):
            interne.append(full_url)
        else:
            externe.append(full_url)
    return interne, externe

interne, externe = split_links(legaturi, "cybercor.org")
print(f"Legături interne: {len(interne)} | Legături externe: {len(externe)}")
print("-" * 30)

# Exercițiul 39. Propriile metode.
class ImageFinder(HTMLParser):
    """Parser HTML care colectează atributul src al tuturor tag-urilor <img>."""
    def __init__(self):
        super().__init__()
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "img":
            src = dict(attrs).get("src")
            if src:
                self.images.append(src)

test_html = """
<html><body>
  <img src="/logo.png" alt="Logo">
  <IMG SRC="poza.jpg">
  <img alt="imagine fără src">
  <img src="https://cdn.example.com/banner.webp" />
  <a href="/despre">Aceasta nu este o imagine</a>
</body></html>
"""

finder_test = ImageFinder()
finder_test.feed(test_html)
print("Imagini test:", finder_test.images)
assert finder_test.images == [
    "/logo.png",
    "poza.jpg",
    "https://cdn.example.com/banner.webp",
], "Parserul nu a găsit exact imaginile așteptate"
print("Testul a trecut!")

finder_real = ImageFinder()
finder_real.feed(response.text)
print(len(finder_real.images), "imagini găsite pe cybercor.org")
for src in finder_real.images:
    print(src)
print("-" * 30)
# Observație: Metoda `handle_starttag()` este apelată automat în fundal de către metoda `.feed()` din clasa părinte `HTMLParser` de fiecare dată când întâlnește un tag HTML de deschidere.

# Exercițiul 40. Amprenta paginii.
def page_fingerprint(url):
    """Calculează și returnează hash-ul SHA-256 al conținutului unei pagini."""
    r = requests.get(url, timeout=TIMEOUT)
    return hashlib.sha256(r.content).hexdigest()

time.sleep(1)
hash1 = page_fingerprint(BASE_URL)
time.sleep(1)
hash2 = page_fingerprint(BASE_URL)
print("Hash 1:", hash1)
print("Hash 2:", hash2)
print("Sunt identice?:", hash1 == hash2)
print("-" * 30)
# Observație: Amprentele (hash-urile) ar fi diferite dacă pagina și-ar schimba conținutul între cereri (de exemplu, pagini dinamice cu ora curentă, token-uri CSRF, reclame sau actualizări de conținut).

# Exercițiul 41. Salvarea în JSON.
def save_and_load_headers(headers_dict, filename="headers.json"):
    """Salvează antetele într-un fișier JSON și le încarcă înapoi."""
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(dict(headers_dict), f, indent=2)
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)

antete_incarcate = save_and_load_headers(response.headers)
print("Content-Type încărcat din JSON:", antete_incarcate.get("Content-Type", "lipsește"))
print("-" * 30)

# Exercițiul 42. Interogare DNS.
def resolve(hostname):
    """Returnează adresa IP asociată unui nume de domeniu."""
    return socket.gethostbyname(hostname)

ip_cybercor = resolve("cybercor.org")
print("Adresa IP pentru cybercor.org:", ip_cybercor)
print("-" * 30)

# Exercițiul 43. Expirarea certificatului.
def cert_days_left(hostname):
    """Returnează numărul de zile rămase până la expirarea certificatului SSL."""
    context = ssl.create_default_context()
    with socket.create_connection((hostname, 443), timeout=TIMEOUT) as sock:
        with context.wrap_socket(sock, server_hostname=hostname) as ssock:
            cert = ssock.getpeercert()
            expire_ts = ssl.cert_time_to_seconds(cert["notAfter"])
            expire_dt = datetime.fromtimestamp(expire_ts, tz=timezone.utc)
            now_dt = datetime.now(tz=timezone.utc)
            return (expire_dt - now_dt).days

zile_ramase = cert_days_left("cybercor.org")
print(f"Certificatul SSL pentru cybercor.org expiră în {zile_ramase} zile.")
print("-" * 30)
