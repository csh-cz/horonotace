# Horonotace pro macOS · fáze 2

18. 12. 2026 · [Návrh](navrh-macos-aplikace.md) · [Sestavení a kontrola](macos-faze-1.md#sestavení-a-kontrola)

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

| Údaj | Výpočet a meze |
|---|---|
| Převod záběru | Počet otáček hnaného kola na jednu otáčku hnacího. U dvojice 90 a 12 zubů je to 90/12 = 15/2. U šroubu se místo zubů použijí `chody`. |
| Celkový převod | Součin poměrů od vstupu k výstupu po směru vazeb `zaber` a `spojka`. Větve se počítají zvlášť. Neúplná cesta, více vstupů do téže hřídele, cyklus, kývavý pohyb nebo unášeč nedávají jednoduchý součin. |
| Doba otáčky | Základem je zadaná `perioda` hřídele, přednost mají vstupy. Výpočet používá přesné zlomky. U planetových soukolí rozlišuje pohyb vůči rámu a vůči ramenu. U šikmé osy na ramenu jediná absolutní perioda chybí. |
| Kyvy za hodinu | Dvojnásobek počtu zubů krokového nebo korunového kola krát jeho otáčky za hodinu. Používá se pro uvedený kotvový, Grahamův, Brocotův, vřetenový nebo foliotový krok ve stejném ústrojí. U neznámého kroku se hodnota nedoplňuje. |
| Doba chodu | Kladný počet `otacky` za celý chod krát doba jedné otáčky. Pokud je u šneku uveden jen počet závitů drážky, výsledek platí při využití celé drážky. Ze závitů samotného pera se doba chodu neurčuje. |

Bez časového údaje lze určit převod, ale samotné počty zubů neurčují rychlost
stroje. Pomlčka znamená, že pro danou hřídel nelze dobu otáčky odvodit.
U hřídele na unášeči platí zadaná perioda vůči ramenu. Buben se šesti
otáčkami po dvou hodinách tedy dává 12 hodin chodu, i když rychlost ramena
neznáme. V takovém případě se u bubnu zobrazí pomlčka jen u doby otáčky vůči rámu.
U šnekového a kuželového převodu nelze ze samotných počtů zubů určit směr.
Pokud připadají v úvahu dvě doby otáčky vůči rámu, výpočty nabídnou obě.
Směr vůči ramenu lze upřesnit polem `smysl`.

Kola v záběru musejí ležet na různých hřídelích. Při chybě se místo výsledků
zobrazí identifikátory obou kol a společné hřídele. Po opravě se výpočty obnoví.
Počty zubů a chodů musejí být kladná celá čísla. Zápisy `96` a `96.0` mají
stejný význam a výpočet zachová původní zápis v YAML.

U `ukazka-jednoduchy` vychází pro `h-stredni` 45 minut, u `vezni-pocitadlo`
90 minut. Oba příklady uvádějí hodinu. Jde o dvě známá upozornění z `check.py`.

Ve webovém editoru rozbalte pod YAML položku **Výpočty**. V příkazové řádce
spusťte z kořene repozitáře například

```sh
python3 tools/vypocty.py examples/cech-1525.yaml
python3 tools/vypocty.py --lang en examples/vezni-jici-bici.yaml
python3 tools/test_vypocty.py
```

## Měření

Apple M3 Max, macOS 26.5.2, Xcode 26.6, Python 3.12.11. Porovnali jsme
výchozí revizi `d2509c9` a fázi 2 se stejným interpretem připraveným pro aplikaci.
Po jednom zahřívacím volání jsme sedmkrát měřili `api.render(text, "E")`
pomocí `time.perf_counter()`. Text už byl v paměti. Časy zahrnují čtení YAML
a vytvoření českého SVG ve stylu web.

| Čelní pohled | Medián před úpravou | Medián po úpravě |
|---|---:|---:|
| `cech-1525` | 1 118,83 ms | 43,16 ms |
| `vezni-pocitadlo` | 4,58 ms | 4,64 ms |

Nejvíc času zabíralo opakované měření vzdálenosti popisků od obrysů součástí.
Kreslicí program teď předem vyřadí vzdálené mnohoúhelníky. Místa s odkazovou
čarou zkouší teprve tehdy, když přímé umístění popisku nevyšlo. Pořadí
preferovaných míst zůstalo stejné.

V sestavení Release s místním podpisem zabírá aplikace na disku 47 MiB.
Při pěti startech (`tests/benchmark.py --runs 5`) byl medián od spuštění procesu
po dekódování první elevace `vezni-pocitadlo` ve WebKitu **383 ms**.
V běžícím jádře trvaly u Čechových hodin elevace 24,32 ms, číselník 18,61 ms
a čelní pohled 44,51 ms včetně přípravy oblastí výběru. Časy kreslení nezahrnují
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

Jde o místní sestavení. Pro distribuci stále zbývá podpis Developer ID,
notarizace a zkouška na dalším Macu.
