# Babbage 1826 — znaková notace strojů (Mechanical Notation)

> Doplněk k [reserse-prior-art.md](reserse-prior-art.md). Podrobný popis nejbližšího
> historického předchůdce horonotace: zápisu, který Charles Babbage navrhl roku 1826
> a předvedl na osmidenních hodinách s bitím.
>
> Značení: **[ověřeno]** = přečteno v originále (sken *Philosophical Transactions*,
> archive.org); **[sekundárně]** = převzato z citované sekundární literatury nebo katalogu.
>
> Obrázky v [img/babbage-1826/](img/babbage-1826/) jsou výřezy ze skenu článku
> (Internet Archive, `philtrans09445034`). Rytiny z roku 1826 jsou volné dílo.

## Pramen a souvislosti

Charles Babbage: *On a Method of Expressing by Signs the Action of Machinery.*
*Philosophical Transactions of the Royal Society of London* 116, 1826, s. 250–265,
tabule VII–X. Předloženo 17. ledna 1826, předneseno 16. března 1826. **[ověřeno]**

Babbage notaci vymyslel při stavbě diferenčního stroje. Z výkresů nedokázal rychle
zjistit, zda se určitá část v daném okamžiku hýbe, nebo stojí, a ještě hůř zjišťoval stav
několika částí najednou. Výkres totiž zachytí stroj jen v jednom okamžiku jeho chodu.
Běžný jazyk mu připadal příliš rozvláčný, a tak sáhl po „jazyce znaků“ po vzoru
matematické analýzy. Cílem bylo, aby šlo „jedním pohledem oka“ vybrat kteroukoli část,
zjistit její stav pohybu či klidu v libovolném okamžiku, její vztah k pohybu ostatních částí
a zpětně dohledat, odkud pohyb dostává, až k hnací síle. **[ověřeno]**

Jako příklady zvolil **obyčejné osmidenní hodiny** („the common eight day clock“), protože
jejich stavbu každý zná, a **hydraulický beran**, protože se na něj metoda zdála těžko
použitelná. Hodinám patří tabule VII a VIII (výkresy) a IX (notace), beranu tabule X.
**[ověřeno]**

![Babbage 1826, tabule VII: osmidenní hodiny s bitím, pohled na stroj](img/babbage-1826/tab07-hodiny.jpg)

*Tabule VII: osmidenní hodiny, pohled na stroj. Dole dva perovníky s vykreslenými pery,
nad nimi šneky a kola; písmena odpovídají řádku „Signs“ v notaci.*

![Babbage 1826, tabule VIII: osmidenní hodiny, pohled na desku s bicím ústrojím](img/babbage-1826/tab08-hodiny.jpg)

*Tabule VIII: tytéž hodiny v perspektivě, pohled na přední desku s pákami bicího ústrojí.*

## Stavba zápisu

Notace je velká tabulka. Každá pohyblivá část stroje má vlastní svislou čáru, které
Babbage říká **indikační čára** („indicating line“). Nahoře je název části, pod ním
v řádcích následují údaje o ní a pod nimi běží svisle dolů čas. **[ověřeno]**

1. **Názvy.** Části se vyjmenují jednotlivě; pro samotné součásti znaky nezavádí, protože
   strojních prvků je příliš mnoho druhů. Pořadí se volí tak, aby části spolupracující
   na jednom úkonu stály vedle sebe. U hodin to znamená, že bicí část je pohromadě
   a opakovací (repetiční) část hned vedle ní, ale oddělená.
2. **Odkazy na výkresy.** Pod názvem je písmeno, kterým je část označena na výkresech.
   Pro různé průměty doporučuje abecedu bez čárky, s jednou a se dvěma čárkami (a, a′, a″);
   počet čárek pak říká číslo výkresu.
3. **Počet zubů** kola, pastorku nebo sektoru, případně počet kolíků či čepů na otáčivém
   válci.
4. **Rychlosti** ve třech řádcích:
   - *lineární rychlost* částí s přímočarým pohybem (u proměnné rychlosti největší
     a nejmenší hodnota);
   - *úhlová rychlost* otáčivých částí; jednotkou je jedna otáčka zvolené části;
   - *srovnávací úhlová rychlost* („comparative angular velocity“): kolik otáček udělá
     část za jednu otáčku jiné části. Liší se od úhlové rychlosti tím, že započítává
     i dobu, kdy část stojí. Dvě kola se stejnou úhlovou rychlostí mají srovnávací
     rychlost 1 : 2, jestliže jedno z nich polovinu času stojí.
5. **Původ pohybu.** Šipky spojují indikační čáru každé části s čárou části, od níž
   pohyb dostává. Druh šipky říká, jakým způsobem (viz další oddíl). Část poháněná
   ze dvou zdrojů má šipky k oběma; má-li dva druhy pohybu (třeba otáčivý a posuvný),
   dostane dvě indikační čáry spojené složenou závorkou.
6. **Seřízení** („adjustments“): které části se seřizují, jak a v jakém pořadí.
7. **Cyklus:** stav pohybu nebo klidu každé části v každém okamžiku pracovního cyklu
   stroje. Babbage ho považuje za „poslední a nejpodstatnější“ údaj.

Pro dlouhé tabulky radí napsat názvy částí na samostatný proužek papíru se stejnými
rozestupy jako indikační čáry a posouvat ho po stránce dolů. **[ověřeno]**

## Pět druhů šipek

Šipku zvolil proto, že se ve strojních výkresech běžně kreslí pro směr pohybu. Druh
spojení rozlišuje drobnou úpravou šipky. **[ověřeno, s. 254]**

![Babbage 1826, s. 254: pět způsobů přenosu pohybu a jejich šipky](img/babbage-1826/s254-sipky.png)

*Strana 254 originálu: pět způsobů přenosu pohybu a jejich šipky.*

| Spojení podle Babbage | Znak | Protějšek v horonotaci |
|---|---|---|
| Část je s druhou pevně spojena, např. kolík na kole nebo kolo a pastorek na téže hřídeli. | šipka s příčnou čárkou na začátku `—+——>` | prvky na téže hřídeli (`hridele`, v lineárním zápisu pomlčka) nebo `spojka`, `druh: pevna` |
| Část je hnána druhou tak, že se pohne vždy, když se pohne hnací část, např. kolo hnané pastorkem. | prostá šipka `———>` | `zaber` (v lineárním zápisu lomítko) |
| Část je s druhou spojena třením („stiff friction“). | šipka z čárek přerušovaných tečkami `—·—·—>` | `spojka`, `druh: treci`; u kola `ulozeni: treci` |
| Část je hnána druhou, ale nehýbe se pokaždé, když se hýbe hnací část, např. čep jednou za otáčku zvedne závoru. | šipka z poloviny plná, z poloviny tečkovaná `———·····>` | `spousteni` (v lineárním zápisu `!`) |
| Kolo je s druhým spojeno rohatkou, jako hlavní kolo hodin se šnekem. | tečkovaná šipka se zubem rohatky na konci | `spojka`, `druh: rohatka` |

Rozlišení spojení podle toho, *zda a kdy* se poháněná část pohne, je v horonotaci
zachované téměř beze změny: záběr, pevné spojení, tření, rohatka a spouštění.

## Značky pro průběh cyklu

Vedle každé indikační čáry se kreslí doprovodné čáry, které ukazují stav části v čase.
Čas běží shora dolů a v levém okraji je časová stupnice. Babbage dává deset pravidel;
podstatné jsou tato: **[ověřeno, s. 258–260]**

- plná čára = pohyb, tečkovaná čára (nebo žádná) = klid;
- čára vpravo od indikační čáry = pohyb zprava doleva, vlevo = zleva doprava; kde to nejde
  rozlišit, znamenají čáry na opačných stranách opačné směry;
- rovnoběžné rovné čáry = rovnoměrný pohyb, křivka = proměnná rychlost; svislá
  vzdálenost křivky od indikační čáry má být úměrná rychlosti;
- pohyb, jehož začátek nebo konec není pevně dán, se kreslí přes celé možné rozmezí
  a krátká příčná čárka ukazuje, který konec je pevný (na začátku, na konci, nebo
  uprostřed, je-li neurčitý obojí);
- u západky, závory nebo ventilu leží tečkovaná čára vpravo, když je mimo činnost
  (odjištěno, otevřeno), a vlevo v opačném stavu; pro závoru se třemi polohami jsou
  zvláštní pravidla.

Pro případy, které pravidla nepokrývají, Babbage výslovně počítá s tím, že si uživatel
značky doplní sám.

## Seřízení

Seřízení dělí na tři druhy: **trvalá** (nastaví výrobce jednou provždy), **obvyklá**
(podle práce, kterou stroj právě dělá, např. vzdálenost mlýnských kamenů) a **periodická**
(natahování závaží nebo pera; označuje je písmenem P). Čísla na indikačních čarách dávají
pořadí seřizování; co se musí seřídit současně, má stejné číslo. Pro dva nejčastější druhy
zavádí znaky: **vzdálenost** dvou míst (krátká příčná čárka na indikační čáře, u dvou
částí vodorovná spojnice jejich čar) a **úhel** mezi dvěma prvky na téže ose (kroužek se
dvěma poloměry nebo s úhlem vepsaným číslem). **[ověřeno, s. 255–258]**

## Příklad: osmidenní hodiny (tabule IX)

**Skupiny sloupců.** Tabulka se dělí na *Time part* (jicí část) se dvěma skupinami
*Movement* (soukolí) a *Motion* (soukolí ručiček), *Reading off part* (ručky: hodinová,
minutová, vteřinová), *Striking part* (bicí část) a *Repeating part* (opakovací část).
Jicí část začíná sloupci *Gravity* (tíže), *Pendulum* (kyvadlo), *Crutch* (vidlice kyvadla)
a *Pallet a*, *Pallet b* (palety). Pohon je pero v perovníku přes šnek (*Fusee*). **[ověřeno]**

![Babbage 1826, tabule IX, levá horní čtvrtina: notace osmidenních hodin, jicí část a ručky](img/babbage-1826/tab09-notace-a.png)

*Tabule IX, levá horní čtvrtina. Shora: názvy částí, písmena z výkresů (Signs), počty zubů,
lineární, úhlová a srovnávací rychlost, původ pohybu (šipky), seřízení (čísla
v kroužcích) a cyklus. Čas běží dolů od 3 h 59 min 48 s přes čtvrtou hodinu; vlnovky vlevo jsou
kyvadlo a vidlice.*

![Babbage 1826, tabule IX, pravá horní čtvrtina: bicí a opakovací část](img/babbage-1826/tab09-notace-b.png)

*Tabule IX, pravá horní čtvrtina: bicí a opakovací část až po posůvku (Gathering pallet).
Dolní polovina tabule pokračuje cyklem dál.*

**Počty zubů a úhlové rychlosti jicí části**, jak je uvádí tabulka (jednotkou je jedna
otáčka kola, které Babbage nazývá *escapement or 3rd wheel*, tedy jedna minuta):
**[ověřeno, tabule IX]**

| Část (Babbage) | Zuby | Úhlová rychlost |
|---|---|---|
| Escapement or 3rd wheel / pinion on ditto | 60 / 8 | 1 |
| 2nd wheel / pinion on d° | 60 / 8 | 2/15 |
| Centre or hour wheel / pinion on hour wheel | 64 / 8 | 1/60 |
| Great wheel / Fusee | 96 / – | 1/720 |
| Cannon pinion / Pinion of report | 40 / 40 | 1/60 |
| Small pinion on d° / 12 hour wheel | 6 / 72 | 1/60, 1/720 |

Čísla jsou vzájemně konzistentní: 60/8 = 7,5, tedy 1 : 7,5 = 2/15; 64/8 = 8, tedy
2/15 : 8 = 1/60 (centrální kolo se otočí jednou za hodinu); 96/8 = 12, tedy hlavní kolo
1/720 (jednou za 12 hodin). Soukolí ručiček: 40/40 × 72/6 = 12. (Kontrolní výpočet je
náš.)

**Bicí část.** Aby šlo rychlosti bicí a jicí části srovnávat, Babbage předpokládá, že se
šnek bicí části otočí jednou za minutu. Srovnávací rychlost vysvětluje na bití: hodiny
odbijí za dvanáct hodin, tedy za jednu otáčku hodinové ručky, 78 úderů; kolíčkové kolo
tím projde 78 kolíků a jeho srovnávací úhlová rychlost je 9¾. **[ověřeno]** Z toho plyne,
že kolíčkové kolo má 8 kolíků (78 : 9¾ = 8). (Výpočet je náš.)

**Seřízení hodin**, v pořadí čísel: (1) vidlice, uvést hodiny do taktu; (2) délka kyvadla
na vteřinový kyv; (3) současně hodinová a minutová ručka a stupnice (snail) na hodinovém
kole, aby při ručce na „3“ byla minutová ručka na „12“ a hodiny odbily tři; (4) vteřinová
ručka na 60 s; (5) minutová a hodinová ručka na nejbližší celou minutu podle kapesních
hodinek; (6) kyvadlo podržet v krajní výchylce a pustit v okamžiku, kdy hodinky dojdou
k času nastavenému na ciferníku. **[ověřeno]**

**Cyklus.** Celý dvanáctihodinový cyklus by zabral příliš místa, a tak tabulka ukazuje jen
úsek kolem čtvrté hodiny. Babbage na něm předvádí čtení: v sedmé vteřině po čtvrté
hodině se kyvadlo s vidlicí pohybuje zprava doleva, nejdřív zrychluje a pak zpomaluje;
jicí soukolí většinu té vteřiny stojí a těsně před jejím koncem se pohne celé najednou.
Bicí soukolí se z větší části otáčí rovnoměrně, ale dvě části (příčka, *cross piece*,
a část, která pohybuje kladivem) na okamžik obrátí směr. To je okamžik úderu. Ve stejném okamžiku působí západka
početníku („hawk's bill“) a posůvka („gathering pallet“). **[ověřeno]**

Celou historii jedné části přečteme podél její indikační čáry, vše, co se děje současně,
podél vodorovné čáry daného času. Zpětné dohledání pohonu ukazuje na minutové ručce:
minutová ručka ← pevně → minutová trubka (*cannon pinion*) ← třením → centrální kolo
← pevně → jeho pastorek ← záběrem → hlavní kolo ← rohatkou → šnek ← perovník, „počátek
všech pohybů“. **[ověřeno]**

![Babbage 1826, tabule X: hydraulický beran a jeho notace](img/babbage-1826/tab10-beran.jpg)

*Tabule X: druhý příklad, hydraulický beran. Notace je pod řezem; přívodní voda má dvě
indikační čáry (A, A), protože během cyklu teče třemi cestami.*

## Pozdější vývoj a ohlas

- **Laws of Mechanical Notation (1851).** Na světové výstavě v Londýně 1851 Babbage
  rozdával krátký tisk s 20 „zákony mechanické notace“ a žádal o připomínky. Vyšel znovu
  v knize *Babbage's Calculating Engines* (ed. H. P. Babbage, 1889, s. 242–245).
  **[sekundárně: Dutz – Schlimm 2021]**
- **Notace počítacích strojů.** Babbage notaci dál rozvíjel na analytickém stroji
  a diferenčním stroji č. 2. Babbage Papers ve Science Museum obsahují mimo jiné 39 listů
  pracovních notací diferenčního stroje č. 2 (z větší části asi 1848–1849, série BAB/J),
  devět velkých čistých listů 112 × 73 cm (série BAB/H, nedigitalizováno) a listy
  „Analysis of the trains with reference to cycles and verticals“ (1845).
  **[sekundárně: katalog Science Museum Group]**
- **Passages from the Life of a Philosopher (1864)** se k notaci vrací; Babbage tam
  navrhuje, aby se zákony notace zabývaly vědecké akademie a mezinárodní kongres.
  **[sekundárně: Dutz – Schlimm 2021]**
- **Ohlas.** Notace se neujala. Ceccarelli a Krylov (2026) ji hodnotí jako příliš složitou
  a brzy zapomenutou. **[ověřeno, viz rešerše]**

## Co z toho plyne pro horonotaci

| Babbage 1826 | Horonotace |
|---|---|
| seznam částí seskupený podle funkce (jicí, ručky, bicí, opakovací) | prvky s `ustroji`; vrstva C skládá ústrojí do bloků |
| odkaz na písmena ve výkresech | `id` prvku; vazba na fotografie a výkresy jen přes `pozn` a zdroje |
| počet zubů, kolíků, sektorů | `zuby`, `koliky`, případně `zuby_nejistota` |
| úhlová rychlost | dopočitatelná z modelu (převody, periody); samostatný výpočetní nástroj zatím chybí |
| srovnávací úhlová rychlost (započítává klid) | nemá protějšek; u bicí části by šla odvodit z počtu úderů za cyklus |
| pět druhů šipek pro původ pohybu | vazby `zaber`, `spojka` (`pevna`, `treci`, `rohatka`), `spousteni`; navíc `blokovani` |
| seřízení, jejich druh a pořadí | nemá protějšek |
| cyklus: pohyb a klid každé části v čase | nemá protějšek; horonotace zapisuje stavbu, ne časový průběh |

Horonotace tedy od Babbage přebírá jeho hlavní myšlenku, že se spojení mezi částmi dělí
podle toho, zda a kdy se poháněná část pohne. Dál jde v tom, že model je strojově čitelný,
kontrolovatelný schématem a z jednoho zdroje se kreslí několik pohledů. Babbage má
navíc dvě věci, které horonotace nezná: **časový průběh cyklu** a **seřízení**. Obojí je
kandidát na budoucí rozšíření, zejména pro bicí soukolí, kde pořadí úkonů (vypouštění,
varování, úder, posůvka) rozhoduje o správné funkci.

Náměty k ověření:

- Přepsat jicí část Babbageových osmidenních hodin do modelu YAML a lineárního zápisu
  podle tabule IX a ověřit, že horonotace pojme vše kromě cyklu a seřízení.
- Prověřit, zda 60 zubů kola *escapement or 3rd wheel* odpovídá vteřinovému kyvadlu
  (seřízení č. 2), nebo zda jde o třetí kolo a krokové kolo má Babbage jinde.
- Přečíst *Laws of Mechanical Notation* (1851/1889) v originále.

## Zdroje

- Babbage, C.: On a Method of Expressing by Signs the Action of Machinery.
  *Philosophical Transactions of the Royal Society of London* 116, 1826, s. 250–265,
  tab. VII–X. doi:10.1098/rstl.1826.0022. Sken:
  <https://archive.org/details/philtrans09445034> **[ověřeno]**
- Babbage, C.: Laws of Mechanical Notation. In: Babbage, H. P. (ed.): *Babbage's
  Calculating Engines.* Cambridge University Press, 1889, s. 242–245. **[sekundárně]**
- Babbage, C.: *Passages from the Life of a Philosopher.* London 1864. **[sekundárně]**
- Ceccarelli, M. – Krylov, E.: Early Symbolic Notations for Mechanism Design in the 19th
  Century. *Advances in Historical Studies* 15 (4), 2026, s. 286–304.
  doi:10.4236/ahs.2026.154011
- Dutz, J. – Schlimm, D.: Babbage's Guidelines for the Design of Mathematical Notations.
  *Studies in History and Philosophy of Science* 88, 2021, s. 92–101.
  doi:10.1016/j.shpsa.2021.03.001. Autorský rukopis:
  <https://www.cs.mcgill.ca/~dirk/dutzSchlimm2021-AM-babbage_guidelines.pdf>
- Science Museum Group, The Babbage Papers: *Draft notation of the Difference Engine
  No. 2* (BAB/J), <https://collection.sciencemuseumgroup.org.uk/documents/aa110000018>;
  *Miscellaneous mechanical notations* (BAB/Q),
  <https://collection.sciencemuseumgroup.org.uk/documents/aa110000025>
