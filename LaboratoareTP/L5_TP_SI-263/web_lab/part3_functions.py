# Laborator: funcții, metode și importuri pe web
# Student: Botnarenco Vlad

import requests
import time

BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10  # secunde

# Exercițiul 21. Prima funcție.
def fetch(url):
    return requests.get(url, timeout=TIMEOUT)

r_21 = fetch(BASE_URL)
print("Status Ex 21:", r_21.status_code)
print("-" * 30)

# Exercițiul 22. Returnarea unei singure valori.
def get_status(url):
    response = requests.get(url, timeout=TIMEOUT)
    return response.status_code

time.sleep(1) # Pauză obligatorie între cereri
print("Status /:", get_status(BASE_URL + "/"))
time.sleep(1)
print("Status /robots.txt:", get_status(BASE_URL + "/robots.txt"))
time.sleep(1)
print("Status /sitemap.xml:", get_status(BASE_URL + "/sitemap.xml"))
print("-" * 30)

# Exercițiul 23. Parametri impliciți.
def fetch(url, timeout=10):
    return requests.get(url, timeout=timeout)

time.sleep(1)
r_23_default = fetch(BASE_URL)
time.sleep(1)
r_23_custom = fetch(BASE_URL, timeout=3)
print("Status cu timeout implicit:", r_23_default.status_code)
print("Status cu timeout custom:", r_23_custom.status_code)
print("-" * 30)

# Exercițiul 24. O singură sarcină pe funcție.
def get_title(html):
    start = html.find("<title>") + len("<title>")
    sfarsit = html.find("</title>")
    return html[start:sfarsit].strip()

time.sleep(1)
html_24 = fetch(BASE_URL).text
print("Titlu Ex 24:", get_title(html_24))
print("-" * 30)

# Exercițiul 25. Docstring-uri.
def get_title(html):
    """Returneaza textul dintre tagurile <title> si </title> dintr-un sir HTML."""
    start = html.find("<title>") + len("<title>")
    sfarsit = html.find("</title>")
    return html[start:sfarsit].strip()

help(get_title)
print("-" * 30)

# Exercițiul 26. Adnotări de tip.
def get_status(url: str) -> int:
    response = requests.get(url, timeout=TIMEOUT)
    return response.status_code
# Dacă scriem get_status(123), Python NU oprește programul, dă eroare abia la funcția requests.get pentru că URL-ul nu e corect formatat.
time.sleep(1)
print("Status type hints:", get_status(BASE_URL))
print("-" * 30)
# Observație: Adnotările de tip (type hints) nu opresc execuția programului în Python dacă se trimite un alt tip de dată; ele au doar un rol informativ pentru programator[cite: 11].

# Exercițiul 27. Fără opriri neașteptate.
def page_exists(url):
    try:
        requests.get(url, timeout=TIMEOUT)
        return True
    except requests.RequestException:
        return False

time.sleep(1)
print("Există cybercor.org?:", page_exists(BASE_URL))
print("Există domeniu fals?:", page_exists("https://this-domain-does-not-exist.invalid"))
print("-" * 30)

# Exercițiul 28. Returnarea unui dicționar.
def check_paths(base, paths):
    rezultate = {}
    for path in paths:
        time.sleep(1)
        rezultate[path] = get_status(base + path)
    return rezultate

dictionar_status = check_paths(BASE_URL, ["/", "/robots.txt", "/sitemap.xml"])
print("Dicționar rute:", dictionar_status)
print("-" * 30)

# Exercițiul 29. Argumente cu nume.
def get_header(url, name, default="lipsește"):
    response = requests.get(url, timeout=TIMEOUT)
    return response.headers.get(name, default)

time.sleep(1)
print("Server header:", get_header(BASE_URL, name="Server"))
print("-" * 30)

# Exercițiul 30. Antete de securitate.
def security_headers(url):
    response = requests.get(url, timeout=TIMEOUT)
    headers_cautate = [
        "Strict-Transport-Security",
        "Content-Security-Policy",
        "X-Frame-Options",
        "X-Content-Type-Options",
        "Referrer-Policy"
    ]
    rezultat = {}
    for h in headers_cautate:
        rezultat[h] = h in response.headers
    return rezultat

time.sleep(1)
rezultate_securitate = security_headers(BASE_URL)
print("Antete securitate:", rezultate_securitate)
print("-" * 30)

# Exercițiul 31. Funcții care apelează funcții.
def score_headers(results):
    scor = sum(results.values())
    total = len(results)
    return f"{scor}/{total}"

time.sleep(1)
scor_final = score_headers(security_headers(BASE_URL))
print("Scor securitate:", scor_final)
print("-" * 30)

# Exercițiul 32. Două funcții, o sarcină.
def fetch_robots(base):
    try:
        response = requests.get(base + "/robots.txt", timeout=TIMEOUT)
        response.raise_for_status()
        return response.text
    except requests.RequestException:
        return None

def disallowed_paths(robots_text):
    if not robots_text:
        return []
    cai = []
    for linie in robots_text.splitlines():
        if linie.startswith("Disallow:"):
            cai.append(linie.split(":")[1].strip())
    return cai

time.sleep(1)
text_r = fetch_robots(BASE_URL)
lista_interzise = disallowed_paths(text_r)
print("Căi interzise:", lista_interzise)
print("-" * 30)

# Exercițiul 33. Oricâte argumente.
def response_times(*urls):
    timpi = {}
    for u in urls:
        start = time.perf_counter()
        requests.get(u, timeout=TIMEOUT)
        timpi[u] = time.perf_counter() - start
        time.sleep(1)
    return timpi

timpi_r = response_times(BASE_URL, ECHO_URL)
print("Timpi răspuns:", timpi_r)
print("-" * 30)

# Exercițiul 34. Argumente cu nume colectate.
def log(message, **details):
    print(f"{message} | ", end="")
    detalii_formatate = [f"{k}={v}" for k, v in details.items()]
    print(" | ".join(detalii_formatate))

log("verificat", url=BASE_URL, status=200)
print("-" * 30)
# Observație: Diferența dintre a afișa o valoare cu `print()` în interiorul 
# unei funcții și a o returna cu `return` este că `print()` o arată doar pe ecran 
# (nu poate fi folosită mai departe de program), în timp ce `return` transmite 
# rezultatul înapoi în sistem pentru a fi stocat într-o variabilă[cite: 11].
