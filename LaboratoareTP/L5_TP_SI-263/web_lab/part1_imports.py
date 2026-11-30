# Laborator: funcții, metode și importuri pe web
# Student: Botnarenco Vlad
 
BASE_URL = "https://cybercor.org"
ECHO_URL = "https://httpbin.org"
TIMEOUT = 10  # secunde

# Exercițiul 1. Primul import.
import requests
import urllib.request

print(requests.__version__)

# Explicație: 
# requests a avut nevoie de pip install deoarece este un modul extern.
# urllib nu a avut nevoie pentru că face parte din biblioteca standard Python[cite: 1].

# Exercițiul 2. Două stiluri de import.
from requests import get

raspuns_1 = requests.get(BASE_URL)
print("Cod de stare 1:", raspuns_1.status_code)

raspuns_2 = get(BASE_URL)
print("Cod de stare 2:", raspuns_2.status_code)

# Avantaj 'import requests': este clar din ce bibliotecă face parte comanda.
# Avantaj 'from requests import get': codul este mai scurt și mai rapid de scris.

# Exercițiul 3. Alias-uri.
import requests as rq

raspuns_3 = rq.get(BASE_URL)
print("Cod de stare 3 (alias):", raspuns_3.status_code)

# Avantaj alias: Face codul mai ușor de citit și de scris când numele original al bibliotecii este foarte lung.
# Dezavantaj alias: Face codul mai greu de înțeles pentru alții dacă prescurtarea aleasă este ciudată sau neclară[cite: 1].

# Exercițiul 4. Doar biblioteca standard.
# Creăm o cerere cu "deghizare" de browser ca să nu primim eroarea 403
cerere_4 = urllib.request.Request(BASE_URL, headers={'User-Agent': 'Mozilla/5.0'})

# Trimitem cererea
raspuns_4 = urllib.request.urlopen(cerere_4)
print("Cod de stare 4 (urllib):", raspuns_4.status)

# Citim corpul paginii și îl transformăm din bytes în text normal
corp_pagina = raspuns_4.read().decode("utf-8")
print("Primele 200 de caractere:\n", corp_pagina[:200])

# Exercițiul 5. Priviți în interiorul unui modul.
print(dir(requests))

# Cele trei nume alese din rezultat:
# 1. 'get' este o funcție.
# 2. 'Session' este o clasă.
# 3. 'exceptions' este un modul.

# Exercițiul 6. Citiți documentația.
# Afișăm manualul de instrucțiuni pentru funcția get
help(requests.get)

# Din documentația de mai sus am aflat că parametrul se numește 'timeout'.
# Îl folosim acum într-o cerere reală (folosind constanta TIMEOUT=10 definită la început):
raspuns_6 = requests.get(BASE_URL, timeout=TIMEOUT)
print("Cod de stare 6 (cu timeout):", raspuns_6.status_code)

# Exercițiul 7. Cronometrarea unei cereri.
import time

# Pornim cronometrul
timp_start = time.perf_counter()

# Trimitem cererea
raspuns_7 = requests.get(BASE_URL, timeout=TIMEOUT)

# Oprim cronometrul
timp_stop = time.perf_counter()

durata_manuala = timp_stop - timp_start

print(f"Durata măsurată manual: {durata_manuala:.4f} secunde")
print(f"Durata măsurată de requests (elapsed): {raspuns_7.elapsed.total_seconds():.4f} secunde")

# Comparație: Timpul măsurat de noi manual este puțin mai mare decât response.elapsed.
# Explicație: perf_counter măsoară inclusiv timpul în care Python procesează codul funcției, 
# pe când response.elapsed măsoară strict timpul de rețea de la trimitere până la primirea răspunsului.

# Exercițiul 8. Când un import eșuează.
try:
    import bs4
except ImportError:
    print("Instalați modulul cu: pip install beautifulsoup4")

# Verificarea de la finalul Părții 1 (diferența dintre modul, pachet și bibliotecă):
# 1. Modul: Un singur fișier Python (ex. un fisier .py cu funcții).
# 2. Pachet: Un folder (director) care conține mai multe module la un loc.
# 3. Bibliotecă: O colecție extinsă de pachete (de obicei publicată și instalabilă, cum e 'requests')[cite: 1].