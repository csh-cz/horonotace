# Horonotace: jednotný zápis hodinových strojů

**Návrh a podklad k diskusi**

*David Knespl, Český spolek horologický*

**Hodinový stroj umíme popsat textem, nakreslit nebo vyfotografovat. Chybí ale stručný
a jednotný zápis, ze kterého by se dal stroj spočítat, nakreslit i citovat. Horonotace je
návrh takového zápisu a tento článek ji předkládá k diskusi muzejníkům, restaurátorům,
hodinářům, sběratelům a všem, kdo hodinové stroje popisují. Nic v ní není konečné ani
závazné. Článek ukazuje, jak je zápis uspořádaný a jak se čte, hlavně na věžních
strojích: na typickém stroji s jicím a bicím soukolím, na starším stroji s vřetenovým
krokem a na Staroměstském orloji. Na stolních hodinách Jakuba Čecha z roku 1525 pak
zkouší, co zápis unese u skutečného, podrobně doloženého stroje. Hlavní text končí
otázkami, ke kterým čtenáře prosím o připomínky.**

## Proč nový zápis

Kdo dnes popisuje hodinový stroj, má tři prostředky. **Volný text** zachytí cokoli, ale
každý autor píše jinak a z textu nic nespočítáme. **Technický výkres** je přesný, jenže
pracný a pro srovnání desítek strojů těžkopádný. **Fotografie** ukáže stav stroje, ne jeho
funkci. U věžních hodin je to znát nejvíc: stroje jsou rozeseté po věžích a půdách,
dokumentuje je každý jinak a srovnat dva stroje z různých kostelů znamená číst dvě
zprávy psané různým jazykem. Pro evidenci, restaurátorské zprávy a srovnávací studium
chybí střední vrstva: krátký formální popis toho, co pohání co, kolik má které kolo zubů,
jak stroj bije a co ukazuje.

Hodináři si částečně pomáhají už dlouho. Zápis převodů typu `96/12 – 96/12 – 90/12 – 30`
je přesný a dá se z něj počítat, ale končí u jicího soukolí: krok, bití a indikace
nepopíše a každý autor ho píše trochu jinak. Martínek a Řehoř [1] kreslí stroj jako
blokové schéma: pohon, soukolí, krok, oscilátor a ukazovací větev. Ludwig Oechslin
kreslí ve svých knihách (např. [2]) soukolí důsledně jako „elevaci mezi deskami“:
vodorovné čáry jsou desky, svislé čáry hřídele a úzké obdélníky s počtem zubů kola.

Jiné obory formální zápis mají. Chemik zapíše molekulu na jeden řádek (SMILES [3]), šachista
partii (PGN), hudebník skladbu (ABC, MEI). Ve všech případech se odděluje *podstata* od
*vykreslení*: z jednoho zápisu se kreslí obrázek, počítá a vyhledává. Horonotace zkouší
totéž pro hodinové stroje.

Jednotný zápis má smysl jen tehdy, když ho přijmou ti, kdo stroje skutečně popisují:
muzejníci při evidenci sbírek, restaurátoři ve zprávách, hodináři a sběratelé při popisu
vlastních strojů. Proto horonotaci nepředkládám jako hotovou normu, ale jako návrh, který
má projít oponenturou a podle připomínek se změnit. Podobně postupoval už Charles Babbage,
když roku 1851 rozdával svá pravidla mechanické notace s poznámkou „for consideration“,
tedy k posouzení (podrobněji v oddílu „Kdo se o to pokusil dřív“).

Článek nejdřív ukáže notaci na příkladech. Proč k témuž nestačí kinematické schéma,
kterým se kreslí jiné mechanismy, a kdo se o podobný zápis pokusil dřív, rozebírají dva
oddíly za příklady. Závěrečný oddíl shrnuje otázky k diskusi.

## Jeden model, několik pohledů

Základem horonotace je **model stroje** (vrstva A): podrobný a uspořádaný popis stroje,
který umí číst člověk i počítač. Jak vypadá zapsaný, ukazuje oddíl „Zápis pro počítač:
model v YAML“ dále v článku. Z modelu se pak vytvářejí ostatní vrstvy:

| Vrstva | Co to je | K čemu slouží |
|---|---|---|
| A – model | strukturovaný popis stroje | zdroj, ze kterého se počítá i kreslí |
| B – lineární zápis | jeden řádek textu | citace v článku, rychlé psaní rukou |
| C – elevace soukolí | schéma stroje z boku | jak je stroj poskládaný podél hřídelí |
| D – ciferník | schéma ciferníku zepředu | co a jak stroj ukazuje |
| E – čelní pohled na soukolí | kola jako roztečné kružnice | kde hřídele leží a která kola spolu zabírají |

Vrstvy C a E jsou dva průměty téhož stroje, z boku a zepředu. Obrázky se nekreslí ručně:
generují je programy z modelu, takže schéma vždy odpovídá zápisu. Pokud se model opraví,
stačí obrázky vygenerovat znovu.

## Z čeho se model skládá

Model popisuje stroj pěti druhy údajů:

- **prvky** jsou všechny hmotné části: kola, pastorky, krokové kolo, kotva, kyvadlo, buben,
  závaží, kladivo, cimbál, ručky, páky bicího ústrojí. Každý prvek má typ z řízeného
  slovníku (s českým, anglickým a německým termínem; české termíny vycházejí
  z hodinářské literatury, např. [4, 5]) a podle typu další údaje, například
  počet zubů nebo průměr bubnu;
- **hřídele** spojují prvky, které se otáčejí spolu (kolo a pastorek na téže ose,
  lanový buben s hlavním kolem). Sem patří i soustředné trubky, například ručky
  astrolábu nad sebou;
- **vazby** říkají, jak prvky na sebe působí: záběr ozubení, pohon, spouštění bití,
  blokování, pohon ručky;
- **ústrojí** jsou funkční celky: pohon, jicí soukolí, krok, oscilátor, bicí soukolí,
  ukazovací ústrojí;
- **konstrukce** říká, zda stroj stojí mezi deskami jako interiérové hodiny, nebo
  v rámu jako věžní stroje: ve starším kovaném **klecovém rámu**, nebo v **plochém
  (flatbed) rámu**, kde leží hřídele vedle sebe v jedné rovině. Na výpočet převodů to
  vliv nemá, jen na kreslení. Komplikace jako fáze Měsíce nebo kalendárium bývají
  u věžních hodin na straně ciferníku mimo rám a model to umí odlišit.

Model je síť, ne strom: jicí soukolí spouští bicí a bicí soukolí se přes počitadlo
a závěrnou páku blokuje samo, takže vazby tvoří smyčky. Popis nemusí být úplný. Stroj lze zapsat na úrovni bloků („má jicí a bicí
soukolí, jicí spouští bicí“), když počty zubů neznáme, nebo kolo po kole. Zásada zní:
**zapisuje se jen to, co je doloženo; nedoložené se nedomýšlí.** Nejistý údaj se označí,
například počet zubů s tolerancí.

## Věžní stroj na jednom řádku

Model je podrobný a pro text článku příliš dlouhý. Proto vznikl lineární zápis (vrstva B), který
navazuje na tradiční zápis převodů. Typický věžní stroj 19. století, s jicím a bicím
soukolím, kotvovým krokem, vteřinovým kyvadlem a počitadlovým bitím, se zapíše takto:

```
J: Zv>>Bu-Ct-Kl-96/12-96(!^1)(>Ru=minuty)/12-90/12-Kk30, Ko,
   Kr:kotvovy, Ky{2 s}, Cf, Sr>Ru=hodiny;
B: Zv>>Bu-Ct-Kl-96^2/12-84/12-48(!Kd!Ci)/8-Ve, Vp^1!Zr^3#^2, Za:pocitadlo#^3
```

Řádek `J:` je jicí soukolí. Čte se: *závaží (Zv) pohání buben (Bu); na téže hřídeli je
natahovací čtyřhran (Ct), klika (Kl) a hlavní kolo s 96 zuby, které zabírá do pastorku
s 12 zuby. S pastorkem je na hřídeli minutové kolo s 96 zuby; to spouští (`!`) prvek
s návěštím `^1` v bicím soukolí a nese minutovou ručku. Minutové kolo zabírá do pastorku
12, s ním je na hřídeli mezilehlé kolo 90 v záběru s pastorkem 12 a s ním krokové kolo
s 30 zuby (Kk30). Kotva (Ko) stojí za čárkou, protože má vlastní hřídel. Krok je kotvový, kyvadlo má periodu 2 s, hodinovou ručku
pohání soukolí ručiček.*

Řádek `B:` je bicí soukolí: *závaží, buben, natahovací čtyřhran a klika, hlavní kolo 96 (návěští `^2`) v záběru
s pastorkem 12, kolo 84 s pastorkem 12 a kolíčkové kolo 48, které zvedá kladivo (Kd)
a to bije na cimbál (Ci). Kolíčkové kolo zabírá do pastorku 8 větrníku (Ve).
Vypouštěcí páka (Vp; má návěští `^1`, takže ji spouští minutové kolo) uvolní závěrnou páku
(Zr); závěrná páka blokuje (`#`) hlavní kolo bicího soukolí a sama je blokována
závěrkovým kolem, tedy počitadlem (Za).*

Pravidel je málo. Prvky mají dvoupísmenné značky jako chemické prvky (Zv závaží, Bu
buben, Kk krokové kolo, Kd kladivo, Ci cimbál, Ve větrník…). Pomlčka znamená „na téže
hřídeli“, lomítko záběr, `>>` pohon, `!` spouštění a `#` blokování. Zápis `96/12` je
zároveň zlomek převodu, takže celkový převod je součin zlomků po cestě. Odbočky se píší do
závorek a vzdálené prvky, například páky v bicím soukolí spouštěné z jicího, se propojují
návěštím (`^1`), stejně jako v chemickém zápisu SMILES. Úplný seznam značek a operátorů
je v příloze na konci článku.

Z modelu se spočítá, co se dá z počtu zubů spočítat. Krokové kolo se otočí
96/12 × 90/12 = 60krát za hodinu, tedy jednou za minutu, a při 30 zubech dává
3 600 kyvů za hodinu: kyvadlo je vteřinové. Hlavní kolo jicího soukolí se otočí za
8 hodin. Při osmi návinech lana na bubnu jde stroj 64 hodin. Závěrkové kolo s výřezy pro
1 až 12 úderů nechá za 12 hodin odbít 78 úderů. Počty zubů v tomto příkladu jsou
ilustrativní a nepocházejí z konkrétního stroje; převody jicího soukolí však odpovídají
skutečnému vteřinovému kyvadlu.

Stejný stroj se dá zapsat mnoha způsoby. Program, který lineární zápis vytváří z modelu,
proto vybírá vždy jeden **kanonický tvar**, který nezávisí na pořadí údajů v modelu.
Dva shodné modely tak dají do písmene stejný řádek a shodu dvou strojů lze poznat na
první pohled.

Zápis nemusí být úplný. Stroj ve věži, který nelze rozebrat, se zapíše jen tím, co je
vidět a co je doloženo:

```
J: 96/12-90/12-Kk30, &J!&B; B:
```

*Jicí soukolí s koly 96 a 90 a krokovým kolem 30 spouští bicí soukolí; o bicím soukolí
víc nevíme.* Prázdný oddíl `B:` říká jen to, že stroj bicí soukolí má.

## Schémata

**Elevace soukolí (vrstva C)** kreslí stroj z boku v duchu Oechslinových elevací [2] (obr. 1).
Svislá čára je hřídel, vodorovná úsečka kolo nebo pastorek, délka úsečky odpovídá počtu
zubů a číslo u ní tento počet uvádí. Dvě úsečky na sousedních hřídelích, které se
dotýkají, znamenají záběr. Krokové kolo má pilové konce, nad ním je kotva nebo vřeteno.
Věžní stroj má kolem soukolí silně kreslený rám s označením typu. Páky regulace bití se
kreslí přímo u svých kol; čárkovaná šipka znamená spouštění a míří k tomu, co se spouští.
Dole visí závaží na laně z bubnu a kyvadlo. Natahování ukazuje čtyřhran, klika a rohatka
se západkou.

![Obr. 1. Typický věžní stroj s jicím a bicím soukolím v plochém (flatbed) rámu, elevace
soukolí (vrstva C). Vlevo jicí soukolí s kotvovým krokem a vteřinovým kyvadlem, vpravo
bicí soukolí s kolíčkovým kolem, kladivem, cimbálem, větrníkem a počitadlem. Čárkovaná
šipka vede od vypouštěcí páky u minutového kola k závěrné páce bicího soukolí. Počty
zubů jsou ilustrativní.](../../render/styly/tisk/vezni-jici-bici.svg)

**Čelní pohled na soukolí (vrstva E)** kreslí kola jako roztečné kružnice (obr. 2).
Odpovídá plánu, který si kreslí restaurátor při kontrole záběrů (anglicky *depthing*):
ukazuje, kde hřídele leží a jak se kola překrývají. Dotyk dvou kružnic znamená záběr.
Když model zná skutečné polohy hřídelí v milimetrech, kreslí se stroj věrně v měřítku
a program ohlásí, jak přesně kružnice na sebe navazují. Bez poloh, jako u našeho
věžního stroje, se rozmístění dopočte z počtu zubů a jicí a bicí soukolí se kreslí pod
sebou.

![Obr. 2. Týž věžní stroj v čelním pohledu (vrstva E), schematicky z počtu zubů. Nahoře
jicí soukolí 96 – 96 – 90 s pilovým krokovým kolem 30, dole bicí soukolí 96 – 84 – 48
s pastorkem větrníku 8. Ústrojí se rozlišují typem čáry.](../../render/styly/tisk/vezni-jici-bici-front.svg)

**Ciferník (vrstva D)** kreslí čelní pohled na indikace: soustředné stupnice hodin,
minut a kalendáře, u astronomických hodin geometricky správný astroláb ve stereografické
projekci. Od verze 0.2 lze ciferník popsat i seznamem prstenců od okraje ke středu
a kreslit ho v měřítku.

Schémata se kreslí v několika stylech: pro web, pro černobílý tisk (tenké písmo, ústrojí
rozlišená typem čáry), pro barevný tisk a pro projekci. Obrázky v tomto článku jsou ve
stylu pro tisk.

## Starší věžní stroj: vřetenový krok a italské hodiny

Druhý příklad je vymyšlený stroj staršího typu, jaký mohl stát v kovaném klecovém rámu
v 16. či 17. století: závažový pohon, vřetenový krok s korunovým kolem a lihýřem místo
kyvadla, ciferník s italskými hodinami.

```
J: Zv>>Bu-96/12-96(>Ru=minuty)/12-84/8-Kn15,
   Kr:vretenovy, Vr, Li, Cf, In:francouzske-hodiny, Sr>Ru="italské hodiny"
```

Proti předchozímu stroji se mění hlavně konec řádku: místo krokového kola a kotvy je
korunové kolo s 15 zuby (Kn15), vřeteno (Vr) a lihýř (Li). Ručku italských hodin pohání
soukolí ručiček (Sr), které otáčku minutového kola převádí na jednu otáčku za 24 hodin.
Korunové kolo se otočí
96/12 × 84/8 = 84krát za hodinu, lihýř tedy vykoná 2 520 kyvů za hodinu a jeden kyv
trvá asi 1,4 s. Ciferník (obr. 3) nese vně italské hodiny I až XXIV počítané od západu
Slunce, uvnitř dvanáctihodinovou stupnici „francouzských“ hodin a minutovou stupnici.
Francouzské hodiny (italsky *ore francesi*) se počítají dvakrát po dvanácti od půlnoci
a od poledne; u nás se témuž počítání říkalo německé hodiny nebo půlorloj.

![Obr. 3. Ciferník imaginárního italského věžního stroje (vrstva D): soustředné stupnice
italských hodin I–XXIV, francouzských hodin I–XII a minut.](../../render/styly/tisk/italske-vezni-cifernik.svg)

## Staroměstský orloj: co je doloženo a co ne

Třetí věžní příklad je skutečný stroj, pražský Staroměstský orloj, zapsaný podle Horského
a Procházky [6]. Na něm je dobře vidět, jak notace zachází s tím, co doloženo je,
a s tím, co doloženo není.

```
J: Zv>>K, Kr:vretenovy, Li, &J(~!&B)!^1;
B: Zv>>&B, Ci, Kd, Za:pocitadlo, In:automat;
astrolab: 24(/365@1->In:zverokruh=zvěrokruh)(/366@1->Ru=Slunce)/379@1(/^2)->Ru=Měsíc;
faze: K57^2->In:faze-mesice="fáze Měsíce";
kalendar: 365^1(>^3)->In:kalendar=kalendář, Cf;
staroceske: In:staroceske-hodiny="staročeský čas"^3
```

Řádek `J:` se čte: *závaží pohání kolo, jehož počet zubů neznáme (`K`); krok je
vřetenový s lihýřem. Jicí soukolí jako celek (`&J`) je s bicím soukolím (`&B`) spojeno
tokem (`~`, vazba mezi celými ústrojími) a spouští ho (`!`); spouští i prvek
s návěštím `^1`, tedy kalendářní kolo.* V oddílu `astrolab:` zabírá pastorek 24 do tří
kol. Zápis `->` jsou dva operátory za sebou: kolo je s ukazatelem na téže hřídeli (`-`)
a pohání ho (`>`). Značka `In` je indikace, která není ručkou, například prstenec
zvěrokruhu.

**Astroláb** je doložený do posledního zubu [6]. Společný pastorek s 24 zuby zabírá do tří
kol se 365, 366 a 379 zuby, která sedí na soustředných trubkách jedné osy (`@1`). Kolo
Slunce s 366 zuby se otočí jednou za sluneční den. Zvěrokruh má o zub méně, a proto se
otáčí o něco rychleji, jednou za 23 h 56 min, tedy za hvězdný den. Kolo Měsíce má 379
zubů a otočí se za 24 h 51 min, což odpovídá střednímu pohybu Měsíce. Koule fází Měsíce
má vnitřní věnec s 57 zuby a kalendářní deska kolo s 365 zuby, které se posune o jeden
zub o půlnoci. Fáze Měsíce i kalendárium jsou na straně ciferníku, mimo rám (obr. 4).

**Jicí soukolí** naopak literatura v počtech zubů neuvádí. V zápisu proto zůstává jen
`Zv>>K`: závaží pohání kolo, jehož počet zubů neznáme. Bicí soukolí je zapsané jen
výčtem částí. Nic se nedopočítává ani neodhaduje. Krok je zapsaný v původní podobě,
vřetenový s lihýřem. Že ho při opravě v letech 1865–1866 nahradil chronometr Romualda
Božka, říká jen poznámka v modelu.

V repozitáři je i druhý zápis orloje, podle *Zprávy o orloji pražském* Jana Táborského
z roku 1570 [7]. Táborský počty zubů většinou neuvádí, a tak je astroláb v tomto zápisu
složený z kol bez čísel (`K`). Topologie, tedy co pohání co, ale zapsat jde. Notace tak
unese i popis stroje podle archivního pramene.

![Obr. 4. Staroměstský orloj, elevace soukolí astrolábu (vrstva C). Společný pastorek 24
pohání kola 365, 366 a 379 na soustředných trubkách; vpravo za čárkovanou čarou na straně
ciferníku fáze Měsíce (věnec 57) a kalendárium (365). Jicí soukolí je jen naznačené
blokem, protože jeho počty zubů nejsou doložené.](../../render/styly/tisk/praga-orloj.svg)

## Zkouška na podrobně doloženém stroji: hodiny Jakuba Čecha z roku 1525

Ilustrativní příklady snadno projdou. Proto jsem horonotaci vyzkoušel i na stroji, který
je doložený do detailu, přestože to věžní stroj není: na stolních astronomických
hodinách Jakuba Čecha z roku 1525, které patří Society of Antiquaries of London. Počty
zubů jsou doložené dvěma nezávislými rozbory stroje, Vulliamyho zprávou [8]
a Ottovými články v Horological Journal [9], které se v počtech zubů shodují.
Rozměry a polohy hřídelí jsem odměřil z výkresů a fotografií a mají přesnost odhadu.

Hodiny pohání pero v perovníku přes střívko a šnek, který vyrovnává klesající tah pera.
Jicí soukolí končí příčným kolem a korunovým kolem s 21 zuby vřetenového kroku
s lihýřem. Jedna ručka ukazuje 24 hodin. Pod ciferníkem je kalendářní soukolí
s ukazateli Slunce a Měsíce ve zvěrokruhu, stářím Měsíce a obrazcem aspektů. Kolo
s jedním kolíkem jednou za hodinu zvedne kladívko, které udeří na zvonek. V lineárním
zápisu vypadá jicí soukolí a hodinový signál takto:

```
J: Kc!Ct@1-Ro18^1-Sn^2+60@1(-15/60@2^3>Ru="hodiny (24 h)")/10^4-56/8-48/6-Kn21, …;
B: 36(-^4)/36-33-+<koliky>1!Kd!Zn; astro: …
```

Výpustky (…) do notace nepatří: řádek je v článku zkrácený, úplný je v galerii. Řádek
`J:` začíná natahováním: *klíček (Kc) otáčí natahovacím čtyřhranem (Ct), s ním je na
hřídeli rohatka s 18 zuby (Ro18) a šnek (Sn).* Šnek unáší hlavní kolo 60 přes rohatku
(operátor `+`), následují záběry 60/10, 56/8, 48/6 a korunové kolo s 21 zuby. Řádek `B:`
se čte: *kolo 36 na hřídeli pastorku 10 (návěští `^4`) zabírá do druhého kola 36; s ním
je na hřídeli kolo s 33 pilovými zuby, kterým se prstem nastavuje okamžik úderu, a jeden
kolík (`<koliky>1`), který zvedá kladívko (Kd), a to udeří na zvon (Zn).* Typ bez vlastní
značky, zde kolíky, se píše celým názvem v lomených závorkách. Z toho vychází 2 352 kyvů lihýře za
hodinu, tedy jeden kyv za 1,53 s, a při osmi závitech šneku 48 hodin chodu. Kolo Slunce
oběhne zvěrokruh za 369 dní místo 365,24; stáří Měsíce vychází přesněji, lunace trvá
29,52 dne, o čtvrt hodiny méně než skutečná. Jak kola ve stroji skutečně leží, ukazuje
čelní pohled ve věrném režimu (obr. 5).

![Obr. 5. Hodiny Jakuba Čecha, 1525: čelní pohled na soukolí (vrstva E) ve věrném režimu
podle odměřených poloh hřídelí. Levý panel ukazuje patro mezi deskami, pravý patro pod
ciferníkem.](../../render/styly/tisk/cech-1525-front.svg)

Verze 0.1 Čechovy hodiny zapsat neuměla, aspoň ne bez improvizací. Zápis jsem proto prošel
místo po místu a sepsal, co chybí. Z toho vzniklo rozšíření **0.2** (zatím návrh), které
jen přidává a nic z verze 0.1 nemění. Přibyly například druhy ozubení (korunové,
rohatkové, kolíky, hvězdice), spojení bez záběru (rohatka se západkou, třecí spojka),
krokový převod, hřídel rovnoběžná s deskami, skutečné rozměry a polohy hřídelí,
ciferník popsaný prstenci a nejistota počtu zubů. Mnohé z toho se uplatní i u věžních
strojů.

Stejně cenné je, co zapsat nejde a co v modelu zůstává jen jako poznámka: ruční
seřizování okamžiku úderu, dorazy a posuvná závažíčka lihýře, pořadí souosých kol podél
hřídele, historie oprav nebo písmena na ciferníku. To vysvětlí text, výkres a fotografie,
ne schéma. Horonotace nemá nahradit popis stroje, ale dát mu společnou kostru.

## Proč nestačí kinematické schéma

Nabízí se otázka, proč hodinový stroj nezakreslit jako každý jiný mechanismus, tedy
kinematickým schématem. Takové schéma zjednodušeně ukazuje, jak stroj přenáší pohyb:
které členy jsou spojené, jak se pohybují a jakým převodem. Značky pro něj stanoví
mezinárodní norma ISO 3952 *Kinematic diagrams – Graphical symbols* [10], u nás platná
jako ČSN EN ISO 3952.[^normy]

[^normy]: Norma má čtyři části z let 1979–1984 a připravila ji technická komise
    ISO/TC 10; Československo pro ni hlasovalo. Všechny části platí dodnes v prvním
    vydání, ISO je naposledy potvrdila roku 2024. Jediná pozdější změna, z roku 2002,
    přidala značku pro koncový efektor robotu. U nás platí jako ČSN EN ISO 3952-1 až 4
    z let 1997 a 1999. Před nimi platila ČSN 01 3226 [11] z roku 1982, převzatá z normy
    RVHP ST SEV 2519-80. Tutéž normu RVHP označuje i sovětská GOST 2.770-68 [12], takže
    česká a sovětská kinematická schémata měla společný základ.

**Jak se kreslí.** Hřídel je silná čára. Kolo je v bočním pohledu tenká úsečka napříč
hřídelí; ozubené kolo má na obou koncích krátké příčky, takže připomíná písmeno I. Dvě
kola v záběru se dotýkají konci svých úseček. Norma má dál značky pro ložiska, páky,
vačky, rohatku se západkou, spojky, setrvačník a řemenové a řetězové převody a umí
vyznačit i druh pohybu: pohyb jedním směrem s přestávkami a kývání. Stroj se obvykle
kreslí **rozvinutý**: hřídele leží vedle sebe v jedné rovině bez ohledu na skutečnou
polohu. Samotná ISO 3952 stanoví jen značky. Počet zubů a číslování hřídelí římskými
číslicemi u nás požadovala samostatná norma ČSN 01 3225 z roku 1981 [13] (v SSSR GOST
2.703-68 [14]), která byla roku 2002 zrušena bez náhrady. Počet zubů se tedy k dnešnímu
kinematickému schématu píše ze zvyku.

**Věžní stroj jako kinematické schéma.** Typický věžní stroj z obr. 1 je na obr. 6
nakreslený podle ISO 3952 tak věrně, jak to norma dovolí. Jicí soukolí od hlavního kola
96 po krokové kolo 30 i bicí soukolí po pastorek větrníku norma zakreslí bez potíží
a z počtů zubů lze spočítat převody. Pro všechno ostatní značka chybí, nebo ji musí
zastoupit jiná; v obrázku jsou tyto části šedě a čárkovaně a popisek je vyjmenovává.
Nejvíc je to znát na kroku. Lze ho nakreslit jen jako páku, která se dotýká kola, tedy
stejně jako západku rohatky. Zda jde o kotvový, nebo vřetenový krok a že kolo pouští po
jednom zubu, schéma neřekne.

![Obr. 6. Typický věžní stroj z obr. 1 nakreslený jako kinematické schéma podle ISO 3952
v rozvinutém bočním pohledu. Hřídele I–IX, u kol počty zubů. Černě značky normy, šedě
a čárkovaně části a vazby, pro které norma značku nemá: 1 buben s lanem a závažím,
2 krok, 3 kyvadlo, 4 větrník (nakreslen jako setrvačník), 5 závěrkové kolo a závěrná
páka (jako vačka s pákou), 6 spouštění bití, 7 kladivo a zvon, 8 ručky. U krokového kola
je značka pohybu s přestávkami, u kyvadla značka kývání.](obr/kinematicke-schema-vezni.svg)

S touto potíží se potkali i hodináři, kteří kinematické schéma používali. Sovětská
učebnice S. V. Tarasova *Pribory vremeni* [15] kreslí soukolí hodinového stroje se
setrvačkou značkami normy GOST i s počty zubů, pro setrvačku, vlásek a kotvu ale musí
použít vlastní obrázky. „Kinematické schéma“ nástěnných hodin se závažím je v téže knize
dokonce perspektivní kresba.

Z obrázku i z normy plyne pět mezer:

**Je to norma pro kreslení, ne pro záznam.** Určuje, jak značku nakreslit, ale ne,
které údaje se musí uvést. Schéma navíc nemá jednoznačný tvar. Dva autoři rozvinou
tentýž stroj jinak a jinak očíslují hřídele, takže počítač ze dvou obrázků nepozná, že
jde o tentýž stroj, a nespočítá z nich převod.

**Kinematika zná spojitý převod, hodiny pracují po krocích.** Krokové kolo se pootočí
o zub a zastaví se. Bicí soukolí stojí skoro celou hodinu a pak se na několik vteřin
rozběhne. Kalendářní kolo poskočí o zub o půlnoci. Rozhodující vazby tu nejsou převody,
ale řízení: jicí soukolí bicí soukolí **spouští**, závěrná páka ho **blokuje**
a počitadlo **odpočítá**, kolikrát kladivo udeří. Pro spouštění, blokování a počítání
kinematické schéma žádný prostředek nemá.[^formaty]

[^formaty]: Totéž platí pro novější strojové formáty z robotiky a simulace. Modelica
    i formát SDF znají převod jen jako jedno číslo, poměr, a hotový prvek pro krok
    nemají. Formát URDF navíc nepřipouští uzavřené smyčky, které soukolí hodin běžně
    tvoří.

**Hodiny měří čas, schéma ho nezná.** Pro hodináře je u každé hřídele nejdůležitějším
údajem její perioda: jedna otáčka za minutu, za hodinu, za hvězdný den nebo za rok.
Kinematické schéma udává nanejvýš poměr. Nevztahuje ho k času ani k astronomické
periodě, kterou má ukazatel napodobit.

**Ukazatel, poloha a evidence leží mimo kinematiku.** Schéma neřekne, co ručka nebo
kotouč ukazuje: staročeské (italské), nebo německé hodiny, polohu Slunce ve zvěrokruhu,
fázi Měsíce. Hřídele rozložené do jedné roviny neukazují, kde ve stroji leží a která
kola se překrývají, a právě to potřebuje restaurátor. Evidence navíc chce údaje, které
kinematiku nezajímají: typ rámu, materiál, výrobce, dataci, místo a inventární číslo.

**Historický stroj se zná jen zčásti.** Kinematické schéma předpokládá úplný a známý
mechanismus. U historických strojů ale díly chybějí, počty zubů nejsou doložené a stroj
prošel přestavbami. Popis musí umět říct „tento údaj neznáme“ nebo „tento počet zubů je
nejistý“ a odlišit doložené od rekonstruovaného.

Srovnání shrnuje tabulka:

| Co popis hodinového stroje potřebuje | Kinematické schéma (ISO 3952) | Horonotace |
|---|---|---|
| soukolí a převody | značky kol a hřídelí; počet zubů jen jako nepovinná popiska | počet zubů je údaj prvku, převod se dá spočítat |
| krok a oscilátor | značka chybí, jen páka nebo rohatka | krokové kolo, kotva, vřeteno, kyvadlo, lihýř, setrvačka |
| pohon | buben, lano ani závaží nemají značku | buben, závaží, lano, natahování |
| bicí ústrojí | značky chybí, nejblíž je vačka a setrvačník | kladivo, cimbál, závěrkové kolo, početník, větrník |
| spouštění a blokování | žádný prostředek | vazby spouštění a blokování |
| čas | poměr převodu, druh pohybu značkou | perioda hřídele, počet kyvů, doba chodu |
| indikace | mimo rozsah normy | ciferník (vrstva D), co která ručka ukazuje |
| poloha hřídelí | rozvinuté schéma ji obvykle nezachová | čelní pohled (vrstva E), i v měřítku |
| nejistota a doloženost | nelze vyjádřit | nejistý počet zubů, zásada doloženosti |
| evidence | mimo rozsah normy | hlavička: výrobce, datace, místo, sbírka |

Horonotace proto z kinematického schématu přebírá jen to, co se osvědčilo: hřídel
a záběr. Z hodinářské tradice bere zápis převodu zlomkem. Doplňuje, co hodinám chybí:
hodinářské prvky jako plnoprávné typy, počty zubů jako strukturovaný údaj, vazby
spouštění a blokování, periody, indikace a míru doloženosti.

## Kdo se o to pokusil dřív

Myšlenka zapsat hodinový stroj znaky není nová. Charles Babbage roku 1826 navrhl ve
*Philosophical Transactions* způsob, jak znaky vyjádřit činnost strojů, a jako hlavní
příklad zvolil právě obyčejné osmidenní hodiny s bitím [16]. K notaci ho
dohnala stavba diferenčního stroje: z výkresů nedokázal zjistit, která část se
v daném okamžiku hýbe a která stojí, protože výkres zachytí stroj jen v jedné poloze.

Babbageův zápis je velká tabulka. Každá pohyblivá část má svislou čáru a pod jejím
názvem jsou v řádcích písmeno, kterým je označena na výkresech, počet zubů, rychlost
otáčení a šipky, které ukazují, od které části dostává pohyb. Šipky jsou pěti druhů podle
způsobu spojení: pevně na téže hřídeli, záběrem, třením, občasným zdvihem (čep jednou za
otáčku zvedne páku) a rohatkou. Pod tím běží svisle dolů čas a plné a tečkované čáry
u každé části ukazují, kdy se hýbe a kdy stojí. U hodin tak lze přečíst, co se děje
v sedmé vteřině po čtvrté hodině: kyvadlo jde zprava doleva, jicí soukolí většinu vteřiny
stojí a bicí soukolí právě udeří, přičemž současně působí západka početníku a posůvka.
Babbage zapsal i seřízení hodin a jejich pořadí, od uvedení do taktu po spuštění kyvadla
podle kapesních hodinek.

Babbage notaci dál rozvíjel na svých počítacích strojích a roku 1851 rozdával na světové
výstavě v Londýně tisk *Laws of Mechanical Notation* s dvaceti pravidly, jak značit
výkresy strojů písmeny [17, 18].
Mimo jeho vlastní práci se ale neujala: byla příliš složitá a brzy upadla v zapomnění
[19]. Rozdělení spojení podle toho, zda a kdy se poháněná část
pohne, přesto horonotace přebírá téměř beze změny. Podrobnější popis Babbageovy notace
s ukázkami z původních tabulí je v příloze na konci článku.

Franz Reuleaux [20] zavedl roku 1875 symbolický zápis
kinematických dvojic, v němž má své znaménko i západka, a krok chápal jako druh rohatkového ústrojí.
Časový průběh a počítání jeho zápis nezachytí, stejně jako dnešní kinematické
schéma.

Z novější doby má k horonotaci nejblíž dvojice prací o astronomických hodinách 18. století.
**Ludwig Oechslin** v knize z roku 1996 rozebral 28 astronomických hodin a mechanismů, které
postavili kněží-mechanici (*Priestermechaniker*) v Německu, Rakousku a jinde, a k nim
orrery George Adamse [2]. Většinu strojů sám rozebral a restauroval, spočítal zuby
každého kola, kola změřil, nakreslil a spočítal převody. Šest strojů je pražských: tři
hodiny Jana Kleina z let 1732–1752 a tři Seigeovy stroje z konce 18. století. Oechslin
kreslí soukolí z boku. Každé kolo je obdélník s jednou vynechanou stranou; při pohledu
z této strany se kolo otáčí ve směru hodinových ručiček. Kola v záběru mají vynechanou
stranu střídavě, takže lze sledovat směr otáčení podél celého soukolí. Čísla dostávají
jen hřídele a trubky, kola ne. Převody počítá vlastním zápisem se třemi indexy: kolikrát
se otočí hřídel *a*, když se hřídel *b* otočí jednou, měřeno vůči vztažné části *c*.

**Denis Roegel** Oechslinovu práci nyní zpřístupňuje v rozpracovaném průvodci,
který je volně na webu [21]. Oechslinova kniha podle něj nedostala pozornost, kterou
si zaslouží: vyšla v nákladu 550 výtisků, německy, s černobílými obrázky a drobně
tištěnými tabulemi. Oechslinův zápis je pro ostatní „téměř šifrou“ a kromě autora ho
nikdo soustavně nepoužívá. Roegel proto všech 29 mechanismů prochází znovu, Oechslinovy
výpočty přepočítává a podává srozumitelněji. Místo počtu otáček používá rychlost hřídele
vůči zvolené vztažné části v otáčkách za den, kladnou proti směru hodinových ručiček,
protože tak se pohybuje většina nebeských těles. Rychlosti se pak jen sčítají a odčítají
a není třeba pamatovat si zvláštní vzorce. K Oechslinovým výkresům Roegel dodává, co by
jim pomohlo: čelní pohled vedle bočního, odlišení soustředných trubek, jména kol místo
čísel hřídelí (číslo hřídele si sám několikrát spletl s počtem zubů) a u počtu zubů
prosté *N* místo značky *z* z normy ISO 701, když se jiné údaje o ozubení neuvádějí.

Pro horonotaci z toho plyne několik věcí. Elevace ve vrstvě C vychází z Oechslinových
výkresů, jeho značení směru otáčení ale zatím nepřebírá. Většinu Roegelových přání
horonotace splňuje: čelní pohled je vrstva E, soustředné trubky se ve vrstvě C kreslí
vnořené a různě dlouhé, každý prvek má vlastní jméno a počet zubů je samostatný údaj,
v lineárním zápisu prosté číslo. Roegelův počet s rychlostmi ve vztažných částech
horonotace naopak nemá. Zná jen periodu hřídele vůči rámu; u planetárií s koly
obíhajícími na ramenech by se Roegelův postup hodil jako rozšíření. Oechslin ani Roegel ale
nepopisují krok, bití ani vazby mezi ústrojími. Jde jim o převody astronomických
indikací, ne o popis celého stroje.

Z dalších novějších prací jsou nejblíž tři směry:

- **Výzkum mechanismu z Antikythéry** [22] pojmenovává kola podle osy
  a pořadí (b1, e3 …) a kreslí schematický řez s počty zubů. Je to užitečná konvence
  značení, ne obecný zápis.
- **Formální modely z inženýrství a umělé inteligence.** Projekt CLOCK [23] kvalitativně simuloval mechanické hodiny z geometrie dílů. Hong-Sen Yan
  a jeho spolupracovníci (např. [24]) rekonstruují ztracené čínské
  astronomické hodiny pomocí zobecněných kinematických řetězců s typy kloubů. Oba přístupy
  slouží simulaci nebo hledání variant rekonstrukce, ne dokumentaci a evidenci.
- **Soupisy věžních hodin.** Nejpropracovanější je formulář databáze Turret Clock Group
  při britské Antiquarian Horological Society, která eviduje přes 7 500 strojů [25]. Zapisuje se
  typ rámu, krok, počet soukolí a hřídelí a způsob řízení bití. Počty zubů formulář
  neobsahuje, jen žádá přiložit náčrt převodů. Je to katalog, ne popis mechanismu.

Rešerše v knihovně ČSH, v zahraniční literatuře i na webu nenašla zápis, který by celý
hodinový stroj formálně a strojově čitelně popsal: jicí i bicí soukolí, krok, indikace
a jejich vzájemné vazby. Horonotace na tyto pokusy navazuje a snaží se je spojit.

## Zápis pro počítač: model v YAML

Tento a další dva oddíly jsou pro ty, kdo chtějí s horonotací pracovat sami nebo ji
zpracovávat počítačem. K porozumění předchozímu textu nejsou potřeba.

Horonotace je od začátku navržená tak, aby se dala **zpracovat počítačem**. Model stroje
(vrstva A) je obyčejný textový soubor ve formátu YAML. Člověk ho přečte v libovolném
textovém editoru, a přitom ho bez úprav načte každý programovací jazyk. Úryvek z modelu
věžního stroje z oddílu „Věžní stroj na jednom řádku“ vypadá takto:

```yaml
horonotace: "0.1"
hlavicka:
  nazev: "Věžní hodiny — typický stroj (jicí + bicí)"
  typ: vezni
  datace: "19. století"
stroj:
  konstrukce: { typ: flatbed-ram, material: "litina" }
  prvky:
    - { id: hlavni-kolo-j, typ: kolo, role: hlavni, zuby: 96 }
    - { id: p-stredni, typ: pastorek, zuby: 12 }
    - { id: stredni-kolo, typ: kolo, role: minutove, zuby: 96 }
    - { id: vypousteci, typ: vypousteci-paka }
    # … další kola, krok, kyvadlo, bicí soukolí, ručky
  hridele:
    - { id: h-stredni, nese: [p-stredni, stredni-kolo] }   # 1 ot./h
  vazby:
    - { typ: zaber, z: hlavni-kolo-j, do: p-stredni }
    - { typ: spousteni, z: stredni-kolo, do: vypousteci }
```

Každý prvek má vlastní označení (`id`), typ z řízeného slovníku a údaje podle typu.
Hřídel říká, které prvky nese, vazba říká, co na co působí. Hlavička nese údaje pro
citaci a evidenci: název, výrobce, místo, dataci, inventární číslo, sbírku, případně
odkaz do Wikidat.

Co s takovým souborem počítač udělá:

- **zkontroluje ho** proti pevnému schématu (JSON Schema): ohlásí chybějící povinný
  údaj, chybnou stavbu souboru nebo neplatnou hodnotu tam, kde ji slovník pevně určuje,
  například u druhu vazby nebo typu konstrukce;
- **nakreslí** schémata C, D a E v kterémkoli stylu; u čelního pohledu v měřítku
  ohlásí, jak přesně na sebe kružnice v záběru navazují;
- **převede** model na lineární zápis a naopak: z řádku napsaného rukou sestaví model
  zpět;
- **umožní spočítat** převody, počet kyvů, dobu chodu a u astronomických ukazatelů
  periodu a odchylku od skutečnosti, protože všechny potřebné údaje jsou v modelu
  na jednom místě (samostatný výpočetní nástroj zatím hotový není; čísla v tomto
  článku jsou z modelu spočítaná ručně);
- **umožní vyhledávat a porovnávat** stroje ve sbírce nebo v databázi, například všechny stroje
  s vřetenovým krokem nebo s počitadlovým bitím, nebo stroje se stejným jicím soukolím.
  Protože každý typ má ve slovníku český, anglický a německý termín, lze záznamy
  sdílet i se zahraničím.

Kdo nikdy neprogramoval, tomu může formální zápis v YAML zpočátku připadat složitý.
Záleží v něm na odsazení řádků, na dvojtečkách a závorkách a na přesných názvech polí
a hodnot ze slovníku. Právě tuto překážku dnes dobře odstraní umělá inteligence. Stačí
popsat stroj vlastními slovy, přiložit fotografie a spočítané zuby a jazykový model (AI)
z toho sestaví soubor YAML podle schématu. Člověk pak kontroluje obsah, tedy zda model
odpovídá stroji, a ne čárky a mezery; formální chyby ohlásí kontrola proti schématu.

Model tedy nemusí nikdo psát od nuly. Nástroje, ve kterých se s horonotací pracuje,
a postup, jak si s popisem stroje nechat pomoci od AI, popisují následující dva oddíly.

## Nástroje

S horonotací se dá pracovat v prohlížeči bez instalace i ve vlastním počítači.

**Galerie** (<https://csh-cz.github.io/horonotace/>) ukazuje všechny příklady ve všech
vrstvách, česky i anglicky, a katalog symbolů. U vybraných příkladů jsou i ukázky stylů
pro tisk a prezentaci.

**Živý editor** (<https://csh-cz.github.io/horonotace/editor.html>) běží celý
v prohlížeči. Vlevo se píše model v YAML, vpravo se při psaní překresluje schéma
(elevace, ciferník nebo čelní pohled) a pod ním se ukazuje lineární zápis. Když model
nejde přečíst nebo vykreslit, editor místo obrázku ukáže chybu. Editor
nabízí příklady z galerie jako výchozí bod a přepíná jazyk popisků a styl obrázku
(web, tisk černobílý, tisk barevný, prezentace). Nic se neinstaluje, stačí počkat asi
deset sekund, než se v prohlížeči načte Python.

**Textový editor se schématem.** Model je obyčejný text, takže ho lze psát v jakémkoli
editoru. Pohodlnější je editor, který rozumí schématu JSON Schema, například Visual Studio
Code s rozšířením YAML. Řádek

```yaml
# yaml-language-server: $schema=https://raw.githubusercontent.com/csh-cz/horonotace/main/schema/horonotace.schema.json
```

na začátku souboru zapne kontrolu přímo při psaní: editor podtrhne chybějící povinný
údaj a u polí s pevným výběrem, jako je druh vazby, nabídne povolené hodnoty.

**Programy na příkazové řádce** (Python 3 s knihovnami PyYAML a jsonschema) jsou
v repozitáři ve složce `tools/` a dělají totéž co editor, jen hromadně:

| Program | Co dělá |
|---|---|
| `terse.py` | převod modelu na lineární zápis a zpět, sjednocení ručně psaného zápisu |
| `render_svg.py` | elevace soukolí (vrstva C) |
| `render_dial.py` | ciferník (vrstva D) |
| `render_front.py` | čelní pohled na soukolí (vrstva E) |

Další pomocné programy, například kontrolu příkladů proti schématu nebo katalog symbolů,
popisuje soubor README v repozitáři.

Všechny kreslicí programy berou volbu stylu (`--styl=tisk`) a jazyka (`--lang=en`).
Obrázky vycházejí ve formátu SVG, který se bez ztráty kvality zvětší pro tisk
a vloží do Wordu, sazby i prezentace.

## Popis stroje s pomocí AI

Jazykové modely, jako jsou Claude, ChatGPT nebo Gemini, umějí horonotaci číst i psát.
Pravidla jsou veřejná a krátká, schéma je strojově čitelné a příklady ukazují, jak má
výsledek vypadat. AI tak může z fotografií, výpisu počtů zubů nebo restaurátorské
zprávy připravit první verzi modelu, kterou pak člověk zkontroluje a opraví. S pomocí AI
vznikly i příklady v galerii a programy horonotace.

**Co AI dát.** Odkaz na repozitář nebo přímo specifikaci a schéma, jeden podobný příklad
(u věžního stroje třeba `examples/vezni-jici-bici.yaml`) a všechny podklady ke stroji:
fotografie s popisem, co na které je, spočítané zuby, rozměry, výňatek z literatury.
Čím přesnější podklady, tím méně si model domýšlí.

**Jak zadání napsat.** Osvědčilo se zadání v tomto duchu:

```
Popiš hodinový stroj v horonotaci jako model YAML podle schématu
https://github.com/csh-cz/horonotace (spec/specifikace.md,
schema/horonotace.schema.json, vzor examples/vezni-jici-bici.yaml).
Podklady: fotografie 1–12, výpis zubů v tabulce, restaurátorská zpráva s. 4–9.
1. Používej jen údaje z podkladů. Co v nich není, vynech.
2. Nejistý počet zubů zapiš i s odchylkou (zuby_nejistota).
3. Ke každému počtu zubů napiš do pole pozn, odkud je (foto, strana).
4. Pod model napiš lineární zápis, počet kyvů za hodinu a dobu chodu.
5. Nakonec vypiš otázky k tomu, co v podkladech chybí.
```

**Jak výsledek zkontrolovat.** Model otevřete v textovém editoru se schématem, který
ukáže chyby ve stavbě souboru. Pak ho vložte do živého editoru a vykreslené schéma
porovnejte s fotografií stroje. Lineární zápis
a z něj spočítané převody ověřte ručně, alespoň počet kyvů a dobu chodu. Každý počet zubů
musí mít v poli `pozn` zdroj; údaj bez zdroje buď doplňte, nebo smažte.

**Na co si dát pozor.** Jazykový model rád doplní „typické“ řešení tam, kde podklady
mlčí: běžný počet zubů, obvyklý krok, chybějící kolo. Zásada horonotace, že se zapisuje
jen doložené, platí pro AI dvojnásob. Neveřejné podklady, například nepublikovanou
restaurátorskou zprávu nebo fotografie ze soukromé sbírky, nevkládejte do veřejné služby
bez souhlasu jejich vlastníka.

AI pomůže i opačným směrem. Z hotového modelu napíše slovní popis stroje pro katalog
nebo výstavní popisku, přeloží ho do angličtiny či němčiny a odpoví na otázky typu
„kolikrát za hodinu kmitne kyvadlo“ nebo „čím se liší tento stroj od jiného v galerii“.

## Otázky k diskusi

Horonotace je veřejně na <https://github.com/csh-cz/horonotace>: specifikace, slovník
termínů, schéma pro kontrolu modelu, programy pro kreslení a osm příkladů. Galerie
a živý editor jsou popsané v oddílu Nástroje. Dokumentace i příklady jsou pod licencí
CC BY 4.0, programy pod EUPL 1.2, takže je může kdokoli volně používat a upravovat.

Specifikace je pracovní návrh a čeká na oponenturu. Prosím čtenáře o názor hlavně na
tyto otázky:

1. **Smysl.** Potřebuje horologická praxe jednotný zápis vůbec? Kde by vám pomohl a kde
   by byl spíš na obtíž?
2. **Čitelnost lineárního zápisu.** Je řádek jako `J: Zv>>Bu-96/12-…` srozumitelný,
   nebo je pro praxi příliš šifrovaný? Pomohly by místo dvoupísmenných značek celé české
   názvy?
3. **Terminologie.** Jsou české termíny ve slovníku správné a odpovídají vaší praxi?
   Hlavně u bicího ústrojí a natahování.
4. **Konstrukce.** Vystihuje rozlišení *desky / klecový rám / plochý rám* a *komplikace na
   straně ciferníku mimo rám* skutečnost věžních i interiérových strojů?
5. **Rozsah.** Chybí celá skupina částí, například čtvrťové bití, repetice, hrací stroj,
   pohyblivé figury nebo rovnice času?
6. **Podrobnost.** Stačí dvě úrovně (bloky a kola), nebo potřebujete pro restaurátorskou
   dokumentaci jemnější (čepy, ložiska, materiály)?
7. **Čitelnost schémat.** Je elevace srozumitelná? Co byste kreslili jinak?
8. **Využití.** Použili byste zápis pro evidenci věžních hodin, restaurátorskou zprávu
   nebo srovnávací studii? Co by muselo přibýt?
9. **Identifikace stroje.** Které údaje v hlavičce záznamu (výrobce, datace, inventární
   číslo, sbírka, místo) jsou nezbytné? A které údaje o strojích v soukromých sbírkách
   naopak zveřejňovat nelze?

Každá skupina čtenářů může pomoci něčím jiným. **Muzejníci a správci sbírek** posoudí,
zda se zápis hodí k evidenci a ke srovnání strojů napříč sbírkami. **Restaurátoři
a hodináři** nejlépe ověří terminologii a podrobnost popisu. **Sběratelé** mohou zkusit
v živém editoru popsat vlastní stroj a říct, kde zápis nestačil.

Věžní stroje v galerii jsou zatím ilustrativní, kromě orloje. **Nejvíc by notaci
pomohly zápisy skutečných věžních strojů** s doloženými počty zubů, ať už z restaurátorské
zprávy, z vlastního měření, nebo z literatury. Rád je do galerie zařadím s uvedením
pramene a autora měření.

Připomínky prosím k jednotlivým bodům, nejlépe s příkladem z konkrétního stroje
(pomůže i fotografie nebo náčrt) a u terminologie s uvedením pramene nebo místního úzu.
Poslat je lze autorovi přes Český spolek horologický; kdo pracuje s GitHubem, může je
zapsat i jako *Issue* přímo u projektu.

## Příloha: značky lineárního zápisu

**Oddíly.** Řádek se dělí na oddíly podle ústrojí; oddíly odděluje středník, souvislé
řetězy prvků v oddílu čárka.

| Návěští | Ústrojí |
|---|---|
| `J:` | jicí soukolí (první oddíl smí být bez návěští) |
| `B:` | bicí soukolí |
| `Z:` | zvonicí soukolí |
| `J2:`, `B2:` … | druhé a další soukolí téhož druhu |
| malými písmeny, např. `astrolab:` | komplikace s tímto označením |
| `[flatbed-ram]` na začátku | typ konstrukce (nepovinné) |

**Operátory** stojí mezi dvěma prvky a čtou se zleva doprava.

| Operátor | Význam | Příklad |
|---|---|---|
| `-` | na téže hřídeli | `12-96` pastorek a kolo na jedné hřídeli |
| `/` | záběr, hnací / hnaný | `96/12` |
| `>>` | pohon | `Zv>>Bu` závaží pohání buben |
| `>` | pohání ukazatel | `96>Ru=minuty` |
| `~` | tok mezi ústrojími | `&J~&astrolab` |
| `!` | spouštění | `Vp!Zr` vypouštěcí páka uvolní závěrnou |
| `#` | blokování | `Za:pocitadlo#^3` |
| `+` | spojení bez záběru (rohatka, tření; od verze 0.2) | `Sn+60` šnek unáší kolo 60 |
| `( … )` | odbočka | `24(/365)(/366)/379` |
| `^1`, `^2` … | návěští pro odkaz na vzdálený prvek | `96(!^1)` … `Vp^1` |
| `&J`, `&B` … | odkaz na celé ústrojí | `&J!&B` jicí spouští bicí |

**Upřesnění** se píše hned za značku prvku.

| Zápis | Význam | Příklad |
|---|---|---|
| číslo | počet zubů | `Kk30` |
| `.slovo` | funkční role | `96.minutove` |
| `:slovo` | druh | `Kr:kotvovy` |
| `=slovo` | co ukazatel ukazuje | `Ru=minuty` |
| `{…}` | perioda (u oscilátoru jeho, jinak hřídele) | `Ky{2 s}` |
| `@1` | společná osa soustředných trubek | `365@1` |
| `"…"` | text s mezerami nebo diakritikou | `Ru="italské hodiny"` |

**Značky prvků.** Kolo a pastorek se obvykle píší jen počtem zubů, jak je zvykem
(`96/12`): samotné číslo je pastorek, pokud je v každém svém záběru menším členem,
jinak kolo. Typ, který značku nemá, se píše celým názvem ze slovníku v lomených
závorkách, např. `<hvezdice>12`. Tabulky odpovídají katalogu symbolů v galerii: ke každé
značce lineárního zápisu uvádějí symbol, kterým se prvek kreslí ve schématech, a typ,
pod kterým se zapisuje do modelu. Foliot, počitadlo a zvon sdílejí symbol s lihýřem,
závěrkovým kolem a cimbálem; krok jako celek a soukolí ručiček vlastní symbol nemají.
Tři dvojice značek pojmenovávají tutéž součást dvěma jmény, která se střídají
v literatuře: lihýř a foliot, závěrkové kolo a počitadlo, posůvka a sběrací palec.
Sběrací palec je doslovný překlad z angličtiny a v českých pramenech doložený není,
proto má přednost posůvka.

**Pohon**

| Symbol | Značka | Prvek | Typ v modelu |
|:-:|---|---|---|
| ![](symboly/zavazi.svg) | `Zv` | závaží | `zavazi` |
| ![](symboly/buben.svg) | `Bu` | lanový buben | `buben` |
| ![](symboly/perovnik.svg) | `Pv` | perovník | `perovnik` |
| ![](symboly/pero.svg) | `Pe` | péro tažné | `pero` |
| ![](symboly/snek.svg) | `Sn` | šnek (závitek) | `snek` |
| ![](symboly/retizek-snekovy.svg) | `Rs` | řetízek šnekový | `retizek-snekovy` |
| ![](symboly/rohatka.svg) | `Ro` | rohatka | `rohatka` |
| ![](symboly/zapadka.svg) | `Zp` | západka | `zapadka` |
| ![](symboly/klika.svg) | `Kl` | natahovací klika | `klika` |
| ![](symboly/natahovaci-ctyrhran.svg) | `Ct` | natahovací čtyřhran | `natahovaci-ctyrhran` |
| ![](symboly/klicek.svg) | `Kc` | natahovací klíček | `klicek` |

**Soukolí**

| Symbol | Značka | Prvek | Typ v modelu |
|:-:|---|---|---|
| ![](symboly/kolo.svg) | `K` nebo počet zubů | ozubené kolo | `kolo` |
| ![](symboly/pastorek.svg) | `P` nebo počet zubů | pastorek | `pastorek` |
| ![](symboly/cevkovy-pastorek.svg) | `Cp` | cévkový pastorek | `cevkovy-pastorek` |

**Krok**

| Symbol | Značka | Prvek | Typ v modelu |
|:-:|---|---|---|
| — | `Kr` | krok (celé ústrojí) | `krok` |
| ![](symboly/krokove-kolo.svg) | `Kk` | krokové kolo (pilové) | `krokove-kolo` |
| ![](symboly/korunove-kolo.svg) | `Kn` | korunové kolo | `korunove-kolo` |
| ![](symboly/kolickove-kolo.svg) | `Ki` | kolíčkové krokové kolo | `kolickove-kolo` |
| ![](symboly/cylindrove-kolo.svg) | `Cy` | cylindrové (válcové) kolo | `cylindrove-kolo` |
| ![](symboly/kotva.svg) | `Ko` | kotva vratná | `kotva` |
| ![](symboly/kotva-grahamova.svg) | `Kg` | kotva klidová (Graham) | `kotva-grahamova` |
| ![](symboly/kotva-pakova.svg) | `Kp` | kotva páková (volná) | `kotva-pakova` |
| ![](symboly/vreteno.svg) | `Vr` | vřeteno | `vreteno` |
| ![](symboly/paleta-kolikova.svg) | `Pk` | paleta kolíková (Amant) | `paleta-kolikova` |
| ![](symboly/cylindr.svg) | `Cl` | cylindr (válec) | `cylindr` |
| ![](symboly/detent.svg) | `De` | zarážka chronometru | `detent` |
| ![](symboly/paleta.svg) | `Pa` | paleta | `paleta` |

**Oscilátor**

| Symbol | Značka | Prvek | Typ v modelu |
|:-:|---|---|---|
| ![](symboly/kyvadlo.svg) | `Ky` | kyvadlo | `kyvadlo` |
| ![](symboly/lihyr.svg) | `Li` | lihýř | `lihyr` |
| ![](symboly/lihyr.svg) | `Fo` | foliot | `foliot` |
| ![](symboly/setrvacka.svg) | `Se` | setrvačka | `setrvacka` |
| ![](symboly/vlasek.svg) | `Vl` | vlásek | `vlasek` |

**Bicí ústrojí**

| Symbol | Značka | Prvek | Typ v modelu |
|:-:|---|---|---|
| ![](symboly/zaverka.svg) | `Za` | závěrkové kolo | `zaverka` |
| ![](symboly/zaverka.svg) | `Po` | počitadlo | `pocitadlo` |
| ![](symboly/pocetnik.svg) | `Pc` | početník | `pocetnik` |
| ![](symboly/stupnice.svg) | `St` | stupnice (stupňovitý kotouč bití) | `stupnice` |
| ![](symboly/srdcovka.svg) | `Sd` | srdcovka | `srdcovka` |
| ![](symboly/posuvka.svg) | `Ps` | posůvka | `posuvka` |
| ![](symboly/vypousteci-kolo.svg) | `Vk` | vypouštěcí kolo | `vypousteci-kolo` |
| ![](symboly/vypousteci-paka.svg) | `Vp` | vypouštěcí páka | `vypousteci-paka` |
| ![](symboly/zaverna-paka.svg) | `Zr` | závěrná páka | `zaverna-paka` |
| ![](symboly/zapadka-pocetniku.svg) | `Zc` | západka početníku | `zapadka-pocetniku` |
| ![](symboly/sberaci-palec.svg) | `Sb` | sběrací palec | `sberaci-palec` |
| ![](symboly/vetrnik.svg) | `Ve` | větrník | `vetrnik` |
| ![](symboly/kladivko.svg) | `Kd` | kladivo | `kladivko` |
| ![](symboly/cimbal.svg) | `Ci` | cimbál | `cimbal` |
| ![](symboly/cimbal.svg) | `Zn` | zvon | `zvon` |

**Ukazovací ústrojí**

| Symbol | Značka | Prvek | Typ v modelu |
|:-:|---|---|---|
| ![](symboly/cifernik.svg) | `Cf` | ciferník | `cifernik` |
| ![](symboly/rucka.svg) | `Ru` | ručka | `rucka` |
| — | `Sr` | soukolí ručiček | `soukoli-rucek` |
| ![](symboly/indikace.svg) | `In` | indikace | `indikace` |

**Zvláštní ústrojí**

| Symbol | Značka | Prvek | Typ v modelu |
|:-:|---|---|---|
| ![](symboly/remontoir.svg) | `<remontoir>` | remontoár | `remontoir` |
| ![](symboly/udrzbovy-pohon.svg) | `<udrzbovy-pohon>` | údržbový pohon | `udrzbovy-pohon` |

## Příloha: Babbageova notace strojů z roku 1826

Charles Babbage předložil Královské společnosti v Londýně článek *On a Method of
Expressing by Signs the Action of Machinery* 17. ledna 1826 a přednesl ho 16. března
téhož roku. Vyšel v 116. ročníku *Philosophical Transactions* na stranách 250–265
s tabulemi [16]. Přílohu jsem sestavil podle skenu originálu.

**Proč notace vznikla.** Babbage v té době stavěl diferenční stroj, který měl počítat
tabulky a rovnou je rytím přenášet na měděné desky. Z výkresů nedokázal rychle zjistit,
zda se určitá část v daném okamžiku hýbe, nebo stojí, a ještě hůř zjišťoval stav
několika částí najednou. Výkres zachytí stroj jen v jedné poloze a řada výkresů pro
každý stav je drahá. Běžný jazyk mu připadal příliš rozvláčný, a tak sáhl po „jazyce
znaků“ po vzoru matematické analýzy. Chtěl, aby šlo jedním pohledem vybrat kteroukoli
část, zjistit její stav v libovolném okamžiku, její vztah k ostatním částem a zpětně
dohledat cestu pohybu až k hnací síle. Hlavním příkladem jsou obyčejné osmidenní hodiny
s bitím (obr. 7), protože jejich stavbu každý zná. Babbage ale notaci zamýšlel pro stroje
a zařízení všeho druhu: v témž článku ji ukázal i na jednom vodním zařízení a později ji
používal hlavně pro své počítací stroje.

![Obr. 7. Babbage [16], tabule VII: osmidenní hodiny s bitím. Dole dva perovníky
s vykreslenými pery, nad nimi šneky a kola. Písmena u součástí se opakují v notaci
(obr. 9).](../img/babbage-1826/tab07-hodiny.jpg)

**Stavba zápisu.** Notace je velká tabulka. Každá pohyblivá část stroje má vlastní
svislou *indikační čáru*. Části se vyjmenují jednotlivě, protože strojních součástí je
příliš mnoho druhů, než aby pro ně šlo zavést znaky. Řadí se tak, aby části spolupracující
na jednom úkonu stály vedle sebe: u hodin jicí část, ručky, bicí část a vedle ní oddělená
opakovací (repetiční) část. Pod názvem následují v řádcích:

1. písmeno, kterým je část označena na výkresech (pro různé průměty a, a′, a″);
2. počet zubů kola, pastorku nebo sektoru, případně počet kolíků na otáčivém válci;
3. lineární rychlost částí, které se posouvají;
4. úhlová rychlost otáčivých částí; jednotkou je jedna otáčka zvolené části;
5. *srovnávací* úhlová rychlost, tedy kolik otáček udělá část za jednu otáčku jiné části,
   včetně doby, kdy stojí; dvě kola se stejnou rychlostí mají srovnávací rychlost 1 : 2,
   když jedno z nich polovinu času stojí;
6. původ pohybu: šipka od části, z níž pohyb přichází;
7. seřízení a jejich pořadí;
8. průběh pracovního cyklu, který Babbage považuje za nejpodstatnější údaj.

**Pět druhů šipek.** Šipku zvolil proto, že se ve strojních výkresech běžně kreslí pro
směr pohybu. Druh spojení rozlišil drobnou úpravou šipky (obr. 8). V horonotaci má každý
druh svůj protějšek:

| Spojení podle Babbage | Šipka | Horonotace |
|---|---|---|
| pevně, např. kolo a pastorek na téže hřídeli | s příčnou čárkou | prvky na téže hřídeli (pomlčka), `spojka` pevná |
| hnaná část se pohne vždy s hnací, např. kolo a pastorek | prostá | záběr `zaber` (lomítko) |
| třením, jako minutová trubka na minutovém kole | z čárek a teček | `spojka` třecí, kolo uložené třením |
| hnaná část se nepohne pokaždé, např. čep jednou za otáčku zvedne páku | z poloviny plná, z poloviny tečkovaná | spouštění `spousteni` (`!`) |
| rohatkou, jako hlavní kolo se šnekem | tečkovaná se zubem rohatky | `spojka` rohatková |

![Obr. 8. Babbage [16, s. 254]: pět způsobů přenosu pohybu a jejich
šipky.](../img/babbage-1826/s254-sipky.png)

**Značky pro průběh cyklu.** Čas běží v tabulce shora dolů a v levém okraji je časová
stupnice. Vedle indikační čáry každé části se kreslí doprovodné čáry: plná čára znamená
pohyb, tečkovaná (nebo žádná) klid. Strana, na které čára leží, udává směr pohybu.
Rovnoběžné rovné čáry znamenají rovnoměrný pohyb, křivka proměnnou rychlost a její
vzdálenost od indikační čáry má být úměrná rychlosti. Pohyb s neurčitým začátkem nebo
koncem se kreslí přes celé možné rozmezí a krátká příčná čárka označí pevný konec.
U západek a závor ukazuje strana tečkované čáry, zda jsou v činnosti, nebo mimo ni. Pro případy, které pravidla nepokrývají, Babbage výslovně počítá s tím, že si
uživatel značky doplní.

**Seřízení.** Babbage rozlišuje seřízení trvalá (nastaví je výrobce jednou provždy),
obvyklá (podle práce, kterou stroj právě dělá) a periodická (natahování; značí je
písmenem P). U hodin jsou to například nastavení délky kyvadla, nastavení ručiček
a natažení pera. Čísla na indikačních čarách dávají pořadí; co se seřizuje současně, má
stejné číslo. Pro vzdálenost dvou míst a pro úhel dvou prvků na téže ose zavádí zvláštní
značky.

**Osmidenní hodiny.** Notace hodin zabírá tabuli IX (obr. 9). Jicí část začíná sloupci
tíže, kyvadlo, vidlice a dvě palety, pokračuje soukolím a končí šnekem a perovníkem.
Počty zubů a úhlové rychlosti jicí části jsou tyto (jednotkou je otáčka kola, které
Babbage nazývá „escapement or 3rd wheel“, tedy jedna minuta):

| Část | Zuby | Úhlová rychlost |
|---|---|---|
| kolo „escapement or 3rd wheel“ s pastorkem | 60 / 8 | 1 |
| druhé kolo s pastorkem | 60 / 8 | 2/15 |
| minutové kolo („centre or hour wheel“) s pastorkem | 64 / 8 | 1/60 |
| hlavní kolo | 96 | 1/720 |
| soukolí ručiček | 40 / 40, 6 / 72 | 1/60, 1/720 |

Rychlosti do sebe zapadají: minutové kolo se otočí jednou za hodinu, hlavní kolo a hodinová
ručka jednou za dvanáct hodin. Srovnávací rychlost Babbage vysvětluje na bití. Hodiny
odbijí za dvanáct hodin 78 úderů, kolíčkové kolo tím projde 78 kolíčků a jeho srovnávací
rychlost vůči hodinové ručce je 9¾; z toho plyne, že má 8 kolíčků. Seřízení hodin jsou
očíslována od 1 do 6: uvést hodiny do taktu, nastavit délku kyvadla na vteřinový kyv,
současně nastavit ručky a stupnici bití (stupňovitý kotouč, který určuje počet úderů),
nastavit vteřinovou ručku, nastavit ručky podle
kapesních hodinek a nakonec pustit kyvadlo z krajní výchylky v okamžiku, kdy hodinky
dojdou k nastavenému času.

Jedna věc v tabulce nesedí. Kotva propustí zub krokového kola za dva kyvy, takže 60 zubů
při jedné otáčce za minutu dává 120 kyvů za minutu, tedy půlvteřinové kyvadlo. Babbage
přitom žádá kyvadlo s vteřinovým kyvem a to by potřebovalo krokové kolo s 30 zuby. Buď
počet zubů zaokrouhlil na počet vteřin za otáčku, nebo jde o ideální příklad, ne
o změřené hodiny. V modelu horonotace stojí počet zubů a perioda kyvadla vedle sebe,
takže takový rozpor odhalí jednoduchý výpočet.

![Obr. 9. Babbage [16], tabule IX, levá horní čtvrtina: notace osmidenních hodin. Shora
názvy částí, písmena z výkresů, počty zubů, rychlosti, původ pohybu (šipky), seřízení
(čísla v kroužcích) a cyklus od 3 h 59 min 48 s přes čtvrtou hodinu. Vlnovky vlevo jsou
kyvadlo a vidlice.](../img/babbage-1826/tab09-notace-a.png)

Celý dvanáctihodinový cyklus by zabral příliš místa, a tak tabulka ukazuje jen úsek
kolem čtvrté hodiny. Babbage na něm předvádí čtení. V sedmé vteřině po čtvrté se kyvadlo
s vidlicí pohybuje zprava doleva, nejdřív zrychluje a pak zpomaluje. Jicí soukolí
většinu té vteřiny stojí a těsně před jejím koncem se pohne celé najednou. Bicí soukolí
se z větší části otáčí rovnoměrně, ale dvě jeho části na okamžik obrátí směr: to je
úder. Ve stejném okamžiku působí západka početníku a posůvka. Historii jedné části
přečteme podél její svislé čáry, vše, co se děje současně, podél vodorovné čáry daného
času. Zpětně lze dohledat i pohon: minutová ručka je pevně na minutové trubce, ta je
třením spojena s minutovým kolem, to je pevně na pastorku, do kterého zabírá hlavní
kolo, hlavní kolo je rohatkou spojeno se šnekem a šnekem otáčí perovník, „počátek všech pohybů“.

**Co z toho plyne pro horonotaci.** Horonotace od Babbage přebírá hlavní myšlenku, že
spojení mezi částmi se dělí podle toho, zda a kdy se poháněná část pohne. Pojmenování
částí, počty zubů a seskupení podle ústrojí mají obě notace společné; Babbageovým úhlovým
rychlostem odpovídají v horonotaci periody hřídelí. Dál jde horonotace v tom, že model je
strojově čitelný, dá se zkontrolovat schématem a z jednoho zdroje se kreslí několik
pohledů. Babbage má naopak dvě věci, které horonotace zatím nezná: časový průběh cyklu
a seřízení. Obojí je kandidát na rozšíření, hlavně u bicího soukolí, kde o správné
funkci rozhoduje pořadí úkonů: vypuštění, varování, úder a posůvka.

Babbage se k notaci vracel celý život. Roku 1851 rozdával na světové výstavě v Londýně
čtyřstránkový tisk *Laws of Mechanical Notation (for consideration)*. Tisk obsahuje jen
první kapitolu, dvacet pravidel pro značení výkresů písmeny, a na konci žádá o připomínky
[17, 18]. V pamětech pak Babbage navrhoval, aby se zásadami a zákony notace obecně, nejen
té mechanické, zabývaly vědecké akademie a mezinárodní kongres [26]. Notace jeho počítacích strojů se dochovaly
v Babbageově pozůstalosti ve Science Museum v Londýně, mezi nimi 39 pracovních listů
notace diferenčního stroje č. 2, většinou z let 1848–1849 [27].

## Literatura

\[1\] MARTÍNEK, Zdeněk a ŘEHOŘ, Jaroslav. *Základy hodinářství.* Praha: SNTL, 1964.

\[2\] OECHSLIN, Ludwig. *Astronomische Uhren und Welt-Modelle der Priestermechaniker
im 18. Jahrhundert.* Neuchâtel: Antoine Simonin, 1996.

\[3\] WEININGER, David. SMILES, a Chemical Language and Information System. 1. Introduction
to Methodology and Encoding Rules. *Journal of Chemical Information and Computer
Sciences*, roč. 28 (1988), č. 1, s. 31–36. Dostupné také z:
<https://doi.org/10.1021/ci00057a005>.

\[4\] HAJN, Miroslav. *Základy jemné mechaniky a hodinářství.* Praha: Práce, 1953.

\[5\] ŠPATNÝ, František. *Německo-český slovník pro hodináře a pouzdráře hodinářské.* Praha:
Společenstvo hodinářské, 1882.

\[6\] HORSKÝ, Zdeněk a PROCHÁZKA, Emanuel. Pražský orloj. *Sborník pro dějiny přírodních
věd a techniky*, roč. 9 (1964), s. 83–146.

\[7\] TÁBORSKÝ Z KLOKOTSKÉ HORY, Jan. 1570. *Zpráva o orloji pražském.* Rukopis, opis
z roku 1628. In: Sbírka rukopisů, inv. č. 7916 (Orlojní kniha), fol. 10–19. Místo: Archiv
hlavního města Prahy. Tiskem vydal J. Teige, Praha 1901.

\[8\] SMYTH, W. H. Description of an Astrological Clock, belonging to the Society of
Antiquaries of London. *Archaeologia*, roč. 33 (1849), s. 8–35. Se zprávou
B. L. Vulliamyho na s. 32–35.

\[9\] OTTO, H. The Famous Fusee Clock of Jacob Zech. *The Horological Journal*, roč. 73
(1930–1931), s. 44–46, 62–64, 80–82, 117–120, 138–139, 158–160, 176–178, 220–223.

\[10\] ISO 3952-1:1981, ISO 3952-2:1981, ISO 3952-3:1979, ISO 3952-4:1984. *Kinematic
diagrams – Graphical symbols.* Potvrzeny 2024; změna ISO 3952-1:1981/Amd 1:2002. Česky
ČSN EN ISO 3952-1 až 3 (1997) a ČSN EN ISO 3952-4 (1999), třídicí znak 01 3226.

\[11\] ČSN 01 3226:1982. *Výkresy ve strojírenství. Značky pro kinematická schémata.*
Převzetí ST SEV 2519-80; zrušena 1999.

\[12\] GOST 2.770-68. *JESKD. Oboznačenija uslovnyje grafičeskije v schemach. Elementy
kinematiki.* Odpovídá ST SEV 2519-80.

\[13\] ČSN 01 3225:1981. \[Výkresy ve strojírenství. Kinematická schémata. Požadavky na
kreslení.\] Název přeložen ze slovenského registru norem (STN 01 3225: *Výkresy
v strojárstve. Kinematické schémy. Požiadavky na kreslenie*), český název neověřen.
Převzetí ST SEV 1187-78; zrušena 2002 bez náhrady.

\[14\] GOST 2.703-68. *JESKD. Pravila vypolnenija kinematičeskich schem.*

\[15\] TARASOV, S. V. *Pribory vremeni.* Moskva: Mašinostrojenije, 1976.

\[16\] BABBAGE, Charles. On a Method of Expressing by Signs the Action of Machinery.
*Philosophical Transactions of the Royal Society of London*, roč. 116 (1826), s. 250–265,
tab. VII–X. Dostupné také z: <https://doi.org/10.1098/rstl.1826.0022>. Sken dostupný z:
<https://archive.org/details/philtrans09445034>. \[citováno 2026-12-12\].

\[17\] BABBAGE, Charles. *Laws of Mechanical Notation (for consideration).* \[London\], 1851.
Sken dostupný z: <https://archive.org/details/TO01157442_TO0324_62167_000000>.
\[citováno 2026-12-12\]. Přetisk in: BABBAGE, Henry P. (ed.). *Babbage's Calculating Engines:
Being a Collection of Papers Relating to Them; Their History, and Construction.* London:
E. & F. N. Spon, 1889, s. 242–245.

\[18\] DUTZ, Jonah a SCHLIMM, Dirk. Babbage's Guidelines for the Design of Mathematical
Notations. *Studies in History and Philosophy of Science*, roč. 88 (2021), s. 92–101.
Dostupné také z: <https://doi.org/10.1016/j.shpsa.2021.03.001>.

\[19\] CECCARELLI, Marco a KRYLOV, Eduard. Early Symbolic Notations for Mechanism Design in
the 19th Century. *Advances in Historical Studies*, roč. 15 (2026), č. 4, s. 286–304.
Dostupné také z: <https://doi.org/10.4236/ahs.2026.154011>.

\[20\] REULEAUX, Franz. *Theoretische Kinematik: Grundzüge einer Theorie des
Maschinenwesens.* Braunschweig: Friedrich Vieweg und Sohn, 1875.

\[21\] ROEGEL, Denis. *Astronomical Clocks 1735–1796: A Companion to Ludwig Oechslin's
Astronomische Uhren und Welt-Modelle der Priestermechaniker im 18. Jahrhundert.* Online.
Rozpracováno, verze 0.18. 2025. Dostupné z: <https://roegeld.github.io/oechslin/>.
\[citováno 2026-12-12\].

\[22\] FREETH, T.; BITSAKIS, Y.; MOUSSAS, X.; SEIRADAKIS, J. H.; TSELIKAS, A. et al. Decoding
the Ancient Greek Astronomical Calculator Known as the Antikythera Mechanism. *Nature*,
roč. 444 (2006), č. 7119, s. 587–591. Dostupné také z:
<https://doi.org/10.1038/nature05357>.

\[23\] FORBUS, Kenneth D.; NIELSEN, Paul a FALTINGS, Boi. Qualitative Spatial Reasoning: The
CLOCK Project. *Artificial Intelligence*, roč. 51 (1991), č. 1–3, s. 417–471. Dostupné
také z: <https://doi.org/10.1016/0004-3702(91)90116-2>.

\[24\] HWANG, Zeng-Hui; LIN, Tsung-Yi a YAN, Hong-Sen. Reconstruction Designs of an Early
Chinese Astronomical Clock with a Waterwheel Steelyard Clepsydra. *Mechanical Sciences*,
roč. 12 (2021), č. 2, s. 891–911. Dostupné také z:
<https://doi.org/10.5194/ms-12-891-2021>.

\[25\] ANTIQUARIAN HOROLOGICAL SOCIETY. Turret Clock Group. *Turret Clock Database Recording
form.* Online. 2025. Dostupné z: <https://tcg.ahsoc.org/>. \[citováno 2026-12-12\].

\[26\] BABBAGE, Charles. *Passages from the Life of a Philosopher.* London: Longman, Green,
Longman, Roberts & Green, 1864.

\[27\] SCIENCE MUSEUM GROUP. *The Babbage Papers.* Online. Archivní fond, mj. *Draft Notation
of the Difference Engine No. 2* (BAB/J). London: Science Museum. Dostupné z:
<https://collection.sciencemuseumgroup.org.uk/documents/aa110000018>. \[citováno 2026-12-12\].
