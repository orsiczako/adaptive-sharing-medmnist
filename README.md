# Adaptív paramétermegosztás több orvosi képi feladat közös tanításában

A MedMNIST 12 kétdimenziós képosztályozási feladatának közös tanítása ResNet-18 hálózattal. A projekt a különálló
modellektől a teljes megosztásig terjedő megoldásokat hasonlítja össze, és egy validáción alapuló eljárást ad arra,
hogy rögzített számú hálózat mellett mely taskok osztozzanak egy hálózaton.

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
pedig a TAG szerinti felosztással szemben (0,5, illetve 1 pontos margóval).

<p align="center"><img src="docs/abrak/megosztasi_szerkezetek.svg" width="900"></p>

*A megosztás szerkezetei 3 task (A, B, C) esetén: szürkével a közös, színesen a taskspecifikus részek. A projekt saját
eljárása a csoportosítás egy formája.*

## A konszenzusos hálózatkiosztás

Az eljárás a hálózatok számát rögzíti (itt 4), és két mérésből dönti el, mely taskok kapnak saját vagy közös
hálózatot. Mindkét mérés a kiírás által amúgy is előírt alapmodellekből származik, így a döntéshez nem kell további
modellt tanítani.

Az első mérés a gradiensek egyezése. A hard sharing modell tanításának első felében minden 5. lépésben taskonként 64
képen kiszámítjuk a közös paraméterekre vett gradienseket és ezek páronkénti koszinuszát. A taskpárok átlagos
koszinuszából robusztus z-értéket képzünk (medián és 1,4826·MAD), a 3-nál nagyobb z-értékű párok összekapcsolódnak, és
az összefüggő taskok egy-egy csoportot alkotnak, amely saját hálózatot kap. A második mérés a megosztási veszteség,
vagyis az, hogy egy task a validációs halmazon mennyivel pontosabb a különálló modellben, mint a hard sharing
modellben. A megmaradó hálózatokat a csoportokon kívüli taskok közül a legtöbbet vesztők kapják, a többi task egy közös
hálózaton osztozik.

Mindkét mennyiséget a többi seed méréseinek átlagából számoljuk; az új seedeken a fejlesztési futás 10 seedjének átlaga
dönt. A gradiens-egyezés eredetileg a saját seed mérésére épült. A fejlesztési futásban ez 10-ből 3 seedben a
szerv-taskokon kívül további, seedről seedre nem ismétlődő párokat is összekapcsolt, és e 3 seed átlagában a kiosztás
már a validációs halmazon is elmaradt a különálló modellektől. Az átlagolással a gradiens-egyezés a fejlesztési futás
mind a 10 seedjében csak a három szerv-taskot (organamnist, organcmnist, organsmnist) kapcsolja össze. A megerősítő
futás minden seedjében így a pathmnist és a bloodmnist kapott saját hálózatot, a három szerv-task egy közöset, a
többi 7 task pedig egy közös hálózaton osztozott.

A két ismert csoportosító módszert azonos, 4 hálózatnyi keretben, kimerítő partíciókereséssel vetjük össze. A TAG
([Fifty et al., 2021](https://arxiv.org/abs/2109.04617)) egyetlen közös tanítás alatt méri, hogyan hat egy task
gradienslépése a többi task veszteségére. A páronkénti transzferen alapuló csoportosítás
([Standley et al., 2020](https://arxiv.org/abs/1905.07553)) a taskpárok közös hálózatainak tanítását igényli; itt mind
a 66 taskpárt 5 seeden tanítottuk.

## Eredmények

A számok a `results/tables` könyvtár fájljaiból származnak, az ott közölt kerekítéssel. Az ACC és az AUC a 12 task
átlaga a hivatalos teszthalmazon; a különbségek százalékpontban értendők.

### Megerősítő futás (`09_megerosites.ipynb`)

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
paraméterszám. AUC-ban a négy modell között nincs érdemi különbség.
