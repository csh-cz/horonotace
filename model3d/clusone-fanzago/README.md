# 3D model Fanzagova orloje v Clusone

Model vzniká ze zápisu [examples/clusone-fanzago.yaml](../../examples/clusone-fanzago.yaml).
Počty zubů astronomického ústrojí, rozložení kol na hřídelích, unášené hřídele a prstence
číselníku se čtou ze zápisu. Rozměry a vzhled, které notace nenese, doplňuje
[prepare.py](prepare.py) podle fotografií stroje a u každé skupiny údajů uvádí, odkud pochází.

Model obsahuje číselník se třemi otočnými kotouči, svazek soustředných hřídelí ve zdi,
astronomické soukolí mezi zdí a klecí, kovanou klec s jicím a bicím strojem, kyvadlo u zdi
a dřevěné natahovací kolo. Stavba stroje odpovídá fotografiím ze 14. 8. 2018. Počty zubů
jicího a bicího stroje žádný pramen neuvádí; jejich kola mají jen vzhled a přibližnou velikost
ze snímků, ne doložený převod.

| Soubor | Obsah | Předloha |
|---|---|---|
| [clusone-fanzago.glb](clusone-fanzago.glb) | model ve formátu glTF (metry) s animací | |
| [nahledy/celni-pohled.jpg](nahledy/celni-pohled.jpg) | číselník zpředu | snímek číselníku na věži |
| [nahledy/vystrednost.jpg](nahledy/vystrednost.jpg) | kotouč zvěrokruhu bez kotoučů Slunce a Měsíce s vyznačenou výstředností | konstrukce v GeoGebře |
| [nahledy/cifernik-stred.jpg](nahledy/cifernik-stred.jpg) | střed číselníku: stupnice stáří Měsíce, obrazec aspektů, okno Měsíce | výřez téhož snímku |
| [nahledy/stroj-zboku.jpg](nahledy/stroj-zboku.jpg) | klec z boku, bubny, natahovací kolo | celkový snímek stroje z boku |
| [nahledy/soukoli-u-zdi.jpg](nahledy/soukoli-u-zdi.jpg) | astronomické soukolí mezi zdí a klecí | tři detailní snímky soukolí |
| [nahledy/soukoli-od-zdi.jpg](nahledy/soukoli-od-zdi.jpg) | totéž soukolí ze strany zdi, bez zdi a světlého pásu | výukový panel 2013 |
| [nahledy/krok.jpg](nahledy/krok.jpg) | jicí konec klece: druhé kolo, mosazné krokové kolo, kotva | detailní snímky jicího stroje |
| [nahledy/celek.jpg](nahledy/celek.jpg) | celý stroj z místnosti | |
| [nahledy/bocni-rez.jpg](nahledy/bocni-rez.jpg) | boční pohled, zeď v řezu osou | kresba v rukopisu |

## Přehrávání

V GLB je jediný klip o délce 48 sekund, který odpovídá jednomu dni. Jedna sekunda jsou
30 minut chodu. Otáčí se osm hřídelí popsaných v zápisu:

| Hřídel | Otáček za den | Poznámka |
|---|---|---|
| `h-cas` | 12 | hřídel kola času s pastorkem 8 |
| `h-32` | −3 | kolo 32 a kuželový pastorek 19 |
| `h-slunce` | 1 | kolo 57, kotouč se stupnicí stáří Měsíce a ukazatel Slunce |
| `h-mesic` | 57/59 | kolo 59 a středový kotouč s oknem Měsíce |
| `h-zverokruh` | 23783/23718 | kolo 67 a kotouč zvěrokruhu |
| `h-a` | 1/59 vůči kolu Slunce | kolo 40 a pastorek 15 |
| `h-b` | −5/708 vůči kolu Slunce | kolo 36 a pastorek 26 |
| `h-faze` | −2/59 vůči kotouči Měsíce | kolo G s kotoučkem fáze |

Kladný směr je proti směru hodinových ruček při pohledu z náměstí. Číslice hodinového
prstence rostou proti směru hodinových ruček, proto jde tímto směrem i ukazatel Slunce.
Hřídele `h-a` a `h-b` jsou ve scéně potomky hřídele Slunce a hřídel `h-faze` potomkem hřídele
Měsíce, takže se planetový pohyb skládá sám. Kotouč zvěrokruhu předbíhá Slunce o jednu otáčku
za 23 718/65 dne (přibližně 364,89 dne), Měsíc se za Sluncem opozdí o otáčku za 29,5 dne.

Kola jicího a bicího stroje za hřídelí kola času v animaci stojí, protože jejich převody
nejsou známé. Pohyb je plynulý podle středních převodů, bez kroku a bez vůlí.

`prepare.py` počítá rychlosti z vazeb zápisu pomocí `tools/periody.py`. Kontrola
`python3 check_motion.py` je znovu odvodí jen z počtů zubů a porovná s nimi všechny vzorky
animace ve vyvezeném GLB, včetně toho, která hřídel je unášena kterou.

[Prohlížeč](viewer.html) používá rychlosti z GLB a počítá polohy průběžně i za koncem klipu.
Potřebuje HTTP server a načítá Three.js 0.180.0 z jsDelivr. Pro místní spuštění zadejte ve
složce `model3d` `python3 -m http.server 8000 --bind 127.0.0.1` a otevřete
[prohlížeč modelu](http://127.0.0.1:8000/clusone-fanzago/viewer.html). Nabízí osm pohledů
a čtyři délky simulace: 2 hodiny, den, 29,5 dne a rok.

Do jednoho dne se vše otáčí skutečnou rychlostí. Delší simulace ukazuje číselník každý den
ve stejnou hodinu. Denní otáčka celého středu tím odpadne, ukazatel Slunce stojí a zbude
pohyb, který k dané době patří. Jeho ukazatel je růžový a oblouk značí dráhu, kterou už
na své stupnici urazil.

| Doba | Zvýrazněný ukazatel | Co je vidět |
|---|---|---|
| 2 hodiny, 1 den | Slunce | hodina na pevném prstenci |
| 29,5 dne | Měsíc | stáří Měsíce na stupnici 1–29 a fáze v okénku |
| 365 dní | Slunce | datum, znamení a délka noci na kotouči, který se pod ním otočí; Měsíc stojí |

V přehledu soukolí při delší simulaci stojí kola, která by za 48 sekund udělala víc než
16 otáček. Kolo, které do nich zabírá, se přitom může otáčet dál. Pravidla jsou ve sdíleném
modulu [`intervals.mjs`](../intervals.mjs).

V [galerii](../../gallery.html?example=clusone-fanzago&layer=3D) vyberte **Planetové soukolí**
pro detail převodu zvěrokruhu. V pohledu **Střed číselníku** odpovídá interval 29,5 dne
jedné lunaci. Kolo G má v této rekonstrukci čep o 68 mm blíž ke středu než okénko
o poloměru 60 mm. Díky tomu je v novu celé okénko tmavé a v úplňku zlaté.
Jde o schematickou rekonstrukci, přesná vzdálenost čepu od okénka není doložená.

Pro samostatnou offline verzi spusťte ve složce modelu následující příkazy a otevřete
`build/clusone.html`.

```bash
mkdir -p build/player
npm install --prefix ./build/player --no-save three@0.180.0 esbuild@0.28.2
node viewer.mjs
```

## Jednotlivé záběry

Ze sedmi záběrů zkuste nejprve [Slunce](../../gallery.html?lang=cs&example=clusone-fanzago&layer=3D&pair=c3-5)
a [Měsíc](../../gallery.html?lang=cs&example=clusone-fanzago&layer=3D&pair=c3-4).
Kuželový pastorek s 19 zuby pohání na jednom konci kolo s 57 zuby a na druhém
kolo s 59 zuby. U tří záběrů převodu zvěrokruhu sledujete pohyb z kola Slunce.
U kol F a G ho sledujete z kotouče Měsíce. Uvedené doby otáček se v těchto
pohledech vztahují k nosiči, takže je vidět i pomalý vzájemný pohyb kol.

Tlačítko **Vybrat záběr** nebo klepnutí na kolo v soukolí otevře detail.
Zlatá část pohání tyrkysovou. Obě se pohybují i při dlouhém intervalu.
Tři délky intervalu mění rychlost přehrávání, každý průchod trvá 48 sekund.
Přepnutím na **Celou dvojici** zachováte okamžik zobrazený na posuvníku.
Tlačítko **Všechny** vrátí přehled soukolí a původní délku intervalu.
Galerie přenáší parametr `pair` při změně jazyka i do samostatného prohlížeče.
Výběr se zachová i při přepnutí na
[čelní pohled](../../gallery.html?lang=cs&example=clusone-fanzago&layer=E&pair=c3-4)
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
python3 model3d/clusone-fanzago/prepare.py
```

```bash
blender -b -P model3d/clusone-fanzago/build_blender.py
```

První příkaz potřebuje PyYAML a Pillow a písma Times New Roman a Apple Symbols (macOS). Zapíše
`build/params.json` a čtyři textury číselníku. Druhý sestaví scénu v Blenderu (ověřeno ve
verzi 5.2), uloží `build/clusone-fanzago.blend`, vyveze GLB a vyrenderuje náhledy. Za `--` lze
přidat `--no-render`, `--no-export` nebo `--views=stroj-zboku,krok`. Složka `build/` se do
repozitáře neukládá.

Okamžik, který číselník ukazuje, lze zadat: `prepare.py 2026-12-21T14:00` (UTC). Výchozí je
14. 8. 2018 ve 14.54 středoevropského letního času, kdy vznikl snímek číselníku, takže náhled
[celni-pohled.jpg](nahledy/celni-pohled.jpg) lze se snímkem přímo porovnat. Polohy Slunce
a Měsíce jsou střední délky, stejně jako je ukazuje stroj. Ukazatel Slunce čte občanský čas
s polednem nahoře, jak to odpovídá snímku.

Díly kol, klece a pomocné funkce scény jsou ve sdíleném modulu [../parts.py](../parts.py),
kreslení textur v [../textures.py](../textures.py). Skripty modelu Cremony mají zatím vlastní
kopii těchto funkcí.

## Fotografie stroje a co z nich model přebírá

Fotografie v repozitáři nejsou. Jde o snímky autora zápisu ze 14. 8. 2018 a o snímek kresby
v rukopisu a výukového panelu, které visí u stroje. Model z nich přebírá stavbu a poměry.

**Číselník** (snímek z náměstí):

- bílý pevný prstenec s černými číslicemi I–XII dvakrát, proti směru hodinových ruček, XII
  nahoře; na vnitřním okraji kulaté body u hodin, zdobné hroty s lístky u půlhodin a krátké
  hroty u čtvrtí; prstenec obíhá tmavý lem a mezera kolem otočného kotouče je černá;
- otočný kotouč zapuštěný za prstenec: okrový pás měsíců s černými italskými názvy, tyrkysový
  pás zvěrokruhu se zlatými znameními, černý pás hodin tmy se zlatými číslicemi ve čtrnácti
  nestejných polích;
- před ním vystupuje kotouč Slunce se světlou stupnicí stáří Měsíce 1–29 a zlatý ukazatel se
  sluncem uprostřed a hvězdou na konci;
- nejvíc vpředu je modrý středový kotouč se zlatým obrazcem aspektů, jehož společným vrcholem
  je kulaté okno Měsíce; u okna je šipka, která čte stáří Měsíce na stupnici.

Pole měsíců i hodin tmy mají hranice ze zápisu a dělicí čáry míří k ose otáčení.
Římské číslice se kreslí z tahů stálé tloušťky: silný tah je na celém prstenci stejný a šířka
číslice roste jen s počtem tahů, jako na fotografiích. Znamení zvěrokruhu jsou značky z písma,
ne obrazy z číselníku, a zlaté tečky nad hodinami tmy v modelu chybějí.

**Soukolí u zdi** (tři detailní snímky z místnosti):

- ze zdi vystupuje silná odstupňovaná trubka; končí u světlého svislého pásu, který stojí na
  straně ke zdi, nese lůžko trubky a čep hřídele kola 32;
- hned za pásem jsou jemná kola, dál dvě hrubší kola 57 a 59 vedle sebe, nad nimi dlouhý
  kuželový pastorek 19, na jeho hřídeli tenké kolo 32 a nad ním pastorek 8 na hřídeli kola
  času;
- konec hřídele kola času drží světlý lomený držák přišroubovaný ke kleci;
- mezi pastorkem 8 a čelem klece sedí na hřídeli kola času ještě jedno tmavé kolo s rameny.
  Model ho obsahuje (J0), jeho úloha ani počet zubů ale ze snímků neplynou.

**Klec se stroji** (celkový snímek z boku a šest detailních):

- kovaná klec z plochého železa, rohové sloupky s hroty a nohami stočenými ven, střední
  svislé pásy v obou čelech i uprostřed nesou čepy; stojí na dřevěných trámech nad šachtou
  pro závaží;
- v polovině u zdi je malý dřevěný buben jicího stroje s velkým kolem na konci do místnosti,
  nad ním hřídel s cévovým pastorkem a kolem o šesti ramenech, výš mosazné krokové kolo
  a nahoře hřídel kotvy;
- v druhé polovině je silnější buben bicího stroje. Leží asi o 90 mm níž než buben jicího.
  Na konci ke zdi má velké kolo s kolíky na věnci a rohatku, nad ním druhou hřídel s cévovým
  pastorkem a kolem na konci do místnosti;
- za čelem klece do místnosti je věnec s vnitřními pilovými zuby na zkřížených pásech;
- po celé délce přední strany vedou dvě kované tyče s oky;
- dřevěné natahovací kolo o průměru asi 1 m s kolíky na obvodu a vnitřním zubatým věncem
  stojí asi 0,6 m za klecí na dlouhé hřídeli, která končí v dřevěném sloupku;
- tenká tyč kyvadla visí mezi zdí a soukolím.

## Výstřednost kotouče

Kruhy na kotouči zvěrokruhu nemají společný střed. Model ji přebírá ze zápisu, kde ji nesou
pole `vystrednost` a `vystrednost_uhel`. Úhly se počítají od 0° Berana po směru hodinových
ruček, odpovídají tedy ekliptikální délce. Kotouč sedí na hřídeli mimo svůj střed, takže se
mezera mezi ním a hodinovým prstencem během otáčky přelévá.

V prohlížeči ji zapíná tlačítko „Vyznačit výstřednost“ a samostatný pohled „Výstřednost
kotouče“, který skryje kotouče Slunce a Měsíce. Vyznačení je v měřítku a není součástí stroje;
v GLB ho tvoří objekty `vyklad-*`:

- červeně kalendářní prstenec, jeho střed a přímka apsid (A apogeum, P perigeum);
- červeně čárkovaně tentýž kruh kolem osy otáčení, mezera mezi oběma ukazuje posun;
- modře prstenec hodin tmy a jeho střed;
- bíle osa otáčení.

Proč by měl být kalendář výstředný, vysvětluje schéma ve
[2D pohledu na číselník](../../render/clusone-fanzago-cifernik.svg): podle Ptolemaia obíhá
Slunce rovnoměrně po kruhu, jehož střed leží mimo Zemi, a u apogea se proto zdá pomalejší.

**Nevyřešený rozpor.** Snímek číselníku ze 14. 8. 2018, narovnaný podle hodinových bodů pevného
prstence, výstřednost kalendáře nepotvrzuje:

| | kalendář | hodiny tmy |
|---|---|---|
| konstrukce v GeoGebře (použito v modelu) | 38 mm k 65,5° | 27 mm k 270° |
| fotografie 2018 | 3 mm | 39 mm k 279° |
| kresba po odečtení zbytku perspektivy | 14 mm | 41 mm k 265° |

Na kresbě je stejným směrem jako kalendář posunutý i kotouč lunace, který má být soustředný.
Posun kalendáře tedy může být zčásti nebo celý zbytkem perspektivy v předloze. Hodnoty lze
změnit v zápisu, model i 2D pohled se z něj sestaví znovu.

## Co je doloženo a co ne

| Údaj | Původ |
|---|---|
| počty zubů astronomického ústrojí, které kolo sedí na které hřídeli, hřídele A a B na kole Slunce, kola F a G fáze Měsíce | doloženo: rukopis z konce 18. století, panel 2013 |
| pastorek 8 na hřídeli kola času, pod ním kolo 32 s kuželovým pastorkem | doloženo: rukopis |
| průměr číselníku 3,5 m, šířka hodinového prstence 71,5 cm | doloženo: en.wikipedia, italia.it (FAI uvádí „asi 3 m“) |
| tvar a tloušťka číslic, body, hroty a lem hodinového prstence | fotografie číselníku z roku 2018 narovnaná podle hodinových bodů; výška číslic je roztažená asi o 6 %, aby pole vyplnilo šířku 71,5 cm |
| průměr otočného kotouče 2 m a průměry jeho pásů | zápis: odhad z fotografie a odměření z kresby kotouče, ±5 % |
| výstřednost kalendářního prstence (38 mm k 65,5°) a hodin tmy (27 mm k 270°), hranice polí hodin tmy | konstrukce v GeoGebře (D. Knespl 2018); fotografie z roku 2018 jí u kalendáře neodpovídá, viz níže |
| posun kruhu mezi měsíci a znameními (17 mm k 305°), hranice měsíců | odečteno z téže kresby |
| stupňovité vystupování kotoučů, okno Měsíce na 0,74 poloměru středového kotouče | fotografie; hloubky stupňů jsou odhad |
| stavba soukolí u zdi, klece, obou strojů a natahovacího kola; poměry jejich částí | fotografie stroje |
| délka klece 1,45 m, šířka 1,05 m, výška 1,2 m | odhad z fotografií, ±20 %; žádný pramen rozměr neuvádí |
| moduly kol: 3,4 mm (57, 59 a kuželový pastorek), 4,6 mm (8 a 32), 1,5 mm (jemná kola) | odhad z detailních snímků, ±25 % |
| vzdálenost klece od zdi 0,43 m, tloušťka zdi 0,8 m | odhad a předpoklad |
| pořadí jemných kol podél osy, pastorek 20 s kolem 40 mezi koly 57 a 59, hřídel A procházející kolem Slunce | předpoklad |
| poloha kol F a G uvnitř kotouče Slunce, kotouček fáze napůl zlatý a napůl tmavý | předpoklad podle legendy rukopisu |
| závěs druhého čepu hřídele kola 32, pata světlého pásu | předpoklad; na snímcích nejsou vidět |
| počty zubů jicího stroje (78/6, 60/8, krokové kolo 30) a bicího stroje | zvoleno, nedoloženo |
| délka kyvadla 1,5 m, doba kyvu 2,46 s | dopočteno ze zvolených počtů zubů; rukopis kreslí dlouhé kyvadlo s čočkou pod klecí |
| závěs kyvadla stranou osy a vidlice | předpoklad |
| úloha věnce s vnitřními zuby, dvou tyčí na boku klece a kola J0 | neurčeno; díly jsou v modelu jen podle vzhledu |

Model neobsahuje větrník, kladiva a táhla bicího stroje ani západky bubnů. Na snímcích nejsou
rozpoznatelné natolik, aby se daly postavit bez domýšlení.

## Stavba scény

Délky jsou v metrech. Číselník leží v rovině XZ a hledí k −Y, věž je na straně +Y, osa
číselníku je osa Y. Každá hřídel je prázdný objekt, jehož místní osa Z je osou otáčení; kola
jsou jeho potomky. Vlastní vlastnost `turns_per_day` nese rychlost, `zuby` a `oznaceni` počet
zubů a značku kola.

Kolekce: `cifernik`, `kotouce-a-ukazatele`, `soukoli`, `soukoli-konstrukce`, `stroj`,
`stroj-klec`, `natah-a-kyvadlo`, `lana-a-zavazi`, `zed-a-podlaha`, `vyklad` (vyznačení výstřednosti).

## Prameny

- Fotografie D. Knespla ze 14. 8. 2018 (nepublikované): číselník na věži, stroj ve věži,
  list rukopisu a výukový panel.
- Rukopisný list z konce 18. století s kresbou stroje a legendou kol, vystavený u stroje.
- Výukový panel „Esploso del meccanismo astronomico dell'Orologio planetario Fanzago di
  Clusone“ (Progetto BergamoScienza 2013).
- S. Casu, L'Orologio Fanzago, list ze souboru „Clusone tra Arte e Tempo“ (ISIS A. Fantoni,
  CAI Bergamo 2023).
- Hesla „Fanzago's astronomical clock“ (en.wikipedia) a stránka italia.it: průměr číselníku
  a šířka hodinového prstence.

Úplný výčet pramenů a jejich rozporů je v záhlaví zápisu.
