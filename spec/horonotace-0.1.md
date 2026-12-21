# Horonotace — specifikace 0.1

Status: **návrh**. Tento dokument popisuje strukturní datový model (vrstva A).

## 1. Architektura vrstev

Horonotace záměrně odděluje reprezentace téhož stroje (poučení z SMILES vs. MOL,
ABC vs. MEI). Jádrem v0.1 je vrstva A (strukturní model); **B** (lineární zápis) je
ve stadiu návrhu ([vrstva-b.md](vrstva-b.md)), **C/D/E** (vykreslení) existují jako prototypy (`render_svg.py`,
`render_dial.py`, `render_front.py`).

| Vrstva | Forma | Role | Stav |
|---|---|---|---|
| **A — strukturní model** | YAML / JSON + JSON Schema | Zdroj pravdy. Graf prvků, hřídelí a vazeb. Validovatelný, počitatelný. | **v0.1 (zde)** |
| **B — lineární zápis** | kompaktní řetězec, např. `96/12-96/12-90/12-Kk30-Ko` | Psaní rukou, vložení do textu, citace. Generuje se z A jedním kanonizátorem. Gramatika: [vrstva-b.md](vrstva-b.md), nástroj `tools/terse.py`. | **návrh B/0.1** |
| **C — elevace soukolí** | SVG (web), symboly dle ISO 3952 + horologické glyfy | Schéma stroje. Generuje se z A. Podoba: **Oechslinova „elevace mezi deskami"** (vodorovné = desky `Platine`, svislice = hřídel, závorka = kolo se zuby, vodorovně = záběr) — viz [docs/oechslin-roegel.md](../docs/oechslin-roegel.md). Prototyp: `tools/render_svg.py`. Sada symbolů komponent: [docs/symboly.md](../docs/symboly.md) + `tools/symboly.py` (list `render/symboly.svg`). | prototyp |
| **D — pohled na číselník** | SVG (web) | Schematický **čelní pohled na ciferník** — jak ukazatele opravdu vypadají (zejm. astronomické hodiny: astroláb s polem den/noc, ekliptika, sluneční/měsíční ručka s fází; kalendárium). Generuje se z indikačních prvků A. Prototyp: `tools/render_dial.py`. | prototyp |
| **E — čelní pohled na soukolí** | SVG (web) | **Čelní pohled na soukolí** — kola jako roztečné kružnice (⌀ ∝ zubům), záběr = dotyk, soustředná kola sdílejí střed. Planární uspořádání hřídelí (obdoba depthing plánu); ortografický doplněk elevace C. Schématický režim z počtů zubů, věrný režim z pole `poloha`. Prototyp: `tools/render_front.py`. | prototyp |

Vrstva A je **graf se smyčkami**, ne strom — soukolí i spřažení jicího a bicího
ústrojí tvoří smyčky.

## 2. Datový model

Dokument má tři části: `horonotace` (verze), `hlavicka` (metadata, citace) a
`stroj` (vlastní mechanismus).

```yaml
horonotace: "0.1"
hlavicka: { … }      # kdo, kde, kdy, typ, inv. č. — viz §2.1
stroj:
  ustroji: [ … ]     # úroveň 1: funkční ústrojí (blokové schéma)
  prvky:   [ … ]     # úroveň 2: kola, pastorky, krok, kyvadlo, cimbály, ručky…
  hridele: [ … ]     # sdílené „nety" — souosé prvky
  vazby:   [ … ]     # hrany: záběr, tok, spouštění, pohon, pohání
  konstrukce: { … }  # typ nosné konstrukce: desky (plotny) / klecový rám / flatbed rám
```

> **Konstrukce ≠ topologie.** Abstraktní graf (`prvky`/`hridele`/`vazby`) je nezávislý
> na typu konstrukce. Hřídele (osy) a záběry existují stejně u plotnového i rámového
> stroje; **typ rámu ovlivňuje jen prostorové vykreslení (vrstva C), ne výpočet
> převodů**. Pozor: **věžní hodiny mají rám** (klecový / flatbed), kola jsou uložena
> v rámových sloupcích a příčníkách — **ne mezi plotnami** jako interiérové stroje.

Stroj se popisuje na **dvou vnořených úrovních**:

- **Úroveň 1 (blokové schéma)** — uzly jsou `ustroji` (pohon, jicí soukolí, krok,
  oscilátor, bicí soukolí, ukazovací ústrojí, komplikace), hrany jsou vazby typu
  `tok` a `spousteni`. Stačí samo o sobě (graceful partial spec à la InChI) — když
  detaily kol neznáme, popíšeme jen ústrojí a tok mezi nimi.
- **Úroveň 2 (kola/pastorky)** — `prvky` se zuby, `hridele` jako sdílené nety a
  `vazby` typu `zaber`. Z toho se počítá převod a počet kmitů.

Každý `prvek` odkazuje svým polem `ustroji` na blok, do něhož patří → obě úrovně
jsou propojené a renderer umí mezi nimi přepínat (rozklik bloku na kola).

### 2.1 Hlavička (citace)

Uspořádaná, oddělená od těla stroje (PGN model) → každý záznam je samostatně
citovatelný.

```yaml
hlavicka:
  nazev: "Věžní hodiny, kostel sv. …"
  autor: "Jan Prokeš ze Sobotky"     # výrobce / firma
  misto: "Sobotka"
  datace: "1868"                      # rok nebo rozsah „1860–1870"
  typ: vezni                          # vezni|stolni|nastenne|skrinove|astronomicke|orloj|jine
  inv: "H-1234"                       # inventární číslo
  sbirka: "Hodinárium ČSH"
  wikidata: Q729370                   # volitelně, pro citaci (plán: i CIDOC-CRM)
  pozn: "…"
```

### 2.2 Prvek (`prvky[]`)

Vše hmotné je typovaný prvek. Společná pole `id`, `typ`; další pole závisí na typu
(model je úmyslně rozšiřitelný — `additionalProperties` povolené).

```yaml
- id: stredni-kolo
  typ: kolo
  role: stredni          # funkční role (volitelně)
  ustroji: jdouci        # příslušnost k bloku úrovně 1
  zuby: 90               # u kol/pastorků
  pozn: "nese minutovou ručku"
```

#### Slovník typů — kanonický v [slovnik-typu.md](slovnik-typu.md)

Řízený slovník `typ`/`role`/`druh` je **ukotvený na hodinářský glosář** (skill
`horologicka-terminologie`, prameny Špatný 1882 / Sušický 1900 / Sladkovský 1947 /
Dietzschold 1905). Plná tabulka cs/en/de viz [slovnik-typu.md](slovnik-typu.md).
Stručně:

**Pohon:** `zavazi`, `buben` (`prumer`,`otacky`,`lano`), `pero`, `perovnik`, `snek`/`zavitek` (fusee), `retizek-snekovy`, `rohatka`, `zapadka`
**Soukolí:** `kolo` (`zuby`, `role`: `hlavni|spodni|minutove|mezitimni|sekundove|kolickove|stridne|hodinove`), `pastorek` (`zuby`), `cevkovy-pastorek`
**Krok:** `krok` (`druh`: `vretenovy|kotvovy|grahamuv|amantuv|robertuv|brocotuv|valeckovy|chronometrovy|volny-kotvovy|hippuv|…` — katalog se symboly [docs/kroky.md](../docs/kroky.md)), `krokove-kolo`, `kotva`, `paleta`
**Oscilátor:** `kyvadlo` (`perioda`, `kompenzace`: `rostove|rtutove|invarove`), `lihyr`/`foliot`, `setrvacka`, `vlasek`
**Bicí:** `zaverka` (závěrkové kolo), `pocitadlo`, `pocetnik` (rack), `stupnice` (snail), `srdcovka`, `posuvka`, `vypousteci-kolo`, `vetrnik`, `kladivko`, `cimbal`/`zvon` (`pocet`)
**Ukazovací / indikace:** `cifernik`, `rucka` (`ukazuje`: `hodiny|minuty|vteriny|datum|mesic|…`), `soukoli-rucek` (kvadratura), `indikace` (`druh`: `kalendar|lunace|faze-mesice|equation|astrolab|tellurium|planetarium|…`)

> Změna proti dřívějšku: německé slugy **`rechen` → `pocetnik`**, **`staffel` → `stupnice`**
> (kanonický český termín z glosáře).

> `druh` u `krok` ať odkazuje na slug katalogu kroků (`/kroky/<slug>`), aby web
> propojil schéma s heslem o daném kroku.

### 2.3 Hřídel (`hridele[]`) — sdílený net

Souosé prvky (kolo + pastorek na téže hřídeli) sdílí hřídel. Záběr pak vzniká
*mezi prvky na různých hřídelích*. Hřídel je první-třídní uzel grafu (SPICE model).

```yaml
- id: h-stredni
  nese: [stredni-kolo, p-treti]    # kola/pastorky na téže ose
  perioda: "1 h"                   # doba 1 otáčky (volitelně; např. minutové kolo)
- id: h-slunce
  osa: os-astrolab                 # soustředné trubky (Stützrohr) sdílí osu →
  nese: [kolo-slunce, rucka-slunce] #   vrstva C je kreslí v jednom sloupci nad sebou
```

Pole `osa` značí **soustředné hřídele** (trubky na společné ose, např. ručky Slunce
/ Měsíce / zvěrokruhu na pražském orloji). Vrstva C je vykreslí jako jeden sloupec.

Volitelné pole `poloha: [x, y]` (mm) udává **skutečnou polohu hřídele v plotně/rámu**.
Použije ji **čelní pohled (vrstva E)** pro věrný depthing plán; bez ní se polohy
hřídelí dopočtou schématicky z počtů zubů. Od 0.2 (návrh) určuje osy a stranu pohledu
`konstrukce.pohled` a věrný plán bere průměry z `roztecny_prumer` / `vnejsi_prumer` (§2.5).

### 2.4 Vazba (`vazby[]`) — hrany

```yaml
- typ: zaber                 # záběr: hnací kolo → hnaný pastorek
  z: stredni-kolo
  do: p-treti
  # prevod = zuby(z)/zuby(do) se dopočítá
```

| `typ` | Význam | `z` → `do` |
|---|---|---|
| `pohon` | pohon roztáčí první kolo | pohon → kolo |
| `zaber` | záběr ozubení | hnací → hnaný (kolo i pastorek) |
| `tok` | tok síly/pohybu mezi ústrojími (úroveň 1) | ústrojí → ústrojí |
| `spousteni` | jicí soukolí spouští bicí; páka uvolní páku (let-off / aktuace) | prvek/ústrojí → prvek/ústrojí |
| `blokuje` | člen zamyká/blokuje druhý (zámek bicího stroje, západka) | páka/kolo → soukolí/prvek |
| `pohani` | soukolí pohání ukazovací prvek | prvek → rucka/indikace |
| `spojka` **[0.2]** | spojení bez záběru (`druh`: `rohatka`, `treci`, `pevna`) | prvek → prvek |

### 2.5 Přírůstky 0.2 (návrh)

Verze **0.2 (návrh)** jen přidává; každý soubor platný pro 0.1 zůstává platný a žádné
existující pole nemění význam. Soubor, který nové prostředky používá, uvádí
`horonotace: "0.2"`. Podnětem byl zápis stolních hodin Jakuba Čecha (1525,
[examples/cech-1525.yaml](../examples/cech-1525.yaml)), který 0.1 neuměl zapsat bez
improvizací. Hodnoty slovníku viz [slovnik-typu.md](slovnik-typu.md) (položky **[0.2]**).

| Kde | Pole / hodnota | Význam |
|---|---|---|
| `hlavicka` | `funkce: [slug, …]` | funkce stroje (např. `astronomicke`, `hodinovy-signal`) |
| `konstrukce` | `pohled: zepredu \| zezadu` | odkud se dívá plán `poloha` (osa x doprava, y nahoru, počátek ve středu desek, mm) |
| `ustroji` | `pohon: vlastni \| odvozeny` | ústrojí bez vlastního pohonu (např. signál poháněný jicím soukolím) |
| prvek | `zuby_nejistota` | ± u počtu zubů |
| prvek | `ozubeni: celni \| pricne \| korunove \| rohatkove \| koliky \| hvezdice` | druh ozubení; `rohatkove` = pilové zuby, které nejsou v záběru |
| prvek | `ulozeni: pevne \| treci \| volne` | jak kolo drží na hřídeli |
| prvek | `roztecny_prumer`, `vnejsi_prumer`, `delka`, `zavity` (čísla, mm) | rozměry pro věrné kreslení |
| prvek | `material`, `poloha: [x, y]` | materiál; poloha prvku mimo hřídel (kladivo, zvon) |
| prvek | nové typy `struna-snekova`, `zarazka-natahu`, `koliky`, `hvezdice`; role `pricne`, `vlozene` | střívková struna šneku, zarážka natahování, kolíky, hvězdice, příčné a vložené kolo |
| indikace | `cte: {stupnice, ukazatel}`, `nastaveni: rucni \| strojem`, `cil` | co indikace čte (stupnice na jednom nosiči, ukazatel na druhém), jak se staví, cílová perioda |
| indikace | `druh: aspekty` | obrazec aspektů (trigon, kvadrát, sextil, opozice) |
| ciferník | `sablona: prstence \| astrolab \| koncentricky \| kalendar` | šablonu vrstvy D určuje model, ne odhad z názvů |
| ciferník | `prstence: [{druh, vnejsi, vnitrni, pohyb, …}]` | prstence od okraje ke středu: hodiny, stupně, zvěrokruh, nápisy, lunace, aspekty, kotouč, ukazatel, ručka |
| prstenec | `vystrednost`, `vystrednost_uhel`, `apsidy: true`; u `napis` také `hranice: [stupně, …]` | **[0.3]** střed prstence mimo osu otáčení (mm a směr), směr je apogeum Slunce; hranice nestejně širokých polí |
| prstenec `stupne` | `stupnice_zapadu: true` | na prstenci přiléhajícím ke zvěrokruhu nahradí stupně nad Blíženci a Rakem dvě řady písmen pro nastavení italských hodin |
| hřídel | `smer: kolma \| rovnobezna`, `azimut`, `vyska` | hřídel rovnoběžná s deskami (např. korunového kola): směr ve stupních od +x, výška nad deskou u ciferníku |
| vazba | `typ: spojka` + `druh: rohatka \| treci \| pevna` | spojení dvou prvků bez záběru (rohatka se západkou, tření, pevně) |
| vazba | `zaber` + `druh: krokovy` | krokový převod (kolík posune hvězdici o jeden paprsek) |
| vazba | `uhel`, `pres` | úhel os záběru (příčné kolo 90°); pružný člen, přes který vede pohon (struna, řetízek) |

Renderery nové údaje využívají takto: **C** kreslí korunové kolo jako krokové kolo
vřetenového kroku s vřetenem a lihýřem, ukazovací soukolí pod ciferníkem za rámem (táž
hřídel je spojena čárkovaně), kroužek u kola drženého třením a čárkovaně krokový převod;
**D** kreslí šablonu `prstence` podle seznamu prstenců v měřítku a s legendou od okraje ke
středu; **E** kreslí věrný plán ze skutečných průměrů, patra (mezi deskami × pod
ciferníkem) v samostatných panelech, hřídel rovnoběžnou s deskami z boku a rohatky, kolíky
a hvězdici odlišně od kol v záběru.

### 2.6 Přírůstky 0.3 (návrh)

Verze **0.3 (návrh)** opět jen přidává: soubory 0.1 a 0.2 platí beze změny a žádné pole
nemění význam. Soubor, který nové prostředky používá, uvádí `horonotace: "0.3"`. Přibyla
planetová soukolí, šroub bez konce, kuželová kola a vnitřní ozubení, členy, které se
neotáčejí dokola (páka, segment, vačka), odkazy mezi soubory a jistota údaje. Hodnoty
slovníku viz [slovnik-typu.md](slovnik-typu.md) (položky **[0.3]**).

| Kde | Pole / hodnota | Význam |
|---|---|---|
| hřídel | `unasec: <id hřídele>` | hřídel nese rameno, které se otáčí s uvedenou hřídelí (planetové soukolí); `perioda`, `smysl` i `pohyb` pak platí **vůči ramenu** |
| hřídel | `pohyb`: `otacivy` · `pevny` · `kyvavy` | otáčí se (výchozí), stojí (pevné kolo), jen kývá (páka, segment) |
| hřídel | `smysl`: `po-smeru` · `proti-smeru` | smysl otáčení při pohledu podle `konstrukce.pohled` |
| prvek | `typ: sroub-bez-konce` + `chody` | šroub bez konce; převod = počet chodů : zuby šnekového kola |
| prvek | `ozubeni`: `snekove` · `kuzelove` · `vnitrni` | šnekové kolo, kuželové kolo, vnitřní ozubení (záběr zachovává smysl otáčení) |
| prvek | `typ: rameno`, `segment`, `vacka`, `paka`, `kladka`, `lano`, `hraci-valec` | rameno planetového soukolí, ozubený segment, vačka, páka, kladka, tažný člen, hrací válec |
| segment | `zuby`, `zuby_segmentu` | `zuby` = počet na celý kruh (aby platil převod), `zuby_segmentu` = kolik jich na segmentu je |
| prvek | `typ: vstup` + `odkud`, `typ: vystup` + `kam` | pohyb z jiného stroje a do jiného stroje; odkaz je `{ soubor, prvek }` s cestou relativní k souboru |
| ústrojí | `soubor`, `popis`, `misto: [sloupec, řádek]` | odkaz na podrobný zápis, krátký údaj a místo v přehledu ústrojí |
| prvek, hřídel, vazba, ústrojí | `jistota`: `dolozeno` · `odvozeno` · `predpoklad` · `chybi`, `doklad` | jak jistý údaj je a čím je doložen (volný text) |
| ciferník | prstenec `druh: minuty`, `pocet`, `cislovani` | minutové dělení; čísla po `cislovani` dílcích (výchozí 5, 0 = bez čísel) |

**Planetové soukolí.** Rameno a kola, která po něm chodí, popisují hřídele, ne zvláštní
druh záběru:

```yaml
hridele:
  - { id: h-rameno, nese: [vstup, rameno], perioda: "1 d", smysl: po-smeru }
  - { id: h-pevna,  nese: [pevne], pohyb: pevny }                  # stojí, kola se po něm odvalují
  - { id: h-rocni,  unasec: h-rameno, nese: [rocni], perioda: "365 d", smysl: po-smeru }
```

Záběr se posuzuje v soustavě ramena (Willisovo pravidlo) a platí *absolutní rychlost =
rychlost vůči ramenu + rychlost ramena*. Roční kolo z příkladu se vůči ramenu otočí za
365 dní, vůči rámu za 365/366 dne. Počítá to `tools/periody.py` v přesných zlomcích;
zároveň hlásí rozpor mezi počty zubů a zapsanou periodou a odkaz, který nikam nevede.

**Meze.** Smysl otáčení za kuželovým a šnekovým záběrem z počtu zubů neplyne, proto se
zapisuje (`smysl`); bez něj má absolutní perioda dvě možné hodnoty. Pohyb kývavých členů
(páka na vačce, segment) se nepočítá. Tvar vačky notace nepopisuje.

**Kreslení.** **C** kreslí rameno jako rám uvnitř desek, který nese své hřídele, pevné
kolo se šrafou a nápisem „stojí", šroub bez konce, kuželová kola, vnitřní ozubení,
segment, páku, vačku a vstup a výstup šipkou s odkazem na soubor; víc soukolí v jednom
stroji řadí vedle sebe. **D** umí minutový prstenec. **E** kreslí rameno jako pruh
a segment jako výseč; záběry pod úhlem 90° rozkládá do roviny, takže poloha kol za nimi
je jen schématická. **Přehled ústrojí** (`tools/render_prehled.py`) je nový výkres úrovně
1: ústrojí jako rámečky, tok a spouštění jako šipky, jistota typem čáry.

Příklady s vymyšlenými počty zubů:
[ukazka-rozvod.yaml](../examples/ukazka-rozvod.yaml),
[ukazka-planetova.yaml](../examples/ukazka-planetova.yaml) a
[ukazka-prehled.yaml](../examples/ukazka-prehled.yaml).

## 3. Co se z modelu počítá

- **Celkový převod** soukolí = součin `zuby(kolo)/zuby(pastorek)` po cestě záběrů
  (Martínek/Řehoř `i = (Z₁/z₁)(Z₂/z₂)…`).
- **Počet kmitů za hodinu** oscilátoru z převodu mezi minutovým a krokovým kolem a
  počtu zubů krokového kola (BHI/Britten vzorec).
- **Indikační poměry** (astronomické): poměr period souosých kol — např. orloj
  365 / 366 / 379 se třemi pastorky a opravou Měsíce. Po vzoru **Oechslina/Roegela** (viz
  [docs/oechslin-roegel.md](../docs/oechslin-roegel.md)) ukládat poměry i periody
  jako **exaktní zlomky** (ne desetinná čísla), se znaménkem = smyslem otáčení;
  u indikace volitelně **cílová astronomická perioda** a dopočtená **chyba/drift**.
- **Epicyklická soukolí**: relativní vs. absolutní rychlost přes vztažnou soustavu
  (unášeč), `V_abs = V_rel + V_carrier`. Počítá je `tools/periody.py` podle polí `unasec`,
  `pohyb` a `smysl` (§2.6).
- **Kontrola konzistence:** každý `zaber` musí spojovat prvky na různých hřídelích;
  každé `id` ve `vazby` musí existovat v `prvky`/`ustroji`/`hridele`. Shodu počtů zubů se
  zapsanými periodami a odkazy mezi soubory kontroluje `tools/periody.py --check`;
  `tools/check.py` její nálezy vypisuje jako upozornění.

## 4. Příklady

- [examples/vezni-pocitadlo.yaml](../examples/vezni-pocitadlo.yaml) — věžní stroj se
  závažovým pohonem, kotvovým krokem, vteřinovým kyvadlem a počitadlovým hodinovým
  bitím; obě úrovně granularity.
- [examples/vezni-jici-bici.yaml](../examples/vezni-jici-bici.yaml) — **typický věžní
  stroj**: flatbed rám, plné **jicí soukolí** (96→96→90→krok. kolo 30, vteřinové
  kyvadlo) i **bicí soukolí** (96→84→kolíčkové 48→větrník, počitadlo 78), spouštění
  bití z jicího stroje, dvě závaží.
- [examples/orloj-astrolab.yaml](../examples/orloj-astrolab.yaml) — zjednodušená
  astronomická indikace s převody 365/366/379 a fází Měsíce.
- [examples/praga-orloj.yaml](../examples/praga-orloj.yaml) — **Staroměstský orloj**:
  zápis ve verzi 0.3 zachycuje tři souosá kola 365/366/379, tři pastorky
  po 24 zubech a opravný převod Měsíce 157 → 26, 28 → 169 z roku 1866.
  Zahrnuje také jicí soukolí, fáze Měsíce, kalendárium a staročeský čas.
- [examples/cremona-torrazzo.yaml](../examples/cremona-torrazzo.yaml) — **orloj na
  Torrazzu v Cremoně** (1583): čtyři soustředné hřídele pro hodiny, Měsíc, Slunce a uzly
  měsíční dráhy, převod ke šroubu bez konce přes zkřížené pastorky, indikace čtené ze
  vzájemné polohy ruček (lunace, drakonický měsíc a rok, zatmění). Počty zubů podle
  Margottiho (2013); hodinový stroj prameny nepopisují (`jistota: chybi`).
- [examples/clusone-fanzago.yaml](../examples/clusone-fanzago.yaml) — **Fanzagův orloj
  v Clusone** (1583): Slunce a Měsíc na společném kuželovém pastorku (57 a 59 zubů),
  zvěrokruh odvozený z Měsíce planetovým soukolím, jehož ramenem je kolo Slunce, ukazatel
  jdoucí proti směru hodinových ruček. Počty zubů podle rukopisného listu z konce
  18. století a výukového panelu z roku 2013; jicí stroj prameny nepopisují.
- [examples/ukazka-rozvod.yaml](../examples/ukazka-rozvod.yaml),
  [examples/ukazka-planetova.yaml](../examples/ukazka-planetova.yaml),
  [examples/ukazka-prehled.yaml](../examples/ukazka-prehled.yaml) — vymyšlené ukázky
  přírůstků 0.3: rozvod s kuželovými koly a šroubem bez konce, planetové soukolí, přehled
  stroje složeného z několika souborů.

## 5. Otevřené otázky pro v0.2

1. Lineární zápis (vrstva B) — návrh gramatiky a kanonizátoru je v [vrstva-b.md](vrstva-b.md);
   otevřené otázky k němu tamtéž (§12).
2. Sada symbolů (vrstva C) — které ISO 3952 glyfy převzít, které horologické dodělat.
3. Epicyklická/planetová soukolí — zápis unášeče a výpočet v přesných zlomcích řeší
   návrh 0.3 (§2.6). Zbývá porovnat spočtenou periodu indikace s polem `cil` (cílová
   perioda) a dopočítat `chyba`. Viz [docs/oechslin-roegel.md](../docs/oechslin-roegel.md).
4. Mapování slovníku na Getty AAT URI a hlavičky na CIDOC-CRM / Wikidata.
5. Identita stroje — kanonický hash topologie (InChIKey analogie) pro deduplikaci.
6. **Konstrukční rám a vykreslení podle typu** — axiální/prostorová reference NENÍ
   univerzálně „deska". Plotnové stroje (interiérové, stolní, astronomické) mají
   **desky** (`Platine`/`Doppelplatine`) → Oechslinova elevace mezi deskami. **Věžní
   stroje** mají naopak **rám** — `klecový rám` (birdcage) nebo `flatbed rám` — kola
   jsou uložena v rámových sloupcích/příčníkách. Model proto nese **typ konstrukce**
   (`stroj.konstrukce.typ`) a vrstva C podle něj volí layout: desková elevace
   (Oechslin) vs. rámové schéma. Dále: axiální rozsah hřídele (mezi kterými
   deskami/příčníky vede) a soustředné `Stützrohr` pro souosé výstupy ručiček. Viz
   [docs/oechslin-roegel.md](../docs/oechslin-roegel.md).
