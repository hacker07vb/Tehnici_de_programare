# Laboratorul 6. Informatii invizibile: forensics si steganografie

Student: Botnarenco Vlad, gr. SI-263

## Pregatire

- Tintele au fost generate cu `python probe/pregateste.py` in folderul `probe/`:
  `mesaj.txt`, `xor.bin`, `hashuri.txt`, `wordlist.txt`, `foto.jpg`, `ascuns.png`,
  `challenge.bin`, `challenge_hint.txt`.

## Lucrarea A. Decoderul universal (`arsenal/forensics/decode.py`)

| Intrebare | Raspuns |
|---|---|
| Ce ascundea mesajul cu straturi (`probe/mesaj.txt`) | 3 straturi: `base64 -> base64 -> hex`, text clar `FLAG{straturi_de_encoding}` |
| Exemplul din fisa `NTM1OTU3NTk=` | `base64 -> hex`, rezultat `SYWY` |
| Cheia XOR gasita (`probe/xor.bin`) | `128` (`0x80`); 17 chei dau octeti imprimabili, prima dintre ele si cea mai "textuala" este 128 |
| Textul clar XOR | `Un singur octet tine tot secretul... gaseste-l! FLAG{xor_un_octet}` |
| Parolele sparte (`probe/hashuri.txt`, MD5, 32 caractere) | `password`, `dragon`, `qwerty`, `letmein`, `monkey` (5/5) |
| Fisa JSON | `arsenal/forensics/fisa.json`: `{"strat": "base64 -> base64 -> hex", "rezultat": "FLAG{straturi_de_encoding}"}` |
| Teste | `python -m pytest -v`: 7 teste trec (`test_base64`, `test_hex`, `test_url`, ordinea straturilor, straturi multiple, XOR, hash) |

Comenzi:

```
python arsenal/forensics/decode.py probe/mesaj.txt --fisier
python arsenal/forensics/decode.py probe/xor.bin --fisier --mod xor
python arsenal/forensics/decode.py probe/hashuri.txt --mod hash
python -m pytest -v
```

## Lucrarea B. Forensics pe fisiere si steganografie (`forensics.py`, `stego.py`)

| Intrebare | Raspuns |
|---|---|
| Tipul real `probe/foto.jpg` | `ff d8 ff e0 ...` -> JPEG |
| Tipul real `probe/ascuns.png` | `89 50 4e 47 0d 0a 1a 0a` -> PNG (cu ZIP lipit la coada) |
| Indiciul din strings | `secret.txt` si `FLAG{ascuns_prin_carving}` vizibile ca text in `ascuns.png` |
| Metadate EXIF | `Make = Apple`, `Model = iPhone 13`, `DateTime = 2026:09:14 10:30:00` |
| GPS | `47° 1' 0" N, 28° 51' 27" E` = `47.0167 N, 28.8575 E` (Chisinau) |
| Arhiva ascunsa | semnatura `PK\x03\x04` la octetul 779, salvata ca `gasit.zip`, contine `secret.txt` cu `FLAG{ascuns_prin_carving}` |
| Mesaj LSB | ascuns in `stego.png` (PNG, fara pierderi, 184 biti, 50 de pixeli modificati); dezvaluit: `FLAG{ascuns_in_pixeli}` |
| Bonus `challenge.bin` | base64 -> 27 octeti -> XOR cu cheia `0x80` -> `FLAG{lant_complet_despicat}`, MD5 `8c4eb02d9dcef7d0ff91d8e4c7fea91b` identic cu hint-ul |

Comenzi:

```
python forensics.py magic
python forensics.py strings
python forensics.py exif
python forensics.py carving
python forensics.py challenge
python stego.py ascunde
python stego.py dezvaluie
```

## Observatii

- Textul si octetii sunt lucruri diferite: `b"Salut"[0]` este `83`, nu litera `S`.
- Ordinea de recunoastere conteaza: URL (`%xx`), apoi hex (alfabet strict), apoi base64 (alfabetul cel mai larg).
- Un hash nu se decripteaza: se hashuieste fiecare cuvant din dictionar si se compara.
- Fisierele binare se deschid in modul `"rb"`.
- EXIF poate dezvalui locatia exacta; trebuie sters inainte de publicarea unei poze.
- Imaginea stego se salveaza in PNG; JPEG ar recomprima pixelii si ar distruge bitii ascunsi.
