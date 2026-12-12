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
