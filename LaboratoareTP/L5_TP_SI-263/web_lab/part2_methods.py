# Laborator: funcții, metode și importuri pe web
# Student: Botnarenco Vlad
import requests
import time

BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10  # secunde

# Exercițiul 9. Elementele de bază ale răspunsului.

response = requests.get(BASE_URL, timeout=TIMEOUT)

print("Cod de stare:", response.status_code)  # atribut[cite: 1]
print("Este OK?:", response.ok)               # atribut[cite: 1]
print("URL final:", response.url)             # atribut[cite: 1]
print("Codare text:", response.encoding)      # atribut[cite: 1]
print("-" * 30)

time.sleep(1) 


# Exercițiul 10. Tratarea erorilor cu o metodă.

response.raise_for_status() 

try:
    r_eroare = requests.get(BASE_URL + "/this-page-does-not-exist", timeout=TIMEOUT)
    r_eroare.raise_for_status()
except requests.HTTPError:
    print("Mesaj prietenos: Pagina căutată nu există (Eroare 404)!")
print("-" * 30)


# Exercițiul 11. Toate antetele.

for nume, valoare in response.headers.items():
    print(f"{nume}: {valoare}")
print("-" * 30)

# Exercițiul 12. Metode de dicționar.

print("Server:", response.headers.get("Server", "lipsește"))
print("Content-Type:", response.headers.get("Content-Type", "lipsește"))
print("content-type (mic):", response.headers.get("content-type", "lipsește"))
print("-" * 30)

# Observație ex 12: Antetele în biblioteca requests nu țin cont de litere mari sau mici[cite: 1].


# Exercițiul 13. Înlănțuirea metodelor de șir.

nr_aparitii = response.text.lower().count("cyber")
print(f"Cuvântul 'cyber' apare de: {nr_aparitii} ori.")
print("-" * 30)

# Observație ex 13: Putem înlănțui .lower() și .count() deoarece .lower() returnează tot un text (string), iar stringurile au metoda .count()[cite: 1].


# Exercițiul 14. Găsirea titlului.

html = response.text
start = html.find("<title>") + len("<title>")
sfarsit = html.find("</title>")
titlu_pagina = html[start:sfarsit].strip()
print("Titlul paginii este:", titlu_pagina)
print("-" * 30)


# Exercițiul 15. Numărarea liniilor.

linii_html = html.splitlines()
print(f"Total linii: {len(linii_html)}")
cea_mai_lunga = max(linii_html, key=len)
print(f"Lungimea celei mai lungi linii: {len(cea_mai_lunga)} caractere")
print("-" * 30)

# Exercițiul 16. Verificarea HTTPS.

if response.url.startswith("https://"):
    print("Conexiune securizată")
else:
    print("Conexiune nesecurizată")
print("-" * 30)

time.sleep(1) 


# Exercițiul 17. Urmărirea redirecționărilor.

r_http_simplu = requests.get("http://cybercor.org", timeout=TIMEOUT)
for istoric in r_http_simplu.history:
    print(f"Redirecționare: status {istoric.status_code} -> URL: {istoric.url}")
print("URL final:", r_http_simplu.url)
print("-" * 30)

time.sleep(1) 

# Exercițiul 18. HEAD versus GET.

r_head = requests.head(BASE_URL, timeout=TIMEOUT)
time.sleep(1) # Pauză
r_get = requests.get(BASE_URL, timeout=TIMEOUT)

print(f"Lungime conținut HEAD: {len(r_head.content)} bytes")
print(f"Lungime conținut GET: {len(r_get.content)} bytes")
print("-" * 30)

# Observație ex 18: HEAD aduce de pe server DOAR antetele (fără codul paginii în sine), 
# motiv pentru care lungimea conținutului este 0. E folosit pentru a economisi internet[cite: 1].

# Exercițiul 19. Cookie-uri.

if not response.cookies:
    print("Niciun cookie setat")
else:
    for cookie in response.cookies:
        print(f"Nume: {cookie.name}, Secure: {cookie.secure}")
print("-" * 30)

# Exercițiul 20. Sesiuni.

sesiune = requests.Session()
sesiune.headers.update({"User-Agent": "WebLab-Vlad"}) # Înlocuiește cu numele tău

r_echo = sesiune.get(ECHO_URL + "/headers", timeout=TIMEOUT)
print("Răspuns test sesiune (verificăm dacă apare WebLab-Vlad):")
print(r_echo.text)
print("-" * 30)




