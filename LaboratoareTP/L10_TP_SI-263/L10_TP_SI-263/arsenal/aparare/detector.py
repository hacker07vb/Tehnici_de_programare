"""Detectorul de brute force: prag reglabil, validare la intrare si raport JSON."""
import argparse
import json

from arsenal.aparare.parse_auth import citeste_esecuri, pe_ip


def suspecti(counts, prag=10):
    """Intoarce lista (ip, n) cu n >= prag, sortata descrescator dupa n."""
    if prag < 1:
        raise ValueError(f"prag invalid: {prag} (cel putin 1)")
    rezultat = [(ip, n) for ip, n in counts.items() if n >= prag]
    return sorted(rezultat, key=lambda t: t[1], reverse=True)


def main():
    p = argparse.ArgumentParser(description="Detecteaza atacurile brute force din auth.log")
    p.add_argument("log", help="calea catre fisierul auth.log")
    p.add_argument("--prag", type=int, default=10, help="numarul minim de esecuri (implicit 10)")
    p.add_argument("--json", action="store_true", help="scoate raportul in format JSON")
    a = p.parse_args()

    esecuri = citeste_esecuri(a.log)
    counts = pe_ip(esecuri)
    try:
        sus = suspecti(counts, a.prag)
    except ValueError as err:
        p.error(str(err))

    if a.json:
        raport = {
            "esecuri": len(esecuri),
            "pe_ip": dict(counts.most_common()),
            "suspecti": [{"ip": ip, "incercari": n} for ip, n in sus],
        }
        print(json.dumps(raport, indent=2))
    else:
        print("Esecuri de autentificare:", len(esecuri))
        for ip, n in counts.most_common():
            print(f"  {ip}: {n}")
        print(f"Suspecti (prag {a.prag}):")
        for ip, n in sus:
            print(f"  {ip}  ({n} incercari)  BRUTE FORCE")


if __name__ == "__main__":
    main()
