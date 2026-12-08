import argparse

from PIL import Image

MESAJ = b"FLAG{ascuns_in_pixeli}\x00"


def ascunde(gazda, mesaj, iesire):
    img = Image.open(gazda).convert("RGB")
    original = img.tobytes()
    biti = "".join(f"{x:08b}" for x in mesaj)
    if len(biti) > len(original):
        raise ValueError("mesajul nu incape in imagine")
    canale = bytearray(original)
    for i, bit in enumerate(biti):
        canale[i] = (canale[i] & ~1) | int(bit)
    Image.frombytes("RGB", img.size, bytes(canale)).save(iesire, "PNG")
    modificati = {i // 3 for i in range(len(biti)) if canale[i] != original[i]}
    return img.size, len(biti), len(modificati)


def dezvaluie(cale):
    canale = Image.open(cale).convert("RGB").tobytes()
    biti = []
    for i in range(0, len(canale), 3):
        r, g, b = canale[i:i + 3]
        biti += [r & 1, g & 1, b & 1]
    mesaj = bytearray()
    for i in range(0, len(biti) - 7, 8):
        octet = int("".join(map(str, biti[i:i + 8])), 2)
        if octet == 0:
            break
        mesaj.append(octet)
    return bytes(mesaj)


def main():
    p = argparse.ArgumentParser(description="Steganografie LSB pe canalele R, G, B")
    p.add_argument("actiune", choices=["ascunde", "dezvaluie"])
    p.add_argument("--gazda", default="probe/foto.jpg")
    p.add_argument("--imagine", default="stego.png")
    a = p.parse_args()

    if a.actiune == "ascunde":
        (w, h), n_biti, modificati = ascunde(a.gazda, MESAJ, a.imagine)
        print(f"gazda: {a.gazda} ({w}x{h}, capacitate {w * h * 3} biti)")
        print(f"mesaj: {MESAJ} -> {n_biti} biti")
        print(f"pixeli modificati: {modificati} din {w * h}")
        print(f"salvat fara pierderi: {a.imagine}")
    else:
        mesaj = dezvaluie(a.imagine)
        print(f"citit din: {a.imagine}")
        print(f"octeti recuperati pana la 0x00: {len(mesaj)}")
        print("mesaj dezvaluit:", mesaj.decode())


if __name__ == "__main__":
    main()
