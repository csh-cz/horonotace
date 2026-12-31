# Changelog

Formát dle [Keep a Changelog](https://keepachangelog.com/cs/1.1.0/);
verzování [SemVer](https://semver.org/lang/cs/).

## [Nevydáno]

### Přidáno
- Připomínku k návrhu nebo zápis vlastního stroje lze z úvodní stránky
  poslat formulářem, bez účtu na GitHubu.
- Kliknutím nebo klepnutím na symbol otevřete formulář nové součásti.
  Ze samostatného katalogu začnete nový stroj, tlačítkem **Z katalogu**
  přidáte součást do otevřených hodin. Výběr respektuje jazyk zápisu YAML.
- Stránka **Symboly** vysvětluje elevaci na výkresu závažového stroje,
  porovnává uložení kol a vazby a nabízí 48 značek s českým a anglickým
  popisem i zápisem v YAML. Galerie obsahuje jen příklady strojů.
  Staré odkazy na list symbolů zachovají jazyk i zvolený styl.
- Na telefonu a tabletu otevřete formulář dvojitým klepnutím na součást
  ve výkresu. Jednotlivými klepnutími dál vybíráte i překrývající se kola.
- Dvojklik na součást ve výkresu otevře přímo formulář pro její úpravu.
  Funguje ve všech čtyřech pohledech českého i anglického editoru,
  také při práci v YAML a na celé obrazovce.
- Živý editor se v obou jazycích otevírá ve formuláři. Zápis lze otevřít
  tlačítkem **Zobrazit YAML** nebo přímo parametrem `?input=yaml`.
- V živém editoru lze přes **Nové hodiny** sestavit stroj od začátku
  nebo začít kolem a pastorkem. Český i anglický **Formulář** propojuje
  seznam součástí s výkresem. Při přejmenování upraví i místní odkazy
  a před smazáním součásti zkontroluje, zda se ještě používá.
- Živý editor propojuje český i anglický YAML s výkresem. Kliknutí na
  součást vybere její definici. Kurzor v definici nebo na odkazu zvýrazní
  součást v elevaci, čelním pohledu, na číselníku nebo v přehledu ústrojí.
  V čelním pohledu lze přepnout mezi výběrem záběru a definice v YAML.
  Na telefonu se od definice vrátíte tlačítkem **Zobrazit ve výkresu**.
- Aplikace pro macOS převádí otevřený YAML mezi češtinou a angličtinou přímo
  ve formuláři i v zobrazení zdrojového textu. Používá stejný převodník jako živý editor.
- Poměr velikostí výkresu a 3D modelu v režimu **Vedle sebe** lze měnit
  tažením dělicí čáry nebo šipkami i na celé obrazovce. Dvojklik nebo
  klávesa **Enter** obnoví výchozí rozložení.
- V režimu **Vedle sebe** lze u všech čtyř orlojů zvětšit oba pohledy
  na celou obrazovku a vybírat záběr z horní nabídky. Přepnutí zachová
  natočení 3D modelu i průběh přehrávání. Na výšku se pohledy řadí pod sebe.
- Záložka **Vedle sebe** v galerii propojuje čelní pohled a 3D model
  astrolábu, Staroměstského orloje, Cremony a Clusone. Výběr záběru
  i ovládání pohybu fungují z obou pohledů. Společný pohled na publikovaný
  příklad lze otevřít také z editoru.
- Při přepnutí mezi čelním pohledem a 3D modelem se u všech 27 záběrů
  astrolábu, Staroměstského orloje, Cremony a Clusone zachová poloha obou
  kol, rychlost i stav přehrávání. Platí to i pro minutové kroky pražského
  jicího stroje a pro otevření původního 3D modelu z editoru.
- Galerie i editor přehrávají v čelním pohledu vybraný záběr astrolábu,
  Staroměstského orloje, Cremony a Clusone. Pohyb lze zastavit, zpomalit
  a procházet posuvníkem. Převod se řídí počty zubů a chodů šneku v zápisu.
- V čelních pohledech astrolábu, Staroměstského orloje, Cremony a Clusone
  lze v galerii i editoru vybrat záběr klepnutím na kolo, pastorek nebo šnek.
  Opakovaným klepnutím na stejné místo projdete překrývající se záběry.
- U všech čtyř orlojů lze přejít ze zvýrazněného záběru přímo do 3D
  a zpět do čelního pohledu. Galerie si výběr pamatuje i při odbočce
  na číselník nebo elevaci. Samostatný model odkazuje na odpovídající
  výkres a editor na zvolený záběr v původním 3D modelu.
- V čelních pohledech [Cremony](gallery.html?lang=cs&example=cremona-torrazzo&layer=E&pair=r16-17)
  a [Clusone](gallery.html?lang=cs&example=clusone-fanzago&layer=E&pair=c3-4)
  lze zvýraznit všech 16 záběrů. Výběr se zachová při přechodu mezi galerií,
  3D modelem a editorem i v exportech SVG, PNG a PDF.
- V galerii a živém editoru lze přibližovat a posouvat výkresy, přizpůsobit
  je oknu a prohlížet je na celé obrazovce. Ovládání podporuje myš, dotyk
  i klávesnici v češtině a angličtině.
- Živý editor zvýrazňuje syntaxi YAML, čísluje řádky a automaticky odsazuje
  nové řádky. Klíče a hodnoty našeptává podle českého nebo anglického schématu
  nezávisle na jazyku rozhraní.
- V české i anglické galerii lze sledovat devět záběrů [orloje v Cremoně](gallery.html?lang=cs&example=cremona-torrazzo&layer=3D&pair=r16-17)
  a sedm [orloje v Clusone](gallery.html?lang=cs&example=clusone-fanzago&layer=3D&pair=c3-5).
  Detail ukazuje obě kola v pohybu, počty zubů a dobu otáčky hnaného kola.
  U planetových převodů se pohled otáčí s nosičem.
- [3D model Staroměstského orloje](gallery.html?lang=cs&example=praga-orloj&layer=3D&pair=correction-1)
  umožňuje sledovat všech osm záběrů v detailu i jako celou dvojici. Výběr
  se přenáší mezi čelním pohledem a modelem, do editoru i do odkazu
  v české a anglické galerii.
- Živý editor ověřuje český i anglický YAML podle schématu a kontroluje odkazy
  v dokumentu, periody a směry otáčení. Hlášení v panelu Diagnostika vedou
  přímo na příslušné řádky zápisu.
- [Čelní pohled Staroměstského orloje](gallery.html?lang=cs&example=praga-orloj&layer=E&pair=correction-1)
  v galerii a editoru umožňuje zvýraznit jednotlivé záběry astrolábu, obou
  stupňů opravy Měsíce z roku 1866 a jicího soukolí. Vybranou dvojici lze
  sdílet odkazem a exportovat jako SVG, PNG nebo PDF v obou jazycích.
- [Staroměstský orloj](examples/praga-orloj.yaml) a jeho [anglický zápis](examples/en/praga-orloj.yaml)
  obsahují tři samostatné pastorky, opravný převod Měsíce z roku 1866, jicí
  soukolí k větrníku a gravitační strojek v kouli. Ze stejného zápisu vycházejí
  diagramy i 3D model. Čelní pohled ukazuje oba stupně opravy vedle sebe.
- [Staroměstský orloj ve 3D](model3d/praga-orloj/README.md) v české i anglické
  galerii. Sedm pohledů ukazuje jicí soukolí, tři souosá kola, opravu pohonu
  Měsíce z roku 1866 a pohyb ukazatelů na astronomickém číselníku.
- Živý editor otevírá a stahuje soubory YAML, automaticky ukládá místní koncepty
  a před nahrazením rozpracovaného dokumentu žádá o potvrzení.
- [Interaktivní 3D model astrolábu](model3d/orloj-astrolab/README.md) v galerii.
  Lze vybrat dvojici kol a pastorků, přiblížit záběr zubů, zpomalit čas
  a sledovat rozdílné otáčení tří souosých kol. Výběr se zachová při přechodu
  mezi 3D modelem a čelním pohledem.
- Živý editor převádí rozepsaný YAML mezi češtinou a angličtinou nezávisle
  na jazyku rozhraní. Zachovává komentáře, identifikátory a formátování.
- V čelním pohledu zjednodušeného astrolábu lze zvýraznit záběr pro Slunce,
  zvěrokruh nebo Měsíc. Volba v galerii se přenáší do editoru a jeho exportů.
- [Přehled českých a anglických klíčů YAML](spec/yaml-cs-en.md) a kontroly úplnosti slovníku
  ve schématech, příkladech a formuláři. Anglické příklady používají pro orloj
  `type: astronomical-clock` a anglické názvy indikací v Cremoně a Clusone.
- [Olomoucký orloj — stav po Briegelově opravě 1810–1811](examples/olomouc-orloj-1811.yaml)
  česky i [anglicky](examples/en/olomouc-orloj-1811.yaml), s přehledem ústrojí, elevací a čelním
  pohledem v galerii. Co hlavní stroj poháněl, je zapsané podle Jurendeho kalendáře na rok 1813
  (s. 128–131), vazba na věžní hodiny radnice podle spisu z roku 1811 (AMO, inv. č. 675).
  Počty zubů jsou jen u dochovaných kol astrolábu (57/114, 57/118, 59, 30, 73) a u tří pastorků,
  které z nich plynou. Tvar a rozmístění strojů podle Leowillova řezu z roku 1832 jsou předpoklad.
- Galerie umí u jednoho příkladu ukázat přehled ústrojí vedle elevace a čelního pohledu.
- [Olomoucký orloj — návrh obnovy z roku 1866](examples/olomouc-orloj-1866.yaml) česky
  i [anglicky](examples/en/olomouc-orloj-1866.yaml), s elevací a čelním pohledem v galerii.
  Nerealizovaný společný návrh J. Holluba (normální stroj s remontoárem, čtvrťové a hodinové
  bití) a G. Schmidta (astronomické soukolí). Počty zubů jicího a bicích soukolí podle
  Hollubovy „Proposition“ (AMO, inv. č. 675), astroláb s náhonem 43/64 a vlastními pastorky
  247/331, 256/344 a předlohou 17/10 · 16/11 k měsíčnímu kolu 148/509 a fáze Měsíce s věncem
  57 podle Schmidta (1868, s. 197–201). Pořadí kol v jicím a bicích soukolích, uvolňování
  hlavního stroje každou minutu a jeho pohon jsou zapsány jako předpoklad: popis k Tab. II
  se nedochoval.
- [Fanzagův orloj v Clusone (1583)](examples/clusone-fanzago.yaml) česky
  i [anglicky](examples/en/clusone-fanzago.yaml), s elevací, čelním pohledem a číselníkem
  v galerii. Astronomické ústrojí podle rukopisného listu z konce 18. století a výukového
  panelu z roku 2013: náhon 8/32, kola Slunce (57) a Měsíce (59) na společném kuželovém
  pastorku s 19 zuby a zvěrokruh odvozený z Měsíce převody 20/40, 15/36 a 26/67 na kole
  Slunce. Kola fází Měsíce (40/40) a jicí i bicí stroj jsou zapsány s nižší jistotou.
  Nový druh indikace `delka-noci` ve [slovníku typů](spec/slovnik-typu.md).
- Číselník (vrstva D): prstenec hodin respektuje pole `smer`, takže číslice mohou růst
  proti směru hodinových ruček.
- [Orloj na Torrazzu v Cremoně (1583)](examples/cremona-torrazzo.yaml) česky
  i [anglicky](examples/en/cremona-torrazzo.yaml), s elevací, čelním pohledem a číselníkem
  v galerii. Soukolí podle studie M. Margottiho (2013) a schématu V. Ferraroniho: hodiny,
  Měsíc, Slunce a uzly měsíční dráhy na čtyřech soustředných hřídelích. Rozměry číselníku
  jsou ověřené na fotografii, dějiny a tři stroje podle Museo Verticale. Kolíčkový krok
  s kyvadlem a závěrkové kolo pro dvojí bití (francouzské a italské hodiny, 1786) podle
  studií A.R.A.S.S. z let 2019 a 2022. Nové druhy indikace
  `drakonicky-mesic`, `drakonicky-rok` a `zatmeni` ve [slovníku typů](spec/slovnik-typu.md).
- [3D model orloje na Torrazzu](model3d/cremona-torrazzo/README.md), sestavený v Blenderu
  ze zápisu: číselník s ručkami, astronomické ústrojí ve výklenku, šikmá hřídel od jicího
  stroje a kovaná klec s jicím a bicím strojem. Stavba stroje odpovídá fotografiím.
  U každého rozměru je uvedeno, zda je doložený, odměřený nebo odhadnutý z fotografie,
  nebo předpokládaný.
- Výstředné prstence číselníku: pole `vystrednost`, `vystrednost_uhel` a `apsidy`
  (anglicky `eccentricity`, `eccentricity_angle`, `apsides`) a u nápisů `hranice`
  (`boundaries`) pro nestejně široká pole. Vrstva D je kreslí v měřítku a vysvětluje je
  schématem. Fanzagův orloj v Clusone je používá podle konstrukce v GeoGebře (D. Knespl 2018);
  3D model má kotouč usazený mimo osu a v prohlížeči pohled „Výstřednost kotouče“.
- [3D model Fanzagova orloje v Clusone](model3d/clusone-fanzago/README.md), sestavený
  v Blenderu ze zápisu: číselník se třemi otočnými kotouči, astronomické soukolí mezi zdí
  a klecí s unášenými hřídelemi na kole Slunce, kovaná klec s jicím a bicím strojem, kyvadlo
  a natahovací kolo. Stavba odpovídá fotografiím stroje z roku 2018. Animace otáčí osmi
  hřídelemi zápisu a kontrola `check_motion.py` ji ověřuje proti počtům zubů. Díly kol
  a kreslení textur jsou ve sdílených modulech `model3d/parts.py` a `model3d/textures.py`.
- Číselník (vrstva D): stupnice lunace respektuje pole `smer`, takže čísla mohou růst
  proti směru hodinových ruček. Dlouhý výčet nápisů se v legendě zkrátí.
- [Anglické modely](examples/en/) mají vlastní klíče, řízený slovník a [schéma](schema/horonotace.en.schema.json).
  Editor přijímá český i anglický lineární zápis a uchovává ho odděleně od YAML. Jazyk výpisu volí podle rozhraní,
  `tools/terse.py` podle `--lang=cs` nebo `--lang=en`. Obě varianty popisuje §8.6 specifikace.
- Na [úvodu](index.html#vrstvy) lze porovnat všech pět vrstev zápisu týchž
  hodin. [Galerie](gallery.html#collection) nabízí obrazový přehled a průvodce
  ke každému příkladu. Obsah specifikace vede i na podkapitoly a na telefonu
  se údaje z širokých tabulek řadí pod sebe. Vše česky i anglicky.
- [Česká](spec/index.html) a [anglická](spec/en.html) specifikace přímo na webu
  s obsahem a přepínáním jazyka v téže kapitole. Úvod a galerie vysvětlují
  čtení soukolí na příkladech z článku pro Zpravodaj.
- [Anglické verze všech 11 příkladů YAML](examples/en/). V galerii lze zápis
  stáhnout. Editor při změně jazyka zachová rozepsané úpravy.
- [Číselník hodin Jakuba Čecha](render/cech-1525-cifernik.svg) má nad Blíženci
  a Rakem dvě řady počátečních písmen znamení pro nastavení italských hodin.
  Stupnici zapíná pole `stupnice_zapadu` na prstenci stupňů.
- [Fáze 2 aplikace pro macOS](docs/macos-faze-2.md) propojuje výběr kol a pastorků
  v elevaci a čelním pohledu s řádky formuláře. Zvýraznění zůstává mimo export.
- [Výpočty soukolí](tools/vypocty.py) pro Mac, webový editor a příkazovou řádku.
  Ukazují převody, doby otáček hřídelí, počet kyvů za hodinu, dobu chodu
  a rozdíly proti zadaným periodám. Výsledky se do YAML nezapisují.
- [Editor pro macOS ve fázi 1](docs/macos-faze-1.md) s místním podpisem.
  Otevírá a ukládá YAML, vytváří zálohy a šablony, nabízí formulář podle schématu,
  vkládání soukolí z řádku, živý náhled a export SVG, PDF a PNG.
  Web a aplikace sdílejí kreslení a lineární zápis v [tools/api.py](tools/api.py).
  Testy pokrývají také vytvoření modelu od začátku, změny s odkazy a čitelnost exportů.
- [Samostatný úvod](index.html) v češtině a angličtině s návodem a odkazy na
  konkrétní pohledy v [galerii](gallery.html) a na [živý editor](editor.html).
- Stažení aktuálního diagramu z editoru jako vektorového SVG pro Word,
  obrázku PNG nebo jednostránkového PDF pro tisk na A4.
- [Regresní testy v GitHub Actions](.github/workflows/regressions.yml) pro pull requesty
  do `main`. Samostatně ověřují nástroje, aplikaci pro macOS a web v Chromiu.
  Webový test dekóduje všechny obrázky galerie v obou jazycích, porovnává
  PNG s aktuálním náhledem a kontroluje obsah i umístění diagramu v PDF.
- **Technický prototyp Horonotace pro macOS** – [výsledky fáze 0](docs/prototyp-faze-0.md).
  Okno SwiftUI s živým náhledem používá původní kreslicí programy v přibaleném Pythonu.
  Ověřili jsme místní podpis, shodu všech 103 SVG a uložení 11 neupravených příkladů
  bez změny jediného bajtu. Zpráva obsahuje měření a postup pro budoucí notarizaci.
- **Notace 0.3 (návrh)** — jen přidávací rozšíření, soubory 0.1 a 0.2 platí beze změny.
  Planetová soukolí (`hridel.unasec`, `pohyb`, `smysl`), šroub bez konce (`sroub-bez-konce`
  s polem `chody`), ozubení `snekove`, `kuzelove` a `vnitrni`, nové typy `rameno`, `segment`
  (`zuby_segmentu`), `vacka`, `paka`, `kladka`, `lano`, `hraci-valec`, odkazy mezi soubory
  (`vstup` + `odkud`, `vystup` + `kam`, `ustroji.soubor`), `jistota` a `doklad` u prvku,
  hřídele, vazby i ústrojí, minutový prstenec ciferníku. Popis ve specifikaci (§8.5b), ve
  [spec/horonotace-0.1.md](spec/horonotace-0.1.md) (§2.6) a ve slovníku typů.
- **`tools/periody.py`** — periody všech hřídelí v přesných zlomcích včetně planetových
  soukolí, vůči ramenu i vůči rámu; kontrola proti zapsaným periodám a kontrola odkazů mezi
  soubory. `check.py` nálezy vypisuje jako upozornění, návratový kód nemění.
- **`tools/render_prehled.py`** — přehled ústrojí: rámečky, tok a spouštění, jistota typem
  čáry, odkazy na podrobné soubory.
- **Tři příklady s vymyšlenými počty zubů** — `ukazka-rozvod`, `ukazka-planetova`
  a `ukazka-prehled` s výkresy česky a anglicky.
- **Kreslení prostředků 0.3** — vrstva C: rameno se svými hřídelemi, stojící kolo, šroub bez
  konce, kuželová kola, vnitřní ozubení, segment, páka, vačka, vstup a výstup, víc soukolí
  vedle sebe; vrstva D: minutový prstenec; vrstva E: rameno, segment, vnitřní záběr. Pravidla
  rozvržení, která by změnila starší výkresy, platí jen pro soubory 0.3.
- **Vrstva B** — značky `Sk`, `Vs`, `Vy`, `Ra`, `Sg`, `Va`, rameno `*1`, smysl `{+1 d}`,
  stojící a kývavá hřídel `{0}`, `{~}`.
- **Článek do sborníku 2. hodinářského kolokvia v TMB** —
  [docs/clanek/horonotace-sbornik-tmb.md](docs/clanek/horonotace-sbornik-tmb.md) a jeho Word
  verze: krátká informace o připravované horonotaci (nejvýš 6 tiskových stran včetně
  obrázků) na příkladech věžních strojů a orloje, s odkazem na web pro úplnou specifikaci.
  `tools/spec_docx.py` ho sází na stranu A4 (okraje 2,5 cm, 11 bodů), aby šel ověřit rozsah.
- **Styl vykreslení `clanek`** (`--styl=clanek`) — černobílé obrázky pro článek, čitelné i po
  zmenšení na šířku stránky: větší popisky a značky, bez nadpisu a legendy, jicí a bicí
  soukolí v čelním pohledu vedle sebe. Ukázky v `render/styly/clanek/`.
- **Návrh aplikace pro macOS** — [docs/navrh-macos-aplikace.md](docs/navrh-macos-aplikace.md):
  nativní aplikace (SwiftUI s přibaleným Pythonem nad stávajícími `tools/`) s formulářovým
  editorem modelu, živým náhledem vrstev C–E a lokální AI pro první návrh modelu. Uživatelé
  a postupy, architektura, rozsah první verze, fáze, rizika a otevřené otázky; návrh
  k diskusi doplňují výsledky fáze 0. Kapitola o AI obsahuje zkoušku tří otevřených
  modelů (Qwen 3.5 9B, Qwen 3.8 27B, Qwen4 35B-A3B) na sedmi příkladech: převod slovního
  popisu na model, nutnost přísnějšího generovacího schématu a dělení dlouhých popisů.
- **Článek: kinematické schéma podle ISO 3952 podrobněji** — co norma obsahuje a jak se
  podle ní kreslí, její původ (ST SEV, GOST) a zrušená pravidla ČSN 01 3225, typický věžní
  stroj nakreslený podle normy (nový obr. 1, `tools/obr_kinematicke_schema.py`), sovětská
  učebnice Tarasova a srovnávací tabulka. Obrázky v článku se přečíslovaly.
- **Článek pro Zpravodaj** — [docs/clanek/horonotace-zpravodaj.md](docs/clanek/horonotace-zpravodaj.md)
  a jeho Word verze: představení notace s důrazem na věžní hodiny, model v YAML a jeho
  zpracování počítačem, proč nestačí kinematické schéma (ISO 3952) a kdo se o zápis
  pokusil (Babbage 1826, Reuleaux, Roegel, Antikythéra, AHS), vrstvy A–E, lineární zápis, zkouška na hodinách Jakuba Čecha (1525),
  nástroje, popis stroje s pomocí AI, příloha se značkami a tabulkami symbolů, příloha
  o Babbageově notaci s obrázky jeho tabulí a otázky k připomínkám. Word vyrábí `tools/spec_docx.py`; symboly v tabulkách jsou z
  `tools/symboly.py --styl=tisk --glyphs docs/clanek/symboly` (nová volba: symbol po jednom).
- **Doplňková rešerše prior-artu** — [docs/reserse-prior-art.md](docs/reserse-prior-art.md):
  Babbageova znaková notace strojů (1826, osmidenní bicí hodiny), obsah ISO 3952, Modelica,
  URDF/SDF, Roegelova notace rychlostí (2025), projekt CLOCK, Yanovy kinematické řetězce,
  formulář AHS Turret Clock Group; u každého pramene vyznačeno, zda je ověřen.
- **Popisky bicího soukolí ve vrstvě C česky** — závěrkové kolo, počitadlo, větrník aj.
  už se nevypisují jako typ bez diakritiky.
- **Styly vykreslení** — přepínač `--styl=web|tisk|prezentace` u vrstev C, D, E a listu
  symbolů; vzhled (písmo, velikosti, tloušťky čar, měřítko značek, barvy, vynechané popisky)
  určuje sdílený modul `tools/styly.py`. `web` je dosavadní vzhled (rendery bajtově shodné),
  `tisk` technický černobílý styl s tenkým bezpatkovým písmem (ústrojí ve vrstvě E
  rozlišená i typem čáry), `prezentace` větší písmo
  a značky, silné čáry a vysoký kontrast pro projektor. Ukázky v `render/styly/`, volba stylu
  v živém editoru i v galerii, `check.py` porovnává i ukázky stylů a list symbolů.
- **Styl `tisk-barva`** — technický styl pro barevný tisk: písmo a čáry jako `tisk`, bílý papír,
  barvy ústrojí, trubek a ciferníku jako ve stylu `web`. Ukázky v `render/styly/tisk-barva/`,
  volba v editoru i v galerii.
- **Vrstva B — lineární „terse" zápis** (návrh B/0.1): gramatika, značky prvků
  a pravidla kanonického tvaru v [spec/vrstva-b.md](spec/vrstva-b.md). Zápis vychází
  z tradičního zápisu převodů (`96/12-96/12-90/12-Kk30-Ko`) a přidává větvení,
  křížové odkazy a sekce pro jednotlivá soukolí.
- **`tools/terse.py`** — referenční kanonizátor (A → B) a parser (B → A, výstup YAML),
  zkrácený tvar `--short` a kontrola tam a zpět `--check` nad všemi příklady.
- Živý editor ukazuje pod modelem jeho zápis ve vrstvě B.
- **Notace 0.2 (návrh)** — jen přidávací rozšíření; soubory `horonotace: "0.1"` platí
  beze změny. Nové prostředky: `hlavicka.funkce`, `konstrukce.pohled`, `ustroji.pohon`,
  u prvku `ozubeni`, `ulozeni`, `zuby_nejistota`, `roztecny_prumer`, `vnejsi_prumer`,
  `delka`, `zavity`, `material`, `poloha`; u indikace `cte`, `nastaveni`, `cil`
  a `druh: aspekty`; u ciferníku `sablona` a `prstence`; u hřídele `smer`, `azimut`,
  `vyska`; vazba `spojka` (`rohatka` / `treci` / `pevna`), krokový `zaber`, `uhel`
  a `pres`; typy `struna-snekova`, `zarazka-natahu`, `koliky`, `hvezdice` a role
  `pricne`, `vlozene`. Popis ve [spec/specifikace.md](spec/specifikace.md) §8.5a,
  [spec/specification.en.md](spec/specification.en.md) §8.5a,
  [spec/horonotace-0.1.md](spec/horonotace-0.1.md) §2.5 a ve slovníku typů.
- **Příklad `examples/cech-1525.yaml`** — stolní hodiny Jakuba Čecha (1525): vřetenový
  krok s lihýřem, pero se šnekem a střívkovou strunou, hodinový signál a ciferník se
  Sluncem, Měsícem, stářím Měsíce a aspekty; rendery C, D, E v `render/`.
- **Vrstva D — šablona `prstence`**: ciferník popsaný seznamem prstenců se kreslí
  v měřítku, s legendou od okraje ke středu a s odečtem stáří Měsíce.
- **Vrstva E — věrný plán**: skutečné průměry kol, patra stroje v samostatných panelech,
  hřídel rovnoběžná s deskami z boku, pérovník a šnek se strunou, rohatky, kolíky
  a hvězdice odlišené od kol v záběru; měřítko, obrys desky a kontrola dotyku záběrů.
- **Vrstva B — operátor `+`** pro vazbu `spojka`.

### Změněno
- V prohlížečích 3D modelů pražského orloje, astrolábu a Cremony jsou zřetelnější
  okraje tlačítek a výběrových polí. Klec pražského orloje je v prohlížeči světlejší a teplejší,
  aby v pohledu **Celý stroj** nesplývala s tmavým pozadím.
- Prohlížeče 3D modelů Cremony a Clusone při delší době simulace neroztáčejí rychlá kola
  a ručky. Ty stojí a zvýrazní se ukazatel jevu, který k době patří: stáří nebo oběh Měsíce,
  roční pohyb Slunce, u Cremony i uzly měsíční dráhy. Oblouk ukazuje uraženou dráhu a popisek
  jev vysvětluje. Pravidla sdílí modul `model3d/intervals.mjs`.
- Rychlejší rozmístění popisků v čelním pohledu. U Čechových hodin klesl
  medián z 1,10 s na 43 ms při zachování shodného SVG.
- **„Jicí soukolí“ v celém repozitáři** — „jdoucí soukolí“ nahrazeno termínem „jicí soukolí“
  ve specifikaci, slovníku typů, rešerši, příkladech a ve dvou renderech věžního stroje
  s počitadlem. Identifikátor typu `soukoli-jdouci` se nemění, stávající zápisy platí dál.
- **Článek jako návrh k diskusi** — nový název „Horonotace: jednotný zápis hodinových
  strojů“ s podtitulem „Návrh a podklad k diskusi“; perex a úvod oslovují muzejníky,
  restaurátory, hodináře a sběratele, závěrečný oddíl „Otázky k diskusi“ má devět otázek
  (nově smysl zápisu a čitelnost lineárního zápisu) a co od které skupiny čtenářů
  potřebujeme. Jazyková korektura (např. „schematicky“, „ve slovníku“, čárky).
- **Článek: dvě citace doplněny** — Ottovy články mají ročník (*The Horological Journal*,
  roč. 73, 1930–1931), stejně tak zdroje v `examples/cech-1525.yaml`. ČSN 01 3225 má
  název přeložený ze slovenského registru norem; český název se nepodařilo ověřit
  a položka to uvádí.
- **Článek: Oechslin a Roegel podrobněji** — v oddílu o dřívějších pokusech mají vlastní
  odstavce: Oechslinova kniha (1996) a jeho výkresová konvence, Roegelův průvodce a jeho
  zápis rychlostí, pražské stroje Kleina a Seigeho a co z toho plyne pro horonotaci.
  Odkazy [21] a [22] si vyměnily čísla (pořadí prvního výskytu).
- **Článek: stavba podle revize** — oddíly o kinematickém schématu a o předchůdcích jsou
  až za příklady a obrázky jsou přečíslované (kinematické schéma je obr. 6). Oddíl
  o kinematickém schématu je zkrácený: výčet osmi mezer zůstal jen v popisku obrázku,
  historie norem a strojové formáty jsou v poznámkách pod čarou. Řádky orloje a Čechových
  hodin mají slovní čtení a tabulka programů čtyři řádky.
- **Článek: citace podle ČSN ISO 690:2022** — příjmení verzálkami, u článků ročník, číslo
  a strany slovy, DOI jako odkaz, u online zdrojů „Online“ a datum citování; seznam je
  řazený a číslovaný podle prvního odkazu v textu.
- **Článek: číslované odkazy na literaturu** — seznam literatury je očíslovaný a text na
  každý pramen odkazuje číslem v hranatých závorkách; dosud necitované prameny (Hajn,
  Špatný, Horský – Procházka, Weininger aj.) mají v textu odkaz.
- **Word verze specifikace** (`spec/specifikace.docx`, `spec/specification.en.docx`) jsou
  přegenerované z aktuálních Markdownů a renderů; postup zachycuje nový `tools/spec_docx.py`
  (pandoc, obrázky jako PNG 1700 px, odkazy do repozitáře jako text, obsah do úrovně 2).
- **Popisky ve vrstvě E mimo vyplněné kotouče** — popisky nezasahují do vyplněných kotoučů
  pastorků, pérovníku ani šneku (jejich podklad by do kotouče vyřízl světlý pruh, např.
  „korunové kolo 21" přes pastorek 10 u Čecha). Přednost má místo mimo kotouče; popisek celý
  uvnitř kotouče dostane podklad v jeho odstínu. Popisek rohatky může stát i vně souosého
  pérovníku; počty zubů souosých kol ve schematickém režimu stojí vně pastorku.
- **Podklad popisků i ve vrstvách C a D** — popisky ve vrstvě C mají stejný podklad (halo)
  jako ve vrstvě E, asi půl em široký v barvě papíru. Ve vrstvě D (šablona prstenců) mají
  popisky podklad v barvě prstence pod nimi a kreslí se až po dělicích čarách; obvody
  prstenců, hmatníky, značky a ručky zůstávají nad nimi. Společná funkce `styly.halo()`;
  podklad se ve stylech převádí jako plocha. Specifikace (§6, §7, §7b, nový §7c Styly
  vykreslení) a README popisují spouštění kladiva, popisek *deska* a podklad popisků.
- **Popisky desek ve vrstvě C** — česky „deska" místo německého „Platine" (anglicky dál „plate").
- **Popisky ve vrstvě E mimo čáry** — popisky se nekladou přes rameno lihýře, ramena kladiva
  ani šipky spouštění; podklad v barvě papíru čárkovanou čáru mezi písmeny nezakryl
  (např. „korunové kolo 21" u Čecha). Podklad (halo) popisků je širší, asi půl em,
  takže obrysy kol a spojnice hřídelí končí u písmen.
- **Kladivo, zvon a spouštění** — ve vrstvě E se kladivo natáčí podle vazeb spouštění: patka
  sahá ke kolíku, který ji zvedá, hlava míří ke zvonu; spouštěcí kolík stojí na straně kladiva
  (u jediného kolíku bez průměru se poloměr už nepočítá z „1 zubu"). Ve vrstvě C stojí zvon
  či cimbál přímo u hlavy kladiva a spojnice spouštění vedou od kolíku k čepu kladiva a od hlavy
  ke zvonu, se šipkou u toho, co se spouští. Jakub Čech 1525: zvon (poloha odhadem) přesunut
  k hlavě kladiva.
- **Čitelnost renderů C, D, E (všechny příklady)**: texty se kreslí navrch s podkladem
  v barvě papíru; popisky ústrojí nad elevací mají vlastní řádky a vyhýbají se popiskům
  ukazatelů i svislicím trubek; značky a popisky pák, kladiv a zvonů se umisťují mimo kola,
  záběry a jiné popisky; komplikace na straně ciferníku začínají až za rámem; titulek
  a legenda čelního pohledu nepřetékají plátno; v astrolábu se nepřekrývá „crepusculum",
  „nox" a „jarní bod". Rendery v `render/` jsou přegenerované.
- **Vrstva C — vřetenový krok**: korunové kolo se kreslí jako krokové kolo se štítkem
  „krok: vřetenový", u vřetena jsou palety a pod deskou lihýř (týká se i
  `italske-vezni`).

### Opraveno
- V elevaci stojí vložený pastorek na rameni mezi koly, která spojuje. U příkladu `olomouc-orloj-1811`
  dřív výkres budil dojem, že kolo 59 zabírá přímo do kola 30 místo do pastorku 6. Ostatní vydané
  výkresy se nezměnily.
- **Příklad `olomouc-orloj-1811`** — pastorky se 6 a 3 cévkami na slunečním kole se dochovaly
  (VMO CH 939), zápis je už nevede jako odvozené; nedochoval se jen hnací pastorek. Přibyl pohon
  měsíční koule 30 : 30 (CH 942 a 943), Leowillův list z roku 1834 a dva prameny o dochovaných
  kolech. V elevaci leží pastorky v řadě s koly, se kterými zabírají. Upravené jsou i anglický
  zápis, výkresy a popis v galerii.
- V elevaci se otazník u kola s neznámým počtem zubů už nekryje s popiskem sousedního prvku,
  například větrníku. Vydané výkresy se tím nezměnily.
- **Příklady `ukazka-jednoduchy` a `vezni-pocitadlo`** — počty zubů odpovídají zapsaným
  periodám: 96/12 (hřídel hlavního kola 8 h), 90/12 a 80/10 (krokové kolo 1 ot./min
  s vteřinovým kyvadlem). Jednoduchý stroj proto dostal třetí kolo. Kotva má vlastní hřídel.
  Opravené jsou i anglické příklady, opisy ve specifikaci a ve [spec/vrstva-b.md](spec/vrstva-b.md).
- **Příklad `vezni-jici-bici`** — kotva má vlastní hřídel (`Kk30, Ko` místo `Kk30-Ko`)
  a bicí soukolí má jako jicí natahovací čtyřhran a kliku. Upravené jsou i lineární zápisy
  ve [spec/vrstva-b.md](spec/vrstva-b.md) a v obou článcích.
- **Natahování v elevaci** — čtyřhran, klika a rohatka se kreslí jen tam, kde natahování
  uvádí model (`klika`, `natahovaci-ctyrhran`, `klicek`, `natahovani`), ne u každého bubnu.
  Značka tím zmizela z `ukazka-jednoduchy`, `italske-vezni` a z elevace pražského orloje.
- **Kotva na vlastní hřídeli** — elevace ji staví vedle krokového kola, spojí je tečkovanou
  čarou a pod kotvu kreslí kyvadlo; samostatné `Ko` v lineárním zápisu se čte jako kotva
  s vlastní hřídelí.
- 3D model Clusone: číslice na hodinovém prstenci i u hodin tmy mají jednotnou tloušťku tahů
  a ozdoby, lem a černá mezera kolem kotouče odpovídají fotografiím.
- Formulář macOS upravuje anglické příklady v původním jazyce, zachovává
  komentáře a ověřuje výsledek proti zdrojovému zápisu. Volby, cesty
  k chybám a lineární zápis se řídí jazykem souboru.
- Webový editor před výpočtem a vykreslením ověřuje hodnoty s pevným
  výčtem. Například `mounting: loosee` ani `mounting: volne` už v anglickém
  souboru nepovolí export. Po opravě na `mounting: loose` se náhled obnoví.
- Převod nápisů na číselníku odlišuje volné klíče od názvů znamení.
  Anglické `aries` a `beran` mohou stát vedle sebe bez ztráty nápisu.
- Obě schémata, nástroje i webový editor odmítnou klíč z druhého jazyka
  na místě vyhrazeného pole. Vlastní pole se shodným názvem přejmenujte
  například z `teeth` na `x-teeth` v českém prvku.
- Při neplatném počtu zubů nebo chodů v YAML editor zablokuje náhled
  a stažení. Převod do vrstvy B ohlásí chybu a dávková kontrola
  `terse.py --check` pokračuje dalším souborem.
- Převod YAML i lineárního zápisu chrání vlastní názvy před záměnou za
  vyhrazená slova druhého jazyka. Například české `<worm>3` se anglicky
  zapíše `<x-worm>3`. Pravidlo popisuje §8 specifikace.
- Validace probíhá před překladem podle schématu vstupního YAML. Cesty
  a přípustné hodnoty odpovídají souboru. Anglické modely odmítnou český
  klíč i vedle jeho anglického protějšku.
- Parser a editor odmítají nulový počet zubů a chodů v obou variantách
  vrstvy B. Opravena také anglická ukázka krokového kola a kotvy v README.
- Odkaz „Zpět na obsah“ v patičce české i anglické specifikace nyní
  rozbalí obsah a vrátí čtenáře na jeho začátek i při opakovaném použití
  na telefonu. Klávesou Tab lze přejít na první kapitolu.
- Po zavření obsahu specifikace klepnutím na záhlaví nebo klávesou Escape
  už otočení telefonu obsah znovu neotevře ani po přesunu fokusu do textu
  nebo na jiný odkaz. Při rozbalení obsahu zůstane
  zvýrazněná správná kapitola i na displeji o šířce 430 px.
- Při procházení obsahu specifikace klávesnicí už otočení telefonu nezavře
  obsah. Vybraný odkaz zůstane viditelný a zachová si fokus.
- Po otočení telefonu zůstane ve specifikaci vidět čtený odstavec nebo
  řádek tabulky. Obsah a přepínač jazyka nadále ukazují na stejný oddíl.
  Otočení nemění adresu ani historii prohlížeče.
- Ve specifikaci zůstává přepínač jazyka dostupný i na telefonu na šířku.
  Při změně jazyka se otevře stejná kapitola nebo podkapitola.
- Po přechodu na „Jak začít“ a změně jazyka obnoví tlačítka Zpět a Vpřed
  jazyk úvodu podle adresy včetně ukázky, obrázků a odkazů.
- Po návštěvě obrazového přehledu obnoví galerie při pohybu historií výkres,
  jazyk, styl i odkazy podle adresy. Odkaz na nově vybraný výkres už čtenáře
  nepřesune k náhledům. Popis věžních hodin s počitadlem odkazuje na kladivo
  a cimbál, které jsou v elevaci vidět.
- Rozložení tabulek ve specifikaci se řídí šířkou textu vedle obsahu.
  GitHub Actions při každém pull requestu do `main` ověřují také úvod,
  galerii a specifikaci v obou jazycích na telefonu, tabletu a počítači
  v simulovaných rozměrech obrazovky.
- [Výpočet soukolí](docs/macos-faze-2.md#volné-uložení) odmítne záběr kol
  na stejné hřídeli i při volném uložení. Společný údaj `osa` u dvou
  hřídelí už nemění přenos pohybu. Volné mezikolo ani koncové kolo na vstupu
  nebo výstupu jiného soukolí už neskryje jeho celkový převod.
- Český i anglický příklad Jakuba Čecha výslovně uvádí pevné spojení šneku
  s vlastním čepem. Vůči hřídeli hlavního kola se šnek dál otáčí volně.
- [Výpočty](docs/macos-faze-2.md#volné-uložení) rozlišují pohyb volného
  kola a jeho hřídele. Bez spojky se otáčky z pastorku na hřídel nepřenášejí.
  Volné mezikolo dál přenáší pohyb mezi koly, s nimiž zabírá.
- Při změně jazyka po chybě načítání už [editor](editor.html) nepřepíše
  ručně vložený YAML. Přehled ústrojí má vlastní tlačítko a lze z něj
  přepnout na elevaci, číselník i čelní pohled bez výměny modelu.
- [Stupnice západů](spec/slovnik-typu.md) se zobrazí i na druhém prstenci
  stupňů, pokud přiléhá ke zvěrokruhu a má zapnuté `stupnice_zapadu`.
  Po odstranění šipky u 18 nebo posunutí stupnice mimo horní XII už legenda
  neuvádí původní polohu šipky.
- [Upozornění na odhady](docs/macos-faze-2.md#regrese-po-devátém-review)
  se při výpočtu zobrazí i pro hřídele, vazby a ústrojí s údajem
  `jistota: predpoklad`. Při více odhadech se zobrazí jen jednou.
- [Pevná spojka na jedné hřídeli](docs/macos-faze-2.md#regrese-po-osmém-review)
  už v aplikaci, na webu ani v příkazové řádce neskryje celkový převod
  soukolí. U Čechových hodin se tak zobrazí i převod 6 k hodinovému signálu.
- [Výpočet doby chodu u vnořených ramen](docs/macos-faze-2.md#regrese-po-sedmém-review)
  v aplikaci, na webu i v příkazové řádce funguje i při neznámé rychlosti
  společného unášeče. Kontrola `periody.py --check` odhalí neslučitelné vstupy
  i tehdy, když na stejný soubor vedou různé cesty.
- [Výpočet směru přes mezikolo](docs/macos-faze-2.md#regrese-po-šestém-review)
  v aplikaci, na webu i v příkazové řádce vyloučí nemožné periody i bez počtu
  zubů a rychlosti mezikola. Kontrola `periody.py --check` odmítne také
  vstupy, které by současně vyžadovaly opačné směry téže hřídele.
- [Výpočet planetových soukolí](docs/macos-faze-2.md#regrese-po-pátém-review)
  v aplikaci, na webu i v příkazové řádce připouští oba směry pohyblivého
  středového kola, dokud je neurčí další údaje. Při kontrole směru ramena
  zohledňuje i záběr kola s neznámým počtem zubů.
- [Výpočty soukolí](docs/macos-faze-2.md#regrese-po-čtvrtém-review) zachovávají
  možné rychlosti vnořených ramen a při odvalování po pevném kole už nenabízejí
  chybné zastavení. V uzavřeném soukolí odhalí neslučitelné směry i při chybějícím
  počtu zubů. Opravy platí pro macOS, webový editor a příkazovou řádku.
- [Výpočet period](docs/macos-faze-2.md#regrese-po-třetím-review) zohledňuje
  oba možné směry ramena poháněného kuželovým převodem. Kontrola směru běžného
  záběru funguje i bez počtu zubů. V čelním pohledu na Macu lze samostatně
  vybrat kolo K a kolíky B i při zmenšení náhledu.
- [Výpočty na společném ramenu](docs/macos-faze-2.md#regrese-po-druhém-review)
  odvodí směr otáčení i od hnaného kola a upozorní na neslučitelné směry ve
  větvích soukolí. K výpočtu místních period a doby chodu stačí znát periodu
  některého kola vůči ramenu. Nepřiřazeným kolům se už nepřisuzuje společný krok.
- Počty zubů, kolíků a chodů zapsané s desetinnou tečkou jako `96.0` se
  ve výkresech i lineárním zápisu zpracují stejně jako celá čísla.
- [Výpočty ve fázi 2](docs/macos-faze-2.md#regrese-po-review) zachovají zadanou
  periodu vůči ramenu i při změně pořadí hřídelí, rozliší oba možné směry
  šnekového převodu a upozorní na záběr kol na stejné hřídeli. Počty zubů
  a chodů zapsané jako `96.0` se počítají stejně jako `96`.
- Čelní pohled se vykreslí i s dlouhým popiskem na obsazeném místě. V aplikaci
  lze vybrat kolíkové kolo i vystřídat kola sloučená do jedné kružnice.
  Na malém displeji zůstane YAML čitelný i po rozbalení výpočtů na webu.
- [Editor pro macOS](docs/macos-faze-1.md#regrese-po-review-pr-3) už při výběru
  v poli **Nese** nezamění dvě kola kvůli koncovému odřádkování v ID.
  Schéma odmítne neplatný identifikátor i v odkazu.
- V polích **Nese** a **Funkce** lze odebrat položky také z víceřádkových
  seznamů YAML. Poznámky k ponechaným položkám zůstanou na svém místě.
- [Editor pro macOS](docs/macos-faze-1.md#regrese-po-pátém-review) umožní
  potvrdit změnu v poli **Texty** i s odřádkováním za posledním nápisem.
- [Editor pro macOS](docs/macos-faze-1.md#regrese-po-čtvrtém-review) upozorní
  na chybný typ prvku při zadávání i po otevření YAML. Selhání převodu na
  lineární zápis už neblokuje export platného výkresu.
- V poli **Texty** lze najednou smazat i poslední dva nápisy číselníku
  nebo nahradit všechny nápisy novými.
- [Editor pro macOS](docs/macos-faze-1.md#regrese-po-třetím-review) zachová
  pořadí volných nápisů v YAML, náhledu i exportu číselníku. Přesun v detailu
  ústrojí prohodí jen sousední viditelné řádky.
- [Formulář pro macOS](docs/macos-faze-1.md#regrese-po-druhém-review) při změně
  ID hřídele zachová společnou osu a upozorní na nechtěné spojení os.
  Po odebrání posledního prstence zůstane dokument platný.
- Při úpravách YAML se zachovají překryté výchozí hodnoty ze slučované mapy
  i poznámky k seznamům a jejich položkám při vkládání a změně pořadí.
- [Aplikace pro macOS](docs/macos-faze-1.md) zachová v PDF celou legendu
  a dolní popisky. Text v názvu výkresu už nezablokuje export. Po rychlém návratu
  k předchozímu pohledu se dokončí i převod na lineární zápis.
- Formulář chrání komentáře u víceřádkových hodnot a přesouvá poznámky spolu
  s položkami seznamu. Přidání nápisu zachová rovnítka, mezery i nové řádky
  v existujících nápisech číselníku.
- Při vkládání soukolí se nespojí osy z nezávislých zápisů. Aplikace zohlední
  konstrukci i verzi notace a při konfliktu nechá dokument beze změny.
- Test přenositelnosti aplikace pro macOS rozlišuje cesty převzaté z balíčků
  `rpds-py` a `PyYAML` od cest přidaných při sestavení Horonotace. Shoda domovských
  adresářů v GitHub Actions tak už nezpůsobí falešné hlášení chyby.
- Po návratu tlačítkem **Zpět** galerie zachová zvolený příklad a pohled.
  Editor zobrazí i stáhne diagram ve stejném stylu jako před odchodem ze stránky.
- Pokud číselníku chybí šablona nebo šablona `prstence` nemá žádné prstence,
  editor označí pohled D jako nedostupný a zablokuje stažení ve všech třech
  formátech. Po doplnění prstence lze diagram opět stáhnout.
- Odkaz **Živý editor** v galerii zachová právě zobrazený styl. Pokud ukázka
  požadovaného stylu chybí, lze jej otevřít odkazem pod obrázkem.
- **Načítání YAML** – čtečka odmítne mapu či seznam označené jako skalár i uvnitř
  sloučení. Klíče `=` a `"="` opět čte shodně a jejich společný výskyt v jedné mapě
  hlásí jako duplicitu. Alias klíče `=` může sloužit jako hodnota a alias hodnoty `=`
  jako klíč. Oba směry fungují i při sloučení map.
  Při opakování klíče přes alias uvádí hlášení řádek druhého výskytu klíče
  i tehdy, když je kotva v jiné mapě.
  U chybných hodnot `!!int`, `!!float`, `!!bool` a `!!timestamp` čtečka uvede typ
  a řádek. Nástroje v příkazové řádce označí také soubor s chybou.
- **Slučování map YAML** – při zápisu `<<: [{zuby: 96}, {zuby: 97}]` se hlavní kolo
  vykreslí s 96 zuby. Pro každý klíč má přednost první zdroj, který jej obsahuje.
  Výslovný údaj v cílové mapě přepíše zděděnou hodnotu. Aplikace pro macOS, webový editor
  i nástroje v příkazové řádce používají stejnou čtečku. Ta odmítne opakované klíče
  uvnitř jednoho zdroje, cyklické odkazy i neplatné hodnoty YAML překryté jiným údajem.
  Schéma hodin se kontroluje až po sloučení.
- **Samostatné skripty** – `terse.py` a `periody.py` opět najdou společnou čtečku YAML
  i při spuštění s `-I`, `-P` nebo `PYTHONSAFEPATH=1`.
- **Prototyp pro macOS** – po změně příkladů nebo modulů Xcode znovu podepíše aplikaci.
  Sestavení odstraní staré moduly, zámek instalátoru i spouštěč s neplatnou cestou.
  Přibalený Python funguje po přesunu a soubory v `Resources` smí měnit jen vlastník.
  Sestavení Release ponechává ladicí údaje mimo aplikaci.
  Náhled se zotaví po zrušení výpočtu i při neodpovídajícím jádře. Kontrola vstupu
  odhalí duplicitní klíče i uvnitř sloučení přes `<<`, cyklické odkazy a neplatné znaky
  Unicode. Chyba schématu se zobrazí i při selhání kreslení.
  [Nové měření](docs/prototyp-faze-0.md) ověřuje dekódování SVG ve WebKitu.
- **Přehled ústrojí** – velmi velká celočíselná souřadnice zapsaná s exponentem už
  nezpůsobí nekonečný cyklus při hledání volného řádku.
- **Elevace planetových soukolí (soubory 0.3)** — hřídele na rameni stojí pohromadě a rám ramene
  už nezahrne cizí hřídele; samostatná soukolí dostanou vlastní řady, když by čára záběru vedla
  přes cizí kolo; rameno, vačka a páka ústrojí u ciferníku se kreslí na jeho straně desky,
  takže se neztratí ukazatel. Ukazatel, který se nakreslit nedá, `render_svg.py` ohlásí.
  Také čelní pohled vede rameno k ose na téže straně desky.
- **Přehled ústrojí** — otazník u nedoložené vazby se vyhýbá sousedním čarám, popiskům a rámečkům.
- **Dva popisky ve výkresech** — podtitul čelního pohledu (vrstva E) u úzkých strojů přečníval
  přes okraj a kotouč bez názvu v legendě ciferníku (vrstva D) neměl popisek. Uložené
  výkresy se tím nezměnily.
- **Orloj: „jicí soukolí“ v obrázku** — popisek naznačeného soukolí v elevaci orloje zněl
  „jdoucí soukolí“, články píšou „jicí soukolí“. Překresleny tři rendery orloje a znovu
  sestaveny Word verze obou článků a specifikace.
- **Orloj: kalendárium bez Božka** — model orloje připisoval kalendářní desku Romualdu
  Božkovi. Doložený je jeho chronometr z opravy 1866; deska je od konce 15. století,
  malbu udělal Josef Mánes (1865–66), od 1880 je na orloji kopie. Opraven model,
  překlad popisku a šest renderů orloje; Word článku znovu sestaven (obr. 4).
- **Orloj: Božek jen jako autor chronometru** — záhlaví modelu ho uvádělo jako autora
  „rekonstrukce 1865–66“. Opravu 1864–66 řídila městská komise (hodináři Želízko, Hainz,
  Stibral, Holub a Božek, astronom Böhm aj.); Božek dodal chronometr, který od roku 1866
  spouští starý stroj každou minutu. Záhlaví je teď „Chronometr Romuald Božek (1866)“,
  letopočet u kroku a lihýře opraven z 1865 na 1866 (zdroj orloj.eu); upraven i komentář
  v zápisu podle Táborského.
- **Italský věžní příklad: ručka italských hodin** — ručku už nepohání přímo minutové kolo
  (otočila by se jednou za hodinu), ale soukolí ručiček; perioda hlavního kola je 8 h podle
  převodu 96/12, ne 10 h. Elevace příkladu a ukázka ve `spec/vrstva-b.md` jsou přegenerované.
- **Článek pro Zpravodaj: věcné opravy po revizi** — směr pohonu mezi pérovníkem a šnekem
  u Babbage, periody místo úhlových rychlostí, rozpor Babbageových 60 zubů krokového kola
  s vteřinovým kyvadlem, staročeské (italské) a německé hodiny, smyčka blokování bití,
  původ zápisu převodu zlomkem a dvě nejasné věty.
- **Poznámky o Babbageovi: záběr kol** — Babbage značí záběr prostou šipkou, příčka patří
  pevnému spojení.
- **Staroměstský orloj: druh kroku** — příklad má `druh: vretenovy` podle slovníku typů
  místo hodnoty `foliotovy`, kterou slovník nezná; lihýř zůstává zapsaný jako oscilátor.
  Ukázka ve `spec/vrstva-b.md` a v článku je opravená, rendery se nemění.
- **Článek pro Zpravodaj: drobné opravy a literatura** — společný základ mají jen česká
  a sovětská norma (RVHP), Babbageův tisk z roku 1851 obsahuje jen pravidla pro značení
  výkresů písmeny, přestavba kroku orloje je popsaná konkrétně; v literatuře je doplněný
  původní tisk z roku 1851, u Horského a Procházky sborník a strany, u knih místo vydání
  a nakladatel.
- **Článek pro Zpravodaj: terminologie** — pastorek má zuby, ne „listy“; mezilehlé kolo
  místo „mezitimního“; zvonicí soukolí (i ve `spec/vrstva-b.md`); Babbageovo *centre or
  hour wheel* je minutové kolo; vysvětlené jsou francouzské hodiny, stupnice bití a tři
  dvojice značek pro tutéž součást (lihýř a foliot, závěrkové kolo a počitadlo, posůvka
  a sběrací palec).
- **Specifikace: terminologie** — české jméno role `mezitimni` je „kolo mezilehlé“ místo
  nedoloženého „kolo mezitimní“ (identifikátor role se nemění) a pastorek má zuby, ne
  „listy“; Word verze specifikace jsou přegenerované.
- **Vrstva C — pohon perem**: hrana `pohon` vedoucí od `pero` / `perovnik` / `snek` už
  nekreslí lano se závažím. Kreslí se pérovník (kružnice se spirálou pera), šnek (závitek)
  jako kužel se šroubovicí a mezi nimi řetízek nebo struna; hřídel pérovníku bez kol stojí
  hned vedle hřídele, kterou pohání. Je-li v modelu `klicek`, natahuje se klíčkem, ne klikou.
  Stroje se závažím se kreslí beze změny.
- **Anglický režim bez češtiny**: anglické rendery C, D, E překládají i názvy z modelů
  (titulky, ústrojí, ukazatele), rozměry mají desetinnou tečku; galerie a editor mají
  anglickou patičku, titulek stránky a chybové hlášky. Zvolený jazyk si galerie i editor
  pamatují a předávají si ho (`?lang=en`). Česky zůstávají jen vlastní jména a obsah
  modelu YAML v editoru.
- **Překlad `srdcovka`**: en „hoop wheel" (Encyclopaedia Britannica 1815), de „Herzrad"
  (Špatný 1882) místo „warning / hoop wheel" a „Herzscheibe" — v katalogu symbolů,
  ve specifikaci (cs, en), ve slovníku typů a v anglických rendrech.
- **Překlad `posuvka`**: en „gathering pallet" (Encyclopaedia Britannica 1911), de
  „Schöpfer" (německé patenty na Rechenschlagwerk) místo „lifting cam" a „Hebenocke".
  `sberaci-palec` je táž součást (doslovný překlad z angličtiny, v českých pramenech
  nedoložen): v katalogu a slovníku typů je vedena jako synonymum posůvky, příklad
  v `docs/bici-regulace.md` používá `posuvka`.
- **Překlad `zaverna-paka`**: en „locking-plate detent" (Spon, *Workshop Receipts* IV),
  de „Einfallhebel" (patent DE19165C) místo nedoložených „locking lever" a „Sperrhebel";
  ve slovníku typů doplněn Sladkovského termín „raménko zapadací".
- **Překlad `zapadka-pocetniku`**: en „rack hook" potvrzen (Benson, *Time and
  Time-Tellers*, 1875), de „Sperrklinke" (patent DE92235C) místo nedoloženého
  „Rechenfanghebel".
- **Překlad `vypousteci-paka`**: en „lifting piece" a de „Auslösehebel" ověřeny
  (Encyclopaedia Britannica 1815 a 1911, patent DE75344C), beze změny; ve slovníku typů
  doplněny citace a Sladkovského termín „raménko výpustné".
- **Překlad `vypousteci-kolo`**: katalog a specifikace měly „let-off / release" a
  „Auslösung" (název děje, ne součásti), rendery „let-off wheel". Sjednoceno na en
  „let-off wheel" (popisné, ustálený název v pramenech nenalezen) a de
  „Auslösescheibe" (patent AT17552B).
- **Překlad `stupnice`**: en „snail" (Encyclopaedia Britannica 1911) a de „Staffel"
  (patenty DE13237C, DE109730C) ověřeny, beze změny; ve slovníku typů doplněny citace,
  ve specifikaci (cs, en) odstraněn anglický přívěsek z českého sloupce.
- **Překlad `pocetnik`**: de „Rechen" (Špatný 1882, patenty DE92235C, DE548796C) místo
  v pramenech nedoloženého „Schlagrechen"; en „rack" ověřen (Encyclopaedia Britannica
  1911). Ve slovníku typů už `pocitadlo` neuvádí „početník" jako synonymum: počitadlo
  je závěrkové kolo, početník ozubené rameno bicího stroje se stupnicí.
- **Překlad `pocitadlo`**: de „Schloßscheibe" (Bassermann-Jordan 1914) místo „Zählrad",
  které se v pramenech pro bicí stroj nevyskytuje; en „count wheel" ověřen (Encyclopaedia
  Britannica 1815). Počitadlo je táž součást jako `zaverka`; ve specifikaci (cs, en)
  odstraněno nedoložené „počítací kolo".
- **Název `zaverka`**: česky „závěrkové kolo" (Sladkovský 1947, Michal 1987, Skála 2013)
  místo samotného „závěrka", které prameny pro tuto součást neznají (Sušický 1900 tak
  nazývá vzpěradlo). En „locking plate" (Encyclopaedia Britannica 1911, Spon) a de
  „Schloßscheibe" (Bassermann-Jordan 1914) ověřeny, beze změny. Upraveny katalog symbolů,
  specifikace, slovník typů, vrstva B, dokumentace a poznámky v `vezni-jici-bici.yaml`.
- **Překlad `vetrnik`**: en „fly" (Encyclopaedia Britannica 1911) místo „fly / fan";
  „fan" je jen starší souběžný výraz (Britannica 1815 „a fly or fan"). Katalog symbolů
  se tak shoduje s rendery. De „Windfang" ověřen (Špatný 1882, patent DE19165C).
- **Překlad `kladivko`**: en „hammer" (Encyclopaedia Britannica 1911) a de „Hammer"
  (Špatný 1882) ověřeny, beze změny. Česky zůstává „kladivo", jak píšou prameny
  k věžním hodinám (Táborský 1570, Procházka 1958); učebnice u domácích hodin píšou
  „kladívko" (Sladkovský 1947, Michal 1987). Ve slovníku typů doplněny citace.
- **Překlad `cimbal` / `zvon`**: en „bell" a de „Glocke" (Špatný 1882, Encyclopaedia
  Britannica 1911) místo „bell / gong". Gong je jiné znějící těleso (de „Tonfeder"),
  ne překlad cimbálu. Ve slovníku typů doplněny citace.
- **Překlad role `kolickove`**: de „Hebnägelrad" (Špatný 1882, patenty DE13237C, DE48801C,
  AT17552B) místo „Stiftenrad", který v horonotaci označuje kolíčkové krokové kolo
  (`kolickove-kolo`); en „pin wheel" ověřen (Encyclopaedia Britannica 1815: „the pin-wheel,
  or striking wheel"). Česky všude „kolíčkové kolo" (Špatný „kolo kolíčkové") místo
  „kolíkové kolo" ve specifikaci, dokumentaci a příkladu `vezni-jici-bici`.
- **Překlad `krokove-kolo`**: cs „krokové kolo" (Sušický 1900, Michal 1987), en „escape
  wheel" (Saunier 1887, Britten 1922) a de „Hemmungsrad" (Špatný 1882) ověřeny, beze
  změny. Ve slovníku typů a v `docs/kroky.md` doplněny citace a starší varianty
  („kolo chodové", „stupní kolo", *scape-wheel*, *Steigrad*).
- **Překlad `kotva`**: de „Hakenanker" (Martínek – Řehoř 1968; krok „Hakengang"
  u Neureitera 2019) místo chybného „Ankerrad-Anker"; en „recoil anchor" (Encyclopaedia
  Britannica 1911) a cs „kotva vratná" ověřeny. Ve slovníku typů a v `docs/kroky.md`
  doplněny citace.
- **Překlad druhu kroku `kotvovy`**: de „Hakengang" (Neureiter 2019; „Hakenhemmung"
  u Martínka – Řehoře 1968) místo obecného „Ankerhemmung", které zahrnuje i klidový krok;
  en „recoil anchor" (Encyclopaedia Britannica 1911 „Anchor or Recoil Escapement") místo
  „anchor / recoil", jak už psaly rendery. Cs „kotvový (vratný) krok" ověřen (Sušický 1900,
  Michal 1987; Sladkovský 1947 „anglický zvratný krok").
- **Překlad druhu kroku `volny-kotvovy`**: všude de „freie Ankerhemmung" (Dietzschold
  1905) místo „Ankerhemmung (frei)" ve specifikaci a en „lever" (*lever escapement*
  u Sauniera 1887) místo „detached lever" ve slovníku typů a v `docs/kroky.md`; cs
  „volný kotvový (pákový) krok" sjednocen (Michal 1987). Doplněny citace.

## [0.1] — 2026-07-03

První veřejné vydání.

### Přidáno
- **Datový model (vrstva A)** — YAML + JSON Schema (draft 2020-12): `prvky`, `hridele`,
  `vazby`, `ustroji`, `konstrukce`; graf se smyčkami, dvě úrovně granularity.
- **Řízený slovník** `typ`/`role`/`druh` (cs/en/de), ukotvený na hodinářský glosář.
- **Renderery**: elevace soukolí (vrstva C, `render_svg.py`), čelní pohled na číselník
  (D, `render_dial.py`), čelní pohled na soukolí — kola jako kružnice (E, `render_front.py`).
- **Sada 48 symbolů komponent** (`symboly.py`): pohon + natahování (klika/čtyřhran/klíček),
  soukolí, **typy krokových kol** (pilové / korunové / kolíčkové / cylindrové) a **typy
  kotev** (vratná / klidová Graham / vřeteno / páková / kolíková paleta / cylindr / detent),
  oscilátory, bicí soukolí + regulace (páky), ukazovací prvky.
- **Číselníky (vrstva D)**: stereografický astroláb (projekce ze severního pólu, obratník
  Raka vnější) a koncentrické stupnice (italské / francouzské hodiny).
- **Příklady**: věžní stroje (jicí + bicí), imaginární italský vřetenový stroj (korunové
  kolo + vřeteno + lihýř), Pražský orloj (astroláb + Táborského historická varianta 1570),
  jednoduchý závažový stroj.
- **Oponentní specifikace** v Markdownu i DOCX (k připomínkám).
- Licencování **EUPL-1.2** (kód, schéma) + **CC-BY-4.0** (dokumentace, příklady, render),
  REUSE 3.0.
- **Anglická verze**: `README.en.md`, `spec/specification.en.md` (+ EN docx), dvojjazyčné
  `description` v JSON Schema. **Lokalizace rendererů** (`--lang=en`, modul `tools/i18n.py`)
  — anglicky olabelovaná sada diagramů (`render/*-en.svg`); přepínače jazyků v README i spec.
- **Web UI** na GitHub Pages (<https://csh-cz.github.io/horonotace/>): statická **galerie**
  (`index.html`) a **živý editor** (`editor.html`) — edituješ YAML a schéma se překreslí
  přímo v prohlížeči přes **Pyodide** (Python renderery ve WASM), bez backendu.

### Plánováno
- Vrstva B (lineární „terse" zápis) a kanonizátor.
- Kalkulačka (převody, počet kmitů, drift astronomických indikací, délka chodu).
- Boční panel / integrace akčních členů regulace bití do elevace.
- Mapování slovníku na Getty AAT / Wikidata / CIDOC-CRM.
