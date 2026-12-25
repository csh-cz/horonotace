# Horonotace pro macOS · fáze 1

18. 12. 2026 · [Návrh](navrh-macos-aplikace.md) · [Zdrojové soubory](../app/macos/) · [Prototyp a měření](prototyp-faze-0.md)

Místní sestavení pro Mac s procesorem Apple a macOS 15 nebo novějším. Aplikace obsahuje
Python, schéma, slovník i příklady. Při práci s modelem nepotřebuje připojení k síti.
Verze k veřejnému stažení zatím není připravená.

## První výkres

1. V nabídce Soubor vyberte **Ze šablony → ukazka-jednoduchy**. Otevře se nová kopie.
   Vlastní soubor otevřete pomocí ⌘O. Nový prázdný dokument založíte pomocí ⌘N
   nebo příkazem **Ze šablony → Prázdný model podle druhu**.
2. Vlevo zvolte **Jicí soukolí**, uprostřed **hlavni-kolo**. Od [fáze 2](macos-faze-2.md)
   otevřete úpravy tužkou vedle názvu prvku. Změňte počet zubů
   z 96 na 97. Vpravo se změní elevace i lineární zápis. U odhadu doplňte také
   odchylku, zdroj a jistotu. Volby vedle polí nabízejí hodnoty ze schématu,
   hodinářského slovníku a odkazy na existující součásti.
3. **Použít** přenese celý návrh do dokumentu. **Zrušit** ho zahodí.
   Rozpracovaný řádek je do té doby jen v náhledu. Ukládání, záloha a export
   pracují s potvrzeným dokumentem. ⌘Z vrátí celou potvrzenou změnu, ⌘S soubor uloží.
4. Vyberte elevaci, čelní pohled, číselník nebo přehled ústrojí. Jazyk popisků
   výkresu je nezávislý na jazyce aplikace. Kromě webového stylu jsou na výběr
   tisk, barevný tisk, prezentace a článek.
5. **Export** uloží původní SVG, PDF na jedné stránce A4 nebo PNG s delší stranou
   3508 pixelů. PDF se přizpůsobí orientaci výkresu a ponechá na všech stranách
   alespoň 28 bodů (přibližně 10 mm). Velikost okna ani přiblížení výkresu export
   neovlivní. Pro číselník je zapotřebí jeho šablona, například v modelu
   `praga-orloj`. Při chybě modelu, chybějícím číselníku nebo neaktuálním
   náhledu je export vypnutý. Pokud se u platného výkresu nezdaří jen převod
   na lineární zápis, pod náhledem uvidíte důvod a výkres můžete dál exportovat.

## Jazyk dokumentu

V aplikaci lze otevřít i [anglické příklady](../examples/en/). Podle klíčů
`stroj` a `movement` rozliší aplikace český a anglický zápis. Při změně
jazyka rozhraní zůstane dokument ve svém jazyce. Formulář dál nabízí
hodnoty odpovídající jeho schématu. Do anglického stroje vkládejte soukolí
anglickými zkratkami, třeba `G: 96/12-90/12-Ew30`.

Vedle přepínače **Formulář / YAML** zvolte **YAML do angličtiny** nebo
**YAML do češtiny**. Směr určuje jazyk otevřeného dokumentu. Převod funguje
v obou zobrazeních i bez připojení. Rozpracovanou úpravu ve formuláři nejprve
potvrďte nebo zrušte a opravte případné chyby zápisu.

Převod změní klíče, řízené hodnoty a název schématu v direktivě
`yaml-language-server`. Komentáře, identifikátory, odkazy, volné texty
i formátování zůstanou zachované. Když stejná kotva YAML slouží jako klíčové
slovo i jako identifikátor a převod by změnil význam, aplikace ponechá původní
text. Jazyk rozhraní ani popisků výkresu se při převodu nemění.

Pokud v anglickém souboru stojí `mounting: volne`, ve formuláři vyberte
`loose`. Cesta k chybě vede přes `movement/elements` k poli `mounting`.
Dokud údaj neopravíte, výpočty ani export nejsou k dispozici. V českém
souboru použijte `ulozeni: volne`. Kontrola při zápisu porovnává změny
přímo s původním YAML včetně pořadí nápisů.

## Nový model

V **Hlavičce** zvolte **Upravit**. Doplňte název, druh hodin a verzi notace.
Při použití novějších polí přizpůsobte verzi v hlavičce. Konstrukci zadejte zvlášť.

- Přes **Nové ústrojí** založte třeba pohon. K vybranému ústrojí přidávejte prvky,
  hřídele a vazby. V oddílu **Celý stroj** jsou i položky bez přiřazeného ústrojí.
  U číselníku lze rozbalit prstence a jejich značky. Nabídka se třemi tečkami
  umožní záznam upravit, posunout nebo odstranit.
  V detailu ústrojí vymění **Posunout výš** a **Posunout níž** vybraný řádek
  se sousedním viditelným řádkem. Skryté prvky, hřídele a vazby zůstanou v YAML
  na svých místech. Pořadí samotných ústrojí změníte ve **Všech ústrojích**.
- Po odebrání posledního prstence se z YAML odstraní i nepovinné pole `prstence`.
  Pokud ponecháte šablonu `prstence`, můžete dál exportovat elevaci.
  Pro export číselníku přidejte prstenec nebo vyberte jinou šablonu.
- V poli **Typ** u prvku vyberte hodnotu ze slovníku nebo napište vlastní typ,
  například `moje-kolo`. Používejte malá písmena a–z, číslice a pomlčky.
  První znak musí být písmeno nebo číslice. Vynechte i mezery na konci.
  Při zadání `Kolo` formulář označí chybu přímo u pole. Opravte hodnotu na `kolo`.
  Při otevření souboru se stejnou chybou najdete cestu k poli ve stavovém řádku.
- Identifikátor můžete ponechat prázdný. Vlastní ID musí začínat malým písmenem
  a–z nebo číslicí a dál může obsahovat i pomlčky. Vynechte mezery a odřádkování
  včetně koncového. Neplatné ID z otevřeného YAML se v nabídce odkazů neobjeví.
  Při přejmenování jednoznačného ID se opraví místní odkazy.
  Položku, na niž se stále odkazuje, nelze smazat. Odkazy do jiných
  souborů aplikace nepřepisuje. Nejednoznačné ID opravte po jednotlivých záznamech
  a zkontrolujte, na který prvek mají odkazy mířit.
- Hřídel bez vyplněného pole **Osa** používá jako štítek osy své ID. Když ho
  sdílí s další hřídelí, při přejmenování se původní štítek zapíše do pole
  **Osa**. Automatická ID hřídelí vynechají obsazené štítky. Pokud by ručně
  zadané ID spojilo dvě osy, formulář požádá o jiné ID nebo o výslovnou volbu osy.
- Pro rychlé zadání použijte **Vložit soukolí** a vložte třeba
  `96/12-96/12-90/12-Kk30-Ko`. Převod přidá nové součásti, zachová původní model
  a vyřeší kolize ID. Značka `@1` spojí souosé hřídele v rámci jednoho vložení.
  Při dalším vložení má stejná značka vlastní osu. Lineární zápis pod výkresem
  můžete kopírovat. Obsahuje jen část údajů z YAML.
- Zápis `[klecovy-ram] Sk1/30` doplní do prázdného modelu klecový rám a verzi 0.3.
  Stávající konstrukci stejného typu ponechá i s jejími rozměry a materiálem.
  Při odlišném typu nejprve zkontrolujte konstrukci nebo vynechte označení rámu
  ve vkládaném zápisu. Pokud už stroj obsahuje součásti a potřebujete vyšší verzi
  notace, změňte ji nejprve v hlavičce. Při konfliktu se žádná část soukolí nevloží.
- Chyby schématu a neplatné místní odkazy uvidíte u polí. U seznamů oddělte hodnoty
  čárkou. Do mapy nápisů zapište na každý řádek jednu dvojici `klíč = text`.
  Za posledním nápisem můžete ponechat jedno odřádkování. Mezi nápisy
  nevynechávejte řádky. Chcete-li odstranit všechny nápisy, vymažte celé pole **Texty**.
  Pořadí řádků určuje pořadí volných nápisů v legendě číselníku. Nový nápis
  můžete vložit i na začátek nebo mezi stávající řádky. Nápisy přiřazené
  znamením se nadále řadí podle zvěrokruhu.
  Klíč s rovnítkem a text s krajními mezerami uzavřete do dvojitých uvozovek,
  například `"x=y" = "  AB  "`. Uvnitř uvozovek platí zápis JSON, tedy
  `"první\ndruhý"` je dvouřádkový nápis. Netextové klíče upravujte v YAML.
  Hodnoty notace, technické zprávy parseru a některé chyby jádra zůstávají
  ve svém původním jazyce.

## Soubory a obnova

Záložka **YAML** mění přímo zdroj v UTF-8. Každá úprava se zde ihned stává
součástí dokumentu, včetně neúplného zápisu.
Za běžné ukládání a historii změn odpovídá systém dokumentů macOS.

Po první změně okna vznikne také průběžná kopie v
`~/Library/Application Support/Horonotace/Backups/`. Tlačítko **Záloha** ji ukáže
ve Finderu. **Ze šablony → Otevřít kopii ze zálohy** otevře vybraný stav jako nový
dokument. Každé otevření s úpravami má vlastní kopii. Starší zálohy zůstávají
na disku do ručního odstranění.

Formulář nahrazuje jen dotčené části textu. Před potvrzením výsledek znovu načte
a porovná s požadovaným modelem včetně typů hodnot. Při nejednoznačnosti úpravu
odmítne. Spolu s položkou seznamu se přesune také souvislá skupina komentářů
těsně nad ní se stejným odsazením. U nejasného odsazení nebo komentářů mezi
položkami v hranatých závorkách upravte pořadí přímo v YAML. Při odstraňování
položky aplikace chrání i komentáře na řádku se značkou `|` nebo `>`.

V polích **Nese** a **Funkce** můžete přehodit pořadí jedinečných hodnot nebo
odebrat jednu či více položek i ze seznamu, ve kterém má každá položka vlastní
řádek. Při odebrání položek zůstanou u ostatních původní uvozovky i poznámky.
Pokud má poznámku přímo odebíraná položka, upravte ji v YAML.
Při změně pořadí se poznámky přesunou s položkami. Při prvním vložení do
prázdného seznamu zůstane poznámka k celému seznamu u jeho názvu. Jestliže
současně měníte obsah i pořadí a komentáře nelze jednoznačně přiřadit,
proveďte změnu v YAML.

V poli **Texty** můžete najednou odstranit několik řádků, ponechat jediný
nápis nebo nahradit všechny nápisy novými. Při změně pořadí se spolu s dvojicí
klíče a hodnoty přesune i její komentář v blokové mapě. Pořadí v mapě se
sloučenými hodnotami nebo s komentáři uvnitř složených závorek upravte
přímo v YAML.

Při úpravě místní hodnoty zůstane zachovaná i výchozí mapa sloučená pomocí
`<<`. Změny zděděných hodnot proveďte přímo ve zdrojovém textu.
Pro dokumenty s kotvami, aliasy či výslovnými značkami typů, pro úpravy
blokových skalárů a pro mazání položek s vloženým komentářem použijte záložku
**YAML**. Otevření a uložení beze změny zachovává původní bajty.

## Sestavení a kontrola

Z kořene repozitáře spusťte na Macu s Xcode a `uv` následující příkazy.
První příprava může potřebovat síť. Projekt pro Xcode je součástí repozitáře.
Po změně `project.yml` jej znovu vytvořte příkazem `xcodegen generate` v `app/macos`.

```sh
cd app/macos
scripts/prepare-python.sh
xcodebuild -project Horonotace.xcodeproj -scheme Horonotace -configuration Release \
  -derivedDataPath build/DerivedData -destination 'platform=macOS,arch=arm64' clean build
APP=build/DerivedData/Build/Products/Release/Horonotace.app
codesign --verify --strict --deep "$APP"
open "$APP"
```

Testy Swiftu a WebKitu potřebují přihlášeného uživatele s grafickým prostředím.
Ve stejném adresáři lze použít přímo přibalený Python.

```sh
PY="$APP/Contents/Resources/python/bin/python3.12"
"$PY" -IB tests/test_bundle.py
"$PY" -IB tests/test_yaml.py
"$PY" -IB tests/test_form.py
"$PY" -IB tests/test_preview.py
"$PY" -IB tests/benchmark.py --runs 1
"$PY" -IB tests/test_incremental.py
"$PY" -B ../../tools/check.py
"$PY" -B ../../tools/test_vypocty.py
```

Webový editor a aplikace používají [společné rozhraní](../tools/api.py) pro kreslení,
výpočty a převod na lineární zápis. Kontrolu podle schématu a opačný převod používá aplikace.
Číslo revize přibalených nástrojů najdete ve stavovém řádku. Změny nástrojů na disku
se projeví po dalším sestavení aplikace.

## Co jsme ověřili

| Podmínka z kapitoly 6 návrhu | Výsledek na macOS 26.5 s Xcode 26.6 |
|---|---|
| Otevřít a uložit beze změny | 11 z 11 souborů přes systém dokumentů macOS bajtově shodných. Zvlášť jsme zkontrolovali UTF-8 s BOM, CRLF a zálohu. |
| Shoda s `render/` | Všech 103 SVG z přibaleného jádra je bajtově shodných. |
| Zadat `ukazka-jednoduchy` bez psaní YAML | Test poslal z prázdné kostry stejné požadavky jako formulář. Výsledný model se shoduje s předlohou. Po náhradě příkladu v dočasné kopii prošel i `tools/check.py`. |
| První spuštění po stažení na jiném Macu | Zbývá ověřit po distribučním podpisu a notarizaci. Místní sestavení má podpis ad hoc. |

V testovací kopii aplikace jsme navíc ověřili změnu počtu zubů v náhledu,
potvrzení a návrat přes historii dokumentu. Úprava téhož údaje v záložce YAML
se promítla do formuláře i výkresu. Přepnuli jsme také na čelní pohled s anglickými
popisky ve stylu barevného tisku. Testy formuláře postupně upravily všech
82 údajů o počtu zubů v příkladech. U exportů ověřují testy původní bajty SVG,
rozměry a viditelné čáry v PDF a PNG. `check.py` hlásí dvě známé odchylky period
u příkladů `ukazka-jednoduchy` a `vezni-pocitadlo`.

### Regrese po prvním review

- Test formuláře vkládá každé z deseti soukolí z příkladů dvakrát a porovnává
  seskupení hřídelí. Samostatně zkouší střet verzí a konstrukcí, přesun komentářů
  oběma směry, bezpečné mazání a zachování nápisů při přidání dalšího řádku.
- Test ve WebKitu přeruší převod na lineární zápis po zobrazení elevace. Po rychlém
  návratu z číselníku se musí dokončit také převod. Název s textem `data-placeholder=1`
  dovolí všechny tři exporty, skutečně chybějící číselník je dál zablokuje.
- Test PDF ověřuje polohu všech čtyř stran rámečku na třech poměrech stran.
  V šesti skutečných výkresech jsme vedle toho porovnali vykreslené stránky s PNG.
  Elevace `ukazka-jednoduchy` i čelní pohled `orloj-astrolab` zachovaly spodní popisky.

### Regrese po druhém review

- Testy kontrolují ruční i automatická ID hřídelí, zachování společné osy při
  přejmenování a záměrné spojení přes pole **Osa**.
- Testy YAML rozlišují klíč sloučení `<<` a textový klíč `"<<"`. Ověřují
  komentáře při změně pořadí, prvním vložení a mazání poslední položky.
  U všech 449 sousedních dvojic v příkladech jsme navíc vyzkoušeli přesun
  a návrat na původní pozici. Původní soubor se pokaždé obnovil bajtově.
- Test Swiftu a WebKitu odebírá poslední prstenec a znovu ho vkládá. Po obou
  změnách kontroluje platnost dokumentu i dostupnost exportu číselníku.
  U osmi skutečných výkresů jsme porovnali původní SVG s exportem a vykreslené
  stránky PDF s odpovídajícími PNG.

### Regrese po třetím review

- Testy porovnávají pořadí volných nápisů v poli **Texty**, v YAML a v legendě
  exportovaného SVG. Zahrnují výměnu řádků, vložení na začátek i doprostřed,
  souběžnou změnu hodnoty, uvozovky, komentáře a konce řádků LF i CRLF.
- Test ve Swiftu přesouvá prvky a vazby v ústrojí Týden v příkladu
  `ukazka-rozvod` a hřídele pohonu v `cech-1525`. Ověřuje oba konce seznamu,
  skryté záznamy i návrat k původním bajtům. V příkladech jsme navíc vyzkoušeli
  všech 34 dvojic viditelných sousedů oddělených skrytými záznamy.
  V okně aplikace jsme oba přesuny vrátili a zopakovali přes historii dokumentu.

### Regrese po čtvrtém review

- Testy kontrolují chybu v typu prvku při zadání i po načtení YAML, české
  a anglické hlášení a opravu vlastním typem. Při simulované chybě převodu
  na lineární zápis zůstal výkres dostupný ve všech třech formátech. Po úspěšném
  opakování převodu upozornění zmizelo.
- Při mazání více nápisů testy ověřují začátek, střed i konec mapy, náhradu
  všech klíčů, pořadí legendy, ochranu komentářů a zachování konců řádků.
  Samostatně jsme prošli 384 kombinací mazání a vkládání v blokovém zápisu
  i ve složených závorkách s koncovou čárkou a bez ní.

### Regrese po pátém review

V poli **Texty** jsme smazali vše od začátku druhého řádku. Změnu šlo potvrdit
i s odřádkováním za prvním nápisem. Pro LF, CRLF i zápis bez závěrečného
odřádkování se shodují bajty YAML a SVG i obraz v PDF a PNG. Testy kontrolují
také zachování mezer a zalomení uvnitř uvozovek. Formulář dál odmítá
duplicitní klíče, neúplné dvojice a prázdné řádky mezi nápisy.

### Regrese po review PR #3

- Dvě kola s ID lišícími se jen koncovým odřádkováním se dříve mohla při výběru
  v poli **Nese** zaměnit. Schéma teď kontroluje celý identifikátor i celý odkaz.
  Testy zkoušejí LF i CRLF při vložení, přejmenování a načtení YAML. Test ve Swiftu
  ověřuje, že po opravě ID a zkrácení seznamu zůstane na hřídeli správné kolo.
- Zkrácení blokových seznamů jsme ověřili na poli **Funkce** vytvořeném
  formulářem i na poli **Nese** u hřídele `h-barrel` v příkladu `ukazka-jednoduchy`.
  Testy zahrnují komentáře, opakované hodnoty, konce řádků LF i CRLF
  a soubory bez posledního odřádkování.

Veřejné vydání vyžaduje rozhodnutí o účtu Apple, podpis Developer ID, notarizaci
a zkoušku staženého balíčku na dalším Macu. Podrobný postup uvádí
[zpráva z fáze 0](prototyp-faze-0.md).
