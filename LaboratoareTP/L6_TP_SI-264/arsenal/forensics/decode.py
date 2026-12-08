import argparse
import base64
import binascii
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote

RADACINA = Path(__file__).resolve().parents[2]
FISA = Path(__file__).resolve().parent / "fisa.json"
ALGORITMI = {32: "md5", 40: "sha1", 64: "sha256"}


def demo_octeti(s="Salut"):
    b = s.encode()
    print("text:", s)
    print("bytes:", b, "| b[0] =", b[0])
    h = b.hex()
    print("hex:", h)
    inapoi = bytes.fromhex(h)
    print("refacut din hex:", inapoi, "->", inapoi.decode())


def ghici_strat(s):
    if re.search(r"%[0-9a-fA-F]{2}", s):
        return "url"
    if s and len(s) % 2 == 0 and re.fullmatch(r"[0-9a-fA-F]+", s):
        return "hex"
    if s and len(s) % 4 == 0 and re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", s):
        return "base64"
    return "necunoscut"


def desfa(s):
    strat = ghici_strat(s)
    if strat == "base64":
        return strat, base64.b64decode(s, validate=True)
    if strat == "hex":
        return strat, bytes.fromhex(s)
    if strat == "url":
        return strat, unquote(s).encode()
    return strat, s.encode()


def citibil(b):
    return len(b) > 0 and all(32 <= c < 127 for c in b)


def decodeaza_straturi(val, max_pasi=8):
    straturi = []
    for pas in range(1, max_pasi + 1):
        if ghici_strat(val) == "necunoscut":
            break
        try:
            strat, b = desfa(val)
        except (binascii.Error, ValueError):
            break
        if not citibil(b):
            break
        straturi.append(strat)
        val = b.decode()
        print(f"pas {pas}: {strat:<7} -> {val}")
    return straturi, val


def sparge_xor(date):
    candidati = []
    for k in range(256):
        clar = bytes(b ^ k for b in date)
        if citibil(clar):
            candidati.append((k, clar))
    return candidati


def scor_text(b):
    return sum(c in b" etaoinsrlu" or 65 <= c <= 90 or 97 <= c <= 122 for c in b) / len(b)


def sparge_hash(hashuri, cuvinte):
    gasite = {}
    for tinta in hashuri:
        alg = ALGORITMI.get(len(tinta))
        if alg is None:
            continue
        for cuv in cuvinte:
            if hashlib.new(alg, cuv.encode()).hexdigest() == tinta:
                gasite[tinta] = (alg, cuv)
                break
    return gasite


def citeste_linii(cale):
    with open(cale, encoding="latin1") as f:
        return [linie.strip() for linie in f if linie.strip()]


def salveaza_fisa(intrare, straturi, rezultat):
    fisa = {
        "intrare": intrare,
        "strat": " -> ".join(straturi) if straturi else "necunoscut",
        "numar_straturi": len(straturi),
        "rezultat": rezultat,
    }
    FISA.write_text(json.dumps(fisa, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("fisa salvata:", FISA.relative_to(RADACINA).as_posix())


def main():
    p = argparse.ArgumentParser(description="Decoder universal: straturi, XOR pe un octet, hash prin dictionar")
    p.add_argument("intrare", nargs="*", help="sir de decodat sau cale (cu --fisier)")
    p.add_argument("--fisier", action="store_true", help="trateaza intrarea ca o cale de fisier")
    p.add_argument("--mod", default="auto",
                   choices=["auto", "octeti", "ghici", "desfa", "straturi", "xor", "hash"])
    p.add_argument("--wordlist", default="probe/wordlist.txt")
    a = p.parse_args()

    if a.mod == "octeti":
        demo_octeti(*a.intrare[:1])
        return

    for intrare in a.intrare:
        date = Path(intrare).read_bytes() if a.fisier else intrare.encode()
        if a.fisier:
            print(f"fisier: {intrare} ({len(date)} octeti)")

        if a.mod == "ghici":
            print(f"{intrare!r:>16} -> {ghici_strat(intrare)}")

        elif a.mod == "desfa":
            strat, b = desfa(intrare)
            print(f"{intrare!r:>18} -> {strat:<7} -> {b!r}")

        elif a.mod == "xor":
            candidati = sparge_xor(date)
            print(f"chei incercate: 256, candidati citibili: {len(candidati)}")
            print(f"primul candidat: cheia {candidati[0][0]}")
            k, clar = max(candidati, key=lambda c: scor_text(c[1]))
            print(f"cheie: {k} (0x{k:02x})")
            print("text clar:", clar.decode())

        elif a.mod == "hash":
            hashuri = citeste_linii(intrare)
            cuvinte = citeste_linii(RADACINA / a.wordlist)
            print(f"hash-uri: {len(hashuri)}, cuvinte in wordlist: {len(cuvinte)}")
            gasite = sparge_hash(hashuri, cuvinte)
            for h in hashuri:
                alg, cuv = gasite.get(h, (ALGORITMI.get(len(h), "?"), None))
                print(f"{h}  len={len(h)} {alg:<6} -> {cuv or 'negasit'}")
            print(f"sparte: {len(gasite)}/{len(hashuri)}")

        else:
            text = date.decode("utf-8").strip()
            straturi, rezultat = decodeaza_straturi(text)
            print("straturi:", " -> ".join(straturi) or "niciunul")
            print("rezultat:", rezultat)
            if a.mod == "auto":
                salveaza_fisa(intrare, straturi, rezultat)


if __name__ == "__main__":
    main()
