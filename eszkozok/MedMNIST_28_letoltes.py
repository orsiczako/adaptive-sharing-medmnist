"""Az eredeti 28 képpontos MedMNIST2D-fájlok az n200 és a 14-es futáshoz.
Windows alatt nyiss terminált a fájl mappájában, és írd be a py MedMNIST_28_letoltes.py parancsot.
A MedMNIST_28 mappában keletkező 12 .npz fájlt csatold egy privát Kaggle-adatkészletként.
A program csak letölt és ellenőriz, semmit nem tölt fel. A már letöltött fájlokat újra ellenőrzi.
"""
from pathlib import Path
import hashlib, shutil, sys

ADAT = {
    'pathmnist': ['a8b06965200029087d5bd730944a56c1', 9, False, 3, 89996, 10004, 7180],
    'chestmnist': ['02c8a6516a18b556561a56cbdd36c4a8', 14, True, 1, 78468, 11219, 22433],
    'dermamnist': ['0744692d530f8e62ec473284d019b0c7', 7, False, 3, 7007, 1003, 2005],
    'octmnist': ['c68d92d5b585d8d81f7112f81e2d0842', 4, False, 1, 97477, 10832, 1000],
    'pneumoniamnist': ['28209eda62fecd6e6a2d98b1501bb15f', 2, False, 1, 4708, 524, 624],
    'retinamnist': ['bd4c0672f1bba3e3a89f0e4e876791e4', 5, False, 3, 1080, 120, 400],
    'breastmnist': ['750601b1f35ba3300ea97c75c52ff8f6', 2, False, 1, 546, 78, 156],
    'bloodmnist': ['7053d0359d879ad8a5505303e11de1dc', 8, False, 3, 11959, 1712, 3421],
    'tissuemnist': ['ebe78ee8b05294063de985d821c1c34b', 8, False, 1, 165466, 23640, 47280],
    'organamnist': ['68e3f8846a6bd62f0c9bf841c0d9eacc', 11, False, 1, 34561, 6491, 17778],
    'organcmnist': ['b9ceb9546e10131b32923c5bbeaea2b1', 11, False, 1, 12975, 2392, 8216],
    'organsmnist': ['9ab87b696fb54e2a387ebe992d6ed5f1', 11, False, 1, 13932, 2452, 8827],
}

def md5(fajl):
    h = hashlib.md5()
    with fajl.open("rb") as f:
        for darab in iter(lambda: f.read(1024**2), b""):
            h.update(darab)
    return h.hexdigest()

def adatfajlok(bemenet,tar):
    import urllib.request, urllib.error
    tar.mkdir(exist_ok=True,parents=True)
    eredmeny = {}
    for i,(nev,info) in enumerate(ADAT.items(),1):
        fajl = nev+".npz"
        helyek = [f for f in bemenet.rglob(fajl) if f.is_file()] if bemenet.exists() else []
        if len(helyek)>1:
            raise ValueError(f"Több példány található – {fajl}. Hagyj meg egyet.")
        cel = helyek[0] if helyek else tar/fajl
        print(f"{i}/{len(ADAT)} · {fajl}",flush=True)
        if not cel.exists():
            url = f"https://zenodo.org/api/records/10519652/files/{fajl}/content"
            keres = urllib.request.Request(url,headers={"User-Agent":"MedMNIST-14/1.0 (+https://github.com/orsiczako/adaptive-sharing-medmnist)"})
            resz = cel.with_suffix(".resz")
            try:
                with urllib.request.urlopen(keres,timeout=180) as r, resz.open("wb") as k:
                    if r.status!=200:
                        raise ValueError(f"Váratlan válaszkód – {r.status}")
                    shutil.copyfileobj(r,k,1024**2)
                if md5(resz)!=info[0]:
                    raise ValueError("A letöltött fájl eltér a MedMNIST 3.0.2 által megadott kiadástól.")
                resz.replace(cel)
            except Exception as hiba:
                raise RuntimeError(f"Sikertelen letöltés – {fajl}. {hiba} "
                    "Az eredeti 28 képpontos .npz fájlokat a https://zenodo.org/records/10519652 oldalról is letöltheted. "
                    "Csatold őket egy privát adatkészletben.") from hiba
            finally:
                resz.unlink(missing_ok=True)
        elif md5(cel)!=info[0]:
            raise ValueError(f"Hibás ellenőrzőösszeg – {cel}. Az eredeti 28 képpontos változat szükséges.")
        eredmeny[nev] = str(cel.resolve())
    return eredmeny

if __name__=="__main__":
    cel = Path(__file__).resolve().parent/"MedMNIST_28"
    try:
        adatfajlok(cel,cel)
    except (OSError,ValueError,RuntimeError) as hiba:
        print(hiba,file=sys.stderr)
        print("A kész fájlok megmaradtak. Kézi letöltéskor ugyanebbe a mappába tedd a hiányzó adatfájlokat.",file=sys.stderr)
        print("A szükséges fájlok – "+", ".join(t+".npz" for t in ADAT),file=sys.stderr)
        sys.exit(1)
    print("Mind a 12 adatfájl érvényes. A mappa helye",cel)
