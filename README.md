# Adaptív paramétermegosztás orvosi képek osztályozásában

Mely feladatokat érdemes közös hálózaton tanítani, ha tizenkét különálló hálózat helyett csak négyet szeretnénk tárolni? A [MedMNIST v2](https://doi.org/10.1038/s41597-022-01721-8) tizenkét kétdimenziós feladatán a kiválasztott kiosztás **134,07 millióról 44,72 millióra** csökkentette a tárolt paraméterek számát. A 20 ismétléses kontrollkísérletben a feladatonként átlagolt pontosság 66,82%-ról 67,39%-ra nőtt.

**Az eredmény erősen függ a három CT-nézet súlyától.** Ha mindhárom külön feladat, az előny +0,57 százalékpont. Ha együtt egy egységnek számítanak, az előny +0,03 százalékpont. Az ismert közös képforrás és a validációs pontosság alapján gradiensmérés nélkül is ugyanezt a kiosztást kapjuk.

**Öt új MedIMeta-feladaton a konszenzusszabály előnyét nem sikerült igazolni.** A kiválasztott háromtörzsű kiosztás 75,003%-os átlagos tesztpontosságot ért el. A 25 azonos paraméterszámú kiosztás átlaga 75,029% volt. A [külső vizsgálatban](#külső-vizsgálat-és-érzékenységvizsgálatok) a gradiensmérés egyetlen feladatpárt sem kapcsolt össze, így a validáció önmagában is ugyanazt a kiosztást adta.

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

**Pontosítás a 03-as füzethez.** A képi kapus modell 12 532 908, az egyenletesen súlyozó kontroll 12 526 748 paramétert tartalmaz. Méretük közel azonos, a különbség 6160 paraméter. A 10-es vizsgálat A, B és C karjában a paraméterszám pontosan egyezik.

A kisebb modellkészlet elsősorban **tárhelyet takarít meg**. A 4 és a 12 törzsű változatban egy kép ugyanúgy egy törzsön fut át. A [07-es mérés](notebooks/07_hatekonysag.ipynb) mindkettőnél 11,17 millió aktív paramétert és képenként 0,913 milliárd lebegőpontos műveletet mutatott. A fejlesztési alapmodellek összesített modellideje 57,12 perc volt. A 10-es kísérlet 160 tanítása és értékelése együtt 5,16 modellórát igényelt Tesla T4-en, adat-előkészítés nélkül. Párhuzamos futáskor az eltelt idő ettől eltér.

**64 képpont és ImageNet-előtanítás.** A 06-os sorozatban az eredeti `budget4` pontosságkülönbsége a különálló modellekhez mérve +0,57 pont volt (−0,18 … +1,32, korrigált p = 0,2427). Az utólag rekonstruált konszenzus a PathMNIST-et és az OCTMNIST-et választaná külön. Ehhez a választáshoz a 06-os sorozatból nem rendelhető megerősítő teszteredmény. A felbontás és az előtanítás hatása ebben az összevetésben összefonódik.

[Teljes táblázat](results/tables/summary.md) · [64 képpontos összevetések](results/tables/pretrained_64px_comparison.md) · [Pontosság és paraméterszám](results/figures/pareto.png) · [Megosztási szerkezetek](docs/abrak/megosztasi_szerkezetek.svg)

## Külső vizsgálat és érzékenységvizsgálatok

A [12-es terv](vizsgalat_12.yaml) a **kiosztás szabályát** vizsgálja új feladatokon. Az öt [MedIMeta](https://doi.org/10.1038/s41597-025-04866-4)-feladat a fehérvérsejtek morfológiáját, két különböző szemfenéki célváltozót, emlőelváltozásokat és bőrelváltozásokat fed le. Az [adatkiadásból](https://doi.org/10.5281/zenodo.7884735) forrásonként egy feladat szerepel, a kiadott tanító-, validációs és tesztfelosztás szerint. A korábbi modellek súlyait nem visszük át.

A külső beállítás és a rögzített források együttes SHA-256 lenyomata `a865e6a6772f267021b87996b53d0026c5609397c8a49d062cbb916e70543ff0`.

### A MedIMeta-vizsgálat eredménye

Mind a 610 tanítás elkészült. Tíz fejlesztési magon két alapmodellt és öt, együtt minden feladatpárt lefedő elrendezést tanítottunk. A húsz új tesztmagon a két alapmodell mellett mind a 25 lehetséges, három nem üres csoportra bontott kiosztás szerepelt. Az előtanított ResNet-18 modellek 64 × 64 képpontos képeken tanultak. Egy magon belül minden kar ugyanazt a 200 tanítóképet kapta feladatonként. Az azonos kiosztást választó szabályok egy mérésen osztoznak.

**Elsődleges próba.** Minden magon az öt tesztpontosság azonos súlyú átlagát számoltuk ki. A konszenzus és a mind a 25 kiosztást tartalmazó egyenletes átlag különbsége **−0,025 százalékpont** volt (kétoldali 95%-os t-intervallum −0,411 … +0,361). A konszenzus 9 magon ért el magasabb pontosságot a 20-ból, átlagos helyezése 13,35 volt a 25-ből. Az egyoldali páros t-próba p-értéke 0,5538, a rögzített döntési szint 0,025. A fölény feltétele nem teljesült. A bizonytalanság a rögzített öt feladatra és tesztképekre vonatkozik.

| Kiosztás vagy viszonyítás | Törzsek | Pontosság | Kiegyensúlyozott pontosság | AUC |
|---|---:|---:|---:|---:|
| Konszenzus és csak validáció (`p06`) | 3 | 75,003% | 49,829% | 0,7254 |
| A 25 kiosztás átlaga, a `p06`-ot is beleértve | 3 | 75,029% | 49,929% | 0,7288 |
| Tanult lineáris becslő (`p08`) | 3 | 75,531% | 50,563% | 0,7365 |
| Kézi csoport és validáció (`p11`) | 3 | 74,594% | 49,205% | 0,7151 |
| Gradienskoszinusz, virtuális lépés és elsőrendű affinitás (`p15`) | 3 | 74,577% | 49,289% | 0,7172 |
| Különálló modellek | 5 | 75,101% | 49,966% | 0,7244 |
| Teljes megosztás | 1 | 74,665% | 49,633% | 0,7290 |

**Mit választott a konszenzus?** A tíz pár legnagyobb normált gradienskoszinusza 1,208 volt, a küszöb 3. A két külön törzset a validáció alapján a `skinl_derm` és a `fundus` kapta. Az `aml`, a `glaucoma` és a `mammo_mass` közös törzsön maradt. A második és a harmadik helyet mindössze 0,00082 százalékpont választotta el a validációs különbségek rangsorában. Egy-egy fejlesztési mag kihagyásakor tízből négyszer maradt meg a teljes mintán választott kiosztás.

**A másodlagos összevetések leírók.** A rögzített sorrend szerint az elsődleges eredmény miatt a négy másodlagos próbából nem hozunk megerősítő döntést. A [lineáris becslő](https://arxiv.org/abs/2303.14582) a fejlesztési adatokból a `p08` kiosztást választotta, amely a tesztátlag szerint az első helyen végzett. A becslőhöz öt további elrendezés fejlesztési méréseit is felhasználtuk. **Utólagos ellenőrzésben** ez a választás mind a tíz kihagyáskor megmaradt. Az átfedő részhalmazokból általános fölény nem állapítható meg. A virtuális lépéses TAG-változat, a gradienskoszinusz és az [elsőrendű affinitás](https://arxiv.org/abs/2602.18591) ugyanazt a kiosztást választotta.

**Modellméret.** Öt külön törzsről háromra áttérve 55 895 898-ról 33 542 874-re csökkent a tárolt paraméterek száma. A 39,99%-os megtakarítás mind a 25 kiosztásra érvényes. A konszenzus eltérése az öt külön modellhez mérve −0,098 százalékpont (95%-os intervallum −0,609 … +0,413). A tervben nem szerepelt egyenértékűségi határ.

### Érzékenységvizsgálatok a MedMNIST-en

A MedMNIST hat külön indítható sorozata a már látott tesztkészleteken vizsgálja az érzékenységet. Ezek mindegyikében szerepel a 09-es eredeti kiosztás és az adott beállítás fejlesztési mintáján újraszámolt konszenzus. A tanítóméretek összevetéséhez egymásba ágyazott mintákat használunk. Rögzített számú tanítási kör mellett a nagyobb minta több frissítést is jelent.

## Közösen tanult csoportosítás és szakértőválasztás

A [14-es vizsgálat](notebooks/14_kozos_csoportositas.ipynb) azt méri, hogy a képi jellemzők alapján súlyozott szakértők mellett javít-e a pontosságon a feladatok közös tanulással kialakított besorolása. A korábbi MedMNIST2D-tesztkészleteket használja, ezért feltáró vizsgálat. **A terv és a futtatható program elkészült. A mérések még hátravannak.**

A közös ResNet-18 harmadik és negyedik szakasza után négy csoport közül választunk. Mindegyik csoporthoz három feladat és szintenként két szakértő tartozik. Az első 40 tanítási körben a feladatok pontszámait és a képi kapuk súlyait együttesen tanuljuk. A besorolást ezután rögzítjük, majd 60 körig csak a feladat által használt ág fut. Előrejelzéskor is ismerni kell a feladat azonosítóját. A kiválasztott ágon belül a két szakértő súlya képenként változhat.

| Paraméterkorlát | Belső csatornák | Tanításkor, tanult kiosztással és képi kapuval | Rögzítés után, képi kapuval | Rögzítés után, egyenletes súlyozással |
|---:|---:|---:|---:|---:|
| 11 750 000 | 42 | 11 738 332 | 11 738 284 | 11 732 124 |
| 12 500 000 | 103 | 12 487 900 | 12 487 852 | 12 481 692 |

A fő összevetés a nagyobb keretben tanult besorolást hasonlítja össze ugyanezen besorolás véletlen kezdőállapotának rögzítésével. Mindkét modell képi kaput használ. Magonként egyezik a végső paraméterszám, az induló hálózat, a tanítóminta és a kötegsorrend. A kézi kontroll is azonos végső paraméterszámú. A tanult és a véletlen kiosztás egyenletes szakértősúlyozással is lefut, így mérhető a két döntés kölcsönhatása. A két alapmodell egyetlen közös törzset, illetve tizenkét külön törzset használ.

**Kapcsolódó munkák.** A [tanult elágazás](https://proceedings.mlr.press/v119/guo20e.html), a [paraméterkerethez igazított adapterek](https://openaccess.thecvf.com/content_ICCV_2019/html/Berriel_Budget-Aware_Adapters_for_Multi-Domain_Learning_ICCV_2019_paper.html) és a [kiegyensúlyozott hozzárendelés](https://proceedings.mlr.press/v139/lewis21a.html) korábbi módszerek. A [Mod-Squad](https://arxiv.org/abs/2212.08066) már egy modellen belül tanul feladat–szakértő kapcsolatokat. Itt a feladatok azonos méretű csoportjait és a képi súlyozást két rögzített keretben vizsgáljuk. A hivatkozott módszerekkel szembeni fölényt ez a terv nem teszteli.

## Futtatás

### A meglévő eredmények ellenőrzése

A repó gyökeréből, Python 3.11 vagy újabb környezetben telepítsd a [függőségeket](requirements.txt), majd nyisd meg a [11-es füzetet](notebooks/11_publikacios_ellenorzes.ipynb). A teljes ellenőrzés CPU-n fut. A nyers mérőszámokat olvassa, képeket nem tölt le, a korábbi eredményeket érintetlenül hagyja.

```bash
python -m pip install -r requirements.txt
jupyter notebook notebooks/11_publikacios_ellenorzes.ipynb
```

A [13-as füzet](notebooks/13_medimeta_eredmenyek.ipynb) CPU-n ellenőrzi a MedIMeta-vizsgálat [610 mérését és metaadatait](results/vizsgalat_12/medimeta), majd újraszámolja a fő összevetést, a feladatonkénti eltéréseket és a kiválasztás stabilitását. A közös mezőket és a minták lenyomatát csak egyszer tároljuk. Visszaillesztésük után mind a 610 eredeti rekord SHA-256 lenyomata ellenőrizhető. A fájlok a modellek összesített mérőszámait tartalmazzák, a képek és a betanított súlyok nélkül.

A [10-es külön indító](notebooks/kontroll_10_inditas.ipynb) kibontott repót vár Kaggle-bemenetként. Az `elemzés` mód a kész fájlokból számol, az `újratanítás` üres eredménykészlettel indul, a `folytatás` kizárólag a megjelölt mentést használja. Az eredeti öt fájl lenyomatát a [teljes futáslista](kontroll_10_terv.json) rögzíti. A [10-es terv](kontroll_10.yaml) SHA-256 azonosítója a forrásokat és a futáslistát is magában foglaló rekordra vonatkozik.

```text
fac36bf8d5c09ac2de80e391b0a931af56db4ba4023ee4e58fb501dfd78dc031
```

### A 12-es vizsgálat futtatása Kaggle-ön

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

### A 14-es vizsgálat indítása Kaggle-ön

1. Importáld a [14-es füzetet](notebooks/14_kozos_csoportositas.ipynb). A teljes mérőprogramot tartalmazza. A 12-es vizsgálat eredményei nélkül is elindítható.
2. Csatold a 12 eredeti, 28 képpontos MedMNIST-fájlt, vagy engedélyezd a letöltésüket. Az `n200` bemenete újra felhasználható. Ha a Zenodo a Kaggle kérését elutasítja, a saját gépeden futtasd a [MedMNIST_28_letoltes.py](eszkozok/MedMNIST_28_letoltes.py) programot. Windows alatt a parancs `py MedMNIST_28_letoltes.py`. A `MedMNIST_28` mappából a 12 ellenőrzött `.npz` fájlt töltsd fel egy privát adatkészletbe.
3. Egy vagy két T4 gyorsítóval, `tanítás` módban futtasd az összes cellát. Tíz magon, két kerettel és keretenként öt változattal, valamint magonként két alapmodellel összesen 120 tanítás készül. Az `ellenőrzés` mód képek és GPU nélkül ellenőrzi a programot.
4. Őrizd meg a `vizsgalat_14.zip` mentést, a Kaggle-verziót és a naplót. A `folytatás` az azonos tervű mentésből indul. A teljes archívum `elemzés` módban képek nélkül is újraszámolható. A mérési terv és a program együttes SHA-256 lenyomata `5c143ef0d9db08636048fa82109eeefeebb0c794bf500123590b03d98c5d0ff5`.

## Füzetek és források

| Füzet | Szerep |
|---|---|
| [00](notebooks/00_kozos_fuggvenyek.ipynb) | Adatbetöltés, modellek, tanítás, kiértékelés és összesítés a [közös beállításokkal](config.yaml) |
| [01](notebooks/01_kulonallo_modellek_es_hard_sharing.ipynb) · [02](notebooks/02_adapterek_es_reszleges_megosztas.ipynb) · [03](notebooks/03_mixture_of_experts.ipynb) | Alapmodellek, adapterek, részleges megosztás és szakértői hálózatok |
| [04](notebooks/04_taskcsoportositas.ipynb) · [05](notebooks/05_tobbfeladatos_optimalizalok.ipynb) | Feladatcsoportosítás, köztük a [páronkénti transzfer](https://arxiv.org/abs/1905.07553), valamint többfeladatos optimalizálás |
| [06](notebooks/06_64px_imagenet_elotanitas.ipynb) · [07](notebooks/07_hatekonysag.ipynb) · [08](notebooks/08_transzfer_hasonlosag_es_routing.ipynb) | Előtanítás, erőforrásigény, transzfer és feladathasonlóság |
| [09](notebooks/09_megerosito_futas.ipynb) · [10](notebooks/10_kontrollkiserlet.ipynb) | Az eredeti vizsgálatok, a fent részletezett értelmezési korlátokkal |
| [11](notebooks/11_publikacios_ellenorzes.ipynb) · [12](notebooks/12_kulso_vizsgalat.ipynb) | Számszaki ellenőrzés és a külső vizsgálat módszertana |
| [13](notebooks/13_medimeta_eredmenyek.ipynb) | A MedIMeta-mérések ellenőrzése és a fő eredmények újraszámolása |
| [14](notebooks/14_kozos_csoportositas.ipynb) | Feladatcsoportok és szakértősúlyok együttes tanulása két paraméterkeretben, önálló indítóval |
| [Eredeti indító](notebooks/futtatas_kaggle.ipynb) · [10-es eredeti indító](notebooks/futtatas_kaggle_10.ipynb) | A korábbi futásokhoz tartozó változatlan kód |
