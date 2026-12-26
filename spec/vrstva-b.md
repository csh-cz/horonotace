# Horonotace – vrstva B: lineární zápis

Status: **návrh B/0.1 k připomínkám.** Referenční implementace (kanonizátor i parser):
[tools/terse.py](../tools/terse.py). Vrstvy A, C, D a E popisuje
[horonotace-0.1.md](horonotace-0.1.md).

Anglická varianta odpovídá české. Soukolí `J: Zv>>Bu-96/12-90(>Ru=minuty)/12-Kk30-Ko`
se zapíše `G: Wt>>Dr-96/12-90(>Ha=minutes)/12-Ew30-An`. Přepínač `--lang=en` platí
pro čtení i výpis vrstvy B a výstup YAML z `--parse`. Vstupní YAML se rozpozná podle
klíčů. Viz [specifikaci, §8.6](specifikace.md) pro společnou tabulku zkratek.

## 1. K čemu je

Vrstva B je **jednořádkový zápis celého stroje** – pro psaní rukou, citaci v textu
a rychlé zadání do nástroje. Vychází z tradičního zápisu převodů (`96/12 – 96/12 –
90/12 – 30`) a doplňuje, co v něm chybí: pohon, krok, oscilátor, bicí soukolí,
indikace, větvení a vazby mezi ústrojími.

```
J: Zv>>Bu-96/12-90(>Ru=minuty)/12-80/10-Kk30, Ko, Kr:kotvovy, Ky{2 s}
```

Čte se: *jicí soukolí – závaží pohání buben, na téže hřídeli kolo 96 zubů v záběru
s pastorkem 12; s ním na hřídeli kolo 90, které pohání minutovou ručku a zabírá do
pastorku 12; s ním kolo 80 v záběru s pastorkem 10 a s ním krokové kolo 30 zubů. Kotva má
vlastní hřídel. Krok kotvový, kyvadlo s periodou 2 s.*

Vrstva B je **ztrátová projekce** vrstvy A. Nese topologii, počty zubů a hlavní
upřesnění; nenese identifikátory, poznámky, názvy ani rozměry (viz §9). Zdrojem
pravdy zůstává model (vrstva A).

## 2. Stavba zápisu

```
[flatbed-ram] J: složka, složka; B: složka; astrolab: složka
```

| Část | Zápis | Význam |
|---|---|---|
| konstrukce | `[flatbed-ram]` | `stroj.konstrukce.typ`; nepovinná, jen na začátku |
| sekce | `J: …` | jedno soukolí nebo komplikace; sekce odděluje `;` |
| složka | `Zv>>Bu-96/12` | souvislý řetěz prvků; složky odděluje `,` |

Mezery nemají význam (kromě textu v `"…"` a `{…}`).

### Sekce

| Návěští | Ústrojí (`ustroji.typ`) |
|---|---|
| `J` | jicí soukolí (`soukoli-jdouci`) |
| `B` | bicí soukolí (`soukoli-bici`) |
| `Z` | zvonicí soukolí (`soukoli-zvonici`) |
| `J2`, `B2`, … | druhé a další soukolí téhož typu |
| malými písmeny, např. `astrolab` | komplikace s tímto `id` |

První sekce smí být bez návěští; rozumí se `J`. Prázdná sekce (`B:`) říká jen to,
že stroj takové ústrojí má – stačí pro popis na úrovni blokového schématu.

## 3. Prvek

Prvek je **značka**, za ní nepovinně **počet zubů** a **upřesnění**:

```
Kk30          krokové kolo, 30 zubů
96.minutove   kolo 96 zubů, role „minutové"
Kr:kotvovy    krok, druh kotvový
Ru=minuty     ručka, ukazuje minuty
Ky{2 s}       kyvadlo, perioda 2 s
```

| Upřesnění | Pole modelu | Poznámka |
|---|---|---|
| číslo | `zuby` | hned za značkou |
| `.slovo` | `role` | |
| `:slovo` | `druh` | |
| `=slovo` | `ukazuje` | |
| `{text}` | `perioda` | u oscilátoru perioda prvku, jinak perioda **hřídele** |
| `{+1 d}`, `{-1 d}` | `perioda` a `smysl` hřídele | po směru, proti směru (0.3 návrh) |
| `{0}`, `{~}` | `pohyb` hřídele | stojí, jen kývá; píše se místo periody (0.3 návrh) |
| `@1` | `osa` hřídele | souosé trubky nesou stejné číslo |
| `*1` | `unasec` hřídele | hřídel nese rameno prvku s návěštím `^1` (0.3 návrh) |
| `^1` | – | návěští pro křížový odkaz (§5) |

Hodnota bez uvozovek smí obsahovat písmena, číslice a spojovník, za nímž následuje
malé písmeno (`faze-mesice`). Cokoli jiného patří do uvozovek: `Ru="italské hodiny"`.

Počet zubů nebo chodů musí být kladný. Neznámý počet se vynechá.
Například `Sk` a `Wo` jsou platné, `Sk0` ani `Wo0` platné nejsou.
Nula ve složených závorkách `{0}` nadále značí pevnou hřídel.
Stejná kontrola platí při převodu z YAML. Při neplatném počtu nástroj
`tools/terse.py` ohlásí chybu místo vypsání neplatného řetězce.
S volbou `--check` zkontroluje i zbývající soubory a při chybě skončí
s nenulovým návratovým kódem.

Při převodu do druhého jazyka chrání předpona `x-` vlastní názvy, které by
jinak získaly význam vyhrazeného slova. Českému `J: <worm>3/96` odpovídá
anglické `G: <x-worm>3/96`. České `J: Sk3/96` je anglicky `G: Wo3/96`.
Při převodu zpět se ochranná předpona odstraní. Pokud vlastní název už začíná
na `x-` a základ koliduje, přidá se další předpona. Identifikátory a text
za rovnítkem se nemění.

### Značky

Značka má dvě písmena, velké a malé – jako značky prvků v chemii. Typ, který značku
nemá, se píše celým slugem v lomených závorkách: `<venec>57`.

| Skupina | Značky |
|---|---|
| Pohon | `Zv` závaží · `Bu` buben · `Pe` pero · `Pv` pérovník · `Sn` šnek · `Rs` řetízek šnekový · `Ro` rohatka · `Zp` západka · `Kl` klika · `Ct` natahovací čtyřhran · `Kc` klíček |
| Soukolí | `K` kolo · `P` pastorek · `Cp` cévkový pastorek · `Sk` šroub bez konce (číslo = počet chodů) · `Sg` segment · `Ra` rameno · `Va` vačka · `Vs` vstup · `Vy` výstup (od `Sk` dál 0.3 návrh) |
| Krok | `Kr` krok · `Kk` krokové kolo · `Kn` korunové kolo · `Ki` kolíčkové kolo · `Cy` cylindrové kolo · `Ko` kotva · `Kg` kotva Grahamova · `Kp` kotva páková · `Vr` vřeteno · `Pk` paleta kolíková · `Cl` cylindr · `De` detent · `Pa` paleta |
| Oscilátor | `Ky` kyvadlo · `Li` lihýř · `Fo` foliot · `Se` setrvačka · `Vl` vlásek |
| Bicí | `Za` závěrkové kolo · `Po` počitadlo · `Pc` početník · `St` stupnice · `Sd` srdcovka · `Ps` posůvka · `Vk` vypouštěcí kolo · `Vp` vypouštěcí páka · `Zr` závěrná páka · `Zc` západka početníku · `Sb` sběrací palec · `Ve` větrník · `Kd` kladivo · `Ci` cimbál · `Zn` zvon |
| Ukazovací | `Cf` ciferník · `Ru` ručka · `Sr` soukolí ručiček · `In` indikace |

### Kolo, nebo pastorek?

Kolo a pastorek se obvykle píší **jen počtem zubů**, jak je zvykem: `96/12`. Typ se
pak určí pravidlem:

> Samotné číslo je **pastorek**, pokud je v každém svém záběru menším z obou členů.
> Jinak je to **kolo**.

Kde pravidlo neplatí nebo počet zubů neznáme, píše se typ výslovně: `K59` (kolo
59 zubů v záběru s větším kolem), `P` (pastorek, počet zubů neznámý), `K.hlavni`.

## 4. Vazby

Operátor stojí mezi dvěma prvky a čte se zleva doprava.

| Operátor | Vazba (`vazby.typ`) | Příklad |
|---|---|---|
| `-` | táž hřídel (`hridele.nese`) | `12-96` pastorek a kolo na jedné hřídeli |
| `/` | záběr (`zaber`), hnací/hnaný | `96/12` |
| `>>` | pohon (`pohon`) | `Zv>>Bu` |
| `>` | pohání (`pohani`) | `96>Ru=minuty` |
| `~` | tok (`tok`) | `&J~&astrolab` |
| `!` | spouštění (`spousteni`) | `Vp!Zr` |
| `#` | blokuje (`blokuje`) | `Za:pocitadlo#^3` |
| `+` | spojka (`spojka`, horonotace 0.2 návrh) | `Sn+60.hlavni` šnek unáší hlavní kolo přes rohatku |

Zápis záběru je zároveň **zlomek převodu**: `96/12` zrychluje osmkrát a celkový
převod soukolí je součin zlomků po cestě.

Platí-li mezi dvěma prvky víc vztahů, operátory se píší za sebou: `365->Ru` znamená
*na téže hřídeli a pohání*, `&J~!&B` *tok i spouštění*.

## 5. Větvení a křížové odkazy

Soukolí je graf, ne řetěz. Zápis proto přebírá dva prostředky ze SMILES.

**Větev** se píše do závorek za prvek, ze kterého vychází; začíná operátorem:

```
24(/365->Ru=hvezdy)(/366->Ru=Slunce)/379->Ru=Měsíc
```

V tomto příkladu větvení zabírá jediný pastorek do tří kol. Poslední větev se nezávorkuje.
U pražského orloje níže má každé kolo svůj pastorek.

**Křížový odkaz** spojí prvky, které v řetězu nestojí vedle sebe – jiné sekce, druhý
vstup do téhož prvku, smyčku. Cílový prvek dostane návěští `^1`, odkaz na něj se
píše stejně:

```
J: …-96(!^1)/12-…;  B: …, Vp^1!Zr
```

Kolo 96 v jicím soukolí spouští vypouštěcí páku v bicím soukolí. Odkaz může nést
i operátor `-`: `P(-^1)` je pastorek na téže hřídeli jako prvek `^1`.

## 6. Ústrojí a blokové schéma

Sekce odpovídá ústrojí úrovně 1. Prvky v sekci se do ústrojí řadí **podle typu**:

| Sekce | Prvky pohonu | Krok | Oscilátor | Ručky, ciferník, indikace | Ostatní |
|---|---|---|---|---|---|
| `J` | `pohon-j` | `krok` | `oscilator` | `ukazovaci` | `jdouci` |
| `B`, `Z` | `pohon-b`, `pohon-z` | bicí / zvonicí soukolí | ← | ← | ← |
| komplikace | komplikace | ← | ← | ← | ← |

Běžný tok se nepíše a při čtení se doplní: pohon → soukolí, jicí soukolí → krok →
oscilátor, jicí soukolí → ukazovací ústrojí.

Na ústrojí odkazuje `&` a návěští sekce; dílčí ústrojí jicí sekce `&J.pohon`,
`&J.krok`, `&J.oscilator`, `&J.ukazovaci`. Tak se zapíší vazby na úrovni bloků,
i když kola neznáme:

```
J: 96/12-90/12-Kk30, &J!&B; B:
```

Jicí soukolí spouští bicí; o bicím soukolí víc nevíme.

## 7. Kanonický tvar

Tentýž stroj lze zapsat mnoha způsoby (jiné pořadí větví, jiný začátek řetězu).
Kanonizátor vybírá jediný:

1. **Sekce** v pořadí `J`, `B`, `Z`, pak komplikace podle abecedy.
2. **Složka začíná u zdroje** – u prvku, do něhož v sekci nevede žádná vazba.
   Pořadí složek: pohon, soukolí, krok, oscilátor, bicí prvky, ukazovací prvky;
   při shodě abecedně podle zápisu prvku.
3. **Větve** se řadí od nejkratší; nejdelší pokračuje bez závorek jako hlavní řetěz.
   Při shodě délky rozhoduje abecední pořadí zápisu.
4. **Vazba vede po směru** (hnací → hnaný). Kam se po směru dojít nedá, tam vede
   křížový odkaz.
5. **Čísla** návěští `^n` a os `@n` se přidělují podle pořadí prvního výskytu.
6. Perioda hřídele a `@n` stojí u prvního zapsaného prvku hřídele.
7. Kolo a pastorek se píší samotným číslem, kdykoli to pravidlo z §3 dovolí.
8. Mezery jen za `:` sekce, za `,` a za `;`.

Výstup nezávisí na pořadí položek v YAML. Pořadí v souboru rozhoduje jen mezi
větvemi, jejichž zápis je do písmene stejný.

**Zkrácený tvar** (`--short`) vynechává konstrukci, role a periody hřídelí; hodí se
do běžného textu:

```
J: Zv>>Bu-Ct-Kl-96/12-96(!^1)(>Ru=minuty)/12-90/12-Kk30, Ko, Kr:kotvovy, Ky{2 s}, Cf, Sr>Ru=hodiny;
B: Zv>>Bu-Ct-Kl-96^2/12-84/12-48(!Kd!Ci)/8-Ve, Vp^1!Zr^3#^2, Za:pocitadlo#^3
```

## 8. Gramatika

```
zápis     = [ "[" slug "]" ] sekce { ";" sekce }
sekce     = [ návěští ":" ] [ složka { "," složka } ]
návěští   = ("J" | "B" | "Z") [ číslo ] | slug-komplikace
složka    = řetěz
řetěz     = uzel { "(" vazba řetěz ")" } [ vazba řetěz ]
vazba     = operátor { operátor }
operátor  = "-" | "/" | ">>" | ">" | "~" | "!" | "#" | "+"
uzel      = prvek | "^" číslo | "&" návěští [ "." dílčí ]
dílčí     = "pohon" | "krok" | "oscilator" | "ukazovaci"
prvek     = jádro { upřesnění }
jádro     = číslo | ("K" | "P") [ číslo ] | značka [ číslo ] | "<" slug ">" [ číslo ]
upřesnění = "." hodnota | ":" hodnota | "=" hodnota
          | "{" text "}" | "@" číslo | "*" číslo | "^" číslo
hodnota   = holé-slovo | '"' text '"'
```

`slug` je identifikátor vrstvy A (`[a-z0-9][a-z0-9-]*`), návěští komplikace začíná
písmenem. V `"…"` a `{…}` se znaky `"`, `}` a `\` uvozují zpětným lomítkem.

## 9. Co zápis nenese

Při převodu A → B se ztrácí:

- hlavička (citace), `id` prvků, hřídelí a ústrojí (kromě `id` komplikací),
- `pozn`, `nazev`, `material`, `prumer`, `lano`, `otacky`, `pocet`, `poloha`,
  `umisteni`,
- přírůstky horonotace 0.2 (návrh) kromě vazby `spojka`: `hlavicka.funkce`,
  `konstrukce.pohled`, `ustroji.pohon`, `ozubeni`, `ulozeni`, `zuby_nejistota`,
  rozměry (`roztecny_prumer`, `vnejsi_prumer`, `delka`, `zavity`), `cte`, `nastaveni`,
  `cil`, `sablona` a `prstence` ciferníku, u hřídele `smer`, `azimut`, `vyska`, u vazby
  `druh` (`spojka` i krokový `zaber`), `uhel` a `pres`. Nové typy prvků (`koliky`,
  `hvezdice`, `struna-snekova`, `zarazka-natahu`) se píší výslovně jako `<slug>`;
  vlastní značky zatím nemají.
- přírůstky horonotace 0.3 (návrh) kromě `chody`, `unasec`, `pohyb` a `smysl`:
  `zuby_segmentu`, `odkud`, `kam`, `jistota`, `doklad`, u ústrojí `soubor`, `popis`
  a `misto`. Druh ozubení (`snekove`, `kuzelove`, `vnitrni`) se ztrácí jako ostatní hodnoty
  `ozubeni`. Typy `paka`, `kladka`, `lano` a `hraci-valec` se píší jako `<slug>`.
- pořadí prvků na hřídeli (`nese`).

Při převodu B → A se model **normalizuje**:

- prvky dostanou `id` podle typu (`kolo-1`, `pastorek-2`, …), hřídele `h-1`, …,
- prvky se do ústrojí zařadí podle typu (§6), i když je původní model řadil jinak,
- doplní se běžný tok mezi ústrojími,
- osamocený rotující prvek (kolo, pastorek, buben, závěrkové kolo, větrník, vřeteno, kotva…)
  dostane vlastní hřídel; páky, kyvadlo, ručka či ciferník bez `-` hřídel nemají.

Zaručeno je: `B(A(B(M))) = B(M)` – zápis vygenerovaný z modelu se po přečtení
a novém zápisu nezmění. Typy, počty zubů, role, druhy, vazby mezi prvky i společné
hřídele se zachovají.

## 10. Příklady

Kanonický zápis všech modelů z `examples/` (`python3 tools/terse.py --all`).

**Jednoduchý závažový stroj** – `ukazka-jednoduchy.yaml`

```
[desky] J: Zv>>Bu{8 h}-96.hlavni/12{1 h}-90.minutove(>Ru=minuty)/12-80.mezitimni/10{1 min}-Kk30, Ko, Kr:kotvovy, Ky{2 s}, Sr>Ru=hodiny
```

**Věžní stroj, jicí a bicí soukolí** – `vezni-jici-bici.yaml`

```
[flatbed-ram] J: Zv>>Bu{8 h}-Ct-Kl-96.hlavni/12{1 h}-96.minutove(!^1)(>Ru=minuty)/12-90.mezitimni/12{1 min}-Kk30, Ko, Kr:kotvovy, Ky{2 s}, Cf, Sr>Ru=hodiny;
B: Zv>>Bu-Ct-Kl-96.hlavni^2/12-84/12-48.kolickove(!Kd!Ci)/8-Ve, Vp^1!Zr^3#^2, Za:pocitadlo#^3
```

Regulace bití: minutové kolo spouští vypouštěcí páku (`^1`), ta závěrnou páku (`^3`),
která blokuje hlavní kolo bicího soukolí (`^2`); závěrkové kolo s počitadlem zapisuje
`Za:pocitadlo#^3`.

**Věžní stroj s počitadlem** – `vezni-pocitadlo.yaml`

```
[klecovy-ram] J: Zv{8 h}->>96.hlavni/12{1 h}-90.minutove(>Ru=minuty)/12-80.mezitimni/10{1 min}-Kk30, Ko, Kr:kotvovy, Ky{2 s}, Cf, Sr>Ru=hodiny, &J!&B;
B: Zv-Za:pocitadlo, Ci, Kd, Ve
```

**Italský vřetenový stroj** – `italske-vezni.yaml`

```
[klecovy-ram] J: Zv>>Bu{8 h}-96.hlavni/12{1 h}-96.minutove(>Ru=minuty)/12-84.mezitimni/8-Kn15, Kr:vretenovy, Vr, Li, Cf, In:francouzske-hodiny, Sr>Ru="italské hodiny"
```

**Astroláb (zjednodušený)** – `orloj-astrolab.yaml`

```
J: Pe, &J~&astrolab;
astrolab: 24(/365.hvezdny@1-Ru=hvezdy)-24(/366.slunecni{24 h (sluneční den)}@1-Ru=slunce)-24/379.mesicni@1(/^1)-Ru=mesic;
faze: K59^1->In:faze-mesice
```

**Staroměstský orloj** – `praga-orloj.yaml`

```
[klecovy-ram] J: Zv>>Bu@1^1-112.hlavni/Cp7-72/Cp12-K60/61{1 min}-Ve^2, &J(~!&B)!^3, &J.oscilator(!&staroceske)!^2;
B: Zv>>&B, Ci, Kd, Za:pocitadlo, In:automat;
astrolab: 24(-^1)(/365.hvezdny@2->In:zverokruh=zvěrokruh)-24/366.slunecni{+24 h}@2->Ru=Slunce, 24@1^4/379.mesicni@2^5->Ru=Měsíc, In="Měsíc ve zvěrokruhu";
faze: Sk2{0}/57.venec{-}*5->In:faze-mesice="fáze Měsíce";
kalendar: 365.kalendar^3->In:kalendar=kalendář, Cf;
oprava: 157(-^1)/26-28/169-^4;
staroceske: In:staroceske-hodiny="staročeský čas"
```

Větev `oprava` spojuje závažní hřídel s volnou trubkou měsíčního pastorku.
Odkaz `^4` vede od kola se 169 zuby k pastorku s 24 zuby, který pohání kolo s 379 zuby.

**Orloj podle Táborského (1570)** – `praga-orloj-taborsky.yaml`

```
[klecovy-ram] J: Zv^1->>K.hlavni/K{1 h}-Kk, Li, &J(!^2)!^3;
B: Zv>>K!Kd!Ci;
Z: Zv>>K^3(-!Vp!&B)>Ci;
astro: 365.kalendar^2->In:kalendar="svátky (na „předním kole\")", P(-^1)(/K.ekliptika@1->In:zverokruh=zvěrokruh)(/K.mesic@1->Ru=Měsíc)/K.slunce@1->Ru=Slunce
```

Počty zubů Táborský neuvádí, proto `K` a `P` bez čísla.

**Rozvod se šroubem bez konce (vymyšlený)** – `ukazka-rozvod.yaml`

```
[desky] J: Vs{+1 h}-Ru=minuty^1-24(>^1)/24{1 h}-Sk2/48{+1 d}^2-Vy="denní pohyb", Cf;
tyden: 12(-^2)/84{+7 d}>In:kalendar="den v týdnu"
```

Dvouchodý šroub a kolo 48 (`Sk2/48`) dávají 1 otáčku za den.

**Planetové soukolí (vymyšlené)** – `ukazka-planetova.yaml`

```
[desky] rok: Vs{+1 d}@1^1-Ra->Ru="střední čas", 40.hlavni{0}@1/K20.vlozene{1/2 d}*1/40{1 d}*1-10/50{5 d}*1-16/16{5 d}*1-Sk1/73{+365 d}@1*1^2, Cf;
rovnice: Va:casova-rovnice(-^2)><paka>{~}*1-Sg120/30{~}@1*1>Ru="pravý čas"
```

Rameno `Ra` má návěští `^1`; hřídele s `*1` nese a jejich periody platí vůči němu. Pevné
kolo `40{0}` stojí.

**Přehled stroje z několika souborů (vymyšlený)** – `ukazka-prehled.yaml`

```
J: &J!&B;
B: &B!&figury;
figury:
```

Rozvod a střední čas v zápisu chybějí: zápis zná v jicí sekci jen jedno ukazovací ústrojí
a tok do něj nepíše (§6). Přehled složeného stroje proto patří do modelu a výkresu ústrojí.

## 11. Nástroj

```
python3 tools/terse.py examples/vezni-jici-bici.yaml      # A → B
python3 tools/terse.py --short examples/praga-orloj.yaml  # zkrácený tvar
python3 tools/terse.py --lines examples/praga-orloj.yaml  # každá sekce na řádek
python3 tools/terse.py --parse 'J: 96/12-96/12-90/12-Kk30-Ko'   # B → A (YAML)
python3 tools/terse.py --canon '96/12 - 90/12-Kk30'       # B → kanonický B
python3 tools/terse.py --all                              # všechny příklady
python3 tools/terse.py --check                            # kontrola tam a zpět
```

`--check` u každého příkladu ověří, že zápis je pevným bodem (`B(A(B(M))) = B(M)`),
že zpětně vytvořený model vyhoví JSON Schema a že se zachovaly prvky, vazby
a společné hřídele.

## 12. Otevřené otázky

1. **Značky z češtiny, nebo jazykově neutrální?** Návrh odvozuje značky z českých
   slugů (`Zv`, `Kk`, `Ky`). Anglický čtenář v nich mnemotechniku nenajde.
2. **Samotné číslo pro kolo i pastorek.** Pravidlo z §3 drží tradiční podobu
   `96/12`, ale typ se z něj odvozuje. Alternativa: psát pastorek vždy výslovně
   (`96/P12`).
3. **Co má zápis nést navíc.** Počet cimbálů (`pocet`), otáčky bubnu (`otacky`)
   a hlavička se dnes ztrácejí. Stálo by za to obecné `[klíč=hodnota]`?
4. **Příslušnost k ústrojí.** Prvky se do ústrojí řadí podle typu. Model, který je
   řadí jinak (závaží přímo v bicím soukolí), se po cestě B → A přeskupí.
5. **Označení verze v zápisu.** InChI nese verzi v prefixu; citovaný zápis by ji
   nést měl také (např. `B1:`).
6. **Kanonický tvar a identita stroje.** Pořadí v YAML rozhoduje jen mezi větvemi
   se shodným zápisem. Hash topologie (otázka 5 ve
   [specifikaci 0.1](horonotace-0.1.md)) by měl stavět na tvaru bez upřesnění.
7. **Epicyklická soukolí** zápis zatím neřeší, stejně jako vrstva A.
