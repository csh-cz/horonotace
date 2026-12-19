# Horonotace pro macOS · fáze 2

19. 12. 2026 · [Návrh](navrh-macos-aplikace.md) · [Sestavení a kontrola](macos-faze-1.md#sestavení-a-kontrola)

## Vyzkoušení u stroje

1. Zvolte **Soubor → Ze šablony → vezni-jici-bici**. Pod náhledem přepněte
   z **Lineárního zápisu** na **Výpočty**. Jicí soukolí má převod 480,
   krokové kolo vykoná jednu otáčku za minutu a vychází 3 600 kyvů za hodinu.
   Osm otáček bubnu po osmi hodinách dává 64 hodin chodu. U bicího bubnu
   známe počet otáček, ale nemáme údaj, za jak dlouho je vykoná.
2. Klepněte na hlavní kolo jicího soukolí v elevaci. Osnova přejde na jeho
   ústrojí a formulář ukáže řádek **hlavni-kolo-j**. Jestliže už jste v seznamu
   **Prvky**, zůstanete v něm. V obou případech se seznam posune k vybranému kolu.
3. Vyberte ve formuláři **p-krokove** a přepněte na **Čelní**. Zvýrazní se
   pastorek uvnitř krokového kola. Při překryvu má přednost obvod kola.
   Mezi dvěma blízkými souosými kružnicemi vybíráte tu bližší.
   Kde se čáry kol na různých osách přímo překrývají, klepněte kousek
   vedle průsečíku na obvod požadovaného kola.
   Když kreslicí program zobrazí více kol jedinou kružnicí, opakovaným
   klepnutím je vystřídáte. U Čechových hodin tak vyberete kola D a G.
   V obou pohledech lze vybrat i šest kolíků v záběru s hvězdicí (`kolicky-b`).
4. Tužkou u **hlavni-kolo-j** otevřete úpravy. Změňte 96 zubů na 97.
   Výpočty ukážou 7 275/2 kyvů za hodinu a upozorní na nesoulad se zadanými
   periodami. Dokud řádek upravujete, nelze z náhledu přejít na jiný prvek.
   **Zrušit** vrátí původní hodnoty, **Použít** potvrdí změnu.

Výpočty se do YAML neukládají. Upozornění na nesoulad period nebrání exportu
platného výkresu. Náhled používá samostatnou vrstvu pro výběr nad obrázkem SVG.
Její souřadnice pocházejí přímo z kreslicích programů. V SVG, PDF ani PNG
zvýraznění není. Číselník a přehled ústrojí nemají výběr kol.

## Co znamenají výsledky

[Kalkulačka](../tools/vypocty.py) používá [výpočet period](../tools/periody.py).
Čte jen otevřený model. Neotevírá soubory uvedené v odkazech ani nehledá čísla
v poznámkách. U odhadů počítá s uvedenou hodnotou, bez šíření nejistot.

Pokud model obsahuje `jistota: predpoklad` u prvku, hřídele, vazby nebo
ústrojí, zobrazí se u výsledků jedno společné upozornění na odhady.
Stejné upozornění vyvolá i `zuby_nejistota` u prvku. Platí pro celý model
a neoznačuje jednotlivé výsledky. U přehledu bez výpočtů se nezobrazuje.

| Údaj | Výpočet a meze |
|---|---|
| Převod záběru | Počet otáček hnaného kola na jednu otáčku hnacího. U dvojice 90 a 12 zubů je to 90/12 = 15/2. U šroubu se místo zubů použijí `chody`. |
| Celkový převod | Součin poměrů od vstupu k výstupu po směru vazeb `zaber` a `spojka`. Větve se počítají zvlášť. Neúplná cesta, více vstupů do téže hřídele, cyklus, kývavý pohyb nebo unášeč nedávají jednoduchý součin. |
| Doba otáčky | Základem je zadaná `perioda` hřídele, přednost mají vstupy. Výpočet používá přesné zlomky. U planetových soukolí rozlišuje pohyb vůči rámu a vůči ramenu. U šikmé osy na ramenu jediná absolutní perioda chybí. |
| Kyvy za hodinu | Dvojnásobek počtu zubů krokového nebo korunového kola krát jeho otáčky za hodinu. Používá se pro uvedený kotvový, Grahamův, Brocotův, vřetenový nebo foliotový krok ve stejném ústrojí. U neznámého kroku se hodnota nedoplňuje. |
| Doba chodu | Kladný počet `otacky` za celý chod krát doba jedné otáčky. Pokud je u šneku uveden jen počet závitů drážky, výsledek platí při využití celé drážky. Ze závitů samotného pera se doba chodu neurčuje. |

Celkový převod sleduje přenos pohybu mezi hřídelemi. Spojka mezi dvěma
prvky na téže hřídeli převod nemění. Spojka mezi různými hřídelemi přenáší
při chodu pohyb v poměru 1 : 1.

### Volné uložení

U prvku s `ulozeni: volne` popisuje `nese` jeho umístění. Samotné uložení
na hřídeli neurčuje jeho otáčky. Volný pastorek se může otáčet i na stojící
hřídeli. Pokud zabírá do dvou kol, funguje jako mezikolo. Pokud ho s kolem
pevně spojeným s hřídelí spojuje `spojka`, otáčí se za chodu společně.
Uložení `treci` přenáší za chodu pohyb a dovoluje ruční nastavení.

Dvě kola na téže hřídeli nemohou být navzájem v záběru ani při volném
uložení. Spojka mezi dvěma volnými koly přenáší pohyb mezi nimi. Sama
o sobě je nespojí s jejich nosnými hřídelemi. Shodné označení `osa` slouží
ke společnému vykreslení souosých hřídelí a výpočet neovlivní.

Volné kolo na konci jedné větve může mít ložisko na vstupní nebo výstupní
hřídeli jiného soukolí. Při výpočtu celkového převodu se proto posuzuje
ústrojí volného kola a ústrojí prvku, kterým sledovaná větev začíná nebo
končí. Pokud patří do různých ústrojí, volné kolo převod této větve neovlivní.

Vstup může být určen přímo pohonem nebo vstupním prvkem, výstup například
větrníkem, krokovým kolem či výstupním prvkem. Rozhoduje, zda se příslušný
prvek otáčí s hřídelí. Pokud nelze samostatný začátek či konec doložit
a údaj `ustroji` chybí nebo je u obou prvků stejný, výpočet převod
sporného úseku vynechá.

U [Čechových hodin](../examples/cech-1525.yaml) má šnek vlastní čep
`h-snek`. Údaj `ulozeni: pevne` se vztahuje k tomuto čepu. Vůči souosé
hřídeli hlavního kola `h-hlavni` se šnek otáčí volně. Za chodu je spojuje
rohatka se západkou. Při využití celé drážky tak vychází 48 hodin chodu.
Ve starší kopii příkladu s `ulozeni: volne` u šneku změňte toto pole na
`pevne`, pokud má šnek přebírat pohyb vlastního čepu.

### Časové údaje

Bez časového údaje lze určit převod, ale samotné počty zubů neurčují rychlost
stroje. Pomlčka znamená, že pro danou hřídel nelze dobu otáčky odvodit.
U hřídele na unášeči platí zadaná perioda vůči ramenu. Buben se šesti
otáčkami po dvou hodinách tedy dává 12 hodin chodu, i když rychlost ramena
neznáme. V takovém případě se u bubnu zobrazí pomlčka jen u doby otáčky vůči rámu.

Na společném ramenu lze stejným způsobem dopočítat celý převod. Když kolo
s 24 zuby vykoná vůči ramenu jednu otáčku za dvě hodiny, hnané kolo s 12 zuby
se otočí za hodinu. Šest otáček bubnu na hnané hřídeli tedy znamená šest hodin
chodu. I bez údaje o rychlosti ramena lze zkontrolovat, jestli zadané periody
obou hřídelí souhlasí s počty zubů.

U vnořených ramen se při výpočtu relativní rychlosti společný pohyb vyruší.
Stačí znát pohyby obou kol vůči jejich nejbližšímu společnému unášeči.
Bez rychlosti tohoto unášeče vůči rámu zůstanou absolutní periody neznámé.

Směr otáčení stačí zadat na kterékoli hřídeli propojené běžnými záběry na
společném ramenu. Vnější záběr směr obrací, vnitřní ho zachovává. To platí
i bez údaje o počtu zubů. V takovém případě lze odhalit neslučitelné směry,
ale ze záběru nelze dopočítat převod ani chybějící periodu.
Pokud se mezikolo odvaluje po středovém kole, určuje jeho směr pohyb
středového kola vůči ramenu. Tento směr se přenese i přes mezikolo
bez známé rychlosti.
Při výběru výchozí periody mají přednost vstupy,
pak hřídele blíže pevnému rámu a hnací kola. Při shodě rozhodne pořadí ID.
U šnekového a kuželového převodu nelze ze samotných počtů zubů určit směr.
Pokud připadá v úvahu více dob otáčky, výpočty nabídnou všechny odlišné
hodnoty. Platí to i pro dobu chodu a počet kyvů odvozené z místní rychlosti.
Směr vůči ramenu lze upřesnit polem `smysl`.

Směr ramena a směr kola vůči němu se zadávají samostatně. V [testovacím
modelu](../tools/fixtures/carrier.yaml) roztáčí rameno kuželový převod.
Rameno se otočí jednou za den, ale neznáme směr. Kolo A se vůči ramenu otáčí
po směru hodinových ruček jednou za dvě hodiny. Vůči rámu tak vykoná
12 + 1 nebo 12 − 1 otáček za den. Doba otáčky je tedy 24/13 nebo 24/11 hodiny.
Zadáním směru na hřídeli `h-rameno` vyberete jednu z obou možností.

Jakmile se tentýž pohyb promítne do více záběrů, musí mít v celé variantě
stejný směr. Zadaná perioda nebo směr hnaného kola tak může určit i pohyb
ramena. U složitých soukolí může počet kombinací rychle růst. Pokud by při
jednom výpočtu bylo nutné spojit více než 4 096 variant, editor požádá
o doplnění směru otáčení. Nesouvisející soukolí se posuzují odděleně.

Kola v záběru musejí ležet na různých hřídelích. Při chybě se místo výsledků
zobrazí identifikátory obou kol a společné hřídele. Po opravě se výpočty obnoví.
Kyvy za hodinu se počítají jen tehdy, když mají krokové kolo a popis kroku
vyplněné stejné `ustroji`. Bez přiřazení zůstane druh kroku neznámý.

Počty zubů a chodů musejí být kladná celá čísla. Zápisy `96` a `96.0` dávají
stejný výpočet, lineární zápis i výkres včetně oblastí výběru. Původní zápis
v YAML se tím nemění.

U `ukazka-jednoduchy` vychází pro `h-stredni` 45 minut, u `vezni-pocitadlo`
90 minut. Oba příklady uvádějí hodinu. Jde o dvě známá upozornění z `check.py`.

Ve webovém editoru rozbalte pod YAML položku **Výpočty**. V příkazové řádce
spusťte z kořene repozitáře například

```sh
python3 tools/vypocty.py examples/cech-1525.yaml
python3 tools/vypocty.py --lang en examples/vezni-jici-bici.yaml
python3 tools/periody.py --check examples/*.yaml
python3 tools/test_vypocty.py
```

Příkaz `periody.py --check` kontroluje také odkazy mezi soubory.
Všechny vstupy `odkud` v kontrolovaném modelu musejí současně vyhovět
jedné volbě směrů v každém ze zúčastněných souborů. Stejné ID hřídele
v různých souborech neznamená společný směr. O tom, zda dvě cesty označují
tentýž soubor, rozhoduje souborový systém. Kontrola se omezuje na přímé
odkazy a při překročení hranice 4 096 kombinací požádá o upřesnění směru.
Při spuštění nad všemi příklady vrátí kvůli dvěma výše uvedeným nesouladům
návratový kód 1.

## Měření

Apple M3 Max, macOS 26.5.2, Xcode 26.6, Python 3.12.11. Porovnali jsme
výchozí revizi `d2509c9` a fázi 2 se stejným interpretem připraveným pro aplikaci.
Po jednom zahřívacím volání jsme sedmkrát měřili `api.render(text, "E")`
pomocí `time.perf_counter()`. Text už byl v paměti. Časy zahrnují čtení YAML
a vytvoření českého SVG ve stylu web.

| Čelní pohled | Medián před úpravou | Medián po úpravě |
|---|---:|---:|
| `cech-1525` | 1 143,69 ms | 42,75 ms |
| `vezni-pocitadlo` | 4,52 ms | 4,52 ms |

Nejvíc času zabíralo opakované měření vzdálenosti popisků od obrysů součástí.
Kreslicí program teď předem vyřadí vzdálené mnohoúhelníky. Místa s odkazovou
čarou zkouší teprve tehdy, když přímé umístění popisku nevyšlo. Pořadí
preferovaných míst zůstalo stejné.

V sestavení Release s místním podpisem zabírá aplikace na disku 47 MiB.
Při pěti startech (`tests/benchmark.py --runs 5`) byl medián od spuštění procesu
po dekódování první elevace `vezni-pocitadlo` ve WebKitu **353 ms**.
V běžícím jádře trvaly u Čechových hodin elevace 24,31 ms, číselník 18,88 ms
a čelní pohled 44,20 ms včetně přípravy oblastí výběru. Časy kreslení nezahrnují
prodlevu 220 ms při psaní ani zobrazení ve WebKitu.

## Ověření

- Porovnání s výchozí revizí pokrylo 11 příkladů, dva pohledy C a E, pět stylů
  a dva jazyky. Všech 220 SVG bylo bajtově shodných. `check.py` potvrdil také
  shodu všech 103 publikovaných SVG a platnost 11 příkladů.
- V okně SwiftUI jsme ověřili oba směry výběru a zachování výběru po přepnutí
  pohledu. Automatické testy WebKitu kontrolují překryvy a souosá kola,
  zprávy starého náhledu, rozpracovaný řádek a oddělení výběru od tisku.
- Prošly testy dokumentů a záloh, formuláře, YAML, podpisu, SVG, PNG a PDF.
  Chromium ověřilo výpočty v Pyodide, reakci na úpravu i chybný YAML, galerii
  v obou jazycích a obsah všech tří formátů stažených z editoru.

### Regrese po review

- [Testy výpočtů a kreslení](../tools/test_vypocty.py) pokrývají obě pořadí
  hřídelí i neznámou periodu ramena. V upraveném modelu `ukazka-planetova`
  bez záběru `kuzel-b → kuzel-c` a bez určení směru ročního kola vycházejí
  365/366 a 365/364 dne. Po zadání směru zůstane jen odpovídající hodnota.
- [Test WebKitu](../app/macos/tests/PreviewTests.swift) klepá na skutečný
  obvod společné kružnice D a G. I po změně roztečného průměru kola G
  z 94 na 93,8 mm se výběr střídá. Test kontroluje také zvýraznění kolíků.
- Při obsazeném místě pro dlouhý popisek šneku kreslicí program dopočítá
  počátek odkazové čáry i pro náhradní polohu. Výkres se po bajtech shoduje
  s výchozí revizí. [Webový test](../app/macos/tests/run_web_editor.py)
  kontroluje také stažené SVG a prostor pro úpravy YAML se zavřenými
  i otevřenými výpočty při 667 × 375, 720 × 430, 844 × 390 a 390 × 844 px.

### Regrese po druhém review

- U dvou kol na ramenu, které se otočí jednou za den, určuje směr hnaného
  kola i směr hnacího. V testu vychází pro hnací kolo vůči rámu 24/11 hodiny
  v obou pořadích hřídelí. U dvou větví se vzájemně neslučitelnými směry
  hlásí rozpor i `periody.py --check`.
- V přibaleném jádře jsme ověřili celkem 60 uspořádání hřídelí a záběrů
  tří zkušebních modelů. Ve webovém editoru jsme zopakovali také výpočet
  bez periody ramena a kontrolu dvou krokových kol bez přiřazeného ústrojí.
- U všech 11 příkladů jsme porovnali zápis počtů jako celých čísel a se
  zakončením `.0`. Shodují se výpočty, lineární zápis, SVG vrstev C a E
  i oblasti výběru. Chromium navíc porovnalo stažené čelní pohledy Čechových
  hodin s počtem kolíků zadaným jako `6` a `6.0`.

### Regrese po třetím review

- U kuželově poháněného ramena ověřujeme oba směry místního otáčení i obě
  pořadí hřídelí. Kontrola odkazů mezi soubory v `periody.py` přijme každou
  z přípustných period. Při nesouladu vypíše obě.
- Stejný model zkoušíme ve formuláři i v Chromiu s Pyodide. Po doplnění směru
  ramena zbude jediná absolutní perioda každého kola. U kola B chybí počet
  zubů, přesto oba editory upozorní na neslučitelný směr vnějšího záběru.
- U Čechových hodin test WebKitu rozlišuje kolo K od kolíků B a kolíčkové
  kolo od signálního kola. Při třech velikostech náhledu kontroluje souosé
  kružnice po jednom stupni, celkem ve 4 320 bodech. V místě křížení obrysů
  různých os kontroluje pořadí souosých kol. Zvlášť ověřuje kliknutí na pravý
  okraj každé kružnice a na všech šest kolíků.

### Regrese po čtvrtém review

Tři společné modely ověřují výpočet v nástrojích, ve formuláři aplikace
i ve webovém editoru s Pyodide.

- U [vnořených ramen](../tools/fixtures/nested.yaml) vychází pro poslední
  hřídel 24 + 12 ± 1, tedy 35 nebo 37 otáček za den. Kontrola odkazů přijme
  obě odpovídající periody 288/7 a 1 440/37 minuty. Odmítne 24/13 hodiny,
  což je možná perioda předchozí hřídele. Test střídá všech 24 pořadí hřídelí
  i oba směry každého pohybu.
- Při [odvalování po pevném kole](../tools/fixtures/rolling.yaml) se stejným
  počtem zubů se kolo vůči ramenu otáčí stejnou rychlostí a stejným směrem
  jako rameno vůči rámu. Za den se vůči rámu otočí dvakrát. Perioda je
  vždy 12 hodin, i když směr ramena ani místní periodu kola nezadáme.
- V [uzavřeném soukolí](../tools/fixtures/cycle.yaml) mají hřídele B a C
  shodný směr. Vnější záběr mezi nimi je vyloučený i bez počtu zubů kola B.
  Kontrola ohlásí rozpor ve všech šesti pořadích záběrů. S vnitřním záběrem
  je směr správný. Další test odlišuje klid soukolí vůči ramenu od pohybu
  přeneseného kuželovým převodem.

### Regrese po pátém review

- V [modelu s pohyblivým středovým kolem](../tools/fixtures/moving-sun.yaml)
  se rameno otočí jednou za den po směru hodinových ruček. Středové kolo
  se otočí dvakrát za den, ale jeho směr neznáme. Při shodném počtu zubů
  se tak kolo A vůči rámu buď neotáčí, nebo se otočí čtyřikrát za den.
  Zadaná perioda 8 hodin vůči ramenu vyloučí první možnost. Zbývá **6 hodin**
  vůči rámu. Výpočet prověřujeme pro oba směry ramena a 36 kombinací rychlostí
  a počtů zubů. V samostatném soukolí bez unášeče zůstává jedna referenční
  hřídel pro určení vzájemných směrů.
- V [modelu s chybějícím počtem zubů](../tools/fixtures/rolling-pair.yaml)
  pohání kolo A vnějším záběrem kolo B. Směr B určuje opačný směr A
  a tím i směr ramena, protože se A odvaluje po pevném kole. Kolo B vykoná
  vůči ramenu dvě otáčky za den a rameno jednu v opačném směru. Vůči rámu
  tedy B vykoná **jednu otáčku za den**. Po zadání neslučitelného směru
  ramena dostaneme upozornění i bez počtu zubů. Vnitřní záběr naopak směr
  zachovává.

Oba modely ověřují testy nástrojů, formuláře i webového editoru. Kontrola
odkazů mezi soubory přijme jen přípustné periody. Výpisy period všech 11
publikovaných příkladů se shodují s předchozí revizí `a5c8573`.

### Regrese po šestém review

- V [soukolí s mezikolem](../tools/fixtures/idler.yaml) neznáme počet zubů
  ani periodu kola A. Vůči ramenu se A otáčí stejným směrem jako rameno
  vůči rámu. Při vnějším záběru se B otočí vůči ramenu dvakrát denně
  opačným směrem. Po započtení jedné otáčky ramena vychází vůči rámu
  jen **1 den**. Při vnitřním záběru se rychlosti sečtou a vyjde **8 hodin**.
  Perioda A zůstává neznámá. Při samostatném ověření dalo všech 720 pořadí
  hřídelí a záběrů v každé ze šesti variant očekávaný výsledek.
- U [vnořených ramen](../tools/fixtures/nested.yaml) připouští kontrola
  dvou vstupů z kol A a B dvojice rychlostí **13 a 37** nebo **11 a 35**
  otáček za den. Dvojici 13 a 35 odmítne, protože vyžaduje dva opačné směry
  téhož ramena. Stejně odmítne požadavek na 11 a 13 otáček téhož kola.
  Testy střídají pořadí odkazů, různé zápisy cesty ke stejnému souboru
  i dva nezávislé soubory a ověřují také společný směr v cílovém souboru.

Výpisy period všech 11 publikovaných příkladů se shodují s revizí `3d08127`.

### Regrese po sedmém review

- V [modelu bubnu na vnořeném ramenu](../tools/fixtures/nested-drum.yaml)
  stojí středové kolo s 24 zuby vůči vnějšímu ramenu. Vnitřní rameno se
  vůči vnějšímu otočí jednou za dvě hodiny. Kolo s 12 zuby na hřídeli
  bubnu proto vykoná vůči vnitřnímu ramenu jednu otáčku za hodinu.
  Šest otáček dá **6 hodin chodu**. Zadání periody 4 hodiny vyvolá upozornění
  i při neznámé rychlosti vnějšího ramena. Příkaz `periody.py --check`
  v takovém případě vrátí 1. Samostatná zkouška původního modelu z review
  potvrdila výsledek ve čtyřech variantách po 240 pořadích hřídelí a záběrů.
- Kontrola vstupů `odkud` rozpozná tentýž soubor přes pevný i symbolický
  odkaz. Na svazku, který nerozlišuje velikost písmen, musejí také vstupy
  z `nested.yaml` a `NESTED.yaml` vyhovovat stejné volbě směrů. Dvě samostatné
  kopie mohou pracovat s různými směry, i když mají stejný obsah.

Výpisy period všech 11 publikovaných příkladů se shodují s revizí `d64c631`.

### Regrese po osmém review

- U [Čechových hodin](../examples/cech-1525.yaml) ukazují výpočty také převod
  `h-snek → h-signal`. Rohatka spojuje dvě hřídele, následují záběry
  60/10 a 36/36. Celkem tedy vychází **1 × 60/10 × 36/36 = 6**. Pevná
  spojka kolíkového kola a kolíku na hřídeli signálu už tuto větev neskryje.
- U [věžních hodin](../examples/vezni-jici-bici.yaml) zůstávají převody
  jicího a bicího soukolí **480 a 336** i po přidání pevné spojky na první,
  prostřední nebo poslední hřídeli jicího soukolí. Testy kontrolují oba
  směry zápisu spojky. Při skutečném cyklu, druhém vstupu nebo chybějícím
  zdroji se celkový převod dotčené větve nadále neuvádí.

Při porovnání výstupů `vypocty.py` pro všech 11 příkladů v češtině i angličtině
oproti revizi `8e6d6b6` přibyl jen řádek převodu hodinového signálu.

### Regrese po devátém review

V kopii příkladu `vezni-jici-bici` jsme ponechali jedinou zadanou periodu
hřídele, osm hodin u `h-barrel-j`. Postupně jsme jako předpoklad označili
hlavní kolo, tuto hřídel, první záběr a celé jicí soukolí. Aplikace,
webový editor i příkazová řádka ve všech čtyřech případech upozornily
na odhad. Výsledky zůstaly stejné, **64 hodin chodu a 3 600 kyvů za hodinu**.

Regresní testy kontrolují i souběh více odhadů, návrat k doloženému údaji
ve formuláři a odstranění předpokladu v živém editoru.

### Číselník Jakuba Čecha a stupnice italského času

V [příkladu z roku 1525](../examples/cech-1525.yaml) ukazují dvě řady písmen
nad Blíženci a Rakem polohy pro nastavení italských hodin. Výklad stupnice
popisuje [slovník typů](../spec/slovnik-typu.md).

V testovací kopii jsme rozdělili prstenec stupňů na dvě pásma o průměrech
195/189 a 189/175 mm. Vnější si ponechá dělení po 10°. Na vnitřním se při
zapnutí `stupnice_zapadu` zobrazí dvanáct písmen. Výsledek je stejný,
i když se vnitřní průměr 175 mm odvodí ze zvěrokruhu. Špičky ukazatelů
Slunce a Měsíce zůstávají na jeho okraji.

Po změně horního znamení z Raka na Lva ve formuláři nebo po odstranění šipky
u 18 v editoru zůstává stupnice viditelná. Z legendy zmizí údaj o šipce pod
horní XII. Testy kontrolují i obnovení původního nastavení a stažené SVG.

### Ověření oprav v PR č. 4

- V [příkladu věžních hodin](../examples/vezni-jici-bici.yaml) jsme ponechali
  jen osmihodinovou periodu hřídele bubnu a změnili uložení pastorku
  `p-stredni` na `volne`. Výpočet už neuvádí převod 480 ani 3 600 kyvů
  za hodinu. Převod bicího soukolí zůstává 336. Po přidání pevné spojky
  ke kolu `stredni-kolo` se obě hodnoty obnoví. Při výpočtu od kroku
  přes volný pastorek nelze odvodit dobu chodu bubnu.
- Při přímém záběru téhož volného pastorku do pastorku třetí hřídele
  dostáváme převod 60 a 450 kyvů za hodinu i na pevné prostřední hřídeli.
  Výstupy příkazové řádky pro 11 původních příkladů v obou jazycích se
  proti revizi `0e4fbe9` nezměnily.
- [Test Chromia](../app/macos/tests/run_web_editor.py) přeruší první načtení
  vzoru. Kontroluje zachování vloženého YAML i opakované načtení do prázdného
  pole při změně jazyka. Z přehledu ústrojí v galerii otevře editor, vloží
  Čechovy hodiny a stáhne čtyři různé výkresy SVG ze stejného zápisu.

### Kontrola volných kol po dalším review PR č. 4

- V záběru `p-stredni → stredni-kolo` leží obě kola na `h-stredni`.
  Výpočet označí chybu i při volném uložení jednoho či obou kol.
- Po spojení volného pastorku s dalším volným kolem na jiné hřídeli se
  otáčejí oba prvky. Bez další vazby nelze z jejich pohybu odvodit otáčky
  nosných hřídelí. Výsledek platí pro oba směry zápisu spojky
  i při shodné hodnotě pole `osa`.
- Když volné mezikolo jicího soukolí přesuneme na `h-barrel-b` nebo
  `h-vetrnik`, oba převody zůstanou viditelné. Jicí soukolí v této úpravě
  má převod 60 a krok vykoná 450 kyvů za hodinu. Bicí soukolí si zachová
  převod 336. Při přerušení cesty výpočet nenabídne převod pouhého úseku.
- Výstupy nástroje `vypocty.py` pro 11 příkladů v obou jazycích se shodují
  s revizí `2572538`. Shoduje se i všech 103 publikovaných SVG.

### Volná koncová kola na hřídelích jiného soukolí

V kopii věžních hodin jsme umístili volné kolo jicího soukolí postupně
na hřídel počitadla, bubnu a větrníku. Kontrolovali jsme oba směry přenosu.
Jicí soukolí si ve všech variantách zachovalo převod 480 a bicí soukolí 336.

V [samostatném testovacím modelu](../tools/fixtures/loose-endpoints.yaml)
leží na obou koncích převodu 84/12 volná kola jiného ústrojí. Při volném
uložení vychází převod 7. Po pevném spojení obou kol s jejich hřídelemi
se zapojí i krajní záběry a celkový převod je 96/24 × 84/12 × 24/12 = 56.
Testy formuláře kontrolují i změnu přiřazení k ústrojí a návrat k původním
hodnotám.

Jde o místní sestavení. Pro distribuci stále zbývá podpis Developer ID,
notarizace a zkouška na dalším Macu.
