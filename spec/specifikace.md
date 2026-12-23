# Horonotace — notace pro popis hodinových strojů

*Čeština · [English](specification.en.md)*

### Specifikace v0.1 · pracovní návrh k připomínkám

| | |
|---|---|
| **Stav** | Návrh (draft) — k odborné oponentuře |
| **Datum** | 22. 6. 2026 |
| **Autor** | David Knespl (Český spolek horologický) |
| **Určeno** | restaurátorům, muzejníkům, hodinářům a badatelům k připomínkám |
| **Kontakt na připomínky** | viz §13 |

---

## 0. Stručný přehled

**Horonotace** je navrhovaný způsob, jak **jednotně a strojově čitelně zapsat celý
hodinový stroj** — pohon, soukolí, krok, oscilátor, bicí ústrojí, ukazovací prvky —
tak, aby se z téhož zápisu dal:

1. **vykreslit schématický obrázek** stroje (kinematické schéma) i čelní pohled na ciferník,
2. **spočítat** převod, počet kmitů, případně chyba astronomické indikace,
3. **citovat** v odborném textu a ukládat do databáze sbírek.

Cílem je něco jako „notový zápis" nebo „chemický vzorec" pro hodinové stroje:
jednoznačný, úsporný a sdílitelný popis, který dnes **chybí** (§3).

**Co od vás potřebujeme:** projít zejména **terminologii** (§9), **věrnost popisu
konstrukce** (§5–6) a **rozsah** (§2), a říct, co chybí, co je pojmenované nesprávně a
zda byste takový zápis ve své praxi využili. Konkrétní otázky jsou v §12. Úplnou notaci
(slovník, model, příklad) najdete v §8.

---

## 1. Motivace

Hodinové stroje dnes popisujeme buď **volným textem** (nejednotně, nepřevoditelně na
výpočet), nebo **technickým výkresem** (přesný, ale pracný a nečitelný strojově), nebo
**fotografií** (ukáže stav, ne funkci). Pro evidenci sbírek, restaurátorskou
dokumentaci a srovnávací studium chybí **střední vrstva**: stručný formální popis
*funkce a topologie* stroje — co pohání co, kolik má co zubů, jak se odbíjí, co se
ukazuje.

Inspirací jsou zavedené notace z jiných oborů: **SMILES** v chemii (lineární zápis
molekuly), **PGN** v šachu, **MEI/ABC** v hudbě. Všechny oddělují *podstatu* od
*vykreslení* a jsou čitelné člověkem i strojem (reference §14).

## 2. Rozsah — co notace popisuje a co ne

**Pokrývá** (záměrně): **věžní hodiny** (klecový i flatbed rám), **stolní, nástěnné a
skříňové** interiérové stroje (plotnové), **astronomické hodiny a orloje** (astroláb,
kalendárium, planetární indikace).

**Zatím nepokrývá** (mimo rozsah v0.1): kapesní a náramkové hodinky, čistě
elektrické/quartzové stroje, výrobní/dílenské výkresy (tolerance, materiály, kování).

**Dvě úrovně podrobnosti** — popis nemusí být úplný: **bloková úroveň** (jen funkční
ústrojí a tok mezi nimi, když detaily kol neznáme) a **úroveň kol** (jednotlivá kola a
pastorky s počty zubů). Lze popsat jen to, co je doloženo; nedoložené se nevymýšlí.

## 3. Stav poznání — proč to děláme

Rešerše ukázala, že **formální, strojově čitelná notace pro *celý* hodinový stroj
neexistuje**. Existují jen dílčí prostředky:

- **strojní kinematická schémata** — mezinárodní norma **ISO 3952** definuje grafické
  značky pro kinematická schémata mechanismů; v české strojařské praxi „kinematická
  schémata" (Reuleaux, Artoboleckij — reference §14). Řeší obecné mechanismy, ne
  hodinové ústrojí jako celek (krok, bití, astronomická indikace).
- **horologická literatura** popisuje *jednotlivé* aspekty (vzorce pro počet kmitů,
  katalogy kroků) textem a výkresem, ne jednotným formátem.
- **Ludwig Oechslin** používá ve svých knihách (zejm. *Priestermechaniker*, 1996)
  vlastní **grafickou disciplínu** — „elevaci mezi deskami": vodorovné čáry = desky,
  svislice = hřídel, závorka s číslem = kolo se zuby, vodorovně = záběr, pojmenované
  výstupy = indikace. Není to formalismus, spíš důsledná kreslířská konvence.

Horonotace tuto mezeru zaplňuje: spojuje **strojařské kinematické schéma** (ISO 3952)
s **horologickými glyfy** a Oechslinovou elevací do jednotného, počitatelného formátu.
Podrobnosti: [docs/oechslin-roegel.md](../docs/oechslin-roegel.md),
[docs/reserse-prior-art.md](../docs/reserse-prior-art.md).

## 4. Jak je notace uspořádaná — pět vrstev

Záměrně oddělujeme **podstatu** od **vykreslení**. Z jednoho zdrojového popisu se
generuje vše ostatní.

| Vrstva | Co to je | K čemu | Stav |
|---|---|---|---|
| **A — model** | strukturovaný zápis stroje (textový soubor) | zdroj pravdy; počítá se z něj | hotová v0.1 |
| **B — lineární zápis** | krátký řetězec do textu/citace, např. `96/12-96/12-90/12-Kk30-Ko` | psaní rukou, do článku | návrh ([vrstva-b.md](vrstva-b.md)) |
| **C — elevace soukolí** | schématický **boční** obrázek stroje | „jak je stroj poskládaný" (axiálně) | prototyp |
| **D — pohled na ciferník** | schématický **čelní** obrázek číselníku | „co a jak se ukazuje" | prototyp |
| **E — čelní pohled na soukolí** | kola jako **roztečné kružnice** | planární uspořádání hřídelí (depthing) | prototyp |

Vrstvy C a E jsou **dvě ortografické projekce téhož stroje** (z boku a zepředu).

Vrstva A je **graf** (síť), ne strom — soukolí a spřažení jicího a bicího ústrojí
tvoří smyčky. Restaurátor ani muzejník nemusí psát vrstvu A ručně; cílem je pohodlný
formulář/nástroj. Tato specifikace ji popisuje, aby bylo zřejmé, *co všechno* zápis
zachytí.

## 5. Z čeho se popis skládá

Stroj se skládá z pěti druhů údajů:

- **prvky** — vše hmotné: kola, pastorky, krokové kolo, kotva, kyvadlo, bubny, závaží,
  kladiva, cimbály, ručky, páky… Každý má **typ** (z řízeného slovníku, §8.6) a podle
  typu další pole (kolo má `zuby`, buben má `prumer` a `otacky`).
- **hřídele** — *osy*. Souosé prvky (kolo + pastorek na téže ose) sdílejí hřídel; záběr
  vzniká mezi prvky na **různých** hřídelích. Sem patří i **soustředné trubky** (ručky
  Slunce / Měsíce / zvěrokruhu nad sebou).
- **vazby** — *hrany* mezi prvky: záběr ozubení, pohon, tok pohybu, spouštění bití,
  blokování (zámek), pohon ukazatele.
- **ústrojí** — funkční bloky (pohon, jicí soukolí, krok, oscilátor, bicí soukolí,
  ukazovací ústrojí, komplikace).
- **konstrukce** — typ nosné konstrukce: **desky** (plotny), **klecový rám**, **flatbed
  rám**.

> **Důležité rozlišení:** abstraktní síť (prvky–hřídele–vazby) je *nezávislá* na typu
> rámu. Typ konstrukce ovlivňuje **jen prostorové vykreslení**, ne výpočet převodů.
> **Věžní hodiny mají rám** (klecový nebo flatbed), kola jsou uložena v rámových
> sloupcích a příčníkách — **ne mezi plotnami** jako interiérové stroje. Komplikace
> (fáze Měsíce, kalendárium) bývají **na straně ciferníku, mimo rám** — notace to umí
> odlišit.

## 6. Jak číst schéma stroje (vrstva C)

Vrstva C kreslí stroj **z boku** jako kinematické schéma v duchu Oechslinovy elevace:

- **svislá čára = hřídel (osa);** barva odlišuje jednotlivé dráhy / ústrojí.
- **vodorovná úsečka = kolo nebo pastorek;** délka **úměrná počtu zubů**, číslo u
  úsečky = počet zubů.
- **dvě úsečky nad sebou na sousedních hřídelích, které se dotýkají = záběr.**
- **černý čtvereček** na hřídeli = pevné spojení kola s osou.
- **rám** je obdélník kolem soukolí; **čárkovaná dělicí čára** odděluje *stranu
  ciferníku* (komplikace mimo rám).
- **krokové kolo** = úsečka s **pilovými konci** (nebo **tečkami** u kolíčkového
  kroku), nad ním **kotva**, vpravo štítek *krok: <typ>*. Kotva zapsaná na vlastní hřídeli
  stojí vedle něj a spojuje je tečkovaná čára.
- **regulace bití** (páky) se kreslí **přímo u svého kola** (layout „in-situ");
  **čárkovaná hrana se šipkou** = spouštění (šipka míří k tomu, co se spouští),
  **tečkovaná se značkou zámku** = blokování.
- **kladivo a zvon** (cimbál): zvon stojí přímo u hlavy kladiva; spouštění vede od kolíku
  k čepu kladiva a od hlavy kladiva ke zvonu.
- **desky** stroje (bez rámu) jsou dvě vodorovné čáry s popiskem *deska*.
- **natahování** na natahovacím čepu: **čtyřhran + klika + rohatka se západkou**; kreslí se,
  jen když natahování uvádí model.
- dole visí **závaží** na laně z **bubnu**; **kyvadlo** je naznačeno pod krokem.

**Příklad — typický věžní stroj** (jicí + bicí, flatbed rám):

![Elevace věžního stroje](../render/vezni-jici-bici.svg)

Vlevo červené **jicí soukolí** (hnací kolo 96 → minutové 96 → mezilehlé 90 → krokové
kolo 30, vteřinové kyvadlo, kotvový krok), vpravo zelené **bicí soukolí** (96 → 84 →
kolíčkové 48 → větrník, počitadlo). Páky regulace bití sedí u svých kol; nahoře na hnací
hřídeli jicího soukolí natahování klikou (u bicího ho model neuvádí). Počty zubů jsou zde **ilustrativní** pro běžný
stroj 19. století, ale převod jicího soukolí dává reálné vteřinové kyvadlo.

## 7. Pohled na ciferník (vrstva D)

Elevace ukáže *mechaniku*, ne to, **jak indikace vypadá zepředu**. Vrstva D kreslí
schématický čelní pohled. Má tři šablony: **soustředné stupnice** (prsteny hodin,
minut, kalendáře), **stereografický astroláb** (astronomické hodiny) a od verze 0.2
(návrh) **prstence podle modelu** — ciferník popsaný polem `prstence` se kreslí v měřítku
od okraje ke středu. Šablonu volí pole `sablona` ciferníku; bez něj se odhadne z názvů
indikací. V šabloně prstenců mají popisky podklad v barvě prstence, takže dělicí čáry
končí u písmen; obvody prstenců, značky a ručky zůstávají nad nimi.

**Příklad — imaginární italský věžní stroj, koncentrický číselník:**

![Koncentrický italský číselník](../render/italske-vezni-cifernik.svg)

Soustředné stupnice: vnější 24 **italských hodin** (I…XXIV od západu Slunce), střední
12 **francouzských hodin**, vnitřní minutová; dlouhá italská ruka + minutová.

**Astroláb (astronomické hodiny).** Pro astronomické hodiny vrstva D konstruuje astroláb
geometricky správně jako **stereografickou projekci**. Pozor na konvenci: pražský orloj
je promítán **ze severního pólu** (na rozdíl od běžného evropského astrolábu z jižního
pólu) — poloměr kružnice deklinace `r(δ) = r_E·tan(45°+δ/2)`, takže **obratník Raka je
vnější (největší), Kozoroha vnitřní**; ekliptika je excentrická kružnice tečná k oběma
obratníkům a horizont i soumrak (−18°) jsou excentrické kružnice pro danou zeměpisnou
šířku. (Konkrétní existující stroj — např. orloj — zde záměrně neuvádíme jako vzorový
číselník; šablona je obecná.)

## 7b. Čelní pohled na soukolí (vrstva E)

Elevace (C) ukazuje *axiální* skládání, ciferník (D) *čelní indikaci*. Třetí projekce —
**čelní pohled na soukolí** — kreslí kola jako **roztečné kružnice** a ukazuje *planární*
uspořádání hřídelí: kde sedí, jak se kola překrývají. Je to obdoba restaurátorského
**depthing plánu**. Čte se takto:

- **kružnice = kolo** (poloměr ∝ počtu zubů); **soustředná kola sdílejí střed** (hřídel/osa) —
  u astronomických hodin se tak astroláb přirozeně jeví jako soustředné prstence,
- **dotyk dvou kružnic = záběr** (čárkovaná spojnice = osa záběru, kroužek = bod záběru),
- **krokové kolo** má pilový obvod; **pastorek** je malý plný kroužek; **• = hřídel**.

Dva režimy:

- **schématický** (bez nových dat) — polohy hřídelí se dopočtou z počtů zubů (konstantní
  modul; samostatné stroje, např. jicí a bicí, se kreslí pod sebou),
- **věrný (depthing plán)** — když každá ozubená hřídel má pole `poloha: [x, y]` (mm),
  kreslí se podle skutečných změřených poloh a průměrů (`roztecny_prumer`,
  `vnejsi_prumer`; chybí-li, z modulu stroje). Patra stroje (mezi deskami × pod
  ciferníkem) mají vlastní panel ve stejném měřítku; hřídel rovnoběžná s deskami se kreslí
  z boku, rohatky, kolíky a hvězdice jinak než kola v záběru. Renderer vypíše největší
  odchylku dotyku kružnic od osové vzdálenosti.

**Spouštění bití.** Kladivo se natočí podle vazeb `spousteni`: hlava míří ke zvonu,
patka sahá ke kolíku, který ji zvedá, a popisek říká *kladivo (zvedá ho kolík)*. Jediný
kolík stojí na obvodu kola na straně kladiva. Kde se části nedotýkají, vede mezi nimi
čárkovaná šipka spouštění.

**Popisky** se kladou na volné místo mimo ostatní popisky i mimo rameno lihýře, ramena
kladiva a šipky spouštění; podklad v barvě papíru (asi půl em) přeruší obrysy kol
a spojnice, které popiskem procházejí.

**Příklad — věžní stroj (jicí soukolí nahoře, bicí dole):**

![Čelní pohled na soukolí věžního stroje](../render/vezni-jici-bici-front.svg)

Prototyp: `tools/render_front.py`.

### 7c. Styly vykreslení

Vrstvy C, D, E a list symbolů se kreslí ve čtyřech stylech podle účelu: `web` (galerie,
krémový papír), `tisk` (černobílý tisk: tenké bezpatkové písmo, šedé tóny, ústrojí ve
vrstvě E rozlišená i typem čáry), `tisk-barva` (barevný tisk: technický styl s barvami
ústrojí) a `prezentace` (projektor: větší písmo a značky, silné čáry, vysoký kontrast,
bez podružných popisků). Notace ani model se stylem nemění; mění se jen vzhled. Přehled
a příkazy jsou v [README](../README.md#styly-vykreslení), ukázky v
[render/styly/](../render/styly/).

---

## 8. Kompletní notace

Tato kapitola obsahuje **úplný zápis notace**: strukturu souboru, slovník a kompletní
příklad. Formát je textový (YAML), validovaný proti JSON Schema ([schema/](../schema/)).

V jednom souboru používejte český nebo anglický zápis. Například
`{id: a, typ: kolo, zuby: 96}` a `{id: a, type: wheel, teeth: 96}` označují
stejné kolo. Identifikátory, cesty a volné texty se při načtení nepřekládají.
Vazby mezi prvky proto zůstávají stejné. Starší soubory platí dál.

**Vlastní názvy.** Jestliže se vlastní typ při překladu shoduje s vyhrazeným
slovem cílového jazyka, dostane předponu `x-`. Například český vlastní typ
`typ: worm` se třemi zuby zapíšete anglicky jako `type: x-worm` a ve vrstvě B
jako `<x-worm>3`. Naproti tomu `type: worm` a `Wo3` znamenají šroub se třemi
chody. Při zpětném převodu se jedna předpona odebere. Český `x-worm` se tedy
anglicky píše `x-x-worm`. Stejné pravidlo platí v obou směrech pro rozšiřitelné
slovníky, včetně rolí a druhů. Bez střetu zůstává vlastní název beze změny.

**Počty a kontrola.** Počet zubů i chodů musí být kladné celé číslo.
Neznámý počet vynechte, například `Sk` místo `Sk0`. Zápis `{0}` označuje
nehybnou hřídel. Při kontrole YAML určuje schéma jazyk klíčů souboru.
V českém prvku pište `zuby`, v anglickém `teeth`. Klíč z druhého jazyka
nelze použít ani jako doplňkové pole, a to ani při sloučení map YAML.
Pokud jste v českém prvku používali `teeth` pro vlastní údaj, přejmenujte
ho například na `x-teeth`. Vložená data vlastního pole se nepřekládají.

**Nápisy na číselníku.** V mapě `texty` může být klíčem znamení i volný
název. Anglické `texts: {aries: A, beran: B}` se proto převede na české
`texty: {beran: A, x-beran: B}`. Na prstenci u Berana se zobrazí A,
v legendě oba nápisy. Opačným směrem se český volný klíč `aries` zapíše
anglicky jako `x-aries`. Pro opakované předpony platí stejné pravidlo jako
u vlastních typů.

Totéž soukolí zapíšete česky `J: 96/12-90/12-Kk30` a anglicky
`G: 96/12-90/12-Ew30`. Lomítko značí záběr, pomlčka společnou hřídel.
Poslední kolo je krokové. Příkaz
`python3 tools/terse.py --parse "J: 96/12-90/12-Kk30"` vytvoří český YAML.
Pro anglický zápis přidejte `--lang=en` a použijte anglické zkratky.
Editor zobrazuje lineární zápis v jazyce rozhraní. Přehled značek najdete v §8.6.

### 8.1 Struktura souboru

```yaml
horonotace: "0.1"
hlavicka:  { … }     # metadata, citace (§8.2)
stroj:
  konstrukce: { … }  # typ nosné konstrukce
  ustroji: [ … ]     # úroveň 1: funkční bloky
  prvky:   [ … ]     # úroveň 2: kola, pastorky, krok, kyvadlo, cimbály, ručky…
  hridele: [ … ]     # sdílené osy (souosé prvky)
  vazby:   [ … ]     # hrany: záběr, tok, spouštění, blokování, pohon, pohání
```

### 8.2 Hlavička (citace)

```yaml
hlavicka:
  nazev: "Věžní hodiny, kostel sv. …"
  autor: "Jan Prokeš ze Sobotky"   # výrobce / firma
  misto: "Sobotka"
  datace: "1868"                    # rok nebo rozsah „1860–1870"
  typ: vezni                        # vezni|stolni|nastenne|skrinove|astronomicke|orloj|jine
  inv: "H-1234"                     # inventární číslo
  sbirka: "Hodinárium ČSH"
  wikidata: Q729370                 # volitelně (plán: i CIDOC-CRM)
  pozn: "…"
```

### 8.3 Prvek (`prvky[]`)

Vše hmotné je typovaný prvek. Společná pole `id`, `typ`; další pole závisí na typu
(model je rozšiřitelný).

```yaml
- id: stredni-kolo
  typ: kolo
  role: minutove       # funkční role (volitelně)
  ustroji: jdouci      # příslušnost k bloku úrovně 1
  zuby: 96             # u kol/pastorků
  pozn: "nese minutovou ručku"
```

### 8.4 Hřídel (`hridele[]`) — sdílená osa

```yaml
- id: h-stredni
  nese: [p-stredni, stredni-kolo]  # kola/pastorky na téže ose
  perioda: "1 h"                   # doba 1 otáčky (volitelně)
- id: h-slunce
  osa: os-astrolab                 # soustředné trubky (Stützrohr) na společné ose →
  nese: [kolo-slunce, rucka-slunce] #   vrstva C je kreslí v jednom sloupci nad sebou
  poloha: [0, 0]                   # volitelně: skutečná poloha v plotně [x, y] v mm →
                                   #   čelní pohled (vrstva E) ji použije pro věrný depthing plán
```

### 8.5 Vazby (`vazby[]`) — hrany

```yaml
- { typ: zaber, z: stredni-kolo, do: p-treti }   # převod = zuby(z)/zuby(do)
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

### 8.5a Přírůstky 0.2 (návrh)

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

### 8.5b Přírůstky 0.3 (návrh)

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

![Elevace planetového soukolí](../render/ukazka-planetova.svg)

![Přehled ústrojí](../render/ukazka-prehled-ustroji.svg)

### 8.6 Úplný řízený slovník

Hodnoty `typ`/`role`/`druh` jsou **ukotvené na hodinářský glosář** (prameny §14).
Slug je ASCII bez diakritiky; český termín je preferovaný tvar z glosáře.

**Pohon a natahování**

| `typ` | cs | en | de |
|---|---|---|---|
| `zavazi` | závaží | weight | Gewicht |
| `buben` | lanový buben (`prumer`,`otacky`,`lano`) | drum | Trommel |
| `pero` | péro tažné | mainspring | Zugfeder |
| `perovnik` | perovník | mainspring barrel | Federhaus |
| `snek` / `zavitek` | závitek / šnek | fusee | Schnecke |
| `retizek-snekovy` | řetízek šnekový | fusee chain | Schneckenkette |
| `rohatka` | rohatka | ratchet wheel | Sperrad |
| `zapadka` | západka | pawl / click | Sperrklinke |
| `klika` | natahovací klika | winding crank | Aufzugskurbel |
| `natahovaci-ctyrhran` | natahovací čtyřhran | winding square | Aufzugsvierkant |
| `klicek` | natahovací klíček | winding key | Aufzugschlüssel |

**Soukolí** — `kolo` (+ `role`), `pastorek`, `cevkovy-pastorek`

| `role` (u `kolo`) | cs | en | de |
|---|---|---|---|
| `hlavni` | hlavní / hnací kolo | great wheel | Grundrad |
| `spodni` | kolo spodní / hřídelové | barrel wheel | Federhausrad |
| `minutove` | kolo minutové | center wheel | Minutenrad |
| `mezitimni` | kolo mezilehlé | third wheel | Zwischenrad |
| `sekundove` | kolo sekundové | fourth wheel | Sekundenrad |
| `kolickove` | kolíčkové kolo | pin wheel | Hebnägelrad |
| `stridne` | kolo střídné | minute wheel | Wechselrad |
| `hodinove` | kolo hodinové | hour wheel | Stundenrad |

| `typ` | cs | en | de |
|---|---|---|---|
| `pastorek` | pastorek (`zuby` = počet zubů pastorku) | pinion | Trieb |
| `cevkovy-pastorek` | cévkový pastorek | lantern pinion | Laternengetriebe |

**Krok** — `krok` s polem `druh` (typ kroku, tabulka níže). Krok se skládá z
**komponentních symbolů** — typů krokových kol a typů kotev (mapování druh → komponenty
viz [docs/kroky.md](../docs/kroky.md)):

- krokové kolo: `krokove-kolo` (pilové), `korunove-kolo` (crown — vřetenový krok),
  `kolickove-kolo` (kolíčkové — Amant), `cylindrove-kolo`;
- kotva / člen: `kotva` (vratná), `kotva-grahamova` (klidová), `vreteno`, `kotva-pakova`
  (páková), `paleta-kolikova`, `cylindr`, `detent`, `paleta`.

| `druh` | cs | en | de |
|---|---|---|---|
| `vretenovy` | vřetenový krok | verge | Spindelhemmung |
| `kotvovy` | kotvový (vratný) krok | recoil anchor | Hakengang |
| `grahamuv` | Grahamův krok | deadbeat | ruhende Hemmung |
| `amantuv` | Amantův krok | pin-pallet (Amant) | Stiftenhemmung |
| `robertuv` | Robertův krok | Robert | älterer Stiftengang |
| `brocotuv` | Brocotův krok | Brocot | Brocot-Hemmung |
| `valeckovy` | válečkový / cylindrový | cylinder | Zylinderhemmung |
| `chronometrovy` | chronometrový krok | chronometer / detent | Chronometerhemmung |
| `volny-kotvovy` | volný kotvový (pákový) krok | lever | freie Ankerhemmung |
| `hippuv` | Hippův přerušovač | Hipp toggle | Hipp-Hemmung |

**Oscilátor**

| `typ` | cs | en | de |
|---|---|---|---|
| `kyvadlo` | kyvadlo (`perioda`, `kompenzace`: `rostove`/`rtutove`/`invarove`) | pendulum | Pendel |
| `lihyr` / `foliot` | lihýř / foliot | foliot | Waag |
| `setrvacka` | setrvačka | balance | Unruhe |
| `vlasek` | vlásek | hairspring | Spirale |

**Bicí soukolí a regulace** — dva systémy: počitadlové (závěrkové) a rack-and-snail.
Dokumentace [docs/bici-regulace.md](../docs/bici-regulace.md).

| `typ` | cs | en | de |
|---|---|---|---|
| `zaverka` | závěrkové kolo | locking plate | Schloßscheibe |
| `pocitadlo` | počitadlo | count wheel | Schloßscheibe |
| `pocetnik` | početník | rack | Rechen |
| `stupnice` | stupnice | snail | Staffel |
| `srdcovka` | srdcovka | hoop wheel | Herzrad |
| `posuvka` | posůvka | gathering pallet | Schöpfer |
| `vypousteci-kolo` | vypouštěcí kolo | let-off wheel | Auslösescheibe |
| `vypousteci-paka` | vypouštěcí páka | lifting piece | Auslösehebel |
| `zaverna-paka` | závěrná páka | locking-plate detent | Einfallhebel |
| `zapadka-pocetniku` | západka početníku | rack hook | Sperrklinke |
| `sberaci-palec` | sběrací palec (= posůvka) | gathering pallet | Schöpfer |
| `vetrnik` | větrník | fly | Windfang |
| `kladivko` | kladivo | hammer | Hammer |
| `cimbal` / `zvon` | cimbál / zvon (`pocet`) | bell | Glocke |

**Ukazovací ústrojí a indikace**

| `typ` | cs | en | de |
|---|---|---|---|
| `cifernik` | ciferník | dial | Zifferblatt |
| `rucka` | ručka (`ukazuje`: `hodiny`/`minuty`/`vteriny`/`datum`/`mesic`/…) | hand | Zeiger |
| `soukoli-rucek` | kvadratura (převod ručiček) | motion work | Wechselgetriebe |
| `indikace` | indikace (`druh`: `kalendar`/`lunace`/`faze-mesice`/`equation`/`astrolab`/`tellurium`/`planetarium`) | indication | Anzeige |

**Konstrukce** (`stroj.konstrukce.typ`)

| `typ` | cs | en | de |
|---|---|---|---|
| `desky` | plotny / desky | plates | Platinen |
| `klecovy-ram` | klecový rám | birdcage / posted frame | Vogelkäfig-Gestell |
| `flatbed-ram` | flatbed rám | flatbed frame | Flachbett-Gestell |

**Zkratky lineárního zápisu (B) a typy v YAML (A)**

Jicí, bicí a zvonicí soukolí značíme česky `J:`, `B:`, `Z:` a anglicky
`G:`, `S:`, `C:`. Například `&J.pohon` a `&G.drive` odkazují na stejné ústrojí.
Operátory, čísla, odkazy a periody se nemění. Za tečkou je role, za dvojtečkou
druh a za rovnítkem volný text, například `96.minutove(>Ru=minuty)/12-Kk30`.
Typ bez zkratky uzavřete do lomených závorek, například `<paka>` nebo `<lever>`.

| YAML (CS) | B (CS) | YAML (EN) | B (EN) |
|---|---|---|---|
| `kolo` | `K` | `wheel` | `W` |
| `pastorek` | `P` | `pinion` | `P` |
| `zavazi` | `Zv` | `weight` | `Wt` |
| `buben` | `Bu` | `drum` | `Dr` |
| `pero` | `Pe` | `mainspring` | `Ms` |
| `perovnik` | `Pv` | `barrel` | `Ba` |
| `snek` | `Sn` | `fusee` | `Fu` |
| `retizek-snekovy` | `Rs` | `fusee-chain` | `Fc` |
| `rohatka` | `Ro` | `ratchet` | `Rt` |
| `zapadka` | `Zp` | `click` | `Ck` |
| `klika` | `Kl` | `crank` | `Cr` |
| `natahovaci-ctyrhran` | `Ct` | `winding-square` | `Ws` |
| `klicek` | `Kc` | `key` | `Ke` |
| `cevkovy-pastorek` | `Cp` | `lantern-pinion` | `Lp` |
| `krok` | `Kr` | `escapement` | `Es` |
| `krokove-kolo` | `Kk` | `escape-wheel` | `Ew` |
| `korunove-kolo` | `Kn` | `crown-wheel` | `Cw` |
| `kolickove-kolo` | `Ki` | `pin-wheel` | `Pw` |
| `cylindrove-kolo` | `Cy` | `cylinder-wheel` | `Yw` |
| `kotva` | `Ko` | `anchor` | `An` |
| `kotva-grahamova` | `Kg` | `deadbeat-anchor` | `Da` |
| `kotva-pakova` | `Kp` | `lever-anchor` | `La` |
| `vreteno` | `Vr` | `verge` | `Vg` |
| `paleta-kolikova` | `Pk` | `pin-pallet` | `Pp` |
| `cylindr` | `Cl` | `cylinder` | `Yl` |
| `detent` | `De` | `detent` | `De` |
| `paleta` | `Pa` | `pallet` | `Pa` |
| `kyvadlo` | `Ky` | `pendulum` | `Pd` |
| `lihyr` | `Li` | `balance-bar` | `Bb` |
| `foliot` | `Fo` | `foliot` | `Fo` |
| `setrvacka` | `Se` | `balance` | `Bl` |
| `vlasek` | `Vl` | `hairspring` | `Hs` |
| `zaverka` | `Za` | `locking-plate` | `Lk` |
| `pocitadlo` | `Po` | `count-wheel` | `Co` |
| `pocetnik` | `Pc` | `rack` | `Rk` |
| `stupnice` | `St` | `snail` | `Sl` |
| `srdcovka` | `Sd` | `hoop-wheel` | `Hw` |
| `posuvka` | `Ps` | `gathering-pallet` | `Gp` |
| `vypousteci-kolo` | `Vk` | `let-off-wheel` | `Lw` |
| `vypousteci-paka` | `Vp` | `lifting-piece` | `Lt` |
| `zaverna-paka` | `Zr` | `locking-lever` | `Ll` |
| `zapadka-pocetniku` | `Zc` | `rack-hook` | `Rh` |
| `sberaci-palec` | `Sb` | `gathering-pin` | `Gi` |
| `vetrnik` | `Ve` | `fly` | `Fl` |
| `kladivko` | `Kd` | `hammer` | `Hm` |
| `cimbal` | `Ci` | `chime-bell` | `Cb` |
| `zvon` | `Zn` | `bell` | `Be` |
| `cifernik` | `Cf` | `dial` | `Di` |
| `rucka` | `Ru` | `hand` | `Ha` |
| `soukoli-rucek` | `Sr` | `motion-work` | `Mw` |
| `indikace` | `In` | `indication` | `In` |
| `sroub-bez-konce` | `Sk` | `worm` | `Wo` |
| `vstup` | `Vs` | `input` | `Ip` |
| `vystup` | `Vy` | `output` | `Op` |
| `rameno` | `Ra` | `arm` | `Ar` |
| `segment` | `Sg` | `sector` | `Sc` |
| `vacka` | `Va` | `cam` | `Ca` |

### 8.7 Kompletní příklad — jednoduchý závažový stroj s krokem

Minimální, ale úplný zápis: závažový pohon s bubnem, jicí soukolí,
kotvový krok, vteřinové kyvadlo, minutová a hodinová ručka.

```yaml
horonotace: "0.1"
hlavicka:
  nazev: "Ukázkový jicí stroj"
  typ: nastenne
  datace: "ilustrativní"
stroj:
  konstrukce: { typ: desky, material: "mosaz" }
  ustroji:
    - { id: pohon,     typ: pohon,         nazev: "Závažový pohon" }
    - { id: jdouci,    typ: soukoli-jdouci, nazev: "Jicí soukolí" }
    - { id: krok,      typ: krok,          nazev: "Krok" }
    - { id: oscilator, typ: oscilator,     nazev: "Kyvadlo" }
    - { id: ukazovaci, typ: ukazovaci,     nazev: "Ručky" }
  prvky:
    - { id: zavazi, typ: zavazi, ustroji: pohon }
    - { id: buben,  typ: buben,  ustroji: pohon, prumer: "40 mm", otacky: 6, lano: "struna" }
    - { id: hlavni-kolo, typ: kolo, role: hlavni,   ustroji: jdouci, zuby: 96 }
    - { id: p-stredni,   typ: pastorek,             ustroji: jdouci, zuby: 12 }
    - { id: stredni-kolo, typ: kolo, role: minutove, ustroji: jdouci, zuby: 90 }
    - { id: p-treti,     typ: pastorek,             ustroji: jdouci, zuby: 12 }
    - { id: treti-kolo,  typ: kolo, role: mezitimni, ustroji: jdouci, zuby: 80 }
    - { id: p-krokove,   typ: pastorek,             ustroji: jdouci, zuby: 10 }
    - { id: krokove-kolo, typ: krokove-kolo, ustroji: krok, zuby: 30 }
    - { id: kotva,    typ: kotva,  ustroji: krok }
    - { id: krok-typ, typ: krok,   druh: kotvovy, ustroji: krok }
    - { id: kyvadlo,  typ: kyvadlo, ustroji: oscilator, perioda: "2 s" }
    - { id: rucka-m,  typ: rucka, ukazuje: minuty,  ustroji: ukazovaci }
    - { id: rucka-h,  typ: rucka, ukazuje: hodiny,  ustroji: ukazovaci }
    - { id: kvadratura, typ: soukoli-rucek, ustroji: ukazovaci }
  hridele:
    - { id: h-barrel,  nese: [buben, hlavni-kolo], perioda: "8 h" }
    - { id: h-stredni, nese: [p-stredni, stredni-kolo], perioda: "1 h" }
    - { id: h-treti,   nese: [p-treti, treti-kolo] }
    - { id: h-krokove, nese: [p-krokove, krokove-kolo], perioda: "1 min" }
    - { id: h-kotva,   nese: [kotva] }
  vazby:
    - { typ: pohon, z: zavazi, do: buben }
    - { typ: zaber, z: hlavni-kolo, do: p-stredni }   # 96/12 = 8
    - { typ: zaber, z: stredni-kolo, do: p-treti }    # 90/12 = 7,5
    - { typ: zaber, z: treti-kolo, do: p-krokove }    # 80/10 = 8; 7,5 × 8 = 60 ot./h
    - { typ: tok,    z: jdouci, do: krok }
    - { typ: tok,    z: krok,   do: oscilator }
    - { typ: pohani, z: stredni-kolo, do: rucka-m }
    - { typ: pohani, z: kvadratura,   do: rucka-h }
```

Z tohoto zápisu se spočítá převod i počet kmitů (§11), vykreslí elevace (vrstva C) i
ručky (vrstva D). Spustitelná podoba: [examples/ukazka-jednoduchy.yaml](../examples/ukazka-jednoduchy.yaml)
→ [render/ukazka-jednoduchy.svg](../render/ukazka-jednoduchy.svg). Větší, doložené
příklady viz §10 a [examples/](../examples/).

---

## 9. Katalog komponent (symboly)

Ke každému typu existuje schématický **symbol**. Úplný list (48 symbolů):

![List symbolů](../render/symboly.svg)

Krok se ve schématech **neskládá ze samostatných obrázků každého typu**, ale z
komponentních symbolů — **typů krokových kol** (pilové `krokove-kolo`, korunové
`korunove-kolo` pro vřetenový krok s lihýřem, kolíčkové `kolickove-kolo` pro Amantův
krok, cylindrové) a **typů kotev** (vratná, klidová Graham, vřeteno, páková, kolíková
paleta, cylindr, detent). Mapování `druh` → komponenty viz [docs/kroky.md](../docs/kroky.md).

Dokumentace: [docs/symboly.md](../docs/symboly.md), [docs/kroky.md](../docs/kroky.md),
[docs/bici-regulace.md](../docs/bici-regulace.md).

## 10. Podrobný příklad — soukolí Staroměstského orloje

[Zápis YAML](../examples/praga-orloj.yaml) a [3D model](../gallery.html?example=praga-orloj&layer=3D)
zachycují hlavní stroj po opravě z roku 1866. Při pohledu z náměstí se tři kola
o průměru 116 cm překrývají. Každé má vlastní pastorek s 24 zuby a otáčí se jinou rychlostí.

- **Zvěrokruh** na plné hřídeli má 365 zubů, **Slunce** na prostřední trubce 366.
  Oba pastorky jsou pevné na závažní hřídeli, která se otočí 15,25krát za den.
- **Měsíc** na vnější trubce má 379 zubů. Kolo se 157 zuby pohání dvojici
  spojených pastorků na spodním čepu. První má 26 zubů, druhý 28. Ten zabírá
  do kola se 169 zuby na volné trubce, která nese i měsíční pastorek.
  Poměr (157 × 28) / (26 × 169) zrychluje pastorek o necelých 0,046 %.
  Ručka oběhne číselník za 24 h 50 min 28 s a zvěrokruh za 27,321685 dne.
- **Fáze Měsíce** ukazuje polostříbřená koule. Závaží drží dvouchodý šroub
  ve stálém směru. Při jedné otáčce ručky se vůči ní věnec s 57 zuby pootočí
  o dva zuby. Cyklus trvá 29,498868 dne.
- **Jicí soukolí** vede přes záběry 112 → 7, 72 → 12 a 60 → 61 k větrníku.
  Božkův chronometr jej uvolní jednou za minutu. Poslední hnací kolo má podle
  [Erbenovy rovnice](https://orloj.eu/download/rkp.3412_Erben.pdf#page=30) 60 zubů,
  ve slovním popisu je uvedeno 72.

![Elevace pražského orloje](../render/praga-orloj.svg)

[Čelní pohled](../render/praga-orloj-front.svg) odděluje oba stupně
[opravy Měsíce](https://orloj.eu/download/rkp.3412_Erben.pdf#page=32).
Rozteče os a roztečné průměry jsou ilustrativní. Na [číselníku](../render/praga-orloj-cifernik.svg)
je vedle astrolábu také kalendárium s kolem o 365 zubech.

Historickou variantu (stav 16. století, čtyři „strany" podle Táborského *Zprávy o orloji*
1570 a Listu purkmistra 1410) zachycuje
[examples/praga-orloj-taborsky.yaml](../examples/praga-orloj-taborsky.yaml) — ukázka, jak
notace unese i zápis podle archivního pramene, kde autor počty zubů většinou neuvádí.

## 11. Co se z modelu spočítá

- **celkový převod** soukolí = součin poměrů zubů po cestě záběrů
  (`i = (Z₁/z₁)(Z₂/z₂)…`),
- **počet kmitů za hodinu** oscilátoru z převodu mezi minutovým a krokovým kolem a
  počtu zubů krokového kola,
- **délka chodu / čas** z průměru bubnu, počtu otáček a dráhy závaží,
- **astronomické poměry a chyba** — periody se ukládají jako **přesné zlomky** se
  smyslem otáčení; u indikace volitelně cílová astronomická perioda a dopočtený
  **drift** (po vzoru Oechslinovy dokumentační praxe, §14),
- **periody všech hřídelí** včetně planetových soukolí, vůči ramenu i vůči rámu
  (`tools/periody.py`, §8.5b); rozpor s periodou zapsanou v modelu se ohlásí.

## 12. Otázky k připomínkám

Prosíme zejména o názor na:

1. **Terminologie** — jsou české termíny správné a v souladu s vaší praxí? Co je
   pojmenované špatně? (zejm. §8.6: regulace bití, natahování)
2. **Věrnost konstrukce** — vystihuje rozlišení *desky / klecový rám / flatbed rám* a
   *strana ciferníku mimo rám* realitu věžních i interiérových strojů?
3. **Rozsah** — chybí celá skupina komponent (repetice, hrací stroj, automatické
   figury, rovnice času, sekundové zastavení…)?
4. **Granularita** — je dvojí úroveň (blok / kola) dost, nebo potřebujete jemnější
   (čepy, ložiska, materiály) pro restaurátorskou dokumentaci?
5. **Čitelnost schématu** (vrstva C) — je elevace srozumitelná? Co byste kreslili jinak?
6. **Využití** — dovedete si představit nasazení pro evidenci sbírky, restaurátorskou
   zprávu nebo srovnávací studii? Co by muselo přibýt?
7. **Identifikace stroje** — jaké údaje v hlavičce (výrobce, datace, inv. č., sbírka,
   lokace) jsou nezbytné?

## 13. Jak připomínkovat

Připomínky prosím k jednotlivým bodům s odkazem na číslo kapitoly, ideálně s příkladem
z konkrétního stroje (i fotka/náčrt pomůže); terminologické s uvedením pramene nebo
regionálního úzu.

Kanály pro připomínky:

- **GitHub Issues**: <https://github.com/csh-cz/horonotace/issues> (preferováno — u každé
  připomínky číslo kapitoly),
- kontakt: David Knespl, Český spolek horologický.

Zdrojový repozitář (model, schéma, příklady, renderery): <https://github.com/csh-cz/horonotace>.

## 14. Reference

### Inspirace — notace v jiných oborech

- Weininger, D. (1988): *SMILES, a Chemical Language and Information System.* Journal of
  Chemical Information and Computer Sciences 28(1), 31–36.
- *Portable Game Notation (PGN)* — Edwards, S. J. (1994): Standard specifikace zápisu
  šachových partií.
- *Music Encoding Initiative (MEI)*, music-encoding.org; *ABC notation* (Chris Walshaw).

### Strojní kinematická schémata (klasické)

- **ISO 3952-1 až -4**: *Kinematic diagrams — Graphical symbols* (1. vyd. 1981).
  Mezinárodní norma grafických značek pro kinematická schémata mechanismů.
- Reuleaux, F. (1875): *Theoretische Kinematik. Grundzüge einer Theorie des
  Maschinenwesens.* Vieweg, Braunschweig.
- Artoboleckij, I. I. (1975–1980): *Mechanisms in Modern Engineering Design.* Mir,
  Moskva (katalog kinematických schémat mechanismů).

### Grafická elevace soukolí — hlavní inspirace

- **Oechslin, L. (1996): *Astronomische Uhren und Welt-Modelle der Priestermechaniker
  im 18. Jahrhundert.*** — vzor „elevace mezi deskami" (svislice = hřídel, závorka =
  kolo se zuby, vodorovně = záběr, pojmenované výstupy = indikace). Hlavní inspirace pro
  vrstvu C. Interní rozbor: [docs/oechslin-roegel.md](../docs/oechslin-roegel.md).

### Horologická terminologie a konstrukce (česká a německá)

- Špatný, F. (1882): *Německo-český slovník pro hodináře a pouzdráře hodinářské.*
  (digitální kopie MZK)
- Sušický, V. R. (1900): *Hodinářství. Pro praktickou potřebu hodinářů a škol odborných.*
- Sladkovský, J. (1947): *Učebnice odborné nauky hodinářské.* (zejm. bicí soukolí)
- Hajn, M. (1953): *Základy jemné mechaniky a hodinářství.*
- Martínek, Z. & Řehoř, J. (1964): *Základy hodinářství.* (vzor blokové granularity)
- Dietzschold, C. (1905): *Die Hemmungen der Uhren.* archive.org (kroky / Hemmungen)
- Další period prameny v glosáři skillu `horologicka-terminologie`: Saunier (1887),
  Gros (1913), Šumavský (1851).

### Pražský orloj (příklad §10)

- Horský, Z. & Procházka, E. (1964): *Pražský orloj* (počty zubů astrolábu).
- orloj.eu — popis soukolí a indikací.

### Metadatové standardy (plán, v0.2)

- Getty AAT (Art & Architecture Thesaurus), Wikidata, CIDOC-CRM — mapování slovníku a
  hlavičky pro muzejní evidenci.

---

*Tento dokument je pracovní návrh verze 0.1 a bude se podle připomínek měnit. Děkujeme
za čas věnovaný oponentuře.*
