# 3D model orloje na Torrazzu v Cremoně

Model vzniká ze zápisu [examples/cremona-torrazzo.yaml](../../examples/cremona-torrazzo.yaml).
Počty zubů astronomického ústrojí, rozložení kol na hřídelích a prstence číselníku se čtou ze
zápisu. Rozměry a vzhled, které notace nenese, doplňuje [prepare.py](prepare.py) podle
fotografií stroje a u každého údaje uvádí, odkud pochází.

Model obsahuje číselník s ručkami, astronomické ústrojí (astrario) ve výklenku za číselníkem,
dlouhou šikmou hřídel od jicího stroje a kovanou klec s jicím a bicím strojem uprostřed
místnosti. Astrário, klec, krok s kyvadlem a závěrkové kolo jsou postavené podle fotografií.
Počty zubů jicího a bicího stroje žádný pramen neuvádí; kola těchto dvou strojů proto mají jen
vzhled a přibližnou velikost ze snímků, ne doložený převod.

| Soubor | Obsah | Předloha |
|---|---|---|
| [cremona-torrazzo.glb](cremona-torrazzo.glb) | model ve formátu glTF (metry) | |
| [nahledy/celni-pohled.jpg](nahledy/celni-pohled.jpg) | číselník zpředu | fotografie M. Telò |
| [nahledy/z-namesti.jpg](nahledy/z-namesti.jpg) | číselník v pohledu zdola | |
| [nahledy/astrario.jpg](nahledy/astrario.jpg) | astronomické ústrojí z místnosti | A.R.A.S.S. 2022, s. 6 |
| [nahledy/drak.jpg](nahledy/drak.jpg) | náhon Draka zezadu, bez zdi a číselníku | Ferraroniho schéma |
| [nahledy/stroj-jici.jpg](nahledy/stroj-jici.jpg) | jicí konec klece s kyvadlem | A.R.A.S.S. 2022, s. 4 |
| [nahledy/krok.jpg](nahledy/krok.jpg) | kotva a kolíčkové kolo | A.R.A.S.S. 2022, s. 5 |
| [nahledy/stroj-bici.jpg](nahledy/stroj-bici.jpg) | bicí konec klece se závěrkovým kolem | web katedrály; A.R.A.S.S. 2022, s. 5 a 22 |
| [nahledy/stroj-zboku.jpg](nahledy/stroj-zboku.jpg) | klec z boku, bubny s lany | Cremonaoggi 2013 |
| [nahledy/sal.jpg](nahledy/sal.jpg) | místnost: astrário, šikmá hřídel, klec | |
| [nahledy/bocni-pohled.jpg](nahledy/bocni-pohled.jpg) | boční pohled, zeď v řezu osou | |

## Přehrávání

V GLB je jediný klip o délce 48 sekund. Jedna sekunda odpovídá 30 minutám
chodu. Po 24 hodinách se hodinová ručka vrátí na začátek, ostatní tři ručky
pokračují dál. Opakování klipu v běžném přehrávači je proto vrátí skokem.
V Blenderu má soubor `build/cremona-torrazzo.blend` rozsah 0–1440 při 30 snímcích
za sekundu. Klávesou mezerník spustíte přehrávání. Pro delší chod lze zvýšit
koncový snímek, křivky mají lineární extrapolaci.

[Prohlížeč](viewer.html) používá rychlosti z GLB a počítá polohy průběžně i za
koncem klipu. Webová verze potřebuje HTTP server a načítá Three.js 0.180.0
z jsDelivr. Pro místní spuštění přes HTTP zadejte ve složce `model3d`
`python3 -m http.server 8000 --bind 127.0.0.1` a otevřete
[prohlížeč modelu](http://127.0.0.1:8000/cremona-torrazzo/viewer.html).

Pro použití bez připojení k síti lze z přiloženého GLB vytvořit samostatný HTML
soubor. Potřebujete Node.js a npm. Ve složce tohoto modelu spusťte

```bash
mkdir -p build/player
npm install --prefix ./build/player --no-save three@0.180.0 esbuild@0.28.2
node viewer.mjs
```

Otevřete `build/cremona.html`. Zvolte číselník, astrárium, náhon Draka, vstupní
pastorek nebo celý stroj. V nabídce dole se volí doba chodu za 48 sekund.

Do jednoho dne se vše otáčí skutečnou rychlostí. Delší doba ukazuje jeden pomalý jev:
jeho ručka je růžová, oblouk značí dráhu, kterou už urazila, a co by se jen rychle
točilo, stojí a je potlačené.

| Doba | Zvýrazněná ručka | Co je vidět |
|---|---|---|
| 1 hodina, 1 den | hodinová | oběh čtyřiadvacetihodinového číselníku |
| 30 dní | Měsíc | průchod zvěrokruhem za 27,3 dne a fáze v okénku |
| 365 dní | Slunce | průchod zvěrokruhem a kalendářem |
| 7 200 dní | Drak | oběh uzlů měsíční dráhy |

V přehledu soukolí při delší době stojí kola, která by za 48 sekund udělala víc než
16 otáček. Kolo, které do nich zabírá, se přitom může otáčet dál. Pro kontrolu záběru
R1 s R2 zvolte jednu hodinu. Pravidla jsou ve sdíleném modulu
[`intervals.mjs`](../intervals.mjs).

`prepare.py` počítá rychlosti z vazeb zápisu pomocí `tools/periody.py`.
Vstup se otočí 24krát za den. Hodinová ručka a Drak se při pohledu z náměstí
otáčejí po směru hodinových ruček s periodami 1 a 7 200 dní. Měsíc a Slunce
jdou proti směru s periodami 27,2875 a 365 dní. Stáří Měsíce se tak mění
vzájemným pohybem kotoučů. Směr příčných hřídelí vychází z polohy záběru
kol 12 a 13 v modelu. Tomu odpovídá zvolená levá šroubovice šneku.

Pohyb je plynulý podle středních převodů. Model nezahrnuje ruční korekce,
jednotlivá vypouštění krokem ani dynamiku styku zubů. V kleci zůstávají
jicí a bicí stroj v klidu. Kontrola `python3 check_motion.py` ověří vzorky
animace všech deseti hřídelí a šikmého přívodu přímo ve vyvezeném GLB.

## Jednotlivé záběry

[Zvolte šnek](../../gallery.html?lang=cs&example=cremona-torrazzo&layer=3D&pair=r16-17)
a sledujte, jak jedna otáčka jednochodého šneku posune kolo Draka o jeden zub.
Šnek se otočí za 40 dní, kolo se 180 zuby za 7 200 dní. V nabídce je celkem
devět záběrů astrária včetně pravoúhlého převodu R12–R13.

Tlačítko **Vybrat záběr** nebo klepnutí na kolo v soukolí otevře detail.
Zlatá část pohání tyrkysovou. Obě se pohybují i při dlouhém intervalu.
Tři délky intervalu mění rychlost přehrávání, každý průchod trvá 48 sekund.
Přepnutím na **Celou dvojici** zachováte okamžik zobrazený na posuvníku.
Tlačítko **Všechny** vrátí přehled soukolí a původní délku intervalu.
Galerie přenáší parametr `pair` při změně jazyka i do samostatného prohlížeče.
Výběr se zachová i při přepnutí na
[čelní pohled](../../gallery.html?lang=cs&example=cremona-torrazzo&layer=E&pair=r16-17)
a při přechodu do editoru. Vlevo jsou zvýrazněné obě součásti na původních
místech. Vpravo je samostatné schéma, které pro čitelnost zvětšuje malé pastorky.
Kroužek ve výkresu označuje dotyk roztečných kružnic jen tam, kde se ve schématu
skutečně dotýkají. Po úpravě YAML se popisky změní v editoru a jeho exportech.
Galerie a 3D model vycházejí z publikovaného příkladu.

Sdílený modul [gear-pairs.mjs](../gear-pairs.mjs) čte počty zubů z GLB.
Profily zubů jsou schematické a mají vůli pro animaci. Z modelu nelze odvodit
výrobní rozměry. První kontrola po načtení GLB ověří směry a poměry otáček
a hledá průniky ve 24 polohách během jedné rozteče. Druhá používá Playwright,
Chromium a Pillow k ověření obou jazyků na mobilní i stolní šířce.
Obě kontroly spusťte z kořene repozitáře.

```bash
blender -b --factory-startup --python-exit-code 1 --python model3d/check_italian_meshes.py
python3 model3d/check_italian_viewers.py
```

## Sestavení

```bash
python3 model3d/cremona-torrazzo/prepare.py
```

```bash
blender -b -P model3d/cremona-torrazzo/build_blender.py
```

První příkaz potřebuje PyYAML a Pillow a písma Times New Roman a Apple Symbols (macOS). Zapíše
`build/params.json` a textury číselníku. Druhý sestaví scénu v Blenderu (ověřeno ve verzi
5.2), uloží `build/cremona-torrazzo.blend`, vyveze GLB a vyrenderuje náhledy. Za `--` lze
přidat `--no-render`, `--no-export` nebo `--views=astrario,krok`. Složka `build/` se do
repozitáře neukládá.

Okamžik, který ručky ukazují, lze zadat: `prepare.py 2026-12-21T14:00` (UTC). Polohy Slunce,
Měsíce a uzlu jsou střední délky, stejně jako je ukazuje stroj.

## Fotografie stroje a co z nich model přebírá

Fotografie v repozitáři nejsou. Model z nich přebírá stavbu a poměry, odkazy jsou v oddíle
Prameny.

**Astrário** (A.R.A.S.S. 2022, s. 6; Cremonaoggi 2013; Welfare Network 2016):

- kola vyřezaná z plochého železa, s širokým věncem, tenkými plochými rameny a černým nátěrem;
- kolo TERRA má na straně do místnosti bílé rysky a čísla 1–24, nahoře nad ním je pevný bílý
  hrot, pod kterým se čte hodina; na věncích jsou nápisy TERRA, LUNA, SOLE a DRAGO;
- kolo R9 (180 zubů) leží nad středem na vodorovných železných pásech a zčásti kolo TERRA
  překrývá; pastorek R1 zabírá do kola TERRA asi 17° vpravo od jeho vrcholu;
- na hřídeli času sedí před kolem TERRA dřevěný buben s železným křížem, z něhož stoupá tenké
  lanko šikmo vzhůru: vlastní závaží astronomického ústrojí;
- před soukolím je pod osou dřevěný trám s ložiskem, po stranách dřevěné sloupky, vzadu
  klenutý výklenek vyložený nýtovaným plechem.

**Hřídel času** (A.R.A.S.S. 2022, s. 4 a 6): plochá železná tyč vede šikmo od spodního kola
jicího konce klece vzhůru k pastorku R1. Podle textu se otočí jednou za hodinu.

**Klec s jicím a bicím strojem** (A.R.A.S.S. 2022, s. 4–5; web katedrály; Cremonaoggi 2013;
video ze strojovny):

- kovaná klec ze čtyř rohových sloupků s hroty, pásů spojených klíny a středních svislých
  pásů v obou čelech i uprostřed; stojí na dřevěné bedně v dřevem obložené kóji;
- hřídele leží podél klece, jicí stroj je na konci k číselníku, bicí na opačném;
- oba stroje mají dřevěný buben s lanem a natahovací čtyřhran s klikou na téže straně;
- šikmé vzpěry vedou od rohů klece k obložení.

**Krok** (A.R.A.S.S. 2019 a 2022, popisek „Ancora e ruota a caviglie“): kolíčkové kolo je vně
klece na straně k číselníku, kolíky má na čele věnce neseného čtyřmi rameny. Kotva ze dvou
plochých ramen s příčkou má čep nad horním pásem klece. Levé rameno nese paletu, která zabírá
do kolíků zvenčí, pravé jde před kolíky a nese paletu uvnitř jejich kruhu. Od kotvy vede
zahnuté rameno vidlice ke kyvadlu, které visí vlevo od středu; čočka sahá pod spodní pás.

**Závěrkové kolo** (A.R.A.S.S. 2022, s. 5 a 22): velké kolo před bicím čelem klece, na čepu
středního pásu, s jemnými zuby na obvodu, zářezy na vnitřní hraně věnce a čtyřmi tenkými
rameny. Rozvržení zářezů odpovídá textu: od jedné do šesti dvě stejná pole za sebou, od sedmé
francouzský počet do dvanácti a italský znovu od jedné, to celé dvakrát. Vychází 240 úderů na
otáčku; na fotografii má kolo asi 240 zubů. Šířku zářezů prameny neuvádějí, model ji volí
rovnou jednomu úderu.

## Co je doloženo a co ne

| Údaj | Původ |
|---|---|
| počty zubů astrária, které kolo sedí na které hřídeli, pořadí soustředných hřídelí | doloženo: Margotti 2013 |
| směry ruček, šířky osmi prstenců | doloženo: text z roku 2010, Museo Verticale |
| hřídel od jicího stroje 1 ot./h; krok s kotvou a kolíčkovým kolem; kyvadlo; závěrkové kolo pro dvojí bití | doloženo: A.R.A.S.S. 2019 a 2022, Museo Verticale |
| průměr malby 8,2 m, průměry kotoučů Slunce (2,6 m), Měsíce (2,0 m) a Země (0,63 m), otvor v měsíčním kotouči, nápisy, barvy | odměřeno z fotografie M. Telò |
| stavba astrária, klece, kroku a závěrkového kola; poměry jejich částí | fotografie stroje |
| pořadí kol astrária podél osy | Ferraroniho schéma (Margotti 2013, s. 7) |
| poloměr kola TERRA 0,75 m, šířka klece 1,0 m, délka klece 1,35 m, kyvadlo asi 1,3 m | odhad z fotografií podle postav a rukou, ±15 až 20 % |
| polohy hřídelí ③ a ⑥ | dopočteno ze záběrů kol; na fotografiích je zakrývá kolo TERRA |
| počty zubů jicího a bicího stroje (60, 75, 64 a 30 kolíků; 72, 69, 54) | zvoleny jen pro vzhled; prameny je neuvádějí |
| vzdálenost klece od zdi (3 m), její posun do strany, tloušťka zdi 1,2 m | předpoklad |
| kladka a vedení lanka astrária, táhlo ke zvonu, závěrná páka | předpoklad; na fotografiích nejsou vidět celé |
| světlé pole pod otvorem měsíčního kotouče (fáze); která strana ručky Draka je hlava | předpoklad |

Místa, kde se prameny rozcházejí nebo kde model volí výklad:

- **Ferraroniho schéma není v měřítku.** Kreslí hřídel ③ na svislici mezi ② a ④ a kolo R9
  menší než kolo TERRA jen o málo. Na fotografiích má R9 průměr asi 0,78 kola TERRA a jeho
  střed leží 1,13 poloměru kola TERRA nad osou. S těmito rozměry větev Měsíce na svislici
  nevyjde, hřídel ③ proto leží 39° od svislice a hřídel ⑥ 21°.
- **Průměr číselníku.** Text z roku 2010 uvádí 8,44 m, italská Wikipedie 8,20 m a s měděným
  rámem 8,40 m. Šířky prstenců (dohromady 245 cm) odpovídají na fotografii malbě o průměru
  asi 8,2 m. Model má malbu 8,2 m a rám podle fotografie.
- **Oběh Draka.** Soukolí dává 7200 dní. Prameny uvádějí 18 let a 265, 214 nebo 11 dní.
- **Autor studií A.R.A.S.S. z let 2019 a 2022** není v jejich textu uveden. Stránka spolku
  [Approfondimenti](https://arass-brera.org/approfondimenti/) je vede jako příspěvky člena
  Maria Margottiho, který se podle ní účastnil restaurování stroje roku 2015.
- **Závaží.** Podle Cremonaoggi (2013) visí závaží v místnosti pod strojem za sklem. Model
  proto lana jen spouští bednou a podlahou a závaží nezobrazuje. Na místě ověřeno není.

Model neobsahuje: řetěz a drobná kola na pravé straně jicího čela (na fotografii jsou, jejich
účel prameny nepopisují), kladivo a zvon, závaží, dvě polední čáry na podlaze místnosti
(A.R.A.S.S. 2022, s. 22–24) a obrazy znamení ve zvěrokruhu, které nahrazují značky.

## Stavba scény

Číselník leží v rovině XZ a je obrácen k −Y, středová osa je Y a vnitřek věže +Y. Každá hřídel
je prázdný objekt, jehož místní osa Z je osou otáčení. Otočením tohoto objektu se otočí hřídel
se vším, co nese. Objekty astrária se jmenují podle `id` v zápisu (`kolo-slunce`, `h-drak`),
kola mají vlastnosti `zuby` a `oznaceni` (R1–R17). Hřídele a kola jicího stroje začínají `j-`,
bicího `b-`.

Kolekce: `cifernik`, `rucky-a-kotouce`, `astrario`, `astrario-konstrukce`, `stroj`,
`stroj-ram`, `skrin-a-podstavec`, `lana-a-zavazi`, `zed-a-podlaha`. Materiály odpovídají
fotografiím: astrário černě natřené, klec a kola strojů holé kované železo, bubny dřevěné,
natahovací věnec bicího stroje mosazný.

## Prameny

- M. Margotti, *Orologio del Torrazzo – Cremona. Studio delle frequenze dei ruotismi della
  sezione Astrario*, A.R.A.S.S. – Brera, Milano 2013; schéma soukolí V. Ferraroni.
- M. Margotti, *Cremona, Piazza del Comune – Torrazzo. Orologio astrario, anno 1583*,
  A.R.A.S.S. – Brera (výše citováno jako „A.R.A.S.S. 2019“ a „A.R.A.S.S. 2022“), vydání z roku [2019](http://www.arass-brera.org/documenti/fascicolo-orologio-cremona.pdf)
  a [2022](https://arass-brera.org/documenti/1583-Astrario-Torrazzo-Cremona.pdf). Fotografie
  jicího konce klece, kroku, závěrkového kola a astrária; nápis stavitelů na rámu. Čísla stran
  výše se vztahují k vydání 2022.
- *L'orologio astronomico del Torrazzo*, Noi in poche pagine XI, č. 01, únor 2010.
- Museo Verticale del Torrazzo, *Sala del quadrante. La misura del tempo sul Torrazzo*,
  informační list, Cremona 2019; stránky Sala del quadrante a Sala del meccanismo,
  [museoverticale.it](https://museoverticale.it/).
- Cattedrale di Cremona, fotografie
  [bicího čela stroje](https://www.cattedraledicremona.it/site/wp-content/uploads/2019/02/ingranaggio-orologio-1100x1080.jpg),
  cattedraledicremona.it, 2019.
- Cremonaoggi, březen 2013, fotografie F. Sessy:
  [vnitřek klece](https://www.cremonaoggi.it/app/uploads/2013/03/42.jpg) a
  [astrário zdola](https://www.cremonaoggi.it/app/uploads/2013/03/33.jpg).
- Welfare Network, únor 2016, fotografie astrária v dřevěné konstrukci, welfarenetwork.it.
- [Video ze strojovny](https://www.youtube.com/watch?v=gFHan1gZcCE), YouTube: celek klece na bedně
  v obložené kóji (použit jen náhledový snímek).
- M. Telò (úprava Morn), *Cremona-Orologio astronomico sul Torrazzo perspec.jpg*,
  [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Cremona-Orologio_astronomico_sul_Torrazzo_perspec.jpg),
  CC BY-SA 3.0. Fotografie posloužila k měření a čtení nápisů, v modelu ani v texturách není.
- [Torrazzo di Cremona](https://it.wikipedia.org/wiki/Torrazzo_di_Cremona), italská Wikipedie.
