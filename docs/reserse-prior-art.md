# Rešerše prior-artu: notace pro popis hodinových strojů

> Podklad k návrhu horonotace. Rešerše proběhla ve třech směrech: hodinářská doména
> (web, EN/DE/FR), analogické strojově čitelné notace z jiných oborů, a primární
> literatura v Zotero knihovně ČSH.

## Verdikt

**Formální, strojově čitelná notace pro popis kompletních mechanických hodin
neexistuje.** Existují jen dílčí, vzájemně nepropojené konvence. Jde o reálnou,
neobsazenou mezeru — projekt nekonkuruje zavedenému formalismu, vyplňuje díru.
Žádný akademický článek navrhující formální/ontologickou notaci pro celé strojky
nebyl nalezen; horologické rozšíření CIDOC-CRM neexistuje (potvrzená mezera).

## 1. Co existuje v hodinářské doméně

| Konvence | Co umí | Kde končí |
|---|---|---|
| **Train count** (zuby/leaves, `Z/z`; Hajn 1953 `90—90—80—80 / 14—12—10—10`) | Přesný, počitatelný zápis převodů jdoucího soukolí | Jen aritmetika; každý autor jiné značení; nepokrývá krok/bití/indikace |
| **Beats/hour vzorec** (BHI/Britten/Daniels) | Jediný skutečně kanonický výpočetní artefakt | Výpočet, ne notace |
| **Blokové „skupinové" schéma** (Martínek & Řehoř 1964) | `hnací → soukolí → krok → oscilátor` + ukazovací větev; modulárně i pro bicí/budík/samonatah | Kreslicí konvence, ne kodifikovaná sada značek ani datový formát |
| **Schlagwerk taxonomie** (Schlossscheibe vs. Rechenschlagwerk) | Nejčistší slovník bicích strojů, nese i sémantiku (rack se samočinně koriguje) | Termíny balí chování+mechanismus do jednoho slova → nekomponovatelné |
| **ISO 2203 / ISO 3952** | Standard *kreslení* ozubených kol a kinematických symbolů | Kreslicí norma, ne datový model; bez kroku/bití |
| **ISO 6426 / NIHS / Getty AAT** | Autoritativní termíny; Getty AAT navíc strojově čitelné URI (SKOS/RDF, EN/DE/FR) | Thesaurus, ne model stroje — neřekne, *jak* prvky propojit |
| **Caliber DB** (Ranfft, Grail Watch, 17jewels, PocketWatchDatabase) | ~10–15 společných polí | Próza/HTML, žádné otevřené schéma ani API; Ranfft od 2022 mrtvý |

Astronomické indikace: kvazi-formální jádro je train-count aritmetika —
moon-phase 59zubé kolo (= 2×29,5), pražský orloj tři souosá kola **365 / 366 / 379**
na jednom pastorku (střední sluneční / hvězdný den / střední pohyb Měsíce).
Aproximace poměrů řetězovými zlomky je zavedená *praxe*, ne standard.

## 2. Primární literatura (Zotero ČSH)

Nejblíž formálnímu zápisu jsou jen dva tituly:

- **Martínek & Řehoř 1964, *Základy hodinářství*** (`LXZWE6KE`) — blokové „skupinové"
  schéma toku + algebra převodů `i = (Z₁/z₁)(Z₂/z₂)(Z₃/z₃)`, dělení na I. soukolí
  (krok→minutové kolo) a II. soukolí (hnací→minutový pastorek). **Hlavní předloha
  pro blokovou vrstvu a výpočet převodů.**
- **Hajn 1953, *Základy jemné mechaniky a hodinářství*** (`9MK4QIHS`) — řetězcový
  train-count, teorie záběru.

Vše ostatní (Sušický 1900 `M2MD5J34`, Boukal 1958 `KQVUX5CB`, Dietzschold 1905
`3BFA92ND`, Bassermann-Jordan 1914 `K2ZJJ8PR`) je próza + výpočet + číslované řezy.
Terminologická páteř: **Špatný 1882** (`W6VEJ854`, něm.-čes. slovník — Räderwerk,
Zähnezahl → české ekvivalenty).

## 3. Poučení z analogických notací

Konvergentní doporučení napříč chemií, hudbou, elektronikou a kinematikou:

1. **Dvě/tři vrstvy:** terse lineární forma k psaní (SMILES, ABC, FEN) **i** kanonický
   strukturní model k validaci/výměně (MOL/SDF, MusicXML/MEI). Neslučovat formát,
   který *píšu*, *cituji* a *vykresluji*.
2. **Jeden referenční kanonizátor**, jinak vznikne N dialektů (poučení SMILES vs.
   úspěch jediné implementace InChI).
3. **Graf se smyčkami, ne strom** — soukolí tvoří smyčky; URDF (strom) by selhal.
   Kanonický adjacency kód → test izomorfismu + citovatelné strukturní ID.
4. **Hřídel = sdílený „net", ne hrana** (SPICE: prvek drží terminály, záběr vzniká
   sdílením hřídele). Jeden přirozený datum = pohon/rám (jako SPICE uzel 0).
5. **Vrstvení po typu informace, hlubší vrstvy volitelné** (InChI) — neúplný stroj
   dá validní prefix, který stále sedí na známém soukolí.
6. **Topologie oddělená od kresby** — schéma generovat algoritmicky (Verovio/Mermaid
   model), volitelně dovolit explicitní souřadnice pro historický layout.
7. **Rozšířit existující sadu symbolů** ISO 3952 (linky, klouby, kola, vačky, západky,
   pružiny) — dodělat jen chybějící horologické glyfy (krok, bití).
8. **Povinná uspořádaná hlavička** (PGN Seven Tag Roster) — autor/místo/datace/inv. č.
   oddělené od těla → každý záznam je samostatně citovatelný a napojitelný na katalog.
9. **Citovatelnost přes Wikidata Q-čísla** (Orloj = Q729370) a provenience přes
   **CIDOC-CRM události** (výroba/oprava = `E12`), ne přes vlastní pole.

## 4. Stavební kameny, na nichž horonotace staví

| Potřeba | Nejlepší prior art | Co dodáváme |
|---|---|---|
| Termíny | Špatný 1882, ISO 6426, Getty AAT | Vlastní český slovník (v1), mapování na Getty/Wikidata (později) |
| Topologie soukolí | grafová teorie, train count | Graf prvků + hřídelí + záběrů, počitatelný |
| Funkční dekompozice | blokové schéma Martínek/Řehoř | Vrstva ústrojí + tok/spouštění |
| Bití | Schlagwerk taxonomie | Typovaný prvek `bici-soukoli` + `druh` |
| Citovatelnost | PGN hlavička, Wikidata, CIDOC-CRM | Hlavička stroje, později LOD export |

## Klíčové zdroje (URL)

- Train counting: <http://elgintime.blogspot.com/2013/04/train-counting.html>
- BHI DLC lekce: <https://bhi.co.uk/>
- ISO 2203 (zobrazení kol): <https://www.iso.org/standard/7006.html>
- ISO 3952 (kinematické symboly): <https://www.iso.org/standard/9603.html>
- ISO 6426 (horological vocabulary): <https://www.iso.org/standard/37066.html>
- Getty AAT (krok): <https://vocab.getty.edu/aat/300203656>
- CIDOC-CRM: <https://cidoc-crm.org/>
- Schlagwerk: <https://de.wikipedia.org/wiki/Schlagwerk_(Uhr)>
- Pražský orloj (peer-reviewed simulace): <https://www.mdpi.com/2076-3417/11/9/3989>
- SMILES / InChI / SELFIES; MusicXML / MEI / ABC; SPICE netlist; bond graphs;
  kinematic chain graphs; FEN/PGN; Graphviz DOT / Mermaid / GraphML — viz poučení výše.

## Doplňková rešerše (prosinec 2026)

Cílem bylo ověřit, zda se formálním zápisem celých hodinových strojů někdo zabýval,
a doložit, proč obecné kinematické notace nestačí. Značení: **[ověřeno]** = pramen
otevřen a přečten; **[sekundárně]** = jen katalog, citace nebo cizí shrnutí.

### Historické pokusy o znakový zápis strojů

- **Babbage, C.: On a Method of Expressing by Signs the Action of Machinery.**
  *Phil. Trans. R. Soc. London* 116 (1826), 250–265, doi:10.1098/rstl.1826.0022
  (<https://archive.org/details/philtrans09445034>) **[ověřeno]**. Hlavním příkladem je
  „the common eight day clock“ i s bitím („78 strokes during twelve hours“). Zápis nese
  počty zubů každého kola, pastorku a sektoru a stav pohybu či klidu každé části v cyklu
  („dotted lines imply rest“); zmiňuje „hawk's bill“ (západka početníku) a „gathering
  pallet“ (posůvka). **Nejbližší historický předchůdce horonotace.** Neujal se.
  Podrobný rozbor notace (rozvržení listu, druhy šipek a jejich vztah k vazbám
  horonotace, osmidenní hodiny z tabule IX): [babbage-1826.md](babbage-1826.md).
- **Ceccarelli, M. – Krylov, E.: Early Symbolic Notations for Mechanism Design in the 19th
  Century.** *Advances in Historical Studies* 15 (4), 2026, 286–304,
  doi:10.4236/ahs.2026.154011 **[ověřeno]** — Babbage, Reuleaux, Masi; Babbageův slovník
  znaků hodnotí jako příliš složitý a rychle zapomenutý.
- **Reuleaux, F.: Theoretische Kinematik** (1875; angl. Kennedy 1876), kap. Kinematic
  Notation — symbolický zápis kinematických dvojic včetně západky; krok řadí mezi
  rohatková ústrojí (Gesperre); bicí hodiny rozkládá na soukolí slovně. **[ověřeno jen
  jednou rešerší, citát neověřen druhou kontrolou]** Časování a počítání notace nenese.

### Kinematické normy a formáty

- **ISO 3952-1 až -4** (1981, 1981, 1979, 1984; ISO/TC 10), ČSN EN ISO 3952 (třídicí znak
  01 3226, nahradila ČSN 01 3226:1982). Části 3–4 **[ověřeno, náhled iTeh]**: maltézský
  kříž, rohatka se západkou, spojky, brzdy, řemen, řetěz, šroub, ohebný hřídel,
  setrvačník, dělicí hlava, ložiska, pružiny jen odkazem na ISO 2162. **Žádná značka pro
  krok, kyvadlo, setrvačku, kladivo, zvon, počitadlo, početník, stupnici ani pro
  spouštění a blokování.** Části 1–2 známe jen z obsahu (dvojice, pákové mechanismy,
  třecí a ozubené převody, vačky). Kreslicí norma: počet zubů není povinný údaj, chybí
  čas, události, počítání.
- **ISO 3952 podrobněji (prosinec 2026)** **[ověřeno]**, ukázky ISO 3952-1 a -2 (iTeh),
  ISO OBP/committee.iso.org, katalog ČAS (technicke-normy-csn.cz), plný text GOST 2.770-68
  a GOST 2.703-68 (meganorm.ru):
  - všechny čtyři části v 1. vydání, potvrzeny 2024; jediná změna ISO 3952-1/Amd 1:2002
    (sférická rotační dvojice, koncový efektor robotu). Komise ISO/TC 10, ČSSR hlasovala pro.
  - ČSN EN ISO 3952-1 až 3 (03/1997), -4 (03/1999), třídicí znak 01 3226. Nahradily
    ČSN 01 3226:1982 (= ST SEV 2519-80, tentýž dokument jako GOST 2.770-68).
  - Pravidla kreslení a údaje u značek (počet zubů, modul, římská čísla hřídelí, tloušťky
    čar, rozvinuté schéma) byla v ČSN 01 3225:1981 (= ST SEV 1187-78, GOST 2.703-68);
    zrušena 2002 bez náhrady. Počet zubů je tedy dnes jen zvyklost.
  - Značky: hřídel silná čára; kolo v bočním pohledu tenká úsečka s příčkami na koncích
    (třecí kolo příčka jen z jedné strany); × = pevně na hřídeli; čelní pohled čerchované
    roztečné kružnice. ISO 3952-1 odd. 1 má značky pohybu: pohyb jedním směrem s přestávkou
    (šipka se schodem), kývání (dvojitá šipka). Mechanismus, který přestávky způsobuje,
    značku nemá.
  - GOST 2.770-68 nemá krok, kyvadlo, setrvačku, závaží ani lano; z přerušovaných
    mechanismů jen rohatku a maltézský kříž. V informativní příloze (axonometrie) je
    „fiksator“ a mechanické počítadlo.
  - Tarasov, S. V.: *Pribory vremeni*, Moskva: Mašinostrojenije 1976 **[ověřeno]**: obr. 138
    kreslí soukolí hodin K-2609N značkami GOST s z1–z19, setrvačku, vlásek a kotvu ale
    vlastními obrázky; obr. 78 („kinematické schéma“ nástěnných hodin se závažím) je
    perspektivní kresba.
  - DIN ISO 3952-1 a -2 (1995) platí; použití v německé hodinářské literatuře nenalezeno.
  - Článek ukazuje typický věžní stroj nakreslený podle ISO 3952
    (`tools/obr_kinematicke_schema.py` → `docs/clanek/obr/kinematicke-schema-vezni.svg`).
- **Modelica Standard Library, Rotational** **[ověřeno]** — `IdealGear` má jediný parametr
  `ratio`; žádná komponenta pro krok ani rohatku.
- **URDF** nepřipouští uzavřené kinematické smyčky (Chignoli a kol., *URDF+*,
  arXiv:2411.19753) **[ověřeno]**; **SDFormat** má kloub `gearbox` s jedním číslem
  `gearbox_ratio` **[ověřeno]**.
- Grafy soukolí (Buchsbaum – Freudenstein 1970; Freudenstein 1971; Tsai 2001), VDI 2127,
  VDI 2157, Franke (*Vom Aufbau der Getriebe*, 1943–1958), Wolfova symbolika planetových
  převodů **[sekundárně]** — topologie a spojité převody, bez událostí a stavů.
- Dynamika kroku: Andronov – Vitt – Chajkin, *Teorie kmitů* (1937), kap. III „Theory of the
  Clock“ **[ověřeno, obsah]**; impulsní a hybridní modely vřetenového kroku (Roup,
  Bernstein, Haddad a kol.) **[sekundárně]**. Model bicího ústrojí jako stavového automatu
  či Petriho sítě nenalezen.
- Normu NIHS ani jinou s grafickými značkami pro krok či bicí ústrojí jsme nenašli.

### Hodinářská doména: novější práce

- **Roegel, D.: Astronomical clocks 1735–1796. A companion to Ludwig Oechslin's
  Astronomische Uhren und Welt-Modelle der Priestermechaniker** (rozpracováno, v. 0.18,
  18. 10. 2025, <https://roegeld.github.io/oechslin/>), kap. 1.1.2 a 1.2.2 **[ověřeno]**.
  Oechslinova notace je „almost a cypher for others“ a používá ji jen on sám; Roegel
  navrhuje zápis V^a_b (rychlost hřídele a vůči rámci b v otáčkách za den, Chaslesova
  relace). Postrádá čelní pohled vedle bočního a lepší odlišení soustředných trubek
  („at least two different types of lines“); čelní pohled = naše vrstva E, trubky kreslí
  vrstva C vnořené, různě dlouhé a v barevném stylu různou barvou (ne typem čáry).
  Zmiňuje též Oestmannovu knihu o štrasburském orloji (1993) s rychlostmi
  a Oechslinův popis Faciniho přístroje (1985). Algebra převodů, ne model stroje.
  Doplněno z kap. 1.1–1.2 (prosinec 2026) **[ověřeno]**:
  - Oechslin 1996 = 28 strojů Priestermechaniker + Adamsovo orrery (29 kapitol průvodce);
    většinu rozebral a restauroval, spočítal a změřil zuby, nakreslil, spočítal převody.
    Náklad 550 výtisků, německy, černobíle, drobný tisk tabulí.
  - Pražské stroje v průvodci: Klein, geografické hodiny (c1732–1737), tychonské (1751),
    koperníkovské (1752); Seige, kovové orrery (c1781?), dřevěné orrery (c1785?),
    Weltmaschine (1791).
  - Oechslinova výkresová konvence: kolo = obdélník s vynechanou stranou, z té strany se
    otáčí po směru hodinových ručiček; kola v záběru střídavě; číslují se hřídele
    a trubky, ne kola; vztažné části (rámce) pojmenované. Konvence vznikla asi 1985–1989.
    Výpočty U^c_(a−b) se třemi indexy (Umdrehungen), poprvé tiskem 1985.
  - Roegel: číslo hřídele si vícekrát spletl s počtem zubů → kola pojmenovat; značku z
    (ISO 701) pro pouhý počet zubů odmítá, navrhuje N. Rychlosti v otáčkách/den, kladně
    proti směru hodinových ručiček; pro časové ukazatele zvlášť symbol T.
  - Pro horonotaci: konvence směru otáčení ve vrstvě C chybí (kandidát rozšíření);
    rychlosti ve vztažných částech (epicyklická soukolí planetárií) také chybí.
- **Freeth, T. a kol.: Decoding the ancient Greek astronomical calculator known as the
  Antikythera Mechanism.** *Nature* 444 (2006), 587–591, doi:10.1038/nature05357
  **[ověřeno]** — systematické značení kol písmenem osy a pořadím (b1, e3 …), schematický
  řez s počty zubů „in the style of Price and Wright“. Konvence značení, ne gramatika.
- **Forbus, K. – Nielsen, P. – Faltings, B.: Qualitative spatial reasoning: The CLOCK
  project.** *Artificial Intelligence* 51 (1991), 417–471, doi:10.1016/0004-3702(91)90116-2
  **[ověřeno, citace a stránka QRG]** — kvalitativní simulace mechanických hodin
  z CAD-like popisu dílů; navazuje Faltings – Sun, IJCAI 1993. Geometrie pro simulaci,
  ne dokumentace.
- **Hwang, Z.-H. – Lin, T.-Y. – Yan, H.-S.: Reconstruction designs of an early Chinese
  astronomical clock with a waterwheel steelyard clepsydra.** *Mechanical Sciences* 12
  (2021), 891–911, doi:10.5194/ms-12-891-2021 **[ověřeno]** — zobecněné kinematické
  řetězce s klouby R, P, A, G, T; metoda H.-S. Yana (*Reconstruction Designs of Lost
  Ancient Chinese Machinery*, Springer 2007). Topologie pro hledání variant, bez počtů
  zubů, period a indikací.
- **AHS Turret Clock Group: Turret Clock Database Recording form** (2025,
  <https://tcg.ahsoc.org/>) **[ověřeno]** — typ a materiál rámu, krok, počet hřídelí
  každého soukolí, řízení bití (rack / count wheel), doba chodu; **počty zubů ne**, jen
  „a train count drawing“ jako příloha. McKay, C.: *The Turret Clock Keeper's Handbook*
  (AHS TCG 1998) **[ověřeno]** — slovní typologie rámů. Beeson, *English Church Clocks
  1280–1850* (1971) **[sekundárně]**.
- **Technické muzeum v Brně: databáze Věžní hodinové stroje** (Nekuža 2024,
  doi:10.6157/SDB.2024.02) **[ověřeno]** — 17 strojů, volný text a PDF, bez strukturovaného
  popisu mechanismu. Turmuhren-Datenbank (turmuhren.eu) — obrazový katalog
  **[ověřeno]**.
- Hobby a projektové formáty: GearGoober (`.gear`: `shaft`, `gear … teeth`, `mesh`) —
  čelní soukolí pro výrobu **[ověřeno]**; repliky orlojů s projektovým `clock.yaml`
  **[ověřeno README]**. Bez bicího soukolí, kroku jako prvku a indikací.

### Verdikt doplňkové rešerše

Verdikt výše platí. Formální, strojově čitelný zápis **celého** hodinového stroje
(jicí i bicí soukolí, krok, indikace a jejich vazby, s mírou doloženosti) jsme nenašli.
Nejblíž je Babbageův pokus z roku 1826, který měl časovou osu a počty zubů, ale neujal se;
z novější doby Roegelova algebra rychlostí (výpočet period) a formulář AHS (katalog bez
počtů zubů). Negativní nálezy o národních soupisech (DE, NL, CH, NPÚ), CIDOC-CRM
a Wikidatech jsou výsledkem omezeného webového hledání, ne vyčerpávající rešerše; tištěnou
klasiku (Britten, Rawlings, Gazeley, Bassermann-Jordan, Abeler) jsme v tomto kole
neotevřeli.
