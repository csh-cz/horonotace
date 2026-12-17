# Horonotace pro macOS – technický prototyp, fáze 0

17. 12. 2026 · [Návrh aplikace](navrh-macos-aplikace.md) · [Zdrojové soubory](../app/macos/)

**Pro fázi 1 doporučujeme variantu A.** SwiftUI zobrazuje SVG ve WebKitu. Jeden přibalený
proces Pythonu postupně obsluhuje kreslení, kontrolu schématu a lineární zápis. Po spuštění
se zobrazí elevace věžních hodin s počitadlem. Lze měnit YAML, příklad, pohled, jazyk a styl.
Změny v okně jsou dočasné. Ukládání jsme zkoušeli samostatně. Variantu B (Pyodide) jsme
neměřili, protože přibalení i místní podpis fungují.

## Měření

Apple M3 Max, macOS 26.5.2, Xcode 26.6, Release pro arm64, nástroje z revize `3b37d98`.
Při každém z pěti spuštění vznikl nový proces aplikace i Pythonu. Mezipaměť systému
jsme nemazali. Od spuštění programu po dokončení načtení prvního náhledu ve WebKitu
(`didFinish`) uplynulo **417 ms** (medián, rozpětí 398–431 ms). Od spuštění jádra
do zprávy o připravenosti uplynulo 101 ms (medián). Následné snímky náhledu byly shodné.
Balíček `.app` zabral **46,0 MiB** na disku, z toho Python 44,2 MiB.

| Příklad | C – elevace | D – číselník | E – čelní pohled |
|---|---:|---:|---:|
| `vezni-pocitadlo` | 4,82 ms | bez šablony | 4,88 ms |
| `praga-orloj` | 7,56 ms | 6,46 ms | 6,78 ms |
| `cech-1525` | 23,38 ms | 18,16 ms | 1 102,96 ms |

Tabulka uvádí mediány pěti požadavků na běžící jádro v češtině ve stylu `web`. Čas zahrnuje
načtení YAML a vytvoření SVG. Přenos dat a načtení ve WebKitu zahrnuje jen čas startu.
U věžního stroje by vrstva D zobrazila pouze zprávu o chybějící šabloně. Náhled po změně
čeká 220 ms a zahodí zastaralou odpověď. Výpočet, který už Python zahájil, doběhne.
Pro fázi 1 zbývá vyřešit rušení pomalého čelního pohledu.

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
i všech pěti vnořených binárních souborů. Kopie v jiné složce se spustila s vlastním Pythonem.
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
změně `project.yml`. Z kořene repozitáře spusťte následující příkazy.

```sh
cd app/macos
scripts/prepare-python.sh
xcodebuild -project Horonotace.xcodeproj -scheme Horonotace -configuration Release \
  -derivedDataPath build/DerivedData -destination 'platform=macOS,arch=arm64' build
APP=build/DerivedData/Build/Products/Release/Horonotace.app
PY="$APP/Contents/Resources/python/bin/python3.12"
"$PY" -IB tests/test_yaml.py
"$PY" -IB tests/test_bundle.py
PYTHONDONTWRITEBYTECODE=1 "$PY" ../../tools/check.py
"$PY" -IB tests/benchmark.py --runs 5
du -sk "$APP"
open "$APP"
```

Měření potřebuje přihlášeného uživatele s grafickým prostředím. Výsledky a snímky prvního
náhledu zůstanou v `app/macos/build/benchmark-*/`. Při přerušení nebo chybě měření selže.
