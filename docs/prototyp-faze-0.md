# Horonotace pro macOS – technický prototyp, fáze 0

18. 12. 2026 · [Návrh aplikace](navrh-macos-aplikace.md) · [Zdrojové soubory](../app/macos/)

**Pro fázi 1 doporučujeme variantu A.** SwiftUI zobrazuje SVG ve WebKitu. Jeden přibalený
proces Pythonu postupně obsluhuje kreslení, kontrolu schématu a lineární zápis. Po spuštění
se zobrazí elevace věžních hodin s počitadlem. Lze měnit YAML, příklad, pohled, jazyk a styl.
Změny v okně jsou dočasné. Ukládání jsme zkoušeli samostatně. Variantu B (Pyodide) jsme
neměřili, protože přibalení i místní podpis fungují.

## Měření

Revizi `0e407fa` jsme sestavili na Apple M3 Max s macOS 26.5.2 a Xcode 26.6 jako Release pro arm64.
Při každém spuštění vznikl nový proces aplikace i Pythonu. Mezipaměť systému jsme nemazali.
Při prvním běhu uplynulo od spuštění aplikace po dekódování prvního SVG ve WebKitu 571 ms.
Každá série zahrnuje pět spuštění s dočasným potlačením uspání při nečinnosti
(`caffeinate -i`).

| Série | Medián do dekódování SVG | Rozpětí | Medián do připravenosti Pythonu |
|---|---:|---:|---:|
| 1 | **443 ms** | 436–571 ms | 108 ms |
| 2 | **432 ms** | 430–447 ms | 103 ms |

Před opravou čísel řádků v YAML jsme u revize `09f9ce4` za stejných podmínek naměřili
mediány 436 a 406 ms. U starší revize `9731d13` byly mediány při potlačeném uspání
398 a 408 ms, bez něj 1 488 a 1 309 ms. V jednom běhu nastala prodleva přes 15 minut.
Příčinu rozdílu jsme neurčili. Všech deset snímků nového sestavení i snímek
po přesunu aplikace se bajtově shodovaly se snímkem z revize `9731d13`.
Balíček `.app` zabral **45,9 MiB** na disku, z toho Python 44,2 MiB.

U každého pohledu čekáme na `image.decode()` a ověřujeme nenulové rozměry obrázku.
Samotná událost `didFinish` stránky HTML nastane i při poškozeném obrázku.

| Příklad | C – elevace | D – číselník | E – čelní pohled |
|---|---:|---:|---:|
| `vezni-pocitadlo` | 5,07 ms | bez šablony | 4,95 ms |
| `praga-orloj` | 8,23 ms | 6,79 ms | 6,89 ms |
| `cech-1525` | 24,11 ms | 18,71 ms | 1 119,72 ms |

Tabulka uvádí mediány z první série pro běžící jádro v češtině ve stylu `web`. Čas zahrnuje
načtení YAML a vytvoření SVG. Přenos dat a načtení ve WebKitu zahrnuje jen čas startu.
U věžního stroje by vrstva D zobrazila pouze zprávu o chybějící šabloně.
Nejpomalejší zůstává čelní pohled Čechových hodin. Po změně textu aplikace zruší
zastaralou úlohu a s novým kreslením počká 220 ms.

## Regresní zkoušky po závěrečné revizi

Prošlo všech 24 testů YAML, pět testů balíčku, 16 scénářů ve Swiftu a WebKitu
i zkouška přírůstkového sestavení. V nativním náhledu jsme otevřeli všech 11 příkladů.

- **Podpis a obsah balíčku.** Po čistém sestavení jsme změnili jen komentář v YAML
  a při dalším sestavení odebrali zkušební modul. Podpis prošel kontrolou po všech třech
  sestaveních. Z balíčku zmizel zdroj i přeložený soubor `.pyc`. I při použití starší
  kopie Pythonu sestavení odstraní zámek instalátoru `.lock` a nepotřebný spouštěč
  `bin/jsonschema`. Adresář Pythonu má oprávnění `0755`. V celém stromu `Resources`
  test ověřuje čitelnost a vylučuje právo zápisu pro skupinu i ostatní uživatele.
  Spuštění pod jiným účtem jsme nezkoušeli.
- **Přenositelnost.** Knihovna `libpython` má relativní identifikátor a `sysconfig`
  odvozuje cesty od aktuálního umístění interpretu. Xcode u sestavení Release uchovává
  ladicí údaje v samostatném balíčku `.dSYM`. Test přesunul samotný Python
  a ověřil načtení knihoven i cesty. Také kopie celé aplikace ve složce s mezerami
  a diakritikou měla platný podpis a vytvořila bajtově shodný snímek náhledu.
- **Cesty v závislostech.** Balíčky `rpds-py` a `PyYAML` obsahují cesty z prostředí,
  ve kterém vznikly. V GitHub Actions se jejich domovský adresář shodoval s adresářem
  účtu sestavujícího Horonotaci. Test proto ověří SHA-256 původního souboru
  v `build/python` podle záznamu `RECORD` z balíčku wheel. Po podpisu připustí
  jen stejné řetězce cest na stejných pozicích. Cesty do repozitáře, k dočasnému
  interpretu a do pracovního adresáře linkeru zůstávají vždy chybou.
- **Zotavení po chybě.** Swift má samostatný limit 10 s na úvodní zprávu Pythonu
  a 10 s na zápis požadavku a odpověď. Při překročení limitu nebo zrušení
  rozpracované výměny ukončí pomocný proces. Další požadavek spustí nový.
  Testy ověřily obnovu po chybějící úvodní zprávě, nedokončené odpovědi, zablokovaném
  zápisu i zrušení úlohy. Přehled ústrojí počítá polohy v celých číslech, takže se
  hledání volného řádku nezacyklí ani při souřadnici `1.0e+30`.
- **Vstup a náhled.** Jádro odmítá cyklické odkazy i neplatné znaky Unicode a po chybě
  přijme další požadavek. WebKit odmítl poškozené SVG a při neúspěšném kreslení
  prázdného dokumentu se zobrazila chyba schématu.

### Pořadí slučovaných map YAML

U hlavního kola v `vezni-pocitadlo` přibalený PyYAML 6.0.4 původně vybíral druhý počet
zubů, zatímco `ruamel.yaml` četl první. Aplikace, nástroje v příkazové řádce i webový
editor teď používají [společnou čtečku](../tools/yaml_merge.py). Pro každý klíč platí
[pravidlo návrhu YAML 1.1 pro sloučení](https://yaml.org/type/merge.html).
Přednost má výslovná hodnota cílové mapy, jinak první zdroj, který klíč obsahuje.

| Zápis v mapě hlavního kola | Výsledek v prototypu |
|---|---|
| `<<: [{zuby: 96}, {zuby: 97}]` | 96 zubů |
| `<<: [{zuby: 97}, {zuby: 96}]` | 97 zubů |
| `zuby: 98, <<: [{zuby: 96}, {zuby: 97}]` | 98 zubů bez ohledu na umístění přímého údaje |
| `<<: [{zuby: 96}, {zuby: 0}]` | 96 zubů |
| `<<: [{zuby: 0}, {zuby: 96}]` | Chyba schématu, výsledkem je 0 zubů |
| `<<: {zuby: 96, zuby: 0}` | Chyba YAML, klíč se opakuje uvnitř jedné mapy |
| `<<: {zuby: !!int invalid}, zuby: 96` | Chyba YAML, hodnotu `invalid` nelze načíst jako celé číslo |

Čtečka načte každou zdrojovou mapu včetně hodnot, které při sloučení přepíše jiný údaj.
Odhalí tak opakované klíče, cyklické odkazy i neplatné hodnoty. Schéma hodin kontrolujeme
až po sloučení. V posledních dvou případech tabulky `check.py` v revizi `6cec7a4` chybu
přehlédl. Nyní v obou případech skončil s kódem 1 a označil řádek 33 v `vezni-pocitadlo.yaml`.

Pro obě pořadí jsme porovnali SVG i lineární zápis s přímým zadáním počtu zubů.
U dalších 216 kombinací tří zdrojů, aliasů, vnořených map a přímých údajů se načtený
model shodoval s výsledkem `ruamel.yaml` a uložení zachovalo původní text.

### Explicitní typy YAML a klíč `=`

Zápis `zuby: !!int 96` označuje celé číslo. U zápisu `zuby: !!int {=: 96, =: 0}`
však PyYAML převzal první hodnotu z mapy a zbytek přeskočil. V revizi `4263fd3`
tak náhled hlásil platný model a `check.py` potvrdil shodu všech 103 SVG, přestože
načtení pro úpravy selhalo. Společná čtečka teď odmítne mapu i seznam označené
jako skalár. Kontrola se vztahuje i na hodnoty překryté při sloučení.

V běžné mapě jsou `=` a `"="` dva zápisy téhož klíče. Po přidání `=: 1` do
`stroj.konstrukce` v příkladu s počitadlem prošlo všech 103 SVG beze změny.
Při zápisu obou podob v téže mapě ohlásil `check.py` duplicitu na řádku 16.

Kotva `&k` a alias `*k` odkazují na tentýž údaj. V revizi `44edeed` nešlo použít
alias klíče `=` ze slučované mapy jako hodnotu. Změna pořadí čtení v revizi
`9731d13` opravila tento směr, ale přestal fungovat opačný. Čtečka proto nyní
rozpozná `=` v roli klíče už při sestavování map, před vyhodnocením hodnot.
Samostatnou hodnotu `"="` bez použití jako klíč nadále zapisujeme v uvozovkách.

| Zdroj sloučení | Alias klíče jako hodnota | Alias hodnoty jako klíč |
|---|---|---|
| Jedna mapa | `{<<: {&k =: 1}, pozn: *k}` | `{<<: {pozn: &k =}, *k : 1}` |
| Seznam map | `{<<: [{&k =: 1}], pozn: *k}` | `{<<: [{pozn: &k =}], *k : 1}` |

Ve všech čtyřech případech má klíč `=` hodnotu `1` a pole `pozn` obsahuje řetězec
`"="`. Výsledek kontrolujeme přímo ve společné čtečce. Při použití aliasu hodnoty
jako klíče může `ruamel.yaml` ponechat místo řetězce objekt `TaggedScalar`.
Uložení beze změn zachovalo všechny bajty. Po doplnění polí do `stroj.konstrukce`
v kopii příkladu `vezni-pocitadlo` prošel `check.py` pro každou variantu se 103
shodnými SVG. Dalších 54 kombinací ověřilo vnoření a přednost zdrojů i místních údajů.

### Číslo řádku při opakování klíče přes alias

V kopii `vezni-pocitadlo.yaml` jsme nahradili řádek 16 tímto blokem.

```yaml
  konstrukce:
    typ: klecovy-ram
    <<: {pozn: &k =}
    "=": 1
    *k : 2
    material: "kované železo"
```

V revizi `eb85f67` hlášení odkazovalo na kotvu `&k` na řádku 18. Čtečka teď
u každého aliasu v roli klíče zaznamená jeho pozici v mapě a číslo řádku.
Aplikace, všech sedm nástrojů i webový editor shodně označily druhý výskyt
klíče na řádku 20 v obou pořadích zápisů `"="` a `*k`. Po odstranění duplicity
se náhled obnovil.

V Pythonu 3.12 a 3.13 jsme navíc ověřili 216 víceřádkových variant s klíči
`=` a `material`. Zkouška zahrnula i dva výskyty téhož aliasu, komentáře,
hodnotu na dalším řádku, různé konce řádků a soubory s BOM i bez něj.

### Webový editor a samostatné skripty

V Chromu s Pyodide 0.26.4 se SVG a lineární zápis ve všech 39 platných scénářích
shodovaly s revizemi `3b37d98` a `eb85f67`. Revize `8d8c84d` odmítla čtyři zápisy s aliasem
hodnoty v roli klíče. Zkouška zahrnula všech osm nabízených příkladů, pohledy
C, D a E, změnu jazyka i tiskového stylu. Regresní test editoru ověřil u 17
chybných vstupů číslo řádku a po opravě obnovení náhledu.

V samostatné zkoušce jsme použili `*k` také v názvu hodin, aby byl výsledek
viditelný přímo v SVG. Ve všech 15 variantách včetně kontrolního zápisu
s uvozovkami obsahoval titulek znak `=`. Shodu jsme ověřili v aplikaci,
v nástrojích i v Chromu. Uložení zachovalo také úvodní znak BOM a konce řádků CRLF.

U neplatných hodnot `!!int`, `!!float`, `!!bool` a `!!timestamp` čtečka uvede typ
a řádek. Sedm nástrojů v příkazové řádce při chybě YAML označí také soubor
a skončí s kódem 1 bez výpisu interních výjimek. U `check.py` a `periody.py`
jsme ověřili i chybu v souboru, na který se model odkazuje.

Skripty `terse.py` a `periody.py` najdou společnou čtečku i při spuštění s `-I`, `-P`
nebo `PYTHONSAFEPATH=1`. Výstupy se shodovaly s běžným spuštěním v Pythonu 3.12.11
(PyYAML 6.0.4) i 3.13.1 (PyYAML 6.0.2). Volby `--canon` a `--parse` skriptu `terse.py`
fungují i bez PyYAML.

## Shoda s repozitářem a ukládání

- Jádro v aplikaci vykreslilo všech **103 SVG bajtově shodně** s `render/`. Také `check.py`
  skončil s kódem 0. Všech 11 příkladů prošlo schématem. Dvě upozornění na periodu
  `h-stredni` v `ukazka-jednoduchy` a `vezni-pocitadlo` vydává i výchozí revize.
  Samostatná kontrola `periody.py --check` kvůli nim nadále vrací kód 1.
- Samotné načtení a nový zápis přes `ruamel.yaml` 0.19.1 změnily **11 z 11 souborů**.
  Knihovna upravila mezery a vypustila čtyři řádky komentářů v `cech-1525` a jeden
  ve `vezni-pocitadlo`. Úplný přepis proto nelze použít ani jako náhradní postup.
- [Pokus s úpravami zdrojového textu](../app/macos/core/yaml_edit.py) zachová původní UTF-8.
  Bez úprav se na disk uložilo **11 z 11 souborů bajtově shodně**, včetně původních osmi.
  Při změně hodnoty určí parser její hranice. Po úpravě porovnáme celý načtený model
  s očekávaným výsledkem. Zkouška zahrnula 82 počtů zubů, mezery uvnitř poznámek a CRLF.
  Rizikové zásahy, například přidání prvku za víceřádkovou poznámku nebo úpravu aliasu,
  prototyp odmítne. Samotná kontrola schématu by přesun textu do jiného pole nemusela odhalit.

## Podpis a podmínky vydání

Přibalený CPython 3.12.11 používá PyYAML 6.0.4 a `jsonschema` 4.26.0 včetně nativního
`rpds-py` 2026.9.1. Náhrada validátoru není potřeba. Ověření podpisu prošlo u aplikace
i všech pěti vnořených binárních souborů.
Při podpisu ad hoc chybí společný identifikátor týmu (Team ID). Hardened Runtime proto vyžaduje pro načtení
`libpython` místní výjimku `disable-library-validation` pouze u interpretu.
Gatekeeper při zkoušce distribuce (`spctl`) tento místní podpis podle očekávání odmítl.

**Notarizace neproběhla.** Pro distribuci mimo Mac App Store bude třeba postupovat podle
[požadavků Applu](https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution)
a [návodu pro vlastní sestavení](https://developer.apple.com/documentation/security/customizing-the-notarization-workflow).

1. Určit držitele členství v Apple Developer Program, získat certifikát Developer ID
   Application se soukromým klíčem a uložit přístupové údaje pro notarizaci do Klíčenky
   (`xcrun notarytool store-credentials`, klíč App Store Connect nebo účet Apple,
   heslo pro aplikaci a Team ID).
2. Připravit distribuční sestavení. Podepsat knihovny, rozšíření, interpret a nakonec
   aplikaci stejnou identitou s bezpečným časovým razítkem (`--timestamp`). Ponechat
   Hardened Runtime, odstranit místní výjimku a ladicí oprávnění `get-task-allow`.
   Ověřit podpisy a načtení rozšíření na této sestavě.
3. Zabalit aplikaci pomocí `ditto -c -k --keepParent`, odeslat ZIP příkazem
   `xcrun notarytool submit Horonotace.zip --keychain-profile PROFIL --wait` a zkontrolovat
   výsledek `Accepted` i protokol (`xcrun notarytool log`).
4. Připojit potvrzení k aplikaci pomocí `xcrun stapler staple Horonotace.app`, ověřit je
   příkazem `xcrun stapler validate Horonotace.app` a vytvořit nový ZIP.
   Ověřit `spctl --assess --type execute` a první spuštění stažené aplikace na jiném Macu i bez sítě.

## Jak zkoušku zopakovat

Na Macu s procesorem Apple připravte Xcode a `uv` (vyzkoušeno s 0.7.13). První příprava
stáhne Python a balíčky, pokud ještě nejsou v mezipaměti. XcodeGen je potřeba jen při
změně `project.yml`. Při změně verze Pythonu zkontrolujte také
[úpravu cest](../app/macos/scripts/relocate-python.py), která počítá s formátem
konfigurace CPythonu 3.12.11 pro macOS. Z kořene repozitáře spusťte následující příkazy.

```sh
cd app/macos
scripts/prepare-python.sh
xcodebuild -project Horonotace.xcodeproj -scheme Horonotace -configuration Release \
  -derivedDataPath build/DerivedData -destination 'platform=macOS,arch=arm64' build
APP=build/DerivedData/Build/Products/Release/Horonotace.app
PY="$APP/Contents/Resources/python/bin/python3.12"
"$PY" -IB tests/test_yaml.py
"$PY" -IB tests/test_bundle.py
"$PY" -IB tests/test_preview.py
"$PY" -IB tests/test_incremental.py
PYTHONDONTWRITEBYTECODE=1 "$PY" ../../tools/check.py
caffeinate -i "$PY" -IB tests/benchmark.py --runs 5
du -sk "$APP" "$APP/Contents/Resources/python"
open "$APP"
```

Test Swiftu a WebKitu (`test_preview.py`) i měření vyžadují přihlášeného uživatele
s grafickým prostředím. Test přírůstkového sestavení pracuje v dočasné kopii.
Výsledky a snímky prvního náhledu zůstanou v `app/macos/build/benchmark-*/`.
Při přerušení nebo chybě měření selže.

Pro [regresní zkoušku webového editoru](../app/macos/tests/web_editor.html)
zpřístupněte kořen repozitáře přes místní server HTTP a v prohlížeči otevřete
`/app/macos/tests/web_editor.html`. Webový editor stahuje Pyodide ze sítě.
Po kontrole explicitních typů, klíče `=` a jeho aliasů, čísel řádků u duplicit,
pořadí map a obnovení náhledu se nad editorem objeví `PASS`.
