# Řízený slovník typů a rolí (horonotace)

Kontrolovaný slovník hodnot `prvek.typ`, `prvek.role` a dalších enumerací notace,
**ukotvený na hodinářský glosář** skillu `horologicka-terminologie`
(`reference/glosar.yaml`, cs/en/de/fr). Cíl: stabilní, jednoznačné slugy navázané
na zavedenou českou terminologii (Špatný 1882, Sušický 1900, Sladkovský 1947,
Dietzschold 1905), aby se notace nemusela přepisovat při růstu.

[České a anglické klíče a hodnoty YAML](yaml-cs-en.md) uvádějí přesný zápis podle pole.
Sloupec *en* v tabulkách níže obsahuje odborné názvy. Například „draconic month“
se v YAML píše `kind: draconic-month`.

Slug = ASCII kebab-case (bez diakritiky). Český termín = preferovaný tvar z glosáře.

Položky označené **[0.2]** patří k přírůstkům „0.2 (návrh)" — jsou jen přidávací,
soubory `horonotace: "0.1"` zůstávají platné. Kde u nich není cizojazyčný termín ověřený
v pramenech, stojí „k ověření".

Položky **[0.3]** patří k přírůstkům „0.3 (návrh)", které jsou také jen přidávací. České
termíny mají oporu v pramenech uvedených v poznámce; anglické a německé u nich v pramenech
ověřené nejsou, pokud poznámka neříká jinak.

## 1. Pohon (`pohon`, `pohon-b`, …)

| `typ` | cs (glosář) | en | de | poznámka |
|---|---|---|---|---|
| `zavazi` | závaží | weight | Gewicht | tažné závaží |
| `buben` | buben (lanový / řetězový) | drum / barrel | Trommel | pole `prumer`, `otacky`, `lano` |
| `pero` | péro tažné / pohonná zpruha | mainspring | Zugfeder | |
| `perovnik` | perovník | mainspring barrel | Federhaus | var. *bubínek pérový* (Sušický) |
| `snek` / `zavitek` | závitek / šnek | fusee | Schnecke | vyrovnává tah pera; POZOR: „šnek" znamená i šnekový převod; ten má typ `sroub-bez-konce` **[0.3]** (§2) |
| `retizek-snekovy` | řetízek šnekový | fusee chain | Schneckenkette | |
| `struna-snekova` **[0.2]** | střívková struna (šneku) | gut line | Darmsaite | ohebný člen starších strojů se šnekem; `material: "střívko"`. Hrana `pohon` ji uvádí polem `pres` |
| `rohatka` | rohatka | ratchet wheel | Sperrad | s západkou drží nátah |
| `zapadka` | západka | pawl / click | Sperrklinke | var. *základka* (Sušický) |
| `klika` | natahovací klika | winding crank | Aufzugskurbel | klika na čtyřhranu, natahuje závaží |
| `natahovaci-ctyrhran` | natahovací čtyřhran | winding square | Aufzugsvierkant | čtyřhran na natahovacím čepu |
| `klicek` | natahovací klíček | winding key | Aufzugschlüssel | pružinové/menší stroje |
| `zarazka-natahu` **[0.2]** | zarážka nátahu | fusee stop (stop-work) | k ověření | páka s hákem u šneku: po posledním závitu ji struna zvedne a zastaví natahování; hrana `blokuje` → šnek |

**Rohatka** [0.2]: `zuby` u `typ: rohatka` je počet zubů rohatky — rohatka se nikdy
nekreslí jako kolo v záběru (ozubení `rohatkove`, viz §2). Nejistý počet zapisuje
`zuby: 25` + `zuby_nejistota: 1` (= 25 ± 1).

**Spojka** [0.2]: souosé spojení, které přenáší sílu, zapisuje hrana `typ: spojka`
s polem `druh`:

| `druh` | cs | poznámka |
|---|---|---|
| `rohatka` | jednosměrná spojka (rohatka se západkou) | šnek → hlavní kolo: při chodu unáší, při natahování přeskakuje |
| `treci` | třecí spojka | lze prokluzovat (nastavování); u jednoho prvku stačí `ulozeni: treci` |
| `pevna` | pevné spojení | dva souosé prvky na různých hřídelích spojené napevno |

**Tažné členy a kladky** [0.3]:

| `typ` | cs | en | de | poznámka |
|---|---|---|---|---|
| `lano` **[0.3]** | lano, šňůra, drát | rope, cord, wire | Seil, Schnur, Draht | jeden typ pro všechny ohebné tažné členy; čím se liší, říká `druh` (`snura`, `drat`, `retez`) a `material`. Řetízek a struna šneku mají dál vlastní typy |
| `kladka` **[0.3]** | kladka | pulley | Rolle | `druh: osmihran` = osmihranný kotouč pro článkový řetěz; `prumer` volný text |

Pole `lano` u bubnu (volný text) zůstává; samostatný prvek `lano` použijte, když tažný člen
něco spojuje (páku s pákou, stroj s figurou).

Natahování: v elevaci se na hnacím (natahovacím) čepu kreslí čtyřhran + klika
a rohatka se západkou (drží nátah), jen když natahování uvádí model (`klika`,
`natahovaci-ctyrhran`, `klicek`). Pro pružinové stroje `klicek` místo `klika`.

## 2. Soukolí — kola a pastorky (`kolo`, `pastorek`)

`typ: kolo` + `role:` udává funkci kola. Role jsou z glosáře (Sušický/Sladkovský):

| `role` | cs (glosář) | en | de | poznámka |
|---|---|---|---|---|
| `hlavni` | hlavní / hnací kolo | great wheel | Grundrad | u věžních na hřídeli bubnu |
| `spodni` | kolo spodní / hřídelové | barrel wheel | Federhausrad | synonymum hlavního na perovníku |
| `minutove` | kolo minutové | center wheel | Minutenrad | 1 ot./h, nese minutovou ručku |
| `mezitimni` | kolo mezilehlé | third wheel | Zwischenrad | identifikátor role zůstává `mezitimni` |
| `sekundove` | kolo sekundové / vteřinové | fourth wheel | Sekundenrad | nese vteřinovou ručku |
| `kolickove` | kolíčkové kolo | pin wheel | Hebnägelrad | bicí: kolíčky zdvižné na věnci zvedají kladivo (Špatný 1882: „Hebnägelrad n. kolo kolíčkové“, „Hebnagel m. zdvihací kolíček“; Sladkovský 1947: „kolíčků zdvižných nese věnec kola zdvižného“). En dle Encyclopaedia Britannica 1815 „the pin-wheel, or striking wheel“; de dle Špatného a patentů DE13237C, DE48801C, AT17552B. Kolíčkové krokové kolo je typ `kolickove-kolo` (de *Stiftenrad*) |
| `stridne` | kolo střídné | minute wheel (kvadratura) | Wechselrad | v převodu ručiček 12:1 |
| `hodinove` | kolo hodinové | hour wheel | Stundenrad | nese hodinovou ručku |

| `typ` | cs | en | de | poznámka |
|---|---|---|---|---|
| `pastorek` | pastorek | pinion | Trieb | `zuby` = počet zubů (ceví) pastorku |
| `cevkovy-pastorek` | cévkový pastorek | lantern pinion | Laternengetriebe | tradiční u věžních |

**Další role a typy [0.2]:**

| slug | cs | en | de | poznámka |
|---|---|---|---|---|
| `role: pricne` | příčné (kontrátní) kolo | contrate wheel | k ověření (něm. *Kronrad* značí i korunové kolo) | zuby kolmo k rovině kola, záběr s pastorkem na kolmé ose; k tomu `ozubeni: pricne` a u hrany `zaber` pole `uhel: 90` |
| `role: vlozene` | vložené kolo | idle wheel | k ověření | mění jen směr otáčení / překlenuje vzdálenost, převod nemění |
| `typ: koliky` | kolíky (na čele kola) | pins | Stifte | `zuby` = počet kolíků; pohánějí hvězdici nebo zvedají kladivo |
| `typ: hvezdice` | hvězdice | star wheel | Sternrad | `zuby` = počet paprsků; posouvá se krokově |

**Šroub bez konce a členy, které se neotáčejí dokola [0.3]:**

| `typ` | cs | en | de | poznámka |
|---|---|---|---|---|
| `sroub-bez-konce` | šroub bez konce (šnek šnekového převodu) | worm | Schraube ohne Ende | `chody` = počet chodů; převod = `chody` : zuby šnekového kola. Není to `snek` (ten vyrovnává tah pera). Sušický 1900 „šroub bez konce“; Bureš 1974 „šnekový převod“; de dle Strnadta 1791 „Schraube ohne Ende“ |
| `segment` | ozubený segment | toothed sector | Zahnsegment | `zuby` = počet na celý kruh (kvůli převodu), `zuby_segmentu` = kolik jich na segmentu je; hřídel má `pohyb: kyvavy` |
| `rameno` | rameno planetového soukolí (unášeč) | arm, planet carrier | Steg | leží na hřídeli, na kterou ukazuje `hridel.unasec`; typ jen pojmenuje součást, výpočet určuje pole `unasec` |
| `vstup` | vstup pohybu z jiného stroje | input | Antrieb | `odkud: { soubor, prvek }`; hřídel nese periodu, se kterou pohyb přichází |
| `vystup` | výstup pohybu do jiného stroje | output | Abtrieb | `kam: { soubor, prvek }`, `ukazuje` = krátký popis |

`unasec` není typ prvku, ale pole hřídele (§8). Pro součást, kterou jeden stroj předává
pohyb druhému, slouží `vystup`.

**Druh ozubení — `ozubeni` [0.2].** Pole `zuby` je počet členů ozubení; o jaké ozubení
jde, říká `ozubeni`. Bez pole platí `celni`, u typů `rohatka`, `koliky`, `hvezdice`
a `korunove-kolo` se druh odvodí z typu.

| `ozubeni` | cs | kreslí se jako kolo v záběru |
|---|---|---|
| `celni` | čelní ozubení na obvodu (výchozí) | ano |
| `pricne` | příčné ozubení (zuby kolmo k rovině kola) | ano, s osou pastorku kolmo |
| `korunove` | pilové zuby korunového kola | ne — krokové kolo |
| `rohatkove` | pilové zuby rohatky | ne |
| `koliky` | kolíky | ne — krokový převod |
| `hvezdice` | paprsky hvězdice | ne — krokový převod |
| `snekove` **[0.3]** | šnekové kolo, zabírá se šroubem bez konce (Hajn 1953 „šnekové kolo“, Horský a Procházka 1964 „šroubové kolo“) | ano, s osou šroubu kolmo |
| `kuzelove` **[0.3]** | kuželové kolo (Hajn 1953 „kuželová ozubená kola“) | ano; osy svírají `uhel` hrany `zaber`, obvykle 90 |
| `vnitrni` **[0.3]** | vnitřní ozubení, zuby dovnitř | ano, zevnitř; záběr zachovává smysl otáčení |

Krokový převod (kolík → hvězdice) je hrana `zaber` s `druh: krokovy`: převodový poměr
se počítá stejně (počet kolíků : počet paprsků), pohyb ale není plynulý.

**Uložení na hřídeli — `ulozeni` [0.2]:** `pevne` (výchozí) · `treci` (drží třením,
dá se pootočit — hodinové kolo při stavění ručky) · `volne` (otáčí se na hřídeli volně).

**Rozměry [0.2]:** `roztecny_prumer`, `vnejsi_prumer` a `delka` jsou čísla v mm
(dosavadní `prumer` zůstává volný text). Čelní pohled (vrstva E) kreslí kola podle
`roztecny_prumer`; kde chybí, dopočte průměr z počtu zubů a modulu záběru.

**Role indikačních / astronomických kol** (u orlojů a astronomických strojů; `role` je
volný string, tabulka pojmenovává doložené hodnoty):

| `role` | cs | poznámka |
|---|---|---|
| `ekliptika` | kolo ekliptiky / zvěrokruhu | nese zvěrokruh, 1 ot./hvězdný (siderický) den |
| `slunce` | sluneční kolo | pohon sluneční ručky, 1 ot./24 h |
| `mesic` | měsíční kolo | pohon měsíční ručky / fáze |
| `venec` | věnec (vnitřní ozubení) | prstencové kolo, např. koule fáze Měsíce |
| `kalendar` | kalendářní kolo | 1 ot./rok (365/366) |
| `hvezdny` / `slunecni` / `mesicni` | (siderický / solární / lunární běh) | rozlišení period souosých kol astrolábu (365/366/379) |

Role `slunce` a `mesic` říkají, čí ukazatel kolo nese; periodu udává `hridel.perioda`
(u astrolábu 24 h, u ukazatele Slunce ve zvěrokruhu rok).

## 3. Krok (`krok`) — `druh:`

Slug `druh` u kroku odkazuje na katalog `/kroky/<slug>`. Krok se ve schématech skládá
z **komponentních symbolů** (typ krokového kola + typ kotvy), ne ze samostatných
obrázků každého kroku — mapování druh → komponenty viz [docs/kroky.md](../docs/kroky.md).
Z glosáře:

| `druh` | cs (glosář) | en | de |
|---|---|---|---|
| `vretenovy` | vřetenový krok | verge | Spindelhemmung |
| `kotvovy` | kotvový (vratný) krok | recoil anchor | Hakengang |
| `grahamuv` | Grahamův krok | deadbeat | ruhende Hemmung |
| `amantuv` | Amantův krok | pin-pallet (Amant) | Stiftenhemmung Amant |
| `robertuv` | Robertův krok | Robert | Älterer Stiftengang |
| `brocotuv` | Brocotův krok | Brocot | Brocot-Hemmung |
| `valeckovy` | válečkový / cylindrový | cylinder | Zylinderhemmung |
| `chronometrovy` | chronometrový krok | chronometer / detent | Chronometerhemmung |
| `volny-kotvovy` | volný kotvový (pákový) krok | lever | freie Ankerhemmung |
| `hippuv` | Hippův přerušovač | Hipp toggle | Hipp-Hemmung |

Součásti kroku — **typy krokových kol**: `krokove-kolo` (pilové, Hemmungsrad),
`korunove-kolo` (crown / Kronrad — vřetenový krok s lihýřem), `kolickove-kolo`
(pin / Stiftenrad — Amant), `cylindrove-kolo` (cylinder / Zylinderrad).
Krokové kolo: cs dle Sušického 1900 („zub krokového kola“) a Michala 1987 („krokové kolo
se zuby na obvodě“), starší „kolo chodové“ a „stupní kolo“ (Špatný 1882); en *escape wheel*
(Saunier 1887, Britten 1922; Encyclopaedia Britannica 1911 ještě *scape-wheel*); de
*Hemmungsrad* (Špatný 1882: „Hemmungsrad n. kolo chodové“), u věžních a starších hodin
*Steigrad* (Bassermann-Jordan 1914: „das am schnellsten gehende Rad des Werkes, das
Steigrad“; patent DE13237C).
[0.2] Hřídel korunového kola, která leží rovnoběžně s deskami, se zapisuje
`hridel.smer: rovnobezna` (+ `azimut`, `vyska`).
**Typy kotev / zachycujících členů**: `kotva` (vratná / recoil), `kotva-grahamova`
(klidová / deadbeat), `vreteno` (verge / Spindel), `kotva-pakova` (páková / lever),
`paleta-kolikova` (pin pallet / Amant), `cylindr` (cylinder), `detent` (chronometr),
`paleta` (pallet; `paleta-vstupni`, `paleta-vystupni`). Mapování na `druh` viz docs/kroky.md.
Kotva vratná (`kotva`): cs „kotva“ (Špatný 1882: „Anker m. kotva“; Michal 1987: „kotva
s činnými plochami, tzv. paletami“), „vratný“ krok u Sušického 1900 a Michala 1987; en
*recoil anchor* (Encyclopaedia Britannica 1911: „Anchor or Recoil Escapement“); de
*Hakenanker* (Martínek – Řehoř 1968: „Hakenhemmung … Hakenanker“), krok *Hakengang*
(Neureiter 2019: „Hakengang mit langem Pendel“ podle Clementa).

## 4. Oscilátor (`oscilator`)

| `typ` | cs | en | de | poznámka |
|---|---|---|---|---|
| `kyvadlo` | kyvadlo | pendulum | Pendel | `perioda`, `kompenzace` (roštové/rtuťové/invarové) |
| `lihyr` / `foliot` | lihýř / foliot | foliot | Waag | předkyvadlový vyvažovač |
| `setrvacka` | setrvačka | balance | Unruhe | NE „balanc" jako primární |
| `vlasek` | vlásek | hairspring | Spirale | |

## 5. Bicí soukolí (`bici`) — Sladkovský 1947

| `typ` | cs (glosář) | en | de | poznámka |
|---|---|---|---|---|
| `zaverka` | závěrkové kolo | locking plate | Schloßscheibe | počitadlové bití: kolo s nestejně širokými výřezy, do nichž padá závěrná páka (Sladkovský 1947 „kolo závěrkové“, Michal 1987 „bicí mechanismus … se závěrkovým kolem“, Skála 2013 „velké závěrkové kolo, které určuje počet právě odbíjených úderů“; samotné „závěrka“ je v pramenech jiná součást, u Sušického 1900 vzpěradlo. En dle Encyclopaedia Britannica 1911 „the locking-plate system“ a Spona „the notches of the locking plate“; de dle Bassermann-Jordana 1914 „Schlagwerke mit Schloßscheibe“) |
| `pocitadlo` | počitadlo | count wheel | Schloßscheibe | táž součást jako závěrkové kolo (`zaverka`), jen jiné jméno; není to početník (ten je `pocetnik`). Sladkovský 1947 „kolo závěrkové“; v literatuře o orloji „počítadlo“ (Procházka 1958: „na zevním obvodu počítadla jsou zárazy (výřezy) pro bití hodin“); en dle Encyclopaedia Britannica 1815 „the count-wheel commonly goes round once in 12 or 24 hours“; de dle Bassermann-Jordana 1914 „Schlagwerke mit Schloßscheibe“ |
| `pocetnik` | početník | rack | Rechen | ozubené rameno bicího stroje se stupnicí: vypadne na schůdek stupnice a posůvka ho sbírá po zubu na úhoz (Sladkovský 1947: „bicí stroj s početníkem a stupnicí“; en dle Encyclopaedia Britannica 1911 „the rack always drops just as many teeth as the number of the hour to be struck“; de dle Špatného 1882 „Rechen m. početník“ a patentů DE92235C „Stundenrechen“, DE548796C „Der Rechen … über den Schöpfer“) |
| `stupnice` | stupnice | snail | Staffel | 12 schůdků na hodinové ose, určuje počet úhozů: rameno početníku padne na schůdek (Sladkovský 1947: „stupnice se 12 schůdky“; en dle Encyclopaedia Britannica 1911 „the snail Y, which belongs to the striking work exclusively“; de dle patentu DE13237C „die Staffel r … bildet eine schneckenförmige Platte“, varianta *Staffelscheibe* v DE92235C) |
| `srdcovka` | srdcovka | hoop wheel (detent wheel) | Herzrad | kotouček zapadací: jedna otáčka na úder, raménko zapadací do něj vpadne a zastaví bicí stroj (Sladkovský 1947; en dle Encyclopaedia Britannica 1815, de dle Špatného 1882 „Herzrad – kolo zástavné") |
| `posuvka` | posůvka | gathering pallet | Schöpfer | jedno otočení = jeden úder: posune početník o zub, po posledním zubu ji zastaví kolíček početníku (Sladkovský 1947; en dle Encyclopaedia Britannica 1911, de dle německých patentů na Rechenschlagwerk) |
| `vypousteci-kolo` | vypouštěcí kolo | let-off wheel (k ověření) | Auslösescheibe | kolo nebo kotouč jicího soukolí s kolíky či vačkami, které zvednou vypouštěcí páku a uvolní bicí v celou hodinu; u Sladkovského (1947) kolo střídné nebo čtvrťové s „kolíčky výpustnými“. de dle patentu AT17552B („Auslösescheibe … mit zwei Hubnocken auf den Auslösearm“); en ustálený název nenalezen — „let-off wheel“ je popisný podle doloženého slovesa *let off* (Encyclopaedia Britannica 1911), kolík sám je „discharging pin“ |
| `vypousteci-paka` | vypouštěcí páka | lifting piece | Auslösehebel | zvedaná kolíkem jicího soukolí → uvolní zámek; u Sladkovského (1947) „raménko výpustné“ (en dle Encyclopaedia Britannica 1815: „lifting-pieces … which lift up and unlock the detents“ a 1911; de dle patentu DE75344C: „Der Auslösestift g hebt den Auslösehebel H“) |
| `zaverna-paka` | závěrná páka | locking-plate detent | Einfallhebel | nos padá do výřezu závěrkového kola = zámek; u Sladkovského (1947) „raménko zapadací“ (en dle Spon, *Workshop Receipts* IV: „locking-plate detent … falls into one of the notches of the locking plate“; de dle patentu DE19165C) |
| `zapadka-pocetniku` | západka početníku | rack hook | Sperrklinke | drží početník proti zpětnému pohybu, po posledním úderu zapadne do hlubokého zubu; u Sladkovského (1947) „západka“ (en dle Benson, *Time and Time-Tellers* 1875: „the Rack-hook is placed above the rack to catch the rack“, v Britannice 1911 „click“; de dle patentu DE92235C: „Sperrklinke“ v ozubení Stundenrechen) |
| `sberaci-palec` | sběrací palec | gathering pallet | Schöpfer | synonymum `posuvka` — doslovný překlad z angličtiny, v českých pramenech nedoložen; v nových modelech použijte `posuvka` |
| `vetrnik` | větrník | fly | Windfang | vzdušná brzda rychlosti bití: pastorek se dvěma lehkými křídly (Sladkovský 1947: „z větrníku, který řídí rychlost úderů kladívka“; en dle Encyclopaedia Britannica 1911 „a common striking fly“, starší Britannica 1815 „a fly or fan“; de dle Špatného 1882 „Windfang m. větrník, větrober“ a patentu DE19165C „unter der regulirenden Einwirkung des Windfanges“) |

Hrany regulace bití: `spousteni` (uvolnění/aktuace, např. vypouštěcí páka → závěrná
páka), `blokuje` (zámek — závěrná páka / početník blokuje bicí soukolí).
| `kladivko` | kladivo | hammer | Hammer | zvedají ho kolíčky kolíčkového kola a po sklouznutí udeří na zvon. U věžních hodin prameny píšou „kladivo“ (Táborský 1570 podle Horského a Procházky 1964: „vyzdvihne kladivo neb palici“; Procházka 1958), učebnice u domácích hodin „kladívko“ (Sladkovský 1947: „kolíčků, které zvedají raménka kladívka“; Michal 1987); slug `kladivko` zůstává. En dle Encyclopaedia Britannica 1911 „before a pin begins to lift the hammer“; de dle Špatného 1882 „Hammer m. kladivo; kleiner H. kladívko“ |
| `cimbal` / `zvon` | cimbál / zvon | bell | Glocke | `pocet` = počet. Cimbál je hodinový zvon, na který bije kladivo (Špatný 1882: „der Hammer schlägt an die Glocke kladívko bije na cimbál, na zvonec“; „Glocke f. zvon; das Glöcklein zvonec, zvoneček, cimbál“; u domácích hodin i „Uhrschale f. cimbál“). En dle Encyclopaedia Britannica 1911 „strikes the hours on a bell or gong (… Ger. *Glocke*, a bell)“. Gong je jiné znějící těleso (de *Tonfeder*, patent DE92235C), ne překlad cimbálu |

**Vačky, páky a hrací válec [0.3]** — nejen v bicím soukolí:

| `typ` | cs | en | de | poznámka |
|---|---|---|---|---|
| `vacka` | vačka | cam | Nocken | `druh` = k čemu je (např. `casova-rovnice`); co zvedá, říká hrana `pohani` nebo `spousteni` |
| `paka` | páka (bez zvláštního jména) | lever | Hebel | pro páky bití použijte `vypousteci-paka` a `zaverna-paka`; hřídel má `pohyb: kyvavy` |
| `hraci-valec` | hrací válec | pin barrel | Stiftwalze | zvonkohra; `pocet` = počet kolíků, je-li znám |

> **Aliasy → kanonický slug:** `rechen` → **`pocetnik`**, `staffel` → **`stupnice`**
> (dřívější německé slugy nahrazeny českými z glosáře).

## 6. Ukazovací ústrojí a indikace (`ukazovaci`, `komplikace`)

| `typ` | cs | en | de | poznámka |
|---|---|---|---|---|
| `cifernik` | ciferník | dial | Zifferblatt | |
| `rucka` | ručka / ručička | hand | Zeiger | `ukazuje:` hodiny/minuty/… |
| `soukoli-rucek` | kvadratura (převod ručiček) | motion work | Wechselgetriebe | 12:1 |
| `indikace` | indikace | indication | Anzeige | `druh:` viz níže |

Hodnoty `indikace.druh` (řízené, rozšiřitelné): `kalendar`, `lunace`, `faze-mesice`,
`astrolab`, `tellurium`, `planetarium`, `equation` (rovnice času), `zverokruh`,
`staroceske-hodiny`, `italske-hodiny`, `francouzske-hodiny`, `automat` (pohyblivé figury),
**[0.2]** `aspekty` (obrazec aspektů: trojúhelník, čtverec, šesticípá hvězda). `lunace`
je stáří Měsíce (dny od novu), `faze-mesice` jeho zobrazená fáze.

Indikace vázané na ukazatel uzlů měsíční dráhy („dračí ručku“; cs „drakonický měsíc“,
en *draconic month*, it. *mese draconitico* u Margottiho 2013). Poprvé je používá
[orloj na Torrazzu v Cremoně](../examples/cremona-torrazzo.yaml):

| `druh` | cs | en | poznámka |
|---|---|---|---|
| `drakonicky-mesic` | drakonický měsíc | draconic month | návrat Měsíce k výstupnému uzlu; čte se polohou ukazatele Měsíce vůči hlavě Draka (`cte`) |
| `drakonicky-rok` | drakonický rok | draconic year | návrat Slunce k výstupnému uzlu; čte se polohou ukazatele Slunce vůči hlavě Draka (`cte`) |
| `zatmeni` | zatmění Slunce a Měsíce | eclipses | ukazatele Slunce a Měsíce stojí oba u uzlů; pole `cte` pojme jen dva prvky, proto se podmínka popisuje v `pozn` |

Délka noci na otočném kotouči zvěrokruhu. Poprvé ji používá
[Fanzagův orloj v Clusone](../examples/clusone-fanzago.yaml):

| `druh` | cs | en | poznámka |
|---|---|---|---|
| `delka-noci` | délka noci (hodiny tmy) | length of the night (hours of darkness) | it. *ore di buio*; pás s počtem hodin tmy na kotouči s kalendářem, čte ho ukazatel Slunce (`cte`) |

**Pole indikace [0.2]:**

| pole | význam |
|---|---|
| `cte: { stupnice, ukazatel }` | rozdílová indikace — údaj dává vzájemná poloha dvou pohyblivých prvků (stáří Měsíce: stupnice na slunečním kotouči, čte ukazatel Měsíce) |
| `nastaveni: rucni` | indikace se staví jen rukou a se strojem není spojena (bez hrany `pohani`); výchozí je `strojem` |
| `cil` | skutečná perioda, kterou má indikace napodobit (např. `"29,5306 d (synodický měsíc)"`) — k porovnání s periodou ze soukolí |

**Popis ciferníku [0.2]** — u `typ: cifernik`: `sablona` (`prstence` · `astrolab` ·
`koncentricky` · `kalendar`) výslovně volí šablonu vrstvy D; `prstence` popisuje ciferník
jako soustředné prstence a kotouče **od okraje ke středu**. Hodnoty `prstence[].druh`:

| `druh` | cs | hlavní pole |
|---|---|---|
| `hodiny` | prstenec hodinových číslic | `cislice` (rimske/arabske), `pocet`, `opakovani`, `nahore`, `smer` (kterým směrem čísla rostou), `znacky`, `hmatniky` |
| `minuty` **[0.3]** | minutové dělení | `pocet` (výchozí 60), `cislovani` (číslo po kolika dílcích, výchozí 5; 0 = bez čísel) |
| `stupne` | dělení zvěrokruhu po stupních | `deleni` (krok ve stupních), `stupnice_zapadu` (stupnice pro nastavení italských hodin) |
| `zverokruh` | pás dvanácti znamení | `nahore` (znamení, které nahoře začíná), `smer` |
| `napis` | nápisy | `texty` (klíč = znamení nebo volný klíč), `hranice` **[0.3]** (kde pole nápisů začínají) |
| `lunace` | stupnice stáří Měsíce 1–29½ | `nosic`, `smer` (kterým směrem čísla rostou) |
| `aspekty` | obrazec aspektů | `nosic` |
| `kotouc` | hladký kotouč | `nosic` |
| `ukazatel` | ukazatel nesený kotoučem | `prvek`, `delka`, `znak` (`slunce` · `mesic`) |
| `rucka` | ručka | `prvek`, `delka` |

**Výstředné prstence [0.3]:** `vystrednost` je vzdálenost středu vnějšího obvodu prstence od
osy otáčení v mm, `vystrednost_uhel` její směr. Vnitřní obvod prstenec sdílí s dalším
prstencem, který na něj navazuje stejným průměrem. Úhly i `hranice` se počítají ve stupních od
počátku stupnice, na kotouči zvěrokruhu od 0° Berana. S `apsidy: true` je směr výstřednosti
apogeum Slunce. Vrstva D prstenec nakreslí v měřítku, vyznačí proti němu kruh soustředný s osou
a přidá vysvětlující schéma se zvětšeným posunem. Příklad:
[Fanzagův orloj v Clusone](../examples/clusone-fanzago.yaml).

Značky v `znacky` mají polohu `u` a druh `druh`. Hodnotám `ukazatel`, `knoflik`,
`dvojity-knoflik` a `bod` odpovídají v anglickém `marks[].kind` hodnoty
`pointer`, `knob`, `double-knob` a `dot`.

Společná pole: `vnejsi`, `vnitrni` (průměry v mm), `pohyb` (`pevny` · `otocny` = stavěný
rukou · `hnany` = poháněný strojem), `nosic` (id ručky/ukazatele, se kterým se prstenec
otáčí), `prvek` (id prvku modelu, který prstenec zobrazuje). Znamení mají slugy `beran`,
`byk`, `blizenci`, `rak`, `lev`, `panna`, `vahy`, `stir`, `strelec`, `kozoroh`, `vodnar`,
`ryby`.

U [hodin Jakuba Čecha](../examples/cech-1525.yaml) nahrazuje `stupnice_zapadu: true`
dělení po 5° nad Blíženci a Rakem. Prstenec stupňů přiléhá k vnějšímu okraji
zvěrokruhu. Má-li číselník několik prstenců stupňů, zapněte tuto volbu na tom,
jehož vnitřní průměr odpovídá vnějšímu průměru zvěrokruhu. Pokud údaj
`vnitrni` chybí, odvodí se z dalšího prstence směrem ke středu.

Vnější řada **C A P A T G** začíná Kozorohem a končí Blíženci.
Vnitřní řada **C L V L S S** běží od Raka ke Střelci opačně a písmena jsou
vzhůru nohama. Nad sebou jsou tak znamení se stejnou dobou západu Slunce.

Podle výkladu Davida Knespla se šipka u 18 nastaví na znamení, ve kterém
stojí Slunce. Dvojitý hmatník u 24 pak na pevném kruhu ukáže hodinu západu.
[Nákres](../render/cech-1525-cifernik.svg) ukazuje jarní rovnodennost.
Slunce je na začátku Berana, šipka uprostřed stupnice pod XII a 24 proti večerní VI.
Poznámka o šipce pod XII se v legendě objeví jen tehdy, když nahoře nad šipkou
u 18 na otočném prstenci skutečně stojí XII na pevném prstenci.

## 7. Konstrukce (`stroj.konstrukce.typ`)

| `typ` | cs (glosář) | en | de |
|---|---|---|---|
| `desky` | plotny / desky | plates | Platinen |
| `klecovy-ram` | klecový rám | birdcage / posted frame | Vogelkäfig-Gestell |
| `flatbed-ram` | flatbed rám | flatbed frame | Flachbett-Gestell |

**Souřadnice a směr os [0.2].** `hridel.poloha` (a `prvek.poloha` u prvků mimo hřídel)
je `[x, y]` v mm: počátek ve středu desky, x doprava, y nahoru. Stranu, ze které se
na desku díváme, udává `konstrukce.pohled`: `zepredu` = od ciferníku (výchozí), `zezadu`
= od zadní desky / víka. Z druhé strany je obraz zrcadlový. Hřídel má `smer: kolma`
(výchozí) nebo `rovnobezna` s deskami; u rovnoběžné udává `azimut` směr osy v rovině
desky (stupně od +x proti směru hodinových ruček) a `vyska` výšku osy nad deskou
u ciferníku v mm.

## 8. Hlavička a ústrojí [0.2]

| pole | hodnoty | význam |
|---|---|---|
| `hlavicka.funkce` | seznam slugů, např. `astronomicke`, `bici`, `budik`, `kalendarni` | co stroj umí; `hlavicka.typ` dál říká provedení (stolní, věžní…) |
| `ustroji.pohon` | `vlastni` (výchozí) · `odvozeny` | `odvozeny` = ústrojí nemá vlastní pohon a bere sílu z jiného (hodinový signál z jicího soukolí) |

**Přehled ústrojí [0.3]:**

| pole | hodnoty | význam |
|---|---|---|
| `ustroji.soubor` | relativní cesta k souboru `.yaml` | kde je ústrojí zapsané podrobně |
| `ustroji.popis` | volný text, např. `"1 ot./h"` | krátký údaj do rámečku přehledu |
| `ustroji.misto` | `[sloupec, řádek]` od nuly | místo v přehledu; bez pole ho určí tok |

## 9. Planetová soukolí, smysl otáčení, jistota [0.3]

| pole | hodnoty | význam |
|---|---|---|
| `hridel.unasec` | id hřídele | hřídel nese rameno otáčející se s touto hřídelí (Hajn 1953 „planetové soukolí“); `perioda`, `smysl` a `pohyb` platí vůči ramenu |
| `hridel.pohyb` | `otacivy` (výchozí) · `pevny` · `kyvavy` | otáčí se · stojí · jen kývá |
| `hridel.smysl` | `po-smeru` · `proti-smeru` | směr otáčení při pohledu podle `konstrukce.pohled` |
| `odkud`, `kam` | `{ soubor, prvek }` | odkaz na prvek v jiném souboru |
| `jistota` | `dolozeno` · `odvozeno` · `predpoklad` · `chybi` | viz níže; u prvku, hřídele, vazby i ústrojí |
| `doklad` | volný text | čím je údaj doložen: předmět, výkres, popis, fotografie, literatura |

| `jistota` | kdy |
|---|---|
| `dolozeno` | pramen nebo předmět údaj přímo ukazuje |
| `odvozeno` | plyne z jiných doložených údajů (výpočet, měření z kresby) |
| `predpoklad` | domněnka autora zápisu |
| `chybi` | součást nebo spojení tam být musí, ale pramen o něm mlčí |

Bez pole `jistota` zápis o spolehlivosti nic neříká. Jistota platí pro celou položku;
nejistý počet zubů dál zapisuje `zuby_nejistota`.

## Zdroj a údržba

Kanonické termíny pocházejí z `horologicka-terminologie/reference/glosar.yaml`.
Při sporu o termín ověřit v Zotero (Špatný 1882 `W6VEJ854`, Sušický 1900 `M2MD5J34`,
Sladkovský 1947 `VIBRCUZT`, Dietzschold 1905 `3BFA92ND`) — ne na retailových webech.
Nové typy přidávat sem **i** s cs/en/de a zdrojem.
