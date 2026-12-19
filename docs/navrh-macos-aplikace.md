# Návrh: aplikace Horonotace pro macOS

Návrh k diskusi z 14. 12. 2026. Na [technický prototyp fáze 0](prototyp-faze-0.md)
navazují [editor ve fázi 1](macos-faze-1.md) a [výpočty a výběr kol ve fázi 2](macos-faze-2.md).
Veřejné vydání čeká na distribuční podpis, notarizaci a zkoušku na dalším Macu.

Nativní aplikace pro Mac, ve které se popis hodinového stroje zadává formulářem a schémata
se kreslí hned vedle. Pracuje bez připojení k internetu, ukládá stejné soubory YAML, jaké
jsou v `examples/`, a kreslí je stejnými programy, jaké jsou v `tools/`. Umělá inteligence
běžící na vlastním počítači nebo serveru má později pomoci s první verzí modelu.

Dokument popisuje, pro koho aplikace je, jak má být postavená, co má umět první verze
a co zůstává k rozhodnutí. Co je ověřeno a co je jen předpoklad, shrnuje příloha.

## 1. Proč aplikace, když existuje živý editor

Živý editor v prohlížeči (`editor.html`) ukazuje, že model jde kreslit při psaní. Tři věci
ale neumí:

- **Zadávání bez znalosti YAML.** Editor je textové pole. Kdo nezná stavbu souboru, typy
  prvků a pravidla odsazení, model nenapíše.
- **Práci bez sítě.** Editor si při startu stahuje Python (Pyodide) z internetu. Ve věži
  nebo v depozitáři připojení často není.
- **Práci se soubory YAML.** Editor umí stáhnout výkres jako SVG, PDF a PNG.
  Model YAML z disku zatím neotevře ani do něj neuloží změny.

Aplikace tyto tři mezery zaplňuje. Webový editor a galerie zůstávají: jsou dostupné všem
bez instalace a na všech systémech.

**Co aplikace není:** nový formát ani druhá implementace notace. Model, schéma, slovník
typů i kreslení zůstávají v tomto repozitáři a aplikace je jen používá.

## 2. Uživatelé a postupy

### Kdo ji bude používat

| Uživatel | Co zná | Co potřebuje |
|---|---|---|
| **Hodinář, restaurátor, správce věžních hodin** | stroj a názvosloví; YAML ne | zapsat stroj u něj, rychle a bez sítě, a hned vidět, jestli schéma odpovídá |
| **Badatel, historik** | prameny a literaturu | přepsat popis nebo tabulku zubů, uvést zdroj každého údaje, vyznačit nejistotu |
| **Autor a redaktor sbírky příkladů** | notaci i nástroje | kontrolovat cizí modely, upravovat je a exportovat obrázky do tisku |
| **Zájemce, student** | základy | prohlížet hotové příklady a zkoušet změny |

### Čtyři postupy, které má aplikace pokrýt

1. **Nový popis u stroje.** Uživatel vybere druh hodin, založí ústrojí a zapisuje kola
   a pastorky tak, jak jdou za sebou. Schéma se průběžně překresluje, takže chybějící
   záběr nebo přehozené kolo je vidět hned. Na konci soubor uloží.
2. **Přepis z literatury nebo pramene.** Uživatel má text, tabulku počtů zubů nebo výkres.
   Zapisuje údaje, ke každému uvede zdroj (pole `pozn`, oddíl `reference`) a u odhadů
   nejistotu (`zuby_nejistota`). Tady později pomůže AI (kapitola 5).
3. **Kontrola a publikace.** Redaktor otevře hotový model, zkontroluje ho proti schématu
   a exportuje elevaci, čelní pohled a číselník ve stylu pro tisk, česky i anglicky, jako SVG
   nebo PDF.
4. **Prohlížení a učení.** Zájemce otevře některý z příkladů, přepíná pohledy a zkouší,
   co se stane, když změní počet zubů.

Předání hotového modelu do společné sbírky (e-mailem, přes GitHub) aplikace v první
verzi neřeší. Uložený soubor YAML je k tomu dostatečný.

## 3. Architektura

### Výchozí stav k 14. 12. 2026

- Jádro notace je dnes v Pythonu: `tools/` má zhruba 5 250 řádků, z toho kreslení
  (`render_svg.py`, `render_front.py`, `render_dial.py`, `symboly.py`, `styly.py`) asi
  3 600 a lineární zápis (`terse.py`) necelých 1 000.
- Kreslení potřebuje jedinou cizí knihovnu, PyYAML. Kontrola proti schématu
  (`check.py`) potřebuje navíc `jsonschema`.
- Notace je ve verzi 0.1 s návrhy pro 0.2 a dál se mění. Shodu kreslení hlídá `check.py`:
  každý z 86 uložených obrázků se musí vykreslit bajt po bajtu stejně.

Z toho plyne hlavní požadavek: aplikace musí kreslit **týmiž programy** jako repozitář.
Druhá implementace by se při každé změně notace rozešla s první.

### Varianty

| Varianta | Co to je | Pro | Proti |
|---|---|---|---|
| **A. SwiftUI + přibalený Python** | nativní rozhraní; Python běží jako pomocný proces uvnitř aplikace a volá `tools/` | výkresy shodné s repozitářem; změna notace znamená jen výměnu přibalených souborů; nativní vzhled a práce se soubory | přibalený Python je třeba podepsat a nechat ověřit u Applu (notarizace); aplikace bude větší o desítky MB |
| **B. SwiftUI + Pyodide ve skrytém webovém okně** | nativní rozhraní; Python běží ve WebAssembly stejně jako v živém editoru, jen z přibalených souborů | tatáž cesta jako dnešní editor; odpadá podepisování nativního Pythonu | pomalejší start a výpočet, větší spotřeba paměti; ladění přes dvě vrstvy |
| **C. Tauri** | dnešní webový editor zabalený do okna | nejméně práce; poběží i na Windows a Linuxu | není nativní; formulář by se psal webovými technologiemi |
| **D. Přepis jádra do Swiftu** | kreslení i lineární zápis znovu ve Swiftu | žádný Python; nejmenší a nejrychlejší aplikace; cesta na iPad | dvě implementace se budou rozcházet, dokud se notace mění; týdny práce bez nové funkce |

### Doporučení

**Varianta A**, s variantou B jako záložní. [Prototyp](prototyp-faze-0.md) ověřil
přibalení Pythonu a místní podpis. Distribuční podpis a notarizace závisejí na vývojářském
účtu Apple. Přepis do Swiftu (D) má smysl až po ustálení notace,
nejdřív s verzí 1.0. Tauri (C) nesplňuje zadání nativní aplikace.

### Stavba aplikace

| Část | Úloha |
|---|---|
| **Dokument** | soubor YAML na disku; aplikace ho otevírá, ukládá, průběžně zálohuje a drží historii změn pro krok zpět |
| **Formulář** | zadávání po ústrojích; pole se odvozují ze schématu a slovníku typů |
| **Náhled** | vykreslené SVG ve webovém zobrazení, tedy stejně jako v prohlížeči; přepínání pohledu, jazyka a stylu |
| **Jádro (pomocný proces)** | přibalený Python s kopií `tools/` a `schema/`; přijímá požadavky „vykresli“, „zkontroluj“, „převeď na lineární zápis“, „převeď z lineárního zápisu“ |
| **AI (později)** | návrh modelu z podkladů; výsledek jde vždy přes kontrolu a potvrzení uživatelem |

K jádru tři poznámky:

- **Pomocný proces, ne knihovna uvnitř aplikace.** Programy v `tools/` si jazyk a styl
  drží v globálních proměnných, takže požadavky musí jít jeden po druhém. Samostatný
  proces to zajistí přirozeně, při pádu neshodí aplikaci a zaseknutý výpočet jde ukončit.
- **Jedno vstupní rozhraní.** Web a aplikace volají kreslení, výpočty a převod do lineárního
  zápisu přes [tools/api.py](../tools/api.py). Modul zajišťuje také kontrolu modelu
  podle schématu a převod z lineárního zápisu pro aplikaci.
- **Verze notace je vidět.** Aplikace nese kopii `tools/` a `schema/` z určitého vydání
  repozitáře a ukazuje, které to je. Změny v pracovní kopii se projeví po sestavení
  aplikace. Přepnutí na jinou kopii přímo v aplikaci zůstává námětem pro vývoj.

### Rychlost

Při [měření prototypu](prototyp-faze-0.md#měření) na Apple M3 Max trvalo vytvoření SVG
Čechových hodin v běžícím jádře 24 ms pro elevaci, 19 ms pro číselník a **1,12 s pro
čelní pohled** (mediány pěti běhů). Prototyp kreslí jen zobrazený pohled po pauze 220 ms
v psaní. Novější změna zruší předchozí úlohu. Pokud Python právě počítá, aplikace
ho ukončí a pro další požadavek spustí znovu. Ve [fázi 2](macos-faze-2.md)
klesl čas čelního pohledu Čechových hodin na 43 ms. Stejnou úpravu `render_front.py`
používá webový editor.

### Soubory

- Dokumentem je **obyčejný soubor `.yaml`**, stejný jako v `examples/`. Otevře ho
  kterýkoli textový editor i webový editor a naopak.
- **Komentáře a úprava souboru se musí zachovat.** Příklady nesou v komentářích zdroje
  a výhrady (Čechovy hodiny mají 199 řádků, z toho desítky komentářů). Prototyp uchovává
  původní text a podle údajů z parseru nahrazuje jen upravovanou část. Při uložení
  beze změn musí všechny příklady zůstat bajtově shodné.
- Export: SVG (přímo z kreslení), PDF a PNG, vše ve zvoleném stylu a jazyce.

### Distribuce

- Mimo Mac App Store: podepsaná a notarizovaná aplikace ke stažení z vydání na GitHubu.
  Bez podpisu by ji macOS při prvním spuštění odmítl, což je pro uživatele, kterým je
  aplikace určena, nepřijatelná překážka.
- Podpis vyžaduje placený vývojářský účet Apple. Kdo ho bude držet, je otevřená otázka.
- Kód aplikace pod EUPL-1.2 jako `tools/`.

## 4. Editor

### Rozvržení okna

Tři sloupce: vlevo osnova modelu, uprostřed formulář, vpravo náhled.

- **Osnova:** hlavička, konstrukce, jednotlivá ústrojí (pohon, soukolí jicí, krok,
  oscilátor, soukolí bicí, ukazovací ústrojí), reference. Ústrojí jdou přidávat, mazat
  a řadit.
- **Formulář:** pro vybranou položku osnovy. U ústrojí tabulka prvků (typ, role, počet
  zubů, poznámka), pod ní hřídele a vazby.
- **Náhled:** přepínač elevace / čelní pohled / číselník, jazyk (česky, anglicky) a styl
  (web, tisk, tisk barevně, prezentace). Pod náhledem lineární zápis s tlačítkem pro
  zkopírování.

Formulář a text jsou dva pohledy na tentýž soubor: záložka „YAML“ ukáže zdrojový text
a změna v něm se promítne do formuláře.

### Zásady zadávání

- **Pole se řídí schématem.** Nabídka typů prvků, rolí a druhů kroku se bere ze schématu
  a ze slovníku typů, nápověda k poli z popisu ve schématu (je tam česky i anglicky).
  Když notace dostane nové pole, formulář ho nabídne bez úpravy aplikace.
- **Rychlý zápis soukolí.** Soukolí se dá zapsat jedním řádkem lineárního zápisu, například
  `96/12-96/12-90/12-Kk30-Ko`. Aplikace ho převede na prvky, hřídele a vazby
  (`terse.py --parse` to už umí). Pro zkušeného uživatele je to nejrychlejší cesta, formulář
  pak slouží k doplnění názvů, poznámek a zdrojů. Lineární zápis nenese hlavičku,
  identifikátory, poznámky ani rozměry, proto se hodí jen ke vkládání nových částí, ne
  k přepisu hotového modelu.
- **Identifikátory vznikají samy.** Aplikace je odvodí z typu a role (`hlavni-kolo-j`,
  `p-stredni`) a uživatel je může přepsat. Přejmenování opraví všechny odkazy.
- **Chyba je vidět u pole.** Kontrola proti schématu běží průběžně a hlášení se ukáže
  u pole, kterého se týká, ne jako výpis z programu. Totéž platí pro odkaz na neexistující
  prvek nebo hřídel.
- **Nejistota a zdroj jsou součástí zadání.** U počtu zubů je vedle pole odchylka
  (`zuby_nejistota`) a zdroj údaje. Zásada notace, že se zapisuje jen doložené, má být
  ve formuláři pohodlnější než její porušení.
- **Šablony.** Nový dokument se zakládá z prázdné kostry podle druhu hodin nebo z některého
  z přibalených příkladů.

### Co přijde až po první verzi

- **Výpočty.** Ve fázi 2 používají aplikace, web i příkazová řádka
  [tools/vypocty.py](../tools/vypocty.py). Vedle formuláře se zobrazují převody,
  doby otáček hřídelí, počet kyvů za hodinu a doba chodu podle dostupných údajů.
- **Propojení náhledu s formulářem.** Klepnutí na kolo v elevaci nebo čelním pohledu
  vybere jeho řádek ve formuláři a naopak. Kreslicí programy předávají aplikaci
  souřadnice s identifikátory odděleně od SVG, aby výběr nezasahoval do exportu.
- **Grafový editor soukolí.** Kola a hřídele se skládají myší přímo v obrázku. Je to
  nejpracnější část a má smysl až ve chvíli, kdy formulář potvrdí, že model jde pohodlně
  zadávat.

## 5. Umělá inteligence

Článek o horonotaci už popisuje, jak nechat model připravit jazykovým modelem ve veřejné
službě. Aplikace má totéž nabídnout **bez odeslání podkladů mimo vlastní zařízení**, což je
podstatné u nepublikovaných restaurátorských zpráv a fotografií ze soukromých sbírek.

### K čemu ji použít

| Podklad | Co AI udělá | Spolehlivost |
|---|---|---|
| **Slovní popis stroje** | navrhne ústrojí, prvky a vazby | dobrá, pokud popis uvádí počty zubů |
| **Tabulka počtů zubů** (sken, fotografie stránky) | přečte tabulku a rozdělí ji do soukolí | dobrá u tištěné tabulky, horší u rukopisu |
| **Fotografie stroje** | navrhne stavbu: kolik soukolí, jaký krok, jaký pohon | počty zubů z fotografie jsou jen odhad a vždy se zapíší s nejistotou |

### Pravidla

1. **AI jen navrhuje.** Výsledek je návrh modelu, který projde kontrolou proti schématu
   a uživatel ho přijme po částech. Do souboru se nic nezapíše bez potvrzení.
2. **Jen údaje z podkladů.** Co v podkladech není, se vynechá. Aplikace posílá modelu
   stejná pravidla, jaká doporučuje článek: nejistý počet zubů s odchylkou, u každého počtu
   zdroj, na konci seznam otázek k tomu, co chybí.
3. **Návrh je odlišený.** Hodnoty z AI jsou ve formuláři označené, dokud je uživatel
   nepotvrdí.
4. **Nic neodchází bez vědomí uživatele.** Výchozí nastavení pracuje jen na tomto Macu.
   Server nastavuje uživatel sám a aplikace před odesláním ukáže, kam podklady půjdou.
5. **Aplikace funguje i bez AI.** Na počítači, kde žádný model není, se jen nezobrazí
   nabídka „Navrhnout z podkladů“.

### Kde model poběží

Tři možnosti za jedním rozhraním, uživatel volí v nastavení:

| Možnost | Co to je | Omezení |
|---|---|---|
| **Model v systému** (Apple Foundation Models) | jazykový model, který je součástí macOS; umí vracet výstup v předepsané struktuře | jen na Macích s podporou Apple Intelligence a se zapnutou funkcí; vstupy musí být v podporovaném jazyce – **podporu češtiny je třeba ověřit**; zda přijímá obrázky, je třeba ověřit |
| **Model stažený do aplikace** (MLX) | otevřený jazykový model spuštěný přímo na Macu, i s podporou obrázků | jen procesory Apple; model má jednotky GB a stahuje se zvlášť; na starších strojích pomalý |
| **Vlastní server** | model na serveru v téže organizaci, připojený přes běžné rozhraní | uživatel zadá adresu a klíč; klíč se ukládá do Klíčenky |

Čtení tabulek ze skenů může obstarat rozpoznávání textu vestavěné v macOS, bez jazykového
modelu. U tabulek složených hlavně z čísel na jazyce příliš nezáleží.

Co stojí za vyzkoušení: malému modelu v zařízení zadat, aby psal **lineární zápis**
místo celého YAML. Je mnohem kratší, má přesnou gramatiku a `terse.py` ho buď přijme, nebo
odmítne s chybou. Názvy, poznámky a zdroje by se doplnily ve formuláři.

### Zkouška s otevřenými modely (prosinec 2026)

Převod slovního popisu na model byl vyzkoušen na sedmi příkladech z `examples/`. Osmý,
`ukazka-jednoduchy`, posloužil jako vzorový pár popis–model v zadání. Ke každému příkladu
napsal jiný jazykový model souvislý český popis podle hotového YAML (239 až 1589 slov).
Zkoušený model dostal jen popis, pravidla z kapitoly 5, vzorový pár a schéma, podle
kterého musel odpovědět. Výsledek se porovnal s ručně psaným příkladem: počty zubů, záběry
kol, sestavy na hřídelích, druh kroku, kontrola schématem a vykreslení. Teplota 0, jeden
běh na příklad.

| Model | Kde běžel | Platný a vykreslitelný | Zacyklení | Doplněno nad popis | Čas na příklad |
|---|---|---|---|---|---|
| Qwen 3.5 9B | Mac s M3 Max a 36 GB, Ollama | 5 ze 7 | astroláb, Čech | 2 kola u Pražského orloje | 17–42 s |
| **Qwen 3.8 27B** | server se 128 GB sdílené paměti, llama.cpp | **7 ze 7** | žádné | nic kromě kola, které přidaly všechny tři modely (níže) | 1–3 min |
| Qwen4 35B-A3B | týž server | 5 ze 7 | Čech; u astrolábu za 30 min žádná odpověď | kotvový krok u orloje podle Táborského, kolo u Pražského orloje | 1,5–2,5 min |

**Co z toho plyne:**

1. **Generovací schéma musí být přísnější než schéma notace.** Ve schématu notace je skoro
   všechno nepovinné. S ním vrátily Qwen 3.5 9B i Qwen4 u všech příkladů model bez jediného
   prvku: popis rozepsaly do konstrukce a referencí a dva výstupy se zacyklily na
   odkazech. Teprve schéma, které vyžaduje neprázdné ústrojí, prvky, hřídele a vazby
   a pole `reference` vynechává, je donutilo soukolí opravdu zapsat. Aplikace proto
   potřebuje vlastní schéma pro generování. Výsledek pak projde běžnou kontrolou.
2. **Jednoduché stroje zvládnou všechny tři modely.** U věžních hodin s počitadlem
   a italských věžních hodin souhlasily počty zubů, záběry i hřídele beze zbytku. Občas
   chyběl druh kroku, i u nejlepšího modelu.
3. **Dlouhý popis je třeba dělit.** Popis Čechových hodin (1589 slov) nezvládl celý žádný
   model. Qwen 3.8 27B zapsal 11 z 23 kol, ale každé správně. Ostatní dva se zacyklily.
   Aplikace má posílat popis po ústrojích a výsledky skládat. Každé volání potřebuje strop
   délky odpovědi a časový limit.
4. **Modely si doplňují.** U bicích věžních hodin přidaly všechny tři shodně jedno kolo,
   které v ručně psaném příkladu není. Jinak Qwen 3.8 27B nic nevymyslel. Qwen4 doplnil
   kotvový krok k orloji ze 16. století, kdy kotvový krok ještě neexistoval. Pravidla
   z kapitoly 5 (AI jen navrhuje, uživatel potvrzuje po částech) tím platí beze změny.
5. **Čeština bez cizích znaků.** Žádný výstup neobsahoval cyrilici ani čínské znaky.
   Výstupy jsou ale krátké a jde v nich hlavně o strukturu, ne o souvislý text.
6. **27B na Macu s 36 GB nestačí.** Qwen 3.8 27B (18 GB) pracoval na nejmenším příkladu
   přes hodinu, protože systém odkládal paměť na disk. Výsledek byl přitom bezchybný. Pro
   model stažený do aplikace tedy na běžném Macu připadá v úvahu třída kolem 9B.

**Doporučení:** jako výchozí model Qwen 3.8 27B na vlastním serveru; Qwen 3.5 9B jako
rychlá volba přímo na Macu pro jednoduché stroje, s pečlivou kontrolou výsledku; Qwen4
zatím ne.

**Výhrady.** Sedm příkladů, každý v jediném běhu. Popisy psal model podle hotových YAML,
takže používají stejné názvy a uvádějí počty zubů jasně. Skutečná restaurátorská zpráva
nebo sken z literatury bude těžší. Tabulky ze skenů a fotografie zkoušeny nebyly.

## 6. Rozsah první verze

**Obsahuje:**

- otevření, uložení a průběžné zálohování souboru YAML, se zachováním komentářů;
- formulář pro hlavičku, konstrukci, ústrojí, prvky, hřídele, vazby a reference;
- rychlý zápis soukolí lineárním zápisem;
- živý náhled elevace, čelního pohledu a číselníku, česky i anglicky, ve čtyřech stylech;
- průběžnou kontrolu proti schématu s hlášením u pole;
- lineární zápis pod náhledem;
- záložku se zdrojovým textem YAML;
- export SVG a PDF;
- příklady z `examples/` jako šablony;
- rozhraní česky a anglicky.

**Neobsahuje:** AI, grafový editor, výpočty převodů, propojení náhledu s formulářem,
odesílání do společné sbírky, verzi pro iPad, Windows a Linux.

**Kdy je první verze hotová:**

1. Všechny příklady z `examples/` jde otevřít a bez změny uložit bajtově stejně.
2. Vykreslení každého příkladu v aplikaci se bajtově shoduje se souborem v `render/`.
3. Model `ukazka-jednoduchy` jde zadat od prázdného dokumentu jen formulářem, bez psaní
   YAML, a výsledek projde `check.py`.
4. Aplikace se po stažení spustí na cizím Macu bez varování systému a pracuje bez sítě.

## 7. Fáze

Odhady jsou hrubé a počítají s jedním vývojářem, který má k ruce AI asistenta.

| Fáze | Obsah | Výsledek | Odhad |
|---|---|---|---|
| **0 – technický prototyp** | okno s náhledem příkladů, přibalený Python, místní podpis a zkouška zachování komentářů | [varianta A, měření a podmínky notarizace](prototyp-faze-0.md) | dny |
| **1 – první verze** | rozsah z kapitoly 6 a modul `tools/api.py` | [místní sestavení](macos-faze-1.md), zbývá distribuce | 4–6 týdnů |
| **2 – pohodlí** | výpočty převodů a doby chodu v `tools/`; propojení náhledu s formulářem; zrychlení čelního pohledu | [místní sestavení a měření](macos-faze-2.md) | 2–3 týdny |
| **3 – AI** | návrh ze slovního popisu, potom z tabulky, nakonec z fotografie | první verze modelu z podkladů | 3–4 týdny |
| **4 – grafový editor** | skládání soukolí myší | zadávání bez formuláře | 4–8 týdnů |
| **později** | přepis jádra do Swiftu po ustálení notace; iPad | menší aplikace, práce ve věži na tabletu | – |

Každá fáze končí použitelnou aplikací. Po fázi 1 se dá přestat a nic nezůstane napůl.

## 8. Rizika

| Riziko | Dopad | Opatření |
|---|---|---|
| Podpis a notarizace aplikace s přibaleným Pythonem se zadrhnou | zdržení první verze | místní podpis ověřen, distribuční podpis a notarizaci vyzkoušet po volbě držitele účtu |
| Knihovna `jsonschema` vyžaduje zkompilovanou součást (`rpds-py`) | složitější přibalení a podpis | přibalení a místní podpis ověřeny ve fázi 0 |
| Notace se změní (0.2 a dál) | formulář přestane odpovídat | pole odvozená ze schématu; `tools/` se přibalují, nepřepisují; aplikace ukazuje verzi notace |
| Uložení poškodí ručně psaný soubor (komentáře, úprava) | ztráta zdrojů a výhrad zapsaných v komentářích | uchovat původní text, kontrolovat výsledek úprav a před vydáním ověřit všechny příklady |
| Čelní pohled se kreslí sekundy | náhled se při psaní zadrhává | prodleva, rušení a obnova jádra ověřeny v prototypu, výběr polohy popisků zrychlen ve fázi 2 |
| Web a aplikace se rozejdou | dva editory kreslí různě | společný modul `tools/api.py`; `check.py` zůstává měřítkem |
| AI doplní „typické“ řešení, které v podkladech není | nedoložené údaje v modelu | pravidla z kapitoly 5; počty zubů z fotografií vždy s nejistotou; potvrzení po částech |
| Model v systému není dostupný nebo neumí česky | AI nefunguje u části uživatelů | tři možnosti běhu modelu; aplikace je plně použitelná bez AI |
| Model se u dlouhého popisu zacyklí nebo neodpoví | uživatel čeká a nedostane nic | přísné generovací schéma; popis po ústrojích; strop délky odpovědi a časový limit (viz zkouška v kapitole 5) |
| Údržba dvou rozhraní jedním člověkem | zastarání jednoho z nich | tenké rozhraní nad společným jádrem; žádná logika notace ve Swiftu |
| Grafový editor spotřebuje víc času, než se čeká | odklad užitečnějších věcí | až jako čtvrtá fáze; rychlý zápis soukolí pokryje většinu potřeby dřív |

## 9. Otevřené otázky

1. **Komu má první verze sloužit nejdřív?** Hodináři u stroje, nebo redaktorovi sbírky?
   První vede k důrazu na formulář a šablony, druhé na kontrolu a export.
   *Doporučení:* hodináři u stroje; redaktor si vystačí se záložkou YAML.
2. **Kde bude kód aplikace?** V tomto repozitáři (`app/macos/`), nebo v samostatném?
   *Doporučení:* v tomto, protože aplikace přibaluje `tools/` a `schema/` a jeden commit
   pak popisuje stav, který k sobě patří.
3. **Kdo bude držet vývojářský účet Apple** potřebný k podpisu: spolek, nebo jednotlivec?
   A má aplikace mířit i do Mac App Store? *Doporučení:* zatím jen stažení z GitHubu.
4. **Nejstarší podporovaný macOS a procesory Intel.** Starší Macy členů spolku mluví pro
   širší podporu; každá další verze systému a druhá architektura přidávají zkoušení.
   *Doporučení:* jen procesory Apple a dvě poslední verze macOS, AI jen tam, kde je dostupná.
5. **Patří výpočty převodů a doby chodu už do první verze?** Uživateli u stroje hned
   ukážou chybu v počtu zubů. *Doporučení:* do fáze 2, ale jako první položku.
6. **Kterým podkladem má AI začít:** slovním popisem, tabulkou, nebo fotografií?
   *Doporučení:* tabulkou a slovním popisem; fotografie až nakonec.
7. **Smí aplikace nabídnout i veřejné služby AI,** nebo jen model na Macu a vlastní server?
   *Doporučení:* jen místní model a vlastní server; kdo chce veřejnou službu, má postup
   v článku.
8. **Má notace dostat pole pro stav ověření údaje** (například „navrženo, nepotvrzeno“)?
   Bez něj se označení návrhu z AI po uložení ztratí, nebo skončí v poznámce.
9. **Počítá se do budoucna s iPadem?** Pokud ano, vyplatí se přepis jádra do Swiftu dřív,
   protože přibalený Python je na iPadu výrazně pracnější.
10. **Název a ikona aplikace.** Pracovní název je „Horonotace“.

## Příloha: co je ověřeno a co ne

**Ověřeno v repozitáři (14. 12. 2026):**

- rozsah `tools/` a jejich závislosti (PyYAML pro kreslení, `jsonschema` pro `check.py`);
- `jsonschema` 4.26 závisí na zkompilované knihovně `rpds-py`;
- živý editor tehdy neměl otevření souboru, uložení ani export;
- `check.py`: 8 příkladů bez chyb schématu, 86 obrázků beze změny;
- tehdejší časy pro `cech-1525` byly 14 ms pro elevaci, 4 ms pro číselník, pod 1 ms
  pro lineární zápis a 2,1 s pro čelní pohled (kapitola 3 už uvádí měření prototypu);
- kreslení si jazyk a styl drží v globálních proměnných (`LANG`, `styly.use`);
- vykreslené SVG nenese identifikátory prvků;
- `terse.py` převádí lineární zápis na model (`--parse`) i zpět;
- schéma mělo pole `zuby_nejistota`, společná kalkulačka tehdy chyběla.

**Ověřeno v dokumentaci výrobců:**

- Apple Foundation Models: model v zařízení, výstup v předepsané struktuře, nutná kontrola
  dostupnosti a zapnutá Apple Intelligence, vstupy v podporovaném jazyce;
- MLX pro Swift: spouští jazykové modely i modely s podporou obrázků na procesorech Apple.

**Ověřeno zkouškou (14. 12. 2026), podrobně v kapitole 5:**

- převod slovního popisu na model otevřenými modely Qwen 3.5 9B, Qwen 3.8 27B
  a Qwen4 35B-A3B na sedmi příkladech, s výsledky porovnanými proti ručně psaným modelům;
- nutnost přísnějšího schématu pro generování;
- zacyklení u dlouhých popisů a rychlost na Macu s 36 GB.

**Ověřeno v [prototypu fáze 0](prototyp-faze-0.md) dne 18. 12. 2026**

- Varianta A v `app/macos/` funguje s přibaleným Pythonem včetně `jsonschema` a `rpds-py`.
  Podpis ad hoc prošel kontrolou po čistém i přírůstkovém sestavení a po přesunu aplikace
  do jiné složky. Aplikace zabírá 45,9 MiB.
- Od spuštění po dekódování prvního SVG uplynulo při potlačeném uspání 443 ms a 432 ms
  (mediány dvou sérií po pěti spuštěních). Jádro vykreslilo všech 103 SVG shodně s repozitářem.
  Testy ověřily odmítnutí poškozeného obrázku
  i obnovení náhledu po zrušení úlohy nebo překročení časového limitu.
- Při úplném přepisu přes `ruamel.yaml` se ztratilo pět řádků komentářů. Uchování původního
  textu umožnilo uložit všech 11 příkladů bez úprav bajtově shodně.
- [Společná čtečka YAML](../tools/yaml_merge.py) odhalí opakované klíče, cyklické odkazy
  i chyby v hodnotách, které jiná mapa přepíše. Přednost má výslovný údaj v cílové mapě,
  jinak první zdroj s daným klíčem. Schéma hodin se uplatní až na výsledný model.
  Obě pořadí zdrojů jsme ověřili v aplikaci, v nástrojích i ve webovém editoru v Chromu.
- Čtečka odmítne mapu či seznam označené jako skalár a u chybného údaje uvede typ
  a řádek. V běžné mapě přijme klíč `=` i bez uvozovek a rozpozná jeho opakování.
  Alias klíče `=` lze použít jako hodnotu a alias hodnoty `=` jako klíč.
  Oba směry fungují i při sloučení jedné mapy nebo seznamu map.
  Pokud se klíč opakuje přes alias, aplikace, nástroje i webový editor
  označí řádek druhého výskytu klíče v dané mapě.
- Skripty `terse.py` a `periody.py` fungují i v izolovaném režimu Pythonu 3.12 a 3.13.

**Ověřeno v [místním sestavení fáze 1](macos-faze-1.md) dne 18. 12. 2026**

- Otevření a uložení přes systém dokumentů macOS zachovalo všech 11 příkladů
  bajtově shodných. Změna počtu zubů se promítla do náhledu a šla vrátit.
- Z prázdné kostry vznikl přes rozhraní formuláře model `ukazka-jednoduchy`.
  Prošel kontrolou `check.py` se stejnými dvěma známými upozorněními na periody.
  Všech 103 SVG z jádra aplikace se shoduje s výkresy v repozitáři.
- Testy ověřily přejmenování místních odkazů, vkládání soukolí bez přepisu
  existujících částí, export SVG, PDF a PNG a webový editor po přechodu na společné API.
- [Regresní zkoušky po review](macos-faze-1.md#regrese-po-prvním-review) pokrývají
  také oddělení os při opakovaném vložení, konstrukci a verzi modelu, komentáře
  a nápisy v YAML, obnovu lineárního zápisu a okraje PDF v obou orientacích.
- [Další zkoušky formuláře](macos-faze-1.md#regrese-po-druhém-review) ověřily
  zachování skupin os při změně ID, slučovaných map a poznámek v seznamech.
  Po odebrání i obnovení posledního prstence zůstává dokument platný.
- [Zkoušky pořadí](macos-faze-1.md#regrese-po-třetím-review) potvrdily, že legenda
  číselníku respektuje pořadí volných nápisů z formuláře a přesuny v detailu
  ústrojí ponechají skryté položky na původních místech.
- [Kontrola typu prvku a úprav nápisů](macos-faze-1.md#regrese-po-čtvrtém-review)
  ověřila hlášení chyby u pole a hromadné mazání nápisů. Při samostatném
  selhání převodu na lineární zápis lze platný výkres dál exportovat.
- [Zkouška pole Texty](macos-faze-1.md#regrese-po-pátém-review) potvrdila, že
  koncové odřádkování LF ani CRLF nemění uložené nápisy ani legendu číselníku.
- [Kontrola ID a seznamů](macos-faze-1.md#regrese-po-review-pr-3) potvrdila,
  že koncové odřádkování v identifikátoru nezpůsobí záměnu prvků na hřídeli.
  Blokové seznamy **Nese** a **Funkce** lze zkrátit se zachováním poznámek.

**Ověřeno v [místním sestavení fáze 2](macos-faze-2.md) dne 19. 12. 2026**

- Výpočty fungují v obou jazycích, při úpravě formuláře i ve webovém editoru.
  Čechovy hodiny mají podle soukolí 2 352 kyvů za hodinu. U příkladu
  `vezni-jici-bici` vychází pro jicí soukolí 3 600 kyvů za hodinu a 64 hodin chodu.
- [Po opravách z review](macos-faze-2.md#regrese-po-review) jsme ověřili výpočty
  na unášeči v obou pořadích hřídelí, obě možné periody při neznámém směru,
  výběr kol na společné kružnici a stažení čelního pohledu s dlouhým popiskem.
- [Druhé ověření](macos-faze-2.md#regrese-po-druhém-review) pokrylo i zpětné
  odvození směru od hnaného kola, výpočet soukolí na ramenu neznámé rychlosti,
  nepřiřazená kroková kola a shodu výkresů i lineárního zápisu pro `96` a `96.0`.
- [Třetí ověření](macos-faze-2.md#regrese-po-třetím-review) potvrdilo obě možné
  periody při neznámém směru ramena, kontrolu směru i bez počtu zubů
  a výběr blízkých souosých kol ve třech velikostech náhledu.
- [Čtvrté ověření](macos-faze-2.md#regrese-po-čtvrtém-review) potvrdilo shodu
  aplikace, webu a nástrojů u vnořených ramen, odvalování po pevném kole
  i kontroly směru v uzavřeném soukolí s neznámým počtem zubů.
- [Páté ověření](macos-faze-2.md#regrese-po-pátém-review) potvrdilo správnou
  periodu při neznámém směru středového kola i zpětné odvození směru ramena
  přes záběr bez známého počtu zubů.
- [Šesté ověření](macos-faze-2.md#regrese-po-šestém-review) potvrdilo přenos
  směru přes mezikolo bez zadané periody a počtu zubů. Příkaz `periody.py --check`
  ověřuje, že všechny přímé vstupy lze splnit současně. Aplikace a webový
  editor nadále počítají jen s otevřeným modelem.
- [Sedmé ověření](macos-faze-2.md#regrese-po-sedmém-review) potvrdilo správnou
  dobu chodu bubnu na vnořeném ramenu i bez znalosti rychlosti vnějšího
  ramena. Kontrola vstupů v příkazové řádce pozná jeden soubor i pod
  různými jmény.
- [Osmé ověření](macos-faze-2.md#regrese-po-osmém-review) potvrdilo převod
  6 k hodinovému signálu Čechových hodin. Spojka dvou prvků na téže hřídeli
  už nepřeruší výpočet celkového převodu.
- [Deváté ověření](macos-faze-2.md#regrese-po-devátém-review) potvrdilo,
  že výpočty upozorní na odhad u prvku, hřídele, vazby i ústrojí.
  Více odhadů v jednom modelu vyvolá jediné upozornění.
- Výběr kola funguje oběma směry i při přepnutí pohledu. Tisk a export zachovávají
  původní výkres. Všech 220 porovnaných variant elevace a čelního pohledu
  se po bajtech shoduje s verzí před úpravou.
- Zrychlení čelního pohledu jsme změřili na stejném přibaleném Pythonu před
  úpravou i po ní. U Čechových hodin je vykreslení přibližně 27× rychlejší.

**Zbývá ověřit**

- podpis Developer ID, notarizaci a první spuštění stažené aplikace na jiném Macu;
- úpravy složitých ručně psaných dokumentů s kotvami a aliasy přímo ve formuláři
  (místní verze pro ně nabízí zdrojovou záložku YAML);
- start a rychlost varianty B (Pyodide z přibalených souborů);
- podpora češtiny a obrázků v modelu, který je součástí macOS;
- kvalita rozpoznání tabulek zubů ze skenů a rukopisů;
- všechny časové odhady v kapitole 7.
