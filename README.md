# Adaptív paramétermegosztás több orvosi képi feladat közös tanításában

A MedMNIST 12 kétdimenziós képosztályozási feladatának közös tanítása ResNet-18 hálózattal. A projekt a különálló
modellektől a teljes megosztásig terjedő megoldásokat hasonlítja össze, és egy validáción alapuló eljárást ad arra,
hogy rögzített számú hálózat mellett mely taskok osztozzanak egy hálózaton. A gyakorlatban ez azt jelenti, hogy a 12
különálló modell helyett 4 hálózattal, a paraméterek harmadával is valamivel pontosabb eredmény érhető el. Ezt két, új
seedeken végzett, előre rögzített kísérlet erősítette meg; a másodikban a kiosztás mindkét döntése a véletlen
választásnál is jobbnak bizonyult. A kiosztáshoz nem kell további modellt tanítani, mert a különálló és a
gradiensméréssel futtatott hard sharing alapmodellek futásaiból számítható.

<p align="center"><img src="https://raw.githubusercontent.com/MedMNIST/MedMNIST/main/assets/medmnistv2.jpg" width="900"></p>

*A MedMNIST v2 adatkészletei ([Yang et al., 2023](https://doi.org/10.1038/s41597-022-01721-8)). A projekt a felső két
sor 12 kétdimenziós adatkészletét használja.*

## Összefoglaló

Ha több feladatot egyetlen hálózat tanul, a paraméterszám gyakorlatilag független lesz a taskok számától, a közös
reprezentáció azonban egyes taskoknak árt (negatív transzfer). A projekt a megosztás lehetséges szintjeit egységes
keretben hasonlítja össze: a különálló modellektől a hard sharingen, a taskspecifikus fejeken, az adaptereken és a
részleges megosztáson át a mixture-of-experts routingig, valamint a taskok csoportosításáig és a gradiens alapú
multi-task optimalizálókig. A saját eljárás, a konszenzusos hálózatkiosztás, a megosztástól legtöbbet vesztő taskoknak
saját hálózatot ad, a gradienseik alapján egy irányba tanuló taskokat pedig közös hálózatra teszi. Mindkét döntést a
többi seed méréseinek átlagából hozza, így egyik sem egyetlen futás mérési zajára épül.

Új seedeken végzett megerősítő futásban, a futás előtt rögzített állításokkal a 4 hálózatos kiosztás átlagos
teszt-ACC-je 0,78 ponttal (95% CI: 0,12–1,45) haladta meg a 12 különálló modellét, a paraméterek harmadával. A hard
sharingnél 1,31 ponttal volt pontosabb, és teljesült a nem-rosszabbság AUC-ban a különálló modellekkel, ACC-ben
pedig a TAG szerinti felosztással szemben (0,5, illetve 1 pontos margóval). Egy további, előre rögzített
kontrollkísérletben, 20 új seeden a kiosztás 0,57 ponttal (95% CI: 0,19–0,94) volt pontosabb a különálló modelleknél,
és mindkét döntése felülmúlta az azonos szerkezetű véletlen kiosztásokat. Az előny mindkét kísérletben nagyrészt a
három szerv-taskon jelentkezett, a többi kilenc taskon a kiosztás a különálló modellek szintjén maradt.

<p align="center"><img src="docs/abrak/megosztasi_szerkezetek.svg" width="900"></p>

*A megosztás szerkezetei 3 task (A, B, C) esetén: szürkével a közös, színesen a taskspecifikus részek. A projekt saját
eljárása a csoportosítás egy formája.*

## A konszenzusos hálózatkiosztás

Az eljárás a hálózatok számát rögzíti (itt 4), és két mérésből dönti el, mely taskok kapnak saját vagy közös
hálózatot. Mindkét mérés a kiírás által amúgy is előírt alapmodellek futásaiból származik, a gradienseket a hard
sharing tanítása közben mérjük, így a döntéshez nem kell további modellt tanítani.

```mermaid
flowchart LR
    S["Különálló modellek<br>a többi seeden"] --> L["Megosztási veszteség<br>a validációs halmazon"]
    H["Hard sharing<br>a többi seeden<br>gradiensméréssel"] --> L
    H --> C["Átlagos gradiens-koszinusz<br>taskpáronként"]
    C --> G["Csoportok a<br>gradiens-egyezés szerint"]
    G --> K["Kiosztás 4 hálózatra"]
    L --> K
    K --> T["Tanítás a kiosztott<br>hálózatokkal"]
```

Az első mérés a gradiensek egyezése. A hard sharing modell tanításának első felében minden 5. lépésben taskonként 64
képen kiszámítjuk a közös paraméterekre vett gradienseket és ezek páronkénti koszinuszát. A taskpárok átlagos
koszinuszából robusztus z-értéket képzünk (medián és 1,4826·MAD), a 3-nál nagyobb z-értékű párok összekapcsolódnak, és
az összefüggő taskok egy-egy csoportot alkotnak, amely saját hálózatot kap. A második mérés a megosztási veszteség,
vagyis az, hogy egy task a validációs halmazon mennyivel pontosabb a különálló modellben, mint a hard sharing
modellben. A megmaradó hálózatokat a csoportokon kívüli taskok közül a legtöbbet vesztők kapják, a többi task egy közös
hálózaton osztozik.

Mindkét mennyiséget a többi seed méréseinek átlagából számoljuk; az új seedeken a fejlesztési futás 10 seedjének átlaga
dönt. A gradiens-egyezés eredetileg a saját seed mérésére épült. A fejlesztési futásban ez 10-ből 3 seedben a
szerv-taskokon kívül további, a legtöbb seedben elő sem forduló párokat is összekapcsolt, és e 3 seed átlagában a
kiosztás már a validációs halmazon is elmaradt a különálló modellektől. Az átlagolással a gradiens-egyezés a fejlesztési futás
mind a 10 seedjében csak a három szerv-taskot (organamnist, organcmnist, organsmnist) kapcsolja össze. A megerősítő
futás minden seedjében így a pathmnist és a bloodmnist kapott saját hálózatot, a három szerv-task egy közöset, a
többi 7 task pedig egy közös hálózaton osztozott.

<p align="center"><img src="docs/abrak/gradiens_konfliktus.svg" width="640"></p>

*(a) Két task ütköző gradiense: az összegükkel tett közös gradienslépés a 2. task veszteségét növeli. (b) A PCGrad
([Yu et al., 2020](https://arxiv.org/abs/2001.06782)) ilyenkor a gradienseket egymás normálsíkjára vetíti. A
konszenzusos kiosztás az ütközést nem az optimalizálásban kezeli: a kiugróan egy irányba tanuló taskok külön közös
hálózatot kapnak, a megosztástól legtöbbet vesztők pedig sajátot.*

A két ismert csoportosító módszert azonos, 4 hálózatnyi keretben, kimerítő partíciókereséssel vetjük össze. A TAG
([Fifty et al., 2021](https://arxiv.org/abs/2109.04617)) egyetlen közös tanítás alatt méri, hogyan hat egy task
gradienslépése a többi task veszteségére. A páronkénti transzferen alapuló csoportosítás
([Standley et al., 2020](https://arxiv.org/abs/1905.07553)) a taskpárok közös hálózatainak tanítását igényli; itt mind
a 66 taskpárt 5 seeden tanítottuk.

## Eredmények

A számok a `results/tables` és a `results/kontroll_10` mappa fájljaiból származnak, a táblázatokban az ott közölt
kerekítéssel. Az ACC és az AUC a 12 task
átlaga a hivatalos teszthalmazon; a különbségek százalékpontban értendők.

A vizsgálat három lépésben készült: a fejlesztési futás eredményei alapján rögzítettük a kiosztás szabályát és az
ellenőrizendő állításokat, ezeket új seedeken vizsgáltuk, végül egy újabb, előre rögzített kísérletben a kiosztás
döntéseit véletlen kontrollokkal vetettük össze.

```mermaid
flowchart LR
    D["Fejlesztési futás<br>01–08, seed 0–9"] --> E["Az eredeti kiosztás<br>3 seedben instabil"]
    E --> K["Konszenzusos kiosztás"]
    K --> C["Állítások rögzítése<br>config.yaml"]
    C --> M["Megerősítő futás<br>09, seed 10–19"]
    M --> P["Kontrollterv rögzítése<br>kontroll_10.yaml"]
    P --> X["Kontrollkísérlet<br>10, seed 20–39"]
```

### Megerősítő futás (`09_megerosito_futas.ipynb`)

A konszenzusos kiosztást új seedeken (10–19) értékeltük: ezeknél a tanítóképek sorsolása és az inicializálás is új. Az
állításokat és a döntési szabályt a futás előtt rögzítettük a `config.yaml` `confirmation` részében: egyoldali páros
t-próba a seedek között, α = 0,025. Az elsődleges állítás (C1) önállóan, a másodlagosak Holm-korrekcióval együtt
kerültek elbírálásra.

| | összevetés | különbség [95% CI] | p (Holm) | eredmény |
|---|---|---|---:|---|
| C1 | konszenzusos kiosztás – különálló modellek (ACC) | +0.78 [+0.12; +1.45] | 0.0131 | teljesült |
| C2 | konszenzusos kiosztás – hard sharing (ACC) | +1.31 [+0.72; +1.89] | 0.0007 | teljesült |
| C3 | konszenzusos kiosztás – különálló modellek (AUC, 0,5 pontos nem-rosszabbsági margó) | +0.11 [-0.25; +0.46] | 0.002 | teljesült |
| C4 | konszenzusos kiosztás – TAG szerinti felosztás (ACC, 1 pontos nem-rosszabbsági margó) | +0.53 [+0.00; +1.05] | 0.0002 | teljesült |

| | ACC | AUC | paraméterek (M) |
|---|---|---|---:|
| különálló modellek | 0.670 ± 0.009 | 0.816 ± 0.005 | 134.07 |
| hard sharing | 0.665 ± 0.009 | 0.821 ± 0.005 | 11.22 |
| konszenzusos kiosztás | 0.678 ± 0.009 | 0.817 ± 0.004 | 44.72 |
| TAG szerinti felosztás | 0.673 ± 0.011 | 0.819 ± 0.007 | 44.72 |

A kiosztás a paraméterek harmadával is felülmúlja a különálló modellek pontosságát, a hatás azonban mérsékelt: a
konfidencia-intervallum alsó széle 0,12 pont. A hard sharinggel szemben a többlet egyértelmű, ennek ára a négyszeres
paraméterszám. AUC-ban a négy modell átlaga 0,816 és 0,821 között van; formálisan csak a különálló modellekkel
szembeni nem-rosszabbságot vizsgáltuk, és az teljesült.

### Kontrollkísérlet (`10_kontrollkiserlet.ipynb`)

A megerősítő futásban mért előny utólagos, taskonkénti bontás szerint nagyrészt a három szerv-taskhoz köthető (+3,44
pont; 95% CI: 1,71–5,16), a többi kilenc taskon a négy hálózat a különálló modellek szintjén maradt (−0,10 pont; 95%
CI: −0,80–0,60). Ebből nem dönthető el, hogy maga a kiosztás hordoz-e információt, vagy azonos szerkezetű véletlen
kiosztás is hasonló eredményt adna. Ezért egy újabb, előre rögzített kísérletben a kiosztás két döntését, a pathmnist
és a bloodmnist saját hálózatát, valamint a három szerv-task közös hálózatát véletlen kontrollokkal vetettük össze.
Mind a négy kar azonos kóddal és beállításokkal, 20 új seeden (20–39) tanult, egy-egy seeden belül azonos
tanítóképekkel.

| kar | kiosztás | hálózatok |
|---|---|---:|
| A | a 09-es konszenzusos kiosztás | 4 |
| B | a szerv-hármas közös hálózaton, a két saját hálózatot két véletlenszerűen választott task kapja | 4 |
| C | a pathmnist és a bloodmnist saját hálózaton, a hármas véletlenszerű | 4 |
| D | 12 különálló modell | 12 |

A B és a C kar seedenként 3 előre kisorsolt kiosztással tanult, ezek eredményét seedenként átlagoltuk. Az elsődleges
állítás (H1) szerint az A kar a kilenc nem szerv-taskon pontosabb a B karnál, a másodlagos állítások szerint mind a 12
taskon pontosabb a C karnál (H2) és a különálló modelleknél (H3). A másodlagos állításokat csak H1 teljesülése esetén
értékeltük megerősítő jelleggel, egymás között Holm-korrekcióval. Mindhárom összevetés egyoldali páros t-próba a
seedenkénti átlagos teszt-ACC-n, α = 0,025.

| | összevetés | különbség [95% CI] | p | eredmény |
|---|---|---|---:|---|
| H1 | A − B, a 9 nem szerv-task (ACC) | +0.46 [+0.19; +0.72] | 0.0009 | teljesült |
| H2 | A − C, 12 task (ACC) | +0.54 [+0.28; +0.81] | 0.0004 | teljesült |
| H3 | A − D, 12 task (ACC) | +0.57 [+0.19; +0.94] | 0.0028 | teljesült |

*A H2 és a H3 p-értéke Holm-korrigált.*

A kiosztás mindkét döntésének kimutatható hatása van. A pathmnist pontossága saját hálózattal 4,2, a bloodmnist-é 2,5
ponttal magasabb, mint a B kar véletlen kiosztásaiban, ahol e két task jellemzően a közös hálózaton marad, és a
fejlesztési validáció éppen ezt a két taskot jelölte ki. A kilenc task átlagán mért hatás nagyjából fele a fejlesztési
validációból additív feltevéssel becsült +0,88 pontnak, AUC-ban pedig nem mutatható ki különbség (−0,05 pont; 95% CI:
−0,35–0,25). A szerv-hármas közös hálózata a három taskon átlagosan 3,2 ponttal pontosabb a különálló modelleknél,
véletlenszerűen összeállított hármasok mellett ez a nyereség nem jelentkezik. A különálló modellekkel szembeni előny
így továbbra is a szerv-taskokhoz köthető: a többi kilenc taskon a négy hálózat a különálló modellek szintjén marad
(−0,32 pont; 95% CI: −0,80–0,15), és egyetlen taskon sem nagyobb az elmaradás 1,3 pontnál, miközben a tárolt
paraméterek száma a harmadára csökken.

<p align="center"><img src="results/kontroll_10/figures/tasks.png" width="640"></p>

*Az A–C kar taskonkénti ACC-eltérése a különálló modellektől (D kar) a teszthalmazon, 20 seed átlagában.*

A kísérlet a korábbi futásokkal azonos hivatalos tesztmintán értékel, így a következtetés erre a 12 taskra és erre a
tesztmintára érvényes. További korlát, hogy a szerv-hármas ugyanazon hasi CT-felvételek három síkbeli nézete, ezért
szakértői beosztással is egy csoportba kerülne; a szabály kézi beosztással szembeni előnye csak egy másik taskkészleten
volna vizsgálható. A kísérleti tervet, a 120 kisorsolt kiosztást és a döntési szabályt
([`kontroll_10.yaml`](kontroll_10.yaml)), valamint a teljes futáslistát ([`kontroll_10_terv.json`](kontroll_10_terv.json))
a futás előtt rögzítettük. A rögzítés idejét a futás bemeneteként feltöltött Kaggle-adatkészlet verziója igazolja, a
futás minden eredményfájlja pedig tartalmazza a terv SHA-256 lenyomatát:

```text
fac36bf8d5c09ac2de80e391b0a931af56db4ba4023ee4e58fb501dfd78dc031
```

A nyers futások, a táblák és az ábrák a [`results/kontroll_10/`](results/kontroll_10) mappában vannak.

### Fejlesztési futás (`01`–`08`)

A kiírás szerinti összehasonlítás 10 seeden (0–9). A táblázat a legfontosabb modellek átlagát mutatja; a teljes
táblázat a `results/tables/summary.md`, a páros összehasonlítások 95%-os konfidencia-intervallummal és
Holm-korrekcióval a notebookokban és a `results/tables` többi fájljában találhatók.

| modell | | ACC | AUC | paraméterek (M) | latency (ms / batch) |
|---|---|---:|---:|---:|---:|
| `separate` | 12 különálló hálózat | 0.671 | 0.819 | 134.073 | 27.292 |
| `hard` | közös törzs, lineáris fejek | 0.661 | 0.819 | 11.216 | 27.333 |
| `heads` | közös enkóder, kétrétegű fejek | 0.645 | 0.811 | 12.768 | 27.588 |
| `adapters` | taskonkénti adapterek a felső 2 szakaszban | 0.659 | 0.82 | 15.148 | 29.386 |
| `private-top2` | a felső 2 szakasz taskonként külön | 0.667 | 0.818 | 126.644 | 27.752 |
| `moe-task-top1` | 4 szakértő, task-azonosítós kapu, top-1 | 0.663 | 0.819 | 12.527 | 30.523 |
| `moe-input` | 4 szakértő, a bemenet szerinti kapu | 0.662 | 0.82 | 12.533 | 36.445 |
| `joint-famo` | hard sharing FAMO-optimalizálással | 0.663 | 0.825 | 11.216 | 27.333 |
| `grouped-agree` | a gradiens-egyezés szerinti csoportok | 0.667 | 0.821 | 22.385 | 28.336 |
| `pair4` | 4 hálózat, páronkénti transzfer szerint | 0.671 | 0.821 | 44.723 | 28.597 |
| `tag4` | 4 hálózat, TAG szerint | 0.669 | 0.819 | 44.723 | 28.683 |
| `budget4` | 4 hálózat, az eredeti (saját seedre épülő) kiosztás | 0.675 | 0.819 | 44.723 | 28.546 |

A teljes megosztás a paraméterszámot csaknem tizenkettedére csökkenti, cserébe átlagosan 1 ponttal pontatlanabb, és a
veszteség néhány taskra koncentrálódik: a pathmnist 9,5 pontot veszít a különálló modelljéhez képest. A
taskspecifikus kapacitás olcsó formái ezen nem segítenek, az adapterek és a mixture-of-experts változatok a hard
sharing szintjén maradnak, a sűrű, task-azonosítós kapu pedig rosszabb is nála. A felső szakaszok taskonkénti
másolása fokozatosan visszahozza a különálló modellek pontosságát, de a paraméterszámukat is. A multi-task
optimalizálók (bizonytalanság alapú súlyozás, PCGrad, CAGrad, FAMO) ACC-ben nem tértek el szignifikánsan a hard
sharingtől, ami összhangban van [Xin et al. (2022)](https://arxiv.org/abs/2209.11379) és
[Kurin et al. (2022)](https://arxiv.org/abs/2201.04122) megfigyelésével, hogy ezek a módszerek jól megválasztott
súlyozott összeghez képest nem hoznak rendszeres javulást.

A legtöbbet a taskok csoportosítása hozta. A három szerv-task közös hálózata ezeken a taskokon 3,12 ponttal
(95% CI: 2,19–4,05) pontosabb a hard sharingnél, és ugyanekkora véletlen csoportoknál is 3,35 ponttal. Az eredeti
szabályú 4 hálózatos kiosztás a fejlesztési futásban is pontosabb volt a hard sharingnél (+1,39; 95% CI: 0,97–1,80),
a különálló modellekkel szemben azonban nem mutatott szignifikáns előnyt (+0,43; 95% CI: −0,21–1,07). Ez vezetett a
konszenzusos változathoz.

<p align="center"><img src="results/figures/pareto.png" width="640"></p>

*A fejlesztési futás modelljei az átlagos teszt-ACC és a tárolt paraméterszám szerint; a fekete pontok a
Pareto-frontot jelölik. A `budget4` itt még az eredeti kiosztás.*

## Notebookok

A beállítások a `config.yaml`-ban vannak, a kontrollkísérlet terve a `kontroll_10.yaml`-ban, az eredmények pedig a
`results/` mappába kerülnek. A notebookok a `notebooks/` mappában vannak, számsorrendben követik egymást, és
mindegyik a közös függvényekkel kezdődik.

- [`00_kozos_fuggvenyek.ipynb`](notebooks/00_kozos_fuggvenyek.ipynb): az adatbetöltés, a modellek, a tanítás, a kiértékelés és
  az összesítés közös kódja.
- [`01_kulonallo_modellek_es_hard_sharing.ipynb`](notebooks/01_kulonallo_modellek_es_hard_sharing.ipynb): a 12 különálló
  modell, a hard sharing és a taskonkénti fejek összevetése 10 seeden.
- [`02_adapterek_es_reszleges_megosztas.ipynb`](notebooks/02_adapterek_es_reszleges_megosztas.ipynb): taskonkénti adapterek
  és a felső szakaszok taskonkénti másolása, réteg-szintű ablationnel.
- [`03_mixture_of_experts.ipynb`](notebooks/03_mixture_of_experts.ipynb): mixture-of-experts blokkok task-ID és input alapú
  gate-tel, az expert-használat és a gate collapse vizsgálatával.
- [`04_taskcsoportositas.ipynb`](notebooks/04_taskcsoportositas.ipynb): taskcsoportosítás gradiens-egyezés és
  validáció alapján, 4 hálós keretben, kontrollokkal, a TAG-gal, a páronkénti transzferrel és dinamikus elágazással.
- [`05_tobbfeladatos_optimalizalok.ipynb`](notebooks/05_tobbfeladatos_optimalizalok.ipynb): öt ismert
  többfeladatos optimalizáló (egyenlő súlyok, uncertainty weighting, PCGrad, CAGrad, FAMO) egyetlen közös hálón.
- [`06_64px_imagenet_elotanitas.ipynb`](notebooks/06_64px_imagenet_elotanitas.ipynb): a fő modellek 64 pixeles
  képeken, ImageNet-en előtanított ResNet-18-cal.
- [`07_hatekonysag.ipynb`](notebooks/07_hatekonysag.ipynb): paraméterszám, aktív paraméterek, FLOPs, latency,
  memória és a hatékonysági Pareto-front.
- [`08_transzfer_hasonlosag_es_routing.ipynb`](notebooks/08_transzfer_hasonlosag_es_routing.ipynb): taskonkénti
  transzfer, a taskok hasonlósága, a tanult szerkezet és a hasonlóság kapcsolata, valamint az ismert eljárásokkal való
  összevetés.
- [`09_megerosito_futas.ipynb`](notebooks/09_megerosito_futas.ipynb): a javított kiosztás ellenőrzése új seedeken,
  előre rögzített állításokkal.
- [`10_kontrollkiserlet.ipynb`](notebooks/10_kontrollkiserlet.ipynb): a kiosztás két döntésének vizsgálata azonos,
  4 hálós keretben, véletlen kontrollokkal, új seedeken, előre rögzített állításokkal.
- [`futtatas_kaggle.ipynb`](notebooks/futtatas_kaggle.ipynb): az összes notebook egy menetben Kaggle-ön, 2 T4
  GPU-n, a 12 órás korlát miatt több munkamenetre bontva.
- [`futtatas_kaggle_10.ipynb`](notebooks/futtatas_kaggle_10.ipynb): a kontrollkísérlet Kaggle-ön, 2 T4 GPU-n, a
  rögzített terv lenyomatával.
