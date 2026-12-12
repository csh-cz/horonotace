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
2/15 : 8 = 1/60 (minutové kolo, Babbageovo *centre or hour wheel*, se otočí jednou za hodinu); 96/8 = 12, tedy hlavní kolo
1/720 (jednou za 12 hodin). Soukolí ručiček: 40/40 × 72/6 = 12. (Kontrolní výpočet je
náš.)

**Krokové kolo neodpovídá vteřinovému kyvadlu.** Kolo *escapement or 3rd wheel* je
skutečně krokové kolo: Babbage bere jeho otáčku výslovně jako jednotku úhlové rychlosti
(„one revolution of the scapement wheel, or one minute of time“), nese vteřinovou ručku
a na tabuli VII (písmeno *I*) má pilové zuby a nad sebou kotvu. Rytina ukazuje zhruba
60 zubů (náš odhad z periody zubů na skenu), tedy totéž co tabulka. **[ověřeno]**
Jiné krokové kolo v hodinách není. Kotva propustí jeden zub krokového kola za dva kyvy,
takže 60 zubů při jedné otáčce za minutu dává 120 kyvů za minutu, tedy půlvteřinové
kyvadlo (kyv 0,5 s, délka asi 25 cm). Seřízení č. 2 přitom žádá kyvadlo, které „beat
seconds“, a cyklus ukazuje jicí soukolí, které se pohne jednou za vteřinu. Vteřinové
kyvadlo by potřebovalo krokové kolo s 30 zuby. Tabulka si tu sama odporuje; buď je počet
zubů zaokrouhlený na počet vteřin za otáčku, nebo jde o ideální příklad, ne o změřené
hodiny. (Výpočet a závěr jsou naše.)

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
minutová ručka ← pevně → minutová trubka (*cannon pinion*) ← třením → minutové kolo
← pevně → jeho pastorek ← záběrem → hlavní kolo ← rohatkou → šnek ← perovník, „počátek
všech pohybů“. **[ověřeno]**

![Babbage 1826, tabule X: hydraulický beran a jeho notace](img/babbage-1826/tab10-beran.jpg)

*Tabule X: druhý příklad, hydraulický beran. Notace je pod řezem; přívodní voda má dvě
indikační čáry (A, A), protože během cyklu teče třemi cestami.*

## Pozdější vývoj a ohlas

- **Laws of Mechanical Notation (1851).** Tisk *Laws of Mechanical Notation (for
  consideration)*, datovaný červencem 1851, má čtyři strany. Obsahuje jen první kapitolu
  *On lettering drawings* s pravidly 1–20 o označování výkresů písmeny. Šipky ani cyklus
  v něm nejsou. **[ověřeno, originál]**
  - Rám a nehybné části mají stojatá písmena, pohyblivé části skloněná, pracovní body
    (místa, kde část působí na jinou nebo kde na ni jiná působí) malá písmena.
  - Používají se tři abecedy (etruská, latinská, psací).
  - Výkres se označuje od hřídelí a části na téže hřídeli dostávají písmena téže abecedy
    v pořadí od nejnižší.
  - Pravidlo 13 zavádí pro trvalé spojení nebo trvalý záběr krátkou příčnou čárku v místě
    styku, stejnou příčku jako u šipek z roku 1826.
  - Indexy u písmen označují totožnost dílů jednoho kusu, jejich pořadí po výšce a po
    obvodu a novou abecedu.

  Na konci tisku Babbage žádá o připomínky poštou na svou londýnskou adresu.
  Digitalizovaný exemplář pochází z knihovny Accademia delle Scienze di Torino.
  Přetisk v knize *Babbage's Calculating Engines* (ed. H. P. Babbage, 1889, s. 242–245)
  jsme s tiskem nesrovnávali.
- **Notace počítacích strojů.** Babbage notaci dál rozvíjel na analytickém stroji
  a diferenčním stroji č. 2. Babbage Papers ve Science Museum obsahují mimo jiné 39 listů
  pracovních notací diferenčního stroje č. 2 (z větší části asi 1848–1849, série BAB/J),
  devět velkých čistých listů 112 × 73 cm (série BAB/H, nedigitalizováno) a listy
  „Analysis of the trains with reference to cycles and verticals“ (1845).
  **[sekundárně: katalog Science Museum Group]**
- **Passages from the Life of a Philosopher (1864)**, kapitola IX *Of the Mechanical
  Notation*. Babbage tu notaci dělí na tři části **[ověřeno, originál]**:
  1. tvar a polohu částí ukazují výkresy s písmeny podle pravidel;
  2. čas a trvání každého pohybu ukazují *Notations of Periods*, tedy cyklus;
  3. spojení každé pohyblivé části s ostatními ukazuje diagram *trains*, podle kterého
     lze pohyb sledovat až k hnací síle nebo k výsledku, tedy původ pohybu.

  Notace podle něj dovoluje dokázat, že daný stroj může či nemůže existovat a že splní
  svůj účel. Píše také, že se dá použít na popis bitvy na moři i na souši a funkcí
  živého organismu. Konec předchozí kapitoly navrhuje, aby se zákony notace zabývaly
  vědecké akademie a mezinárodní kongres. V kapitole o analytickém stroji Babbage píše,
  že bez notace by složité vztahy mezi částmi stroje nezvládl.
- **Ohlas.** Notace se neujala. Ceccarelli a Krylov (2026) ji hodnotí jako příliš složitou
  a brzy zapomenutou. **[ověřeno, viz rešerše]**

## Co z toho plyne pro horonotaci

| Babbage 1826 | Horonotace |
|---|---|
| seznam částí seskupený podle funkce (jicí, ručky, bicí, opakovací) | prvky s `ustroji`; vrstva C skládá ústrojí do bloků |
| odkaz na písmena ve výkresech | `id` prvku; vazba na fotografie a výkresy jen přes `pozn` a zdroje |
| počet zubů, kolíků, sektorů | `zuby` (u kolíčkového kola `ozubeni: koliky`), případně `zuby_nejistota` |
| úhlová rychlost | `perioda` hřídele (převrácená hodnota); z převodů ji nástroje zatím nedopočítávají |
| srovnávací úhlová rychlost (započítává klid) | nemá protějšek; u bicí části by šla odvodit z počtu úderů za cyklus |
| pět druhů šipek pro původ pohybu | vazby `zaber`, `spojka` (`pevna`, `treci`, `rohatka`), `spousteni`; navíc `blokuje` |
| seřízení, jejich druh a pořadí | nemá protějšek |
| cyklus: pohyb a klid každé části v čase | nemá protějšek; horonotace zapisuje stavbu, ne časový průběh |

Horonotace tedy od Babbage přebírá jeho hlavní myšlenku, že se spojení mezi částmi dělí
podle toho, zda a kdy se poháněná část pohne. Dál jde v tom, že model je strojově čitelný,
kontrolovatelný schématem a z jednoho zdroje se kreslí několik pohledů. Babbage má
navíc dvě věci, které horonotace nezná: **časový průběh cyklu** a **seřízení**. Obojí je
kandidát na budoucí rozšíření, zejména pro bicí soukolí, kde pořadí úkonů (vypouštění,
varování, úder, posůvka) rozhoduje o správné funkci.

## Zkouška: jicí část v horonotaci

Jicí část, převod ručiček a ručky z tabule IX jsou přepsané do modelu
[babbage-1826-hodiny.yaml](babbage-1826-hodiny.yaml). Model prochází schématem bez chyby
a nástroj `tools/terse.py` z něj dává lineární zápis, který se převede zpět na tentýž
zápis:

```
J: Pe->>Pv>>Sn{12 h}@1+96.hlavni{12 h}@1/8{1 h}@2-64.minutove(/8{7 min 30 s}
   -60.mezitimni/8{1 min}-Kk60>Ru=sekundy)+40{1 h}@2(>Ru=minuty)/40{1 h}(!&B)
   -6/72.hodinove{12 h}@2^1>Ru=hodiny, Rs, Kr:kotvovy, Pa-Pa, Ky{2 s}; B: St-^1
```

(Zápis je zalomený kvůli šířce stránky; ve skutečnosti je to jeden řádek.)

| Babbage, tabule IX | Model | Výsledek |
|---|---|---|
| názvy částí, skupiny *Movement*, *Motion*, *Reading off part* | prvky s `ustroji` (`jdouci`, `krok`, `oscilator`, `ukazovaci`) | vejde se |
| počty zubů 96, 64/8, 60/8, 60/8, 40/40, 6/72 | `zuby` u kol a pastorků | vejde se |
| úhlové rychlosti 1, 2/15, 1/60, 1/720 | `perioda` hřídelí: 1 min, 7 min 30 s, 1 h, 12 h | vejde se, je to převrácená hodnota |
| pevné spojení na hřídeli (šipka s příčkou) | prvky na jedné hřídeli (`nese`) | vejde se |
| záběr kol (prostá šipka bez příčky) | vazba `zaber` | vejde se |
| tření: minutová trubka, hodinová a vteřinová ručka (přerušovaná šipka) | `spojka` s `druh: treci`, u ruček `ulozeni: treci` | vejde se |
| rohatka mezi šnekem a hlavním kolem | `spojka` s `druh: rohatka` | vejde se |
| perovník, šnek | `pero`, `perovnik`, `retizek-snekovy`, `snek`, vazba `pohon` | vejde se; řetízek Babbage jako sloupec nemá |
| soustředné části ve středu (minutová trubka, hodinové kolo) | společná `osa` | vejde se |
| kolík na kole převodu, který spouští bití (*Pin on Pinion of report*) | vazba `spousteni` k ústrojí `bici` | vejde se; kolík nemá vlastní prvek |
| stupnice na hodinovém kole (*Snail*) | prvek `stupnice` na hřídeli hodinového kola | vejde se |
| palety *a* a *b* | dva prvky `paleta` na hřídeli kotvy | vejde se |
| tíže (*Gravity*) a vidlice (*Crutch*) jako samostatné části | žádný typ prvku | **chybí**; vidlice zůstává v poznámce u hřídele kotvy |
| srovnávací rychlost, lineární rychlost | nic | chybí; lineární rychlost je u hodin prázdná |
| cyklus a seřízení 1–6 | nic | chybí, jak se čekalo |
| písmena z výkresů (*I*, *H*, *G*, *g*, *i*) | jen v `pozn` | částečně |

Horonotace tedy pojme celou stavbu jicí části. Kromě cyklu a seřízení chybějí jen dva
typy prvků, tíže a vidlice. Tíži jako zdroj síly kyvadla horonotace nepotřebuje, vidlice
by se hodila jako prvek kroku, protože se na ní dělá seřízení č. 1 (uvedení do taktu).
Lineární zápis podle očekávání ztrácí druh spojky a uložení ruček; ty zůstávají jen
v modelu.

Zkouška také ukázala rozpor mezi počtem zubů krokového kola a vteřinovým kyvadlem (viz
výše). V modelu jsou obě hodnoty vedle sebe (`zuby: 60` a `perioda: "2 s"`), takže by ho
zachytila kontrola počtu kmitů za hodinu, kterou specifikace uvádí mezi dopočitatelnými
hodnotami (§ 11): 60 otáček za hodinu × 60 zubů × 2 = 7 200 kyvů za hodinu proti 3 600
u vteřinového kyvadla. Nástroj, který by to hlídal, zatím chybí.

## Zdroje

- Babbage, C.: On a Method of Expressing by Signs the Action of Machinery.
  *Philosophical Transactions of the Royal Society of London* 116, 1826, s. 250–265,
  tab. VII–X. doi:10.1098/rstl.1826.0022. Sken:
  <https://archive.org/details/philtrans09445034> **[ověřeno]**
- Babbage, C.: *Laws of Mechanical Notation (for consideration).* [Londýn], červenec
  1851, 4 s. Exemplář Accademia delle Scienze di Torino:
  <https://archive.org/details/TO01157442_TO0324_62167_000000> **[ověřeno]**
- Babbage, C.: Laws of Mechanical Notation. In: Babbage, H. P. (ed.): *Babbage's
  Calculating Engines.* London: E. & F. N. Spon, 1889, s. 242–245. **[sekundárně]**
- Babbage, C.: *Passages from the Life of a Philosopher.* London: Longman, Green,
  Longman, Roberts & Green, 1864, kap. IX. Text: Project Gutenberg č. 57532,
  <https://www.gutenberg.org/ebooks/57532> **[ověřeno]**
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
