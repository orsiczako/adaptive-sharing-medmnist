"""Az öt eredeti MedIMeta-archívum letöltése saját gépen, a 12-es vizsgálathoz.

Windows alatt a fájl könyvtárában futtasd a py MedIMeta_letoltes.py parancsot.
A MedIMeta_12 mappában készülő öt .bin fájlt csatold egy privát Kaggle-adatkészletben.
A .bin végződés a ZIP-ek automatikus kibontását előzi meg. A tartalom változatlan.
A program csak letölt és ellenőriz, semmit nem tölt fel.
"""
import hashlib
import shutil
import sys
import http.client
import tempfile
import urllib.request
import zipfile
from pathlib import Path

FORRAS = "https://zenodo.org/records/7884735"
AZONOSITO = "MedMNIST-Kiosztas/1.1 (+https://github.com/orsiczako/adaptive-sharing-medmnist)"
FAJLOK = {
    "aml": "8fcaa86086c12bf324c3acc26d3e1ec8",
    "fundus": "e3ef6be180ec9583889d7ad8823e6eee",
    "glaucoma": "a322c4762de97b510f07b94297038219",
    "mammo_mass": "b69263af33bc46e9363b4370f7f1b88d",
    "skinl_derm": "5e7cdc68c444cc93d2f315131ca18df7",
}

def ellenoriz(fajl, elvart):
    md5 = hashlib.md5()
    with fajl.open("rb") as adat:
        for blokk in iter(lambda: adat.read(2**20), b""):
            md5.update(blokk)
    if md5.hexdigest() != elvart or not zipfile.is_zipfile(fajl):
        raise ValueError(f"A fájl sérült vagy másik kiadásból származik – {fajl}")

def letolt(nev, cel):
    url = f"https://zenodo.org/api/records/7884735/files/{nev}.zip/content"
    keres = urllib.request.Request(url, headers={"User-Agent": AZONOSITO})
    with urllib.request.urlopen(keres, timeout=180) as valasz:
        if valasz.status != 200:
            raise OSError(f"Váratlan válaszkód – {valasz.status}")
        elso = valasz.read(4)
        if elso != b"PK\x03\x04":
            raise ValueError("A kiszolgáló nem ZIP-fájlt küldött.")
        with cel.open("wb") as kimenet:
            kimenet.write(elso)
            for i, blokk in enumerate(iter(lambda: valasz.read(2**20), b""), 1):
                kimenet.write(blokk)
                if i % 100 == 0:
                    print(f"  {nev} – {i} MiB letöltve", flush=True)

def elokeszit(mappa):
    cel = mappa / "MedIMeta_12"
    cel.mkdir(exist_ok=True)
    for i, (nev, md5) in enumerate(FAJLOK.items(), 1):
        fajl = cel / f"{nev}.bin"
        eredeti = mappa / f"{nev}.zip"
        print(f"[{i}/{len(FAJLOK)}] {nev}", flush=True)
        if fajl.exists():
            ellenoriz(fajl, md5)
            print("  Már megvan, az ellenőrzőösszeg egyezik.")
            continue
        with tempfile.NamedTemporaryFile(dir=mappa, prefix=f".medimeta_{nev}_", delete=False) as resz:
            munka = Path(resz.name)
        try:
            if eredeti.is_file():
                print("  A letöltött eredeti ZIP másolása.")
                shutil.copyfile(eredeti, munka)
            else:
                print("  Letöltés a Zenodóról.", flush=True)
                letolt(nev, munka)
            ellenoriz(munka, md5)
            munka.replace(fajl)
        except (OSError, ValueError, EOFError, http.client.HTTPException) as hiba:
            raise RuntimeError(
                f"A(z) {nev}.zip előkészítése sikertelen. {hiba}\n"
                f"Az elkészült fájlok megmaradtak. A forrásoldal – {FORRAS}\n"
                "A hiányzó eredeti ZIP-eket böngészővel is letöltheted. Tedd őket a program "
                "mellé az eredeti nevükön, kibontás nélkül, majd indítsd újra a programot."
            ) from hiba
        finally:
            munka.unlink(missing_ok=True)
        print(f"  Rendben – {fajl.name}")
    print(f"Mind az öt fájl érvényes. A privát Kaggle-adatkészletbe innen töltsd fel őket – {cel}")

if __name__ == "__main__":
    try:
        elokeszit(Path(__file__).resolve().parent)
    except (OSError, RuntimeError, ValueError) as hiba:
        print(hiba, file=sys.stderr)
        sys.exit(1)
