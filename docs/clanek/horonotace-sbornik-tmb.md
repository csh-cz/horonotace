# Horonotace: připravovaný jednotný zápis hodinových strojů

*David Knespl, Český spolek horologický*

**Český spolek horologický připravuje horonotaci, návrh jednotného zápisu hodinových
strojů. Z jednoho zápisu se dá stroj spočítat, nakreslit i citovat a přečte ho člověk
i počítač. Článek horonotaci stručně představuje na příkladech věžních strojů. Úplná
specifikace, příklady a nástroje jsou volně na webu projektu [1]. Návrh je otevřený
připomínkám.**

## Proč jednotný zápis

Hodinový stroj dnes popisujeme volným textem, výkresem nebo fotografií. Text zachytí
cokoli, ale každý autor píše jinak a z textu nic nespočítáme. Výkres je přesný, ale pracný.
Fotografie ukáže stav stroje, ne jeho funkci. U věžních hodin je to znát nejvíc: stroje
jsou rozeseté po věžích a půdách, dokumentuje je každý jinak a srovnat dva stroje z různých
kostelů znamená číst dvě zprávy psané různým jazykem. Pro evidenci, restaurátorské zprávy
a srovnávací studium chybí krátký formální popis toho, co pohání co, kolik má které kolo
zubů, jak stroj bije a co ukazuje.

Hodinářský zápis převodů typu `96/12 – 96/12 – 90/12 – 30` je přesný, ale končí u jicího
soukolí: krok, bití ani indikace nepopíše. Jiné obory formální zápis mají. Chemik zapíše
molekulu na jeden řádek (SMILES [2]) a z téhož zápisu se kreslí obrázek, počítá
i vyhledává. Horonotace zkouší totéž pro hodinové stroje.

## Jeden model, několik pohledů

Základem je **model stroje**, uspořádaný popis, který umí číst člověk i počítač. Tvoří ho
**prvky** (kola, pastorky, krokové kolo, kotva, kyvadlo, buben, závaží, kladivo, cimbál,
ručky, páky bicího ústrojí), **hřídele**, které nesou prvky otáčející se spolu, **vazby**
(záběr, pohon, spouštění, blokování), **ústrojí** (pohon, jicí soukolí, krok, oscilátor,
bicí soukolí, ukazovací ústrojí) a **konstrukce**, tedy desky, klecový rám, nebo plochý
(flatbed) rám. Každý prvek má typ z řízeného slovníku s českým, anglickým a německým
termínem. Model je síť, ne strom: jicí soukolí spouští bicí a bicí soukolí se přes
počitadlo a závěrnou páku blokuje samo.

Popis nemusí být úplný. Stroj lze zapsat po blocích, když počty zubů neznáme, nebo kolo
po kole. Platí zásada: **zapisuje se jen to, co je doloženo; nedoložené se nedomýšlí.**
Nejistý údaj se označí, například počet zubů s tolerancí.

Z modelu se odvozují další pohledy (vrstvy):

| Vrstva | Co to je | K čemu slouží |
|-----------------|-------------------------|-------------------------------------|
| A – model | strukturovaný popis stroje | zdroj, ze kterého se počítá i kreslí |
| B – lineární zápis | jeden řádek textu | citace v článku, rychlé psaní rukou |
| C – elevace soukolí | schéma stroje z boku | jak je stroj poskládaný podél hřídelí |
| D – ciferník | schéma ciferníku zepředu | co a jak stroj ukazuje |
| E – čelní pohled | kola jako roztečné kružnice | kde hřídele leží a co spolu zabírá |

Obrázky se nekreslí ručně, generují je programy z modelu. Schéma tak vždy odpovídá
zápisu.

## Věžní stroj na jednom řádku

Typický věžní stroj 19. století s jicím a bicím soukolím, kotvovým krokem, vteřinovým
kyvadlem a počitadlovým bitím vypadá v lineárním zápisu takto:

```
J: Zv>>Bu-Ct-Kl-96/12-96(!^1)(>Ru=minuty)/12-90/12-Kk30, Ko,
   Kr:kotvovy, Ky{2 s}, Cf, Sr>Ru=hodiny;
B: Zv>>Bu-Ct-Kl-96^2/12-84/12-48(!Kd!Ci)/8-Ve, Vp^1!Zr^3#^2, Za:pocitadlo#^3
```

Prvky mají dvoupísmenné značky jako chemické prvky (Zv závaží, Bu buben, Kk krokové kolo,
Ko kotva, Kd kladivo, Ci cimbál, Ve větrník, Za závěrkové kolo neboli počitadlo). Pomlčka
znamená „na téže hřídeli“, lomítko záběr, `>>` pohon, `!` spouštění a `#` blokování.
Řádek `J:` se čte: *závaží pohání buben, na jehož hřídeli je hlavní kolo 96 v záběru
s pastorkem 12; minutové kolo 96 spouští bití a nese minutovou ručku; po kole 90 následuje
krokové kolo 30 a kotva.* Řádek `B:` popisuje bicí soukolí od hlavního kola po větrník
a regulaci bití počitadlem. Zápis `96/12` je zároveň zlomek, takže převod je součin zlomků
po cestě: krokové kolo se otočí 96/12 × 90/12 = 60krát za hodinu a při 30 zubech dává
3 600 kyvů, kyvadlo je tedy vteřinové. Počty zubů v příkladu jsou ilustrativní. Stroj,
který nelze rozebrat, se zapíše jen tím, co je vidět: `J: 96/12-90/12-Kk30, &J!&B; B:`
říká, že jicí soukolí spouští bicí a o bicím víc nevíme.

![Obr. 1. Typický věžní stroj v plochém (flatbed) rámu, elevace soukolí (vrstva C).
Vlevo jicí soukolí s kotvovým krokem a vteřinovým kyvadlem, vpravo bicí soukolí
s kolíčkovým kolem, kladivem, cimbálem, větrníkem a počitadlem. Čárkovaná šipka vede od
vypouštěcí páky u minutového kola k závěrné páce. Počty zubů jsou ilustrativní.](../../render/styly/clanek/vezni-jici-bici.svg)

**Elevace soukolí** (obr. 1) kreslí stroj z boku v duchu výkresů Ludwiga Oechslina [3]:
svislá čára je hřídel, vodorovná úsečka kolo s počtem zubů, dotyk úseček na sousedních
hřídelích znamená záběr. **Čelní pohled** (obr. 2) kreslí kola jako roztečné kružnice,
podobně jako plán, který si kreslí restaurátor při kontrole záběrů; když model zná
skutečné polohy hřídelí, kreslí stroj v měřítku. **Ciferník** kreslí stupnice hodin, minut a kalendáře,
u astronomických hodin i astroláb.

![Obr. 2. Týž stroj v čelním pohledu (vrstva E). Vlevo jicí, vpravo bicí soukolí.](../../render/styly/clanek/vezni-jici-bici-front.svg)

## Co zápis unese

**Staroměstský orloj** je zapsaný podle Horského a Procházky [4]. Astroláb je doložený do
posledního zubu: pastorek 24 pohání kola 365, 366 a 379 na soustředných trubkách (obr. 3),
z čehož se spočítá hvězdný den zvěrokruhu i střední pohyb Měsíce. Počty zubů jicího
soukolí literatura neuvádí, a tak v zápisu zůstává jen `Zv>>K`: *závaží pohání kolo,
jehož počet zubů neznáme.* Nic se nedopočítává. Druhý zápis orloje, podle Zprávy Jana
Táborského z roku 1570, nemá počty zubů vůbec, a přesto zachytí, co pohání co.

![Obr. 3. Staroměstský orloj, elevace soukolí astrolábu. Pastorek 24 pohání kola 365, 366
a 379 na soustředných trubkách; vpravo na straně ciferníku fáze Měsíce a kalendárium.
Jicí soukolí je jen naznačené, jeho počty zubů nejsou doložené.](../../render/styly/clanek/praga-orloj.svg){width=75%}

Zkouškou na podrobně doloženém stroji byly stolní astronomické hodiny Jakuba Čecha
z roku 1525. Co se v nich zapsat nedalo, doplnil návrh rozšíření 0.2: například korunové
a rohatkové ozubení, rohatku se západkou, skutečné polohy hřídelí a nejistotu počtu
zubů. Ruční seřizování nebo historii oprav ale schéma nezachytí, ty zůstávají
v poznámce. Horonotace nemá nahradit popis stroje, ale dát mu společnou kostru.

## Proč nestačí kinematické schéma

Jiné mechanismy se kreslí kinematickým schématem podle ISO 3952 [5]. Soukolí věžního
stroje jím zakreslíme bez potíží, pro krok, kyvadlo, buben se závažím, větrník
a počitadlo ale norma značku nemá; krok lze nakreslit jen jako páku u kola. Hlavně však
kinematika zná spojitý převod, kdežto hodiny pracují po krocích a rozhodující vazby jsou
řídicí: jicí soukolí bicí **spouští**, závěrná páka ho **blokuje** a počitadlo
**odpočítá** údery. Schéma navíc nezná periodu hřídele, neřekne, co ručka ukazuje,
a neumí vyjádřit neznámý údaj. Horonotace z něj přebírá hřídel a záběr a doplňuje, co
hodinám chybí. Podrobněji se normou zabývá rešerše na webu projektu.

## Na co navazuje

Zapsat hodinový stroj znaky chtěl už Charles Babbage, který roku 1826 jako hlavní příklad
své mechanické notace zvolil osmidenní hodiny s bitím [6]. Jeho rozlišení spojení na
pevné, záběrem, třením, občasným zdvihem a rohatkou horonotace přebírá téměř beze změny.
Pravidla své notace rozdával roku 1851 s poznámkou *for consideration*, tedy k posouzení
[7]. Stejně je míněn i tento návrh. Z novější doby jsou nejblíž Oechslinovy rozbory
astronomických hodin 18. století [3] a průvodce, kterým je zpřístupňuje Denis Roegel [8];
oba se ale věnují převodům indikací, ne kroku a bití. Databáze Turret Clock Group při
britské Antiquarian Horological Society eviduje přes 7 500 věžních strojů [9], počty zubů
ale nezapisuje. Rešerše nenašla zápis, který by celý hodinový stroj popsal formálně
a strojově čitelně.

## Nástroje a umělá inteligence

Model je textový soubor ve formátu YAML, který přečte člověk i program, a schéma ve
formátu JSON Schema v něm ohlásí chybějící či neplatné údaje. Modely lze porovnávat napříč
sbírkami, například vyhledat všechny stroje s vřetenovým krokem. Bez instalace se dá
pracovat v **galerii**, která ukazuje všechny příklady ve všech vrstvách, a v **živém
editoru**, který překresluje schéma už při psaní. Kdo nechce psát YAML ručně, může dát
jazykovému modelu (AI) specifikaci, podobný příklad a podklady ke stroji, tedy fotografie,
spočítané zuby a výňatek z literatury, a nechat si sestavit první verzi. Zásada
doloženosti přitom platí dvojnásob: jazykový model rád doplní „typický“ počet zubů tam, kde
podklady mlčí, proto má každý údaj nést odkaz na svůj zdroj.

## Stav a výzva ke spolupráci

Horonotace je ve verzi 0.1 s návrhem rozšíření 0.2. Specifikace, slovník termínů, schéma,
programy a příklady jsou na webu projektu [1], galerie a editor na
<https://csh-cz.github.io/horonotace/>, specifikace v repozitáři
<https://github.com/csh-cz/horonotace>. Dokumentace je pod licencí CC BY 4.0, programy
pod EUPL 1.2.

Návrh čeká na oponenturu muzejníků, restaurátorů, hodinářů i sběratelů. Věžní stroje
v galerii jsou zatím, kromě orloje, ilustrativní. **Nejvíc by notaci pomohly zápisy
skutečných věžních strojů** s doloženými počty zubů, ať z restaurátorské zprávy,
vlastního měření, nebo literatury. Rád je do galerie zařadím s uvedením pramene a autora
měření. Připomínky lze poslat přes Český spolek horologický nebo zapsat přímo u projektu
na GitHubu.

## Literatura

\[1\] ČESKÝ SPOLEK HOROLOGICKÝ. *Horonotace: notace pro schématický popis hodinových
strojů.* Online. Verze 0.1. 2026. Dostupné z: <https://github.com/csh-cz/horonotace>.
\[citováno 2026-12-15\].

\[2\] WEININGER, David. SMILES, a Chemical Language and Information System. 1. Introduction
to Methodology and Encoding Rules. *Journal of Chemical Information and Computer
Sciences*, roč. 28 (1988), č. 1, s. 31–36. Dostupné také z:
<https://doi.org/10.1021/ci00057a005>.

\[3\] OECHSLIN, Ludwig. *Astronomische Uhren und Welt-Modelle der Priestermechaniker
im 18. Jahrhundert.* Neuchâtel: Antoine Simonin, 1996.

\[4\] HORSKÝ, Zdeněk a PROCHÁZKA, Emanuel. Pražský orloj. *Sborník pro dějiny přírodních
věd a techniky*, roč. 9 (1964), s. 83–146.

\[5\] ISO 3952-1 až 4:1979–1984. *Kinematic diagrams – Graphical symbols.* Česky
ČSN EN ISO 3952-1 až 4 (1997, 1999).

\[6\] BABBAGE, Charles. On a Method of Expressing by Signs the Action of Machinery.
*Philosophical Transactions of the Royal Society of London*, roč. 116 (1826), s. 250–265.
Dostupné také z: <https://doi.org/10.1098/rstl.1826.0022>.

\[7\] BABBAGE, Charles. *Laws of Mechanical Notation (for consideration).* \[London\], 1851.

\[8\] ROEGEL, Denis. *Astronomical Clocks 1735–1796: A Companion to Ludwig Oechslin's
Astronomische Uhren und Welt-Modelle der Priestermechaniker im 18. Jahrhundert.* Online.
Rozpracováno, verze 0.18. 2025. Dostupné z: <https://roegeld.github.io/oechslin/>.
\[citováno 2026-12-12\].

\[9\] ANTIQUARIAN HOROLOGICAL SOCIETY. Turret Clock Group. *Turret Clock Database Recording
form.* Online. 2025. Dostupné z: <https://tcg.ahsoc.org/>. \[citováno 2026-12-12\].
