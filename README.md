# Adaptív paramétermegosztás orvosi képek osztályozásában

Mely feladatokat érdemes közös hálózaton tanítani, ha tizenkét különálló hálózat helyett csak négyet szeretnénk tárolni? A [MedMNIST v2](https://doi.org/10.1038/s41597-022-01721-8) tizenkét kétdimenziós feladatán a kiválasztott kiosztás **134,07 millióról 44,72 millióra** csökkentette a tárolt paraméterek számát. A 20 ismétléses kontrollkísérletben a feladatonként átlagolt pontosság 66,82%-ról 67,39%-ra nőtt.

**Az eredmény erősen függ a három CT-nézet súlyától.** Ha mindhárom külön feladat, az előny +0,57 százalékpont. Ha együtt egy egységnek számítanak, az előny +0,03 százalékpont. Az ismert közös képforrás és a validációs pontosság alapján gradiensmérés nélkül is ugyanezt a kiosztást kapjuk. Az eljárás önálló többletértékét ezért [új feladatokon vizsgáljuk](#külső-vizsgálat-és-érzékenységvizsgálatok). Ehhez a kísérlethez egyelőre csak a terv és a futtatható kód áll rendelkezésre.

## A kiosztás szabálya

Egy hálózat azonos jellemzőkinyerő törzset és feladatonként külön kimeneti réteget jelent. A fejlesztési szakaszban különálló modelleket és egy teljesen közös törzsű modellt tanítunk. A kiosztáshoz két mennyiséget mérünk.

1. **Gradiensen alapuló csoportképzés.** A közös hálózat első 50 tanítási körében minden ötödik lépés után feladatonként 64 tanítóképen kiszámítjuk a törzs gradienseit. A páronkénti koszinuszokat a fejlesztési ismétlések között átlagoljuk. A mediántól számított, skálázott medián abszolút eltéréssel normált érték 3 felett kapcsolatot jelöl. Az összefüggő csoportok saját törzset kapnak.
2. **Validációs veszteség.** Feladatonként kivonjuk a közös modell validációs pontosságát a különálló modelléből. A csoportokon kívül a legtöbbet vesztő feladatoknak önálló törzset adunk. Egy törzset fenntartunk a többi feladatnak.

A 0–9 közötti véletlen magok alapján kiválasztott négy törzs a következőképpen oszlik meg.

| Törzs | Feladatok | A döntés alapja |
|---|---|---|
| 1 | PathMNIST | A közös modell validációs hátránya 5,21 százalékpont |
| 2 | BloodMNIST | A közös modell validációs hátránya 3,53 százalékpont |
| 3 | OrganAMNIST, OrganCMNIST, OrganSMNIST | A három CT-nézet gradienskoszinusza kiugró |
| 4 | ChestMNIST, DermaMNIST, OCTMNIST, PneumoniaMNIST, RetinaMNIST, BreastMNIST, TissueMNIST | A többi hét feladat közös törzse |

A három nézetet eleve egy csoportnak tekintő kézi szabály a validációval együtt pontosan visszaadja a fenti felosztást. A **csak validációs szabály** ettől eltér. A PathMNIST, a BloodMNIST és a PneumoniaMNIST kapna külön törzset. A korábbi kísérletekben ezt a harmadik változatot nem tanítottuk önálló kontrollként.

## A 10-es kontrollkísérlet eredményei

A 20–39 közötti véletlen magok mindegyikénél azonos tanítóképeket és kötegsorrendet használtunk minden karban. Feladatonként 200 képet választottunk ki. Az összes összevetés a hivatalos tesztmintára vonatkozik. A pontosság (ACC) a helyes döntések aránya, a többcímkés ChestMNIST esetén címkénként átlagolva.

| Kar | Kiosztás | Törzsek | Tanítások | Átlagos ACC |
|---|---|---:|---:|---:|
| A | A kiválasztott kiosztás | 4 | 20 | 67,39% |
| B | Az Organ-hármas rögzített, a két önálló feladatot sorsoljuk | 4 | 60 | 67,03% |
| C | A PathMNIST és a BloodMNIST önálló, a háromtagú csoportot sorsoljuk | 4 | 60 | 66,85% |
| D | Minden feladat külön hálózatot kap | 12 | 20 | 66,82% |

A B és C kar három sorsolását először magonként átlagoltuk. A minta így **20 páros különbség**. A táblázat százalékpontban közli a becslést és az egyedi, kétoldali 95%-os t-intervallumot. Az egyoldali páros t-próbák szintje 0,025. A H1 teljesülése után a H2 és H3 esetén Holm-korrekciót alkalmaztunk.

| Próba | Összevetés | Eltérés | 95%-os intervallum | Döntési p |
|---|---|---:|---:|---:|
| H1 | A − B, kilenc feladat az Organ nélkül | +0,457 | +0,192 … +0,722 | 0,00094 |
| H2 | A − C, mind a tizenkét feladat | +0,543 | +0,277 … +0,809 | 0,00041 |
| H3 | A − D, mind a tizenkét feladat | +0,566 | +0,187 … +0,944 | 0,00277 |

Mindhárom feltétel teljesült. A **H1** a két önálló feladat kiválasztását méri a véletlen választáshoz képest. A PathMNIST és a BloodMNIST átlagosan 3,347 pontot nyert, a másik hét feladat átlagosan 0,369 pontot veszített. Ugyanezen a kilenc feladaton az AUC-különbség −0,050 pont volt (−0,351 … +0,252). A H1 eredményéből így sem minden feladatra kiterjedő javulás, sem a különálló hálózatokkal szembeni fölény nem következik.

### Mennyit változtat a CT-nézetek súlya?

Az OrganAMNIST, OrganCMNIST és OrganSMNIST ugyanazon hasi CT-forrás három síkbeli nézetét képviseli. A terv külön kérte az Organ-hármas, a többi kilenc feladat és az összevont Organ-csoport vizsgálatát. Az alábbi bontás leíró jellegű, a H3 eredeti végpontja a tizenkét feladat átlaga.

| A − D, tesztpontosság | 09-es vizsgálat, 10 mag | 10-es vizsgálat, 20 mag |
|---|---:|---:|
| Mind a tizenkét feladat | +0,783 [+0,116 … +1,449] | +0,566 [+0,187 … +0,944] |
| Csak a három Organ-feladat | +3,435 [+1,711 … +5,159] | +3,236 [+2,624 … +3,848] |
| A másik kilenc feladat | −0,102 [−0,800 … +0,597] | −0,324 [−0,798 … +0,149] |
| Az Organ-hármas együtt egy egység | +0,252 [−0,394 … +0,898] | +0,032 [−0,396 … +0,459] |

A 10-es kísérletben az Organ-hármas +0,809 ponttal, a másik kilenc feladat −0,243 ponttal járult hozzá a teljes átlaghoz. Az utolsó sorban a három nézet együttes súlya 25%-ról 10%-ra csökken. Ezzel az A és C kar különbsége is közel nullára változik (−0,002 pont, −0,293 … +0,289). A nullát tartalmazó intervallum önmagában nem igazol egyenértékűséget.

![Az A, B és C kar feladatonkénti eltérése a D kartól a 10-es kísérletben](results/kontroll_10/figures/tasks.png)

A legnagyobb átlagos visszaesés a BreastMNIST-en mérhető, −1,282 pont (−2,876 … +0,311). A [11-es füzet](notebooks/11_publikacios_ellenorzes.ipynb) az összes feladatra közli az egyedi intervallumokat és a tizenkét utólagos, kétoldali próba Holm-korrekcióját. Az előjelcserés érzékenységvizsgálatban és egy-egy mag kihagyásakor is teljesült a H1–H3 döntési feltétele.

[Nyert és veszített pontok feladatonként](results/kontroll_10/tables/tasks.csv) · [Döntési tábla](results/kontroll_10/tables/claims.csv) · [Páros különbségek](results/kontroll_10/tables/seed_differences.csv) · [Nyers adatok](results/kontroll_10/runs)

## A 09-es vizsgálat és a bizonyíték határai

A 10–19 közötti magoknál az inicializálás és a tanítóképek sorsolása változott. A C1 önálló, a C2–C4 együttesen Holm-korrigált egyoldali próbák, 0,025-ös szinten. A C3 és a C4 előírt megengedett hátrányt vizsgál. Egyik sem fölénypróba.

| Próba | A konszenzus viszonyítási alapja | Eltérés százalékpontban | 95%-os intervallum | Döntési p |
|---|---|---:|---:|---:|
| C1 | Különálló modellek, ACC | +0,783 | +0,116 … +1,449 | 0,01309 |
| C2 | Teljes megosztás, ACC | +1,306 | +0,718 … +1,893 | 0,00071 |
| C3 | Különálló modellek, AUC, 0,5 pontos határ | +0,106 | −0,251 … +0,463 | 0,00198 |
| C4 | Elsőrendű affinitás, ACC, 1 pontos határ | +0,530 | +0,005 … +1,055 | 0,00015 |

**A korábbi `tag4` elnevezés értelmezése.** A [00-s füzet](notebooks/00_kozos_fuggvenyek.ipynb) a gradiensek skalárszorzatából, a tanulási rátából és a célfeladat veszteségéből becsüli a relatív változást. Ez a [TAG](https://arxiv.org/abs/2109.04617) elsőrendű közelítése. A C4 kizárólag erre a változatra érvényes. A 12-es vizsgálat külön méri a tényleges virtuális lépés utáni veszteséget.

**Időrend.** A [09-es füzet](notebooks/09_megerosito_futas.ipynb) futási metaadata 2026. december 12-i, a [C1–C4 konfiguráció](https://github.com/orsiczako/adaptive-sharing-medmnist/commit/7c0968f) december 17-én került a Gitbe. Az előzetes rögzítés a nyilvános történetből nem igazolható. A 10-es [terv](https://github.com/orsiczako/adaptive-sharing-medmnist/commit/8213ded) a Gitben megelőzi a [közölt méréseket](https://github.com/orsiczako/adaptive-sharing-medmnist/commit/1ddc735). A 160 eredmény azonos tervlenyomatot tartalmaz. A tényleges tanításkezdet igazolásához a Kaggle bemeneti verziójának és futási naplójának időbélyege is szükséges.

**Az ismétlések köre.** A tesztképek változatlanok, a különböző magok tanítómintái átfedhetnek. A 0–9 közötti magok rekonstruált tanítómintáinak uniója 20 386 kép. A BreastMNIST-en a későbbi 200 tanítókép közül átlagosan 199 már szerepelt ebben az unióban. A közölt intervallumok a tanítás változékonyságára vonatkoznak. Új betegek, intézmények vagy feladatok közötti bizonytalanságot nem mérnek.

## Fejlesztés és számítási költség

A 01–08-as füzetek a különálló és közös modellek mellett feladatspecifikus fejeket, adaptereket, részleges megosztást, szakértői hálózatokat, különböző feladatcsoportosításokat és többfeladatos optimalizálókat vizsgálnak. A 28 képpontos fejlesztési sorozatban a kezdeti `budget4` az adott mag gradiensmérését használta. Tízből háromszor további feladatokat is összekapcsolt. A 09-es változat ezért a fejlesztési magok átlagát veszi.

| Modell a 28 képpontos fejlesztésben | ACC | AUC | Tárolt paraméter (millió) | 128 kép ideje (ms) |
|---|---:|---:|---:|---:|
| Különálló hálózatok | 0,671 | 0,819 | 134,073 | 27,292 |
| Teljes megosztás | 0,661 | 0,819 | 11,216 | 27,333 |
| Adapterek | 0,659 | 0,820 | 15,148 | 29,386 |
| Két felső szakasz feladatonként | 0,667 | 0,818 | 126,644 | 27,752 |
| Négy törzs páronkénti transzferrel | 0,671 | 0,821 | 44,723 | 28,597 |
| Négy törzs elsőrendű affinitással | 0,669 | 0,819 | 44,723 | 28,683 |
| Eredeti négytörzsű kiosztás | 0,675 | 0,819 | 44,723 | 28,546 |

A kisebb modellkészlet elsősorban **tárhelyet takarít meg**. A 4 és a 12 törzsű változatban egy kép ugyanúgy egy törzsön fut át. A [07-es mérés](notebooks/07_hatekonysag.ipynb) mindkettőnél 11,17 millió aktív paramétert és képenként 0,913 milliárd lebegőpontos műveletet mutatott. A fejlesztési alapmodellek összesített modellideje 57,12 perc volt. A 10-es kísérlet 160 tanítása és értékelése együtt 5,16 modellórát igényelt Tesla T4-en, adat-előkészítés nélkül. Párhuzamos futáskor az eltelt idő ettől eltér.

**64 képpont és ImageNet-előtanítás.** A 06-os sorozatban az eredeti `budget4` pontosságkülönbsége a különálló modellekhez mérve +0,57 pont volt (−0,18 … +1,32, korrigált p = 0,2427). Az utólag rekonstruált konszenzus a PathMNIST-et és az OCTMNIST-et választaná külön. Ehhez a választáshoz a 06-os sorozatból nem rendelhető megerősítő teszteredmény. A felbontás és az előtanítás hatása ebben az összevetésben összefonódik.

[Teljes táblázat](results/tables/summary.md) · [64 képpontos összevetések](results/tables/pretrained_64px_comparison.md) · [Pontosság és paraméterszám](results/figures/pareto.png) · [Megosztási szerkezetek](docs/abrak/megosztasi_szerkezetek.svg)

## Külső vizsgálat és érzékenységvizsgálatok

A [12-es terv](vizsgalat_12.yaml) a **kiosztás szabályát** vizsgálja új feladatokon. Az öt [MedIMeta](https://doi.org/10.1038/s41597-025-04866-4)-feladat a fehérvérsejtek morfológiáját, két különböző szemfenéki célváltozót, emlőelváltozásokat és bőrelváltozásokat fed le. Az [adatkiadásból](https://doi.org/10.5281/zenodo.7884735) forrásonként egy feladat szerepel, a kiadott tanító-, validációs és tesztfelosztás szerint. A korábbi modellek súlyait nem visszük át.

A külső beállítás és a rögzített források együttes SHA-256 lenyomata `a865e6a6772f267021b87996b53d0026c5609397c8a49d062cbb916e70543ff0`.

A külső vizsgálatban tíz fejlesztési magon két alapmodell és öt, az összes feladatpárt lefedő elrendezés tanul. Ez 70 tanítás. A kiválasztás után húsz új magon az öt feladat mind a 25 lehetséges, három nem üres csoportra bontott kiosztását és a két alapmodellt tanítjuk. Ez 540 további tanítás. Azonos kiosztás esetén a szabályok közös mérést kapnak.

* **Elsődleges kérdés.** Pontosabb-e a konszenzus a 25 kiosztás egyenletes átlagánál? A kiválasztott kiosztás az átlagban is szerepel. A párosítás egysége a mag, így 20 különbségből számolunk.
* **Másodlagos kérdések.** Az elsődleges próba teljesülése után következik a kizárólag validációs, a kézi csoportot használó, a virtuális lépéses és a [tanult lineáris becslőn](https://arxiv.org/abs/2303.14582) alapuló kontroll. A négy egyoldali próbára Holm-korrekció vonatkozik. Azonos kiosztás esetén a külön hozzájárulás nem azonosítható.
* **Leíró eredmények.** A feladatonkénti pontosság, a kiegyensúlyozott pontosság, az AUC, a legnagyobb visszaesés, a rangsor és a számítási igény is megmarad. A gradienskoszinusz és az [elsőrendű affinitás](https://arxiv.org/abs/2602.18591) külön kontroll. Az utóbbi az ETAP lineáris összetevőjét használja, a tanult nemlineáris korrekciót nem.

A MedMNIST hat külön indítható sorozata a már látott tesztkészleteken vizsgálja az érzékenységet. Ezek mindegyikében szerepel a 09-es eredeti kiosztás és az adott beállítás fejlesztési mintáján újraszámolt konszenzus. A tanítóméretek összevetéséhez egymásba ágyazott mintákat használunk. Rögzített számú tanítási kör mellett a nagyobb minta több frissítést is jelent.

## Futtatás

### A meglévő eredmények ellenőrzése

A repó gyökeréből, Python 3.11 vagy újabb környezetben telepítsd a [függőségeket](requirements.txt), majd nyisd meg a [11-es füzetet](notebooks/11_publikacios_ellenorzes.ipynb). A teljes ellenőrzés CPU-n fut. A nyers mérőszámokat olvassa, képeket nem tölt le, a korábbi eredményeket érintetlenül hagyja.

```bash
python -m pip install -r requirements.txt
jupyter notebook notebooks/11_publikacios_ellenorzes.ipynb
```

A [10-es külön indító](notebooks/kontroll_10_inditas.ipynb) kibontott repót vár Kaggle-bemenetként. Az `elemzés` mód a kész fájlokból számol, az `újratanítás` üres eredménykészlettel indul, a `folytatás` kizárólag a megjelölt mentést használja. Az eredeti öt fájl lenyomatát a [teljes futáslista](kontroll_10_terv.json) rögzíti. A [10-es terv](kontroll_10.yaml) SHA-256 azonosítója a forrásokat és a futáslistát is magában foglaló rekordra vonatkozik.

```text
fac36bf8d5c09ac2de80e391b0a931af56db4ba4023ee4e58fb501dfd78dc031
```

### Új kísérlet Kaggle-ön

1. Importáld a [12-es indítót](notebooks/futtatas_kaggle_12.ipynb). Engedélyezd az internetet, és válassz lehetőleg két T4 gyorsítót. Egy gyorsítóval is használható.
2. Az első cellában válaszd ki a beállítást. Az alapértelmezés a külső vizsgálat. A forrásfájlok a [rögzített változatból](https://github.com/orsiczako/adaptive-sharing-medmnist/tree/76a65a78349c4a549fcb9f67cf99ffd80bba5ac5) töltődnek le. Az indító a csatolt, egyező lenyomatú helyi példányokat is felismeri.
3. Őrizd meg a Kaggle-verziót, a futási naplót és a `vizsgalat_12_<beállítás>.zip` fájlt. Több munkamenet esetén a következőhöz csatold az előző mentést, hagyd változatlanul a beállítást, és válaszd a `folytatás` módot.

**Ha a Zenodo 403-as hibát ad.** Töltsd le a [MedIMeta_letoltes.py](eszkozok/MedIMeta_letoltes.py) programot a saját gépedre. Windows alatt nyiss terminált a fájl mappájában, és futtasd a `py MedIMeta_letoltes.py` parancsot. A program ellenőrzi az öt archívumot, majd a tartalmuk megváltoztatása nélkül `.bin` kiterjesztéssel menti őket. A `MedIMeta_12` mappából töltsd fel az öt fájlt egy privát Kaggle-adatkészletbe, és csatold a füzethez. Ha a helyi letöltést is elutasítja a Zenodo, a [forrásoldalról](https://zenodo.org/records/7884735) kézzel letöltött `aml.zip`, `fundus.zip`, `glaucoma.zip`, `mammo_mass.zip` és `skinl_derm.zip` fájlokat tedd a program mellé, majd futtasd újra.

A `MOD = "adatpróba"` beállítással GPU nélkül ellenőrizheted a csatolt archívumokat. A hiányzóknál a füzet csak a távoli fájl elejét kéri le. Ha korábban még egyetlen tanítás sem fejeződött be, új munkamenetben válaszd a `tanítás` módot. A korábbi üres ZIP-re nincs szükség.
4. A teljes archívum az `elemzés` móddal újraszámolható. A hiányos sorozatból nem készül döntés. Az `ellenőrzés` mód a programokat és a tervet ellenőrzi tanítás nélkül.

| Beállítás | Adatok | Hálózat | Feladatonkénti tanítóméret |
|---|---|---|---:|
| `medimeta` | MedIMeta, 64 × 64 | Előtanított ResNet-18 | 200 |
| `r64` | MedMNIST, 64 × 64 | Előtanított ResNet-18 | 200 |
| `mobile` | MedMNIST, 64 × 64 | Előtanított MobileNetV3-Small | 200 |
| `n50`, `n100`, `n200`, `n500` | MedMNIST, 28 × 28 | ResNet-18 előtanítás nélkül | 50, 100, 200, 500 |

## Füzetek és források

| Füzet | Szerep |
|---|---|
| [00](notebooks/00_kozos_fuggvenyek.ipynb) | Adatbetöltés, modellek, tanítás, kiértékelés és összesítés a [közös beállításokkal](config.yaml) |
| [01](notebooks/01_kulonallo_modellek_es_hard_sharing.ipynb) · [02](notebooks/02_adapterek_es_reszleges_megosztas.ipynb) · [03](notebooks/03_mixture_of_experts.ipynb) | Alapmodellek, adapterek, részleges megosztás és szakértői hálózatok |
| [04](notebooks/04_taskcsoportositas.ipynb) · [05](notebooks/05_tobbfeladatos_optimalizalok.ipynb) | Feladatcsoportosítás, köztük a [páronkénti transzfer](https://arxiv.org/abs/1905.07553), valamint többfeladatos optimalizálás |
| [06](notebooks/06_64px_imagenet_elotanitas.ipynb) · [07](notebooks/07_hatekonysag.ipynb) · [08](notebooks/08_transzfer_hasonlosag_es_routing.ipynb) | Előtanítás, erőforrásigény, transzfer és feladathasonlóság |
| [09](notebooks/09_megerosito_futas.ipynb) · [10](notebooks/10_kontrollkiserlet.ipynb) | Az eredeti vizsgálatok, a fent részletezett értelmezési korlátokkal |
| [11](notebooks/11_publikacios_ellenorzes.ipynb) · [12](notebooks/12_kulso_vizsgalat.ipynb) | Számszaki ellenőrzés és a külső vizsgálat módszertana |
| [Eredeti indító](notebooks/futtatas_kaggle.ipynb) · [10-es eredeti indító](notebooks/futtatas_kaggle_10.ipynb) | A korábbi futásokhoz tartozó változatlan kód |
