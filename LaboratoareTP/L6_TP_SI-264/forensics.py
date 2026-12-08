import argparse
import base64
import hashlib
import io
import re
import zipfile

from PIL import Image
from PIL.ExifTags import GPSTAGS, TAGS

from arsenal.forensics.decode import citibil, sparge_xor

SEMNATURI = [
    (b"%PDF", "pdf"),
    (b"\x89PNG", "png"),
    (b"\xff\xd8", "jpeg"),
    (b"PK\x03\x04", "zip/docx"),
]


def tip_real(cale):
    with open(cale, "rb") as f:
        cap = f.read(8)
    for semnatura, tip in SEMNATURI:
        if cap.startswith(semnatura):
            return tip, cap.hex(" ")
    return "necunoscut", cap.hex(" ")


def siruri(cale, minim=4):
    with open(cale, "rb") as f:
        date = f.read()
    return [m.decode() for m in re.findall(rb"[ -~]{%d,}" % minim, date)]


def in_zecimal(dms, emisfera):
    grade, minute, secunde = (float(x) for x in dms)
    valoare = grade + minute / 60 + secunde / 3600
    return -valoare if emisfera in ("S", "W") else valoare


def citeste_exif(cale):
    img = Image.open(cale)
    exif = img.getexif()
    principale = {TAGS.get(tag, tag): val for tag, val in sorted(exif.items()) if tag != 0x8825}
    gps = exif.get_ifd(0x8825)
    if not gps:
        vechi = getattr(img, "_getexif", lambda: None)() or {}
        gps = vechi.get(0x8825, {})
    gps = {GPSTAGS.get(tag, tag): val for tag, val in gps.items()}
    return principale, gps


def carving(cale, iesire="gasit.zip"):
    with open(cale, "rb") as f:
        date = f.read()
    i = date.find(b"PK\x03\x04")
    if i == -1:
        return None, {}
    with open(iesire, "wb") as f:
        f.write(date[i:])
    with zipfile.ZipFile(io.BytesIO(date[i:])) as z:
        continut = {nume: z.read(nume).decode() for nume in z.namelist()}
    return i, continut


def challenge(cale_bin, cale_hint):
    with open(cale_bin, "rb") as f:
        strat = base64.b64decode(f.read())
    with open(cale_hint, encoding="utf-8") as f:
        md5_asteptat = re.search(r"[0-9a-f]{32}", f.read()).group()
    for k, clar in sparge_xor(strat):
        if hashlib.md5(clar).hexdigest() == md5_asteptat:
            return len(strat), k, clar, md5_asteptat
    return len(strat), None, None, md5_asteptat


def pas_magic():
    for cale in ["probe/foto.jpg", "probe/ascuns.png", "probe/challenge.bin"]:
        tip, cap = tip_real(cale)
        print(f"{cale:<20} primii 8 octeti: {cap:<24} -> {tip}")


def pas_strings():
    gasite = siruri("probe/ascuns.png")
    print(f"secvente imprimabile (>= 4): {len(gasite)}")
    for s in gasite:
        marcaj = "   <-- indiciu" if re.search(r"\.\w{3}$|FLAG", s) else ""
        print(" ", s + marcaj)


def pas_exif():
    principale, gps = citeste_exif("probe/foto.jpg")
    for nume, val in principale.items():
        print(f"{nume} = {val}")
    for nume, val in gps.items():
        print(f"{nume} = {val}")
    lat = in_zecimal(gps["GPSLatitude"], gps["GPSLatitudeRef"])
    lon = in_zecimal(gps["GPSLongitude"], gps["GPSLongitudeRef"])
    print(f"GPS zecimal: {abs(lat):.4f} {gps['GPSLatitudeRef']}, {abs(lon):.4f} {gps['GPSLongitudeRef']}")
    print(f"harta: https://maps.google.com/?q={lat:.4f},{lon:.4f}")


def pas_carving():
    i, continut = carving("probe/ascuns.png")
    if i is None:
        print("nicio semnatura ZIP gasita")
        return
    print("semnatura PK\\x03\\x04 gasita la octetul", i)
    print("arhiva extrasa in gasit.zip")
    for nume, text in continut.items():
        print(f"fisier din arhiva: {nume} -> {text.strip()}")


def pas_challenge():
    n, k, clar, md5 = challenge("probe/challenge.bin", "probe/challenge_hint.txt")
    print(f"strat 1: base64 -> {n} octeti neimprimabili")
    if k is None:
        print("nicio cheie XOR nu da md5-ul din hint")
        return
    calculat = hashlib.md5(clar).hexdigest()
    print(f"strat 2: XOR pe un octet -> cheie {k} (0x{k:02x})")
    print("text clar:", clar.decode())
    print("md5 calculat:", calculat)
    print("md5 din hint:", md5, "->", "OK" if calculat == md5 else "DIFERIT")


PASI = {
    "magic": pas_magic,
    "strings": pas_strings,
    "exif": pas_exif,
    "carving": pas_carving,
    "challenge": pas_challenge,
}


def main():
    p = argparse.ArgumentParser(description="Forensics pe fisiere: magic bytes, strings, EXIF/GPS, carving")
    p.add_argument("pas", choices=[*PASI, "toate"])
    a = p.parse_args()
    for nume, functie in PASI.items():
        if a.pas in (nume, "toate"):
            if a.pas == "toate":
                print(f"--- {nume} ---")
            functie()


if __name__ == "__main__":
    main()
