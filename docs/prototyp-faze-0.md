# Horonotace pro macOS – technický prototyp, fáze 0

17. 12. 2026 · [Návrh aplikace](navrh-macos-aplikace.md) · [Zdrojové soubory](../app/macos/)

**Pro fázi 1 doporučujeme variantu A.** SwiftUI zobrazuje SVG ve WebKitu. Jeden přibalený
proces Pythonu postupně obsluhuje kreslení, kontrolu schématu a lineární zápis. Po spuštění
se zobrazí elevace věžních hodin s počitadlem. Lze měnit YAML, příklad, pohled, jazyk a styl.
Změny v okně jsou dočasné. Ukládání jsme zkoušeli samostatně. Variantu B (Pyodide) jsme
neměřili, protože přibalení i místní podpis fungují.

## Měření

Revizi `0b957ca` jsme sestavili na Apple M3 Max s macOS 26.5.2 a Xcode 26.6 jako Release pro arm64.
Při každém z pěti spuštění vznikl nový proces aplikace i Pythonu. Mezipaměť systému
jsme nemazali. Od spuštění programu po dekódování prvního SVG ve WebKitu uplynulo
**417 ms** (medián, rozpětí 414–756 ms). První běh po sestavení trval 756 ms.
Od spuštění jádra do zprávy o připravenosti uplynulo 101 ms (medián).
Všech pět snímků prvního náhledu se bajtově shodovalo se snímkem z revize `64dc2ae`.
Balíček `.app` zabral **45,9 MiB** na disku, z toho Python 44,2 MiB.

U každého pohledu čekáme na `image.decode()` a ověřujeme nenulové rozměry obrázku.
Samotná událost `didFinish` stránky HTML nastane i při poškozeném obrázku.

| Příklad | C – elevace | D – číselník | E – čelní pohled |
|---|---:|---:|---:|
| `vezni-pocitadlo` | 4,98 ms | bez šablony | 5,14 ms |
| `praga-orloj` | 7,38 ms | 6,82 ms | 6,87 ms |
| `cech-1525` | 24,20 ms | 18,04 ms | 1 095,17 ms |

Tabulka uvádí mediány pěti požadavků na běžící jádro v češtině ve stylu `web`. Čas zahrnuje
načtení YAML a vytvoření SVG. Přenos dat a načtení ve WebKitu zahrnuje jen čas startu.
U věžního stroje by vrstva D zobrazila pouze zprávu o chybějící šabloně.
Nejpomalejší zůstává čelní pohled Čechových hodin. Po změně textu aplikace zruší
zastaralou úlohu a s novým kreslením počká 220 ms.

## Regresní zkoušky po závěrečné revizi

- **Podpis a obsah balíčku.** Po čistém sestavení jsme změnili jen komentář v YAML
  a při dalším sestavení odebrali zkušební modul. Podpis prošel kontrolou po všech třech
  sestaveních. Z balíčku zmizel zdroj i přeložený soubor `.pyc`. I při použití starší
  kopie Pythonu sestavení odstraní zámek instalátoru `.lock` a nepotřebný spouštěč
  `bin/jsonschema`. Adresář Pythonu má oprávnění `0755`. V celém stromu `Resources`
  test ověřuje čitelnost a vylučuje právo zápisu pro skupinu i ostatní uživatele.
  Spuštění pod jiným účtem jsme nezkoušeli.
- **Přenositelnost.** Knihovna `libpython` má relativní identifikátor a `sysconfig`
  odvozuje cesty od aktuálního umístění interpretu. Xcode u sestavení Release uchovává
  ladicí údaje v samostatném balíčku `.dSYM`. V aplikaci jsme nenašli cesty k domovskému
  adresáři sestavitele, repozitáři ani dočasnému interpretu. Test přesunul samotný Python
  a ověřil načtení knihoven i cesty. Také kopie celé aplikace ve složce s mezerami
  a diakritikou měla platný podpis a vytvořila bajtově shodný snímek náhledu.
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
| `<<: {zuby: 96, zuby: 97}` | Chyba, klíč se opakuje uvnitř jedné mapy |

Pro obě pořadí jsme porovnali SVG i lineární zápis s přímým zadáním počtu zubů.
Kontrolu schématu jsme zkusili i s hodnotami 0 a 96. Chybu ohlásila jen při nule
na prvním místě. Testy pokrývají také vnořená sloučení, aliasy a zachování původního
textu. U webového editoru jsme ověřili vložený kód Pythonu s PyYAML 6.0.2 a 6.0.4
v místním interpretu. Spuštění v prohlížeči jsme při této zkoušce neověřovali.

## Shoda s repozitářem a ukládání

- Jádro v aplikaci vykreslilo všech **103 SVG bajtově shodně** s `render/`. Také `check.py`
  skončil s kódem 0. Všech 11 příkladů prošlo schématem. Dvě upozornění na periodu
  `h-stredni` v `ukazka-jednoduchy` a `vezni-pocitadlo` vydává i výchozí revize.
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
"$PY" -IB tests/benchmark.py --runs 5
du -sk "$APP" "$APP/Contents/Resources/python"
open "$APP"
```

Test Swiftu a WebKitu (`test_preview.py`) i měření vyžadují přihlášeného uživatele
s grafickým prostředím. Test přírůstkového sestavení pracuje v dočasné kopii.
Výsledky a snímky prvního náhledu zůstanou v `app/macos/build/benchmark-*/`.
Při přerušení nebo chybě měření selže.
