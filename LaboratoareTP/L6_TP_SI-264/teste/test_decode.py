from pathlib import Path

from arsenal.forensics.decode import citibil, decodeaza_straturi, desfa, ghici_strat, sparge_hash, sparge_xor

PROBE = Path(__file__).resolve().parents[1] / "probe"


def test_base64():
    strat, b = desfa("U2FsdXQ=")
    assert strat == "base64"
    assert b == b"Salut"


def test_hex():
    assert desfa("48656c6c6f") == ("hex", b"Hello")


def test_url():
    assert desfa("%2Fetc%2Fpasswd") == ("url", b"/etc/passwd")


def test_ordinea_straturilor():
    assert ghici_strat("%41") == "url"
    assert ghici_strat("4142") == "hex"
    assert ghici_strat("QUJD") == "base64"
    assert ghici_strat("FLAG{x}") == "necunoscut"


def test_straturi_mesaj():
    straturi, rezultat = decodeaza_straturi((PROBE / "mesaj.txt").read_text().strip())
    assert straturi == ["base64", "base64", "hex"]
    assert rezultat == "FLAG{straturi_de_encoding}"


def test_xor_un_octet():
    date = bytes(b ^ 0x80 for b in b"FLAG{test}")
    assert sparge_xor(date)[0] == (0x80, b"FLAG{test}")
    assert citibil(b"abc") and not citibil(b"\x00a")


def test_hash_dictionar():
    tinta = "5f4dcc3b5aa765d61d8327deb882cf99"
    assert sparge_hash([tinta], ["dragon", "password"]) == {tinta: ("md5", "password")}
