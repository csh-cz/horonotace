# Horonotace: návrh jednotného zápisu hodinových strojů

*David Knespl, Český spolek horologický*

**Hodinový stroj umíme popsat textem, nakreslit nebo vyfotografovat. Chybí ale stručný
a jednotný zápis, ze kterého by se dal stroj spočítat, nakreslit i citovat. Horonotace je
návrh takového zápisu. Článek ukazuje, jak je uspořádaná, jak se čte, a zkouší ji na
stolních hodinách Jakuba Čecha z roku 1525. Na konci prosí čtenáře o připomínky.**

## Proč nový zápis

Kdo dnes popisuje hodinový stroj, má tři prostředky. **Volný text** zachytí cokoli, ale
každý autor píše jinak a z textu nic nespočítáme. **Technický výkres** je přesný, jenže
pracný a pro srovnání desítek strojů těžkopádný. **Fotografie** ukáže stav stroje, ne jeho
funkci. Pro evidenci sbírek, restaurátorské zprávy a srovnávací studium chybí střední
vrstva: krátký formální popis toho, co pohání co, kolik má které kolo zubů, jak stroj bije
a co ukazuje.

Hodináři si částečně pomáhají už dlouho. Zápis převodů typu `96/12 – 96/12 – 90/12 – 30`
je přesný a dá se z něj počítat, ale končí u jicího soukolí: krok, bití a indikace
nepopíše a každý autor ho píše trochu jinak. Martínek a Řehoř (1964) kreslí stroj jako
blokové schéma: pohon, soukolí, krok, oscilátor a ukazovací větev. Norma ISO 3952 dává
značky pro kinematická schémata mechanismů, ovšem bez hodinářských částí. Ludwig Oechslin
kreslí ve svých knihách soukolí důsledně jako „elevaci mezi deskami“: vodorovné čáry jsou
desky, svislé hřídele a vodorovné úsečky s čísly kola. Rešerše v knihovně ČSH
i v zahraniční literatuře nenašla nic, co by tyto dílčí konvence spojovalo. Formální a
strojově čitelný zápis celého hodinového stroje podle všeho neexistuje.

Jiné obory takový zápis mají. Chemik zapíše molekulu na jeden řádek (SMILES), šachista
partii (PGN), hudebník skladbu (ABC, MEI). Ve všech případech se odděluje *podstata* od
*vykreslení*: z jednoho zápisu se kreslí obrázek, počítá a vyhledává. Horonotace zkouší
totéž pro hodinové stroje.

## Jeden model, několik pohledů

Základem horonotace je **model stroje** (vrstva A). Je to textový soubor ve formátu YAML,
který se kontroluje proti pevnému schématu. Z modelu se pak vytvářejí ostatní vrstvy:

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
  závaží, kladivo, zvon, ručky. Každý prvek má typ z řízeného slovníku (s českým,
  anglickým a německým termínem) a podle typu další údaje, například počet zubů;
- **hřídele** spojují prvky, které se otáčejí spolu (kolo a pastorek na téže ose). Sem
  patří i soustředné trubky, například ručky Slunce a Měsíce nad sebou;
- **vazby** říkají, jak prvky na sebe působí: záběr ozubení, pohon, spouštění bití,
  blokování, pohon ručky;
- **ústrojí** jsou funkční celky: pohon, jicí soukolí, krok, oscilátor, bicí soukolí,
  ukazovací ústrojí;
- **konstrukce** říká, zda stroj stojí mezi deskami, v klecovém rámu, nebo v plochém
  (flatbed) rámu. Na výpočet převodů to vliv nemá, jen na kreslení.

Model je síť, ne strom: jicí a bicí soukolí se navzájem spouštějí a blokují, takže vazby
tvoří smyčky. Popis nemusí být úplný. Stroj lze zapsat na úrovni bloků („má jicí a bicí
soukolí, jicí spouští bicí“), když počty zubů neznáme, nebo kolo po kole. Zásada zní:
**zapisuje se jen to, co je doloženo; nedoložené se nedomýšlí.** Nejistý údaj se označí,
například počet zubů s tolerancí.

## Stroj na jednom řádku

Pro text článku je model příliš dlouhý. Proto vznikl lineární zápis (vrstva B), který
navazuje na tradiční zápis převodů. Jednoduchý nástěnný stroj se závažím a kotvovým krokem
se zapíše takto:

```
J: Zv>>Bu-96/12-90(>Ru=minuty)/12-Kk30-Ko, Kr:kotvovy, Ky{2 s}, Sr>Ru=hodiny
```

Čte se: *jicí soukolí (J): závaží (Zv) pohání buben (Bu); na téže hřídeli je kolo
s 96 zuby, které zabírá do pastorku s 12 listy; s pastorkem je na hřídeli kolo
s 90 zuby, které nese minutovou ručku a zabírá do pastorku s 12 listy; s ním je na hřídeli
krokové kolo s 30 zuby (Kk30) a kotva (Ko). Krok je kotvový, kyvadlo má periodu 2 s,
hodinovou ručku pohání soukolí ručiček.*

Pravidel je málo. Prvky mají dvoupísmenné značky jako chemické prvky (Zv závaží,
Pe pero, Sn šnek, Kn korunové kolo, Li lihýř, Kd kladivo, Zn zvon…). Pomlčka znamená „na
téže hřídeli“, lomítko záběr. Zápis `96/12` je zároveň zlomek převodu, takže celkový
převod je součin zlomků po cestě. Odbočky se píší do závorek a vzdálené prvky se propojují
návěštím, stejně jako v chemickém zápisu SMILES. Bicí soukolí má vlastní oddíl (B:),
astronomická indikace také.

Stejný stroj se dá zapsat mnoha způsoby. Program, který lineární zápis vytváří z modelu,
proto vybírá vždy jeden **kanonický tvar**, který nezávisí na pořadí údajů v modelu.
Dva shodné modely tak dají do písmene stejný řádek a shodu dvou strojů lze poznat na
první pohled.

## Schémata

**Elevace soukolí (vrstva C)** kreslí stroj z boku v duchu Oechslinových elevací.
Svislá čára je hřídel, vodorovná úsečka kolo nebo pastorek, délka úsečky odpovídá počtu
zubů a číslo u ní tento počet uvádí. Dvě úsečky na sousedních hřídelích, které se
dotýkají, znamenají záběr. Krokové kolo má pilové konce, nad ním je kotva nebo vřeteno.
Páky bicího ústrojí se kreslí u svých kol, čárkovaná šipka znamená spouštění, tečkovaná
čára blokování. Dole visí závaží na laně z bubnu nebo je naznačen perovník.

**Ciferník (vrstva D)** kreslí čelní pohled na indikace: soustředné stupnice hodin,
minut a kalendáře, u astronomických hodin geometricky správný astroláb ve stereografické
projekci. Od verze 0.2 lze ciferník popsat i seznamem prstenců od okraje ke středu
a kreslit ho v měřítku.

**Čelní pohled na soukolí (vrstva E)** kreslí kola jako roztečné kružnice. Odpovídá
plánu, který si kreslí restaurátor při kontrole záběrů (anglicky *depthing*): ukazuje, kde hřídele leží a jak se kola
překrývají. Dotyk dvou kružnic znamená záběr. Když model zná skutečné polohy hřídelí
v milimetrech, kreslí se stroj věrně v měřítku a program ohlásí, jak přesně kružnice na
sebe navazují. Bez poloh se rozmístění dopočte z počtu zubů.

Schémata se kreslí v několika stylech: pro web, pro černobílý tisk (tenké písmo, ústrojí
rozlišená typem čáry), pro barevný tisk a pro projekci. Obrázky v tomto článku jsou ve
stylu pro tisk.

![Obr. 1. Elevace soukolí ukázkového nástěnného stroje (vrstva C), zapsaného výše na
jednom řádku. Kolo 96 na hřídeli bubnu zabírá do pastorku 12, kolo 90 s minutovou ručkou
do pastorku 12 krokového kola s 30 zuby; pod deskou visí závaží a kyvadlo.](../../render/styly/tisk/ukazka-jednoduchy.svg)

## Zkouška na skutečném stroji: hodiny Jakuba Čecha z roku 1525

Zápis vymyšlený na ukázkových strojích snadno projde. Proto jsem horonotaci vyzkoušel na
stroji, který ukázkový není: na stolních astronomických hodinách Jakuba Čecha z roku 1525,
které patří Society of Antiquaries of London. Počty zubů jsou doložené dvěma nezávislými
rozbory stroje: Vulliamyho zprávou (Smyth 1849) a Ottovými články v Horological Journal
(1930–1931); obě se v počtech zubů shodují. Rozměry a polohy hřídelí jsem odměřil
z výkresů a fotografií a mají přesnost odhadu.

Hodiny pohání pero v perovníku přes střívko a šnek, který vyrovnává klesající tah pera.
Hlavní kolo na hřídeli šneku má 60 zubů a otočí se jednou za 6 hodin. Jicí soukolí končí
příčným kolem a korunovým kolem s 21 zuby vřetenového kroku s lihýřem. Jedna ručka ukazuje
24 hodin. Pod ciferníkem je kalendářní soukolí, které nese ukazatele Slunce a Měsíce ve
zvěrokruhu, stáří Měsíce a obrazec aspektů. Kolo s jedním kolíkem jednou za hodinu zvedne
kladívko, které udeří na zvonek.

V lineárním zápisu vypadá celý stroj takto (zkrácený tvar):

```
J: Kc!Ct@1-Ro18^1-Sn^2+60@1(-15/60@2^3>Ru="hodiny (24 h)")/10^4-56/8-48/6-Kn21,
   Zp#Ro25-Pe->>Pv>>^2, Zp#^1, Kr:vretenovy, Vr-Li, <struna-snekova>,
   <zarazka-natahu>#^2, Cf, In:staroceske-hodiny="staročeské (italské) hodiny",
   &J~&B, &J.ukazovaci~&astro;
B: 36(-^4)/36-33-+<koliky>1!Kd!Zn;
astro: <koliky>6(-^3)/<hvezdice>12-6/82@2(>Ru="Měsíc ve zvěrokruhu")-36/36
   -6/81@2>Ru="Slunce ve zvěrokruhu", In:aspekty=aspekty,
   In:lunace="stáří Měsíce", In:zverokruh
```

Na prvním řádku je celé jicí soukolí: šnek (Sn) unáší hlavní kolo 60 přes rohatku
(operátor `+`), dále záběry `60/10`, `56/8`, `48/6` a korunové kolo s 21 zuby (Kn21).
Řádek `B:` popisuje hodinový signál: na hřídeli pastorku 10, která se otočí jednou za
hodinu, je kolo 36 v záběru s dalším kolem 36, s ním na hřídeli kolo 33 a na něm jeden
kolík, který spouští kladívko, a kladívko zvonek (`!Kd!Zn`). Řádek `astro:` je kalendářní
soukolí: šest kolíků posouvá hvězdici s 12 paprsky a odtud vedou převody ke kolům Měsíce
(82 zubů) a Slunce (81 zubů).

Z modelu program spočítá, co se dá z počtu zubů spočítat. Korunové kolo se otočí za
64,3 s; lihýř tedy vykoná 2 352 kyvů za hodinu a jeden kyv trvá 1,53 s. Při osmi závitech
šneku jdou hodiny 48 hodin. Ukazatel Slunce oběhne zvěrokruh za 369 dní místo 365,24 a Měsíc za
27,33 dne místo 27,32. Stáří Měsíce, které je rozdílem obou pohybů, vychází přesněji:
lunace trvá 29,52 dne, o čtvrt hodiny méně než skutečná.

![Obr. 2. Hodiny Jakuba Čecha, 1525: elevace soukolí (vrstva C). Mezi deskami vlevo
perovník a šnek se střívkem, nad nimi jicí soukolí s hodinovým signálem a vřetenovým
krokem, pod deskou lihýř; vpravo za čárkovanou čarou ukazovací a kalendářní soukolí na
straně ciferníku.](../../render/styly/tisk/cech-1525.svg)

![Obr. 3. Hodiny Jakuba Čecha, 1525: čelní pohled na soukolí (vrstva E) v měřítku podle
odměřených poloh hřídelí. Levý panel ukazuje patro mezi deskami, pravý patro pod
ciferníkem.](../../render/styly/tisk/cech-1525-front.svg)

![Obr. 4. Hodiny Jakuba Čecha, 1525: ciferník (vrstva D) jako soustava prstenců od
okraje ke středu: dvakrát I–XII, otočný prstenec 1–24, zvěrokruh, nápisy BONUM, MEDIUM
a MALUM, stupnice stáří Měsíce a obrazec aspektů.](../../render/styly/tisk/cech-1525-cifernik.svg)

### Co zkouška ukázala

Verze 0.1 Čechovy hodiny zapsat neuměla, aspoň ne bez improvizací. Zápis jsem proto prošel
místo po místu a sepsal, co chybí. Z toho vzniklo rozšíření **0.2** (zatím návrh), které
jen přidává a nic z verze 0.1 nemění. Přibyly například:

- druhy ozubení (korunové, rohatkové, kolíky, hvězdice) a způsob, jak kolo drží na hřídeli
  (pevně, třením);
- spojení bez záběru: rohatka se západkou, třecí spojka;
- krokový převod, kdy kolík posune hvězdici o jeden paprsek;
- hřídel rovnoběžná s deskami, na které sedí příčné kolo;
- skutečné rozměry a polohy hřídelí pro věrné kreslení v měřítku;
- ciferník popsaný prstenci a indikace, která „čte“ stupnici na jednom nosiči ukazatelem
  na druhém (stáří Měsíce, aspekty);
- nejistota počtu zubů.

Stejně cenné je, co zapsat nejde a co v modelu zůstává jen jako poznámka: ruční
seřizování okamžiku úderu pootočením kola s 33 zuby, dorazy a posuvná závažíčka lihýře,
pořadí souosých kol podél hřídele, historie oprav (střívko nahrazené řetízkem) nebo
písmena na ciferníku. To vysvětlí text, výkres a fotografie, ne schéma. Horonotace nemá
nahradit popis stroje, ale dát mu společnou kostru.

## Kde notaci najít a jak se zapojit

Horonotace je veřejně na <https://github.com/csh-cz/horonotace>: specifikace, slovník
termínů, schéma pro kontrolu modelu, programy pro kreslení a osm příkladů, od ukázkového
nástěnného stroje přes věžní stroje až po soukolí Staroměstského orloje podle Horského
a Procházky (1964) a podle Táborského *Zprávy o orloji pražském* (1570). Galerie schémat je na
<https://csh-cz.github.io/horonotace/>. V živém editoru
(<https://csh-cz.github.io/horonotace/editor.html>) lze psát model a hned vidět schémata
i lineární zápis. Dokumentace i příklady jsou pod licencí CC BY 4.0, programy pod EUPL 1.2.

Specifikace je pracovní návrh a čeká na oponenturu. Prosím restaurátory, muzejníky,
hodináře a badatele hlavně o názor na tyto otázky:

1. **Terminologie.** Jsou české termíny ve slovníku správné a odpovídají vaší praxi?
   Hlavně u bicího ústrojí a natahování.
2. **Konstrukce.** Vystihuje rozlišení *desky / klecový rám / plochý rám* a *komplikace na
   straně ciferníku mimo rám* skutečnost věžních i interiérových strojů?
3. **Rozsah.** Chybí celá skupina částí, například repetice, hrací stroj, pohyblivé figury
   nebo rovnice času?
4. **Podrobnost.** Stačí dvě úrovně (bloky a kola), nebo potřebujete pro restaurátorskou
   dokumentaci jemnější (čepy, ložiska, materiály)?
5. **Čitelnost schémat.** Je elevace srozumitelná? Co byste kreslili jinak?
6. **Využití.** Použili byste zápis pro evidenci sbírky, restaurátorskou zprávu nebo
   srovnávací studii? Co by muselo přibýt?
7. **Identifikace stroje.** Které údaje v hlavičce záznamu (výrobce, datace, inventární
   číslo, sbírka, místo) jsou nezbytné?

Připomínky prosím k jednotlivým bodům, nejlépe s příkladem z konkrétního stroje
(pomůže i fotografie nebo náčrt) a u terminologie s uvedením pramene nebo místního úzu.
Lze je zapsat jako *Issue* na GitHubu, nebo poslat autorovi přes Český spolek horologický.

## Literatura

- Hajn, M.: *Základy jemné mechaniky a hodinářství.* 1953.
- Horský, Z. – Procházka, E.: *Pražský orloj.* 1964.
- ISO 3952-1 až 4: *Kinematic diagrams – Graphical symbols.* 1981.
- Martínek, Z. – Řehoř, J.: *Základy hodinářství.* 1964.
- Oechslin, L.: *Astronomische Uhren und Welt-Modelle der Priestermechaniker
  im 18. Jahrhundert.* 1996.
- Otto, H.: The Famous Fusee Clock of Jacob Zech. *The Horological Journal*, 1930–1931,
  s. 44–46, 62–64, 80–82, 117–120, 138–139, 158–160, 176–178, 220–223.
- Smyth, W. H.: Description of an Astrological Clock, belonging to the Society of
  Antiquaries of London. *Archaeologia* 33, 1849, s. 8–35 (se zprávou B. L. Vulliamyho,
  s. 32–35).
- Špatný, F.: *Německo-český slovník pro hodináře a pouzdráře hodinářské.* 1882.
- Táborský z Klokotské Hory, J.: *Zpráva o orloji pražském.* 1570.
- Weininger, D.: SMILES, a Chemical Language and Information System. *Journal of Chemical
  Information and Computer Sciences* 28 (1), 1988, s. 31–36.
