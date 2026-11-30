# Laborator: funcții, metode și importuri pe web
# Student: Botnarenco Vlad

import requests
import time
import urllib.parse
import re
import json
import socket
import ssl
from datetime import datetime, timezone

TIMEOUT = 10
DEFAULT_HEADERS = {"User-Agent": "WebLab-Vlad"}

# Exercițiul 44 & 47. Crearea modulului și constante de modul.
def fetch(url, timeout=TIMEOUT):
    """Descarcă o pagină web folosind antetele implicite și timeout."""
    return requests.get(url, headers=DEFAULT_HEADERS, timeout=timeout)

def get_status(url):
    """Returnează codul de stare HTTP pentru adresa url."""
    return fetch(url).status_code

def get_title(html):
    """Returnează textul dintre tag-urile <title> și </title> dintr-un șir HTML."""
    start = html.find("<title>")
    if start == -1:
        return "Fără titlu"
    start += len("<title>")
    sfarsit = html.find("</title>", start)
    if sfarsit == -1:
        return "Fără titlu"
    return html[start:sfarsit].strip()

def security_headers(url):
    """Verifică prezența celor 5 antete de securitate și returnează un dicționar."""
    response = fetch(url)
    headers_cautate = [
        "Strict-Transport-Security",
        "Content-Security-Policy",
        "X-Frame-Options",
        "X-Content-Type-Options",
        "Referrer-Policy",
    ]
    return {h: (h in response.headers) for h in headers_cautate}

def score_headers(results):
    """Calculează scorul antetelor de securitate sub formă de fracție (ex. '3/5')."""
    return f"{sum(results.values())}/{len(results)}"

def check_paths(base, paths):
    """Verifică o listă de căi pe un domeniu și returnează un dicționar {path: status}."""
    rezultate = {}
    for path in paths:
        time.sleep(1)
        rezultate[path] = get_status(base.rstrip("/") + path)
    return rezultate

def fetch_robots(base):
    """Descarcă /robots.txt sau returnează None dacă lipsește."""
    try:
        r = fetch(base.rstrip("/") + "/robots.txt")
        r.raise_for_status()
        return r.text
    except requests.RequestException:
        return None

def disallowed_paths(robots_text):
    """Extrage toate căile Disallow din textul robots.txt."""
    if not robots_text:
        return []
    cai = []
    for linie in robots_text.splitlines():
        if linie.startswith("Disallow:"):
            cai.append(linie.split(":", 1)[1].strip())
    return list(dict.fromkeys(cai))

def extract_links(html):
    """Extrage toate legăturile (href) unice dintr-un șir HTML."""
    links = re.findall(r'href="([^"]+)"', html)
    return list(dict.fromkeys(links))

def split_links(links, domain):
    """Împarte legăturile în interne și externe față de domeniul dat."""
    interne, externe = [], []
    base = f"https://{domain}"
    for link in links:
        full_url = urllib.parse.urljoin(base, link)
        netloc = urllib.parse.urlparse(full_url).netloc
        if netloc == domain or netloc.endswith("." + domain):
            interne.append(full_url)
        else:
            externe.append(full_url)
    return interne, externe

def resolve(hostname):
    """Returnează adresa IP a unui domeniu."""
    return socket.gethostbyname(hostname)

def cert_days_left(hostname):
    """Returnează numărul de zile rămase până la expirarea certificatului SSL."""
    context = ssl.create_default_context()
    with socket.create_connection((hostname, 443), timeout=TIMEOUT) as sock:
        with context.wrap_socket(sock, server_hostname=hostname) as ssock:
            cert = ssock.getpeercert()
            expire_ts = ssl.cert_time_to_seconds(cert["notAfter"])
            expire_dt = datetime.fromtimestamp(expire_ts, tz=timezone.utc)
            return (expire_dt - datetime.now(tz=timezone.utc)).days

# Exercițiul 50. Proiect final: raportul site-ului.
def site_report(url):
    """Colectează informații complete despre un site, le afișează și le salvează în report.json."""
    parsed = urllib.parse.urlparse(url)
    domain = parsed.netloc

    response = fetch(url)
    titlu = get_title(response.text)
    ip = resolve(domain)

    time.sleep(1)
    r_http = fetch(f"http://{domain}")
    redirects = [f"{h.status_code} -> {r_http.url}" for h in r_http.history]
    redirects_str = ", ".join(redirects) if redirects else "Fără redirecționări"

    time.sleep(1)
    sec_res = security_headers(url)
    scor = score_headers(sec_res)

    zile_cert = cert_days_left(domain)

    legaturi = extract_links(response.text)
    interne, externe = split_links(legaturi, domain)

    time.sleep(1)
    robots_txt = fetch_robots(url)
    cai_interzise = disallowed_paths(robots_txt)

    raport = {
        "url_final": response.url,
        "cod_de_stare": response.status_code,
        "titlu": titlu,
        "adresa_ip": ip,
        "redirectionari": redirects,
        "scor_securitate": scor,
        "zile_certificat": zile_cert,
        "legaturi_interne": len(interne),
        "legaturi_externe": len(externe),
        "cai_interzise": cai_interzise,
    }

    print(f"=== Raport site: {url} ===")
    print(f"Cod de stare:      {raport['cod_de_stare']}")
    print(f"URL final:         {raport['url_final']}")
    print(f"Titlu:             {raport['titlu']}")
    print(f"Adresă IP:         {raport['adresa_ip']}")
    print(f"Redirecționări:    {redirects_str}")
    print(f"Scor securitate:   {raport['scor_securitate']}")
    print(f"Certificat:        {raport['zile_certificat']} de zile rămase")
    print(f"Legături:          {raport['legaturi_interne']} interne, {raport['legaturi_externe']} externe")
    print(f"Căi interzise:     {', '.join(cai_interzise) if cai_interzise else 'Niciuna'}")

    with open("report.json", "w", encoding="utf-8") as f:
        json.dump(raport, f, indent=2, ensure_ascii=False)
    print("Salvat în report.json")
    return raport

# Exercițiul 46. Blocul main.
if __name__ == "__main__":
    print("Autotest:", get_status("https://cybercor.org"))

# Observație Ex 46: Autotestul rulează doar când executăm direct `python webtools.py` deoarece atunci variabila `__name__` are valoarea `"__main__"`. Când `webtools` este importat din `main.py`, `__name__` ia valoarea `"webtools"`, deci blocul `if` este ignorat.
# Am organizat toate funcțiile reutilizabile și constanta `DEFAULT_HEADERS` în modulul propriu `webtools.py`, am adăugat blocul de autotest `if __name__ == "__main__"` și am implementat funcția finală `site_report(url)` care afișează raportul și îl salvează în `report.json`.