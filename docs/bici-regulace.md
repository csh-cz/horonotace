# Regulace bití — početník, závěrkové kolo, páky

Bicí soukolí (`soukoli-bici`) jen pohání kladivo přes kolíčkové kolo a větrník;
**kolik úhozů** zazní a **kdy se zastaví** řídí samostatná sestava — *regulace bití*.
Notace rozlišuje dva systémy (terminologie dle glosáře `horologicka-terminologie`,
Sladkovský 1947).

Symboly všech členů: [render/symboly.svg](../render/symboly.svg) (kategorie Bicí).

## A — Počitadlové (závěrkové) bití · Schloßscheibe

Členy:

| prvek | `typ` | role |
|---|---|---|
| závěrkové kolo | `zaverka` | disk s nestejnými výřezy (1+2+…+12 = 78) |
| závěrná páka | `zaverna-paka` | nos jede po obvodu; padne do **hlubokého** výřezu → zámek |
| vypouštěcí páka | `vypousteci-paka` | zvedaná kolíkem jicího soukolí → uvolní závěrnou páku |
| kolíčkové kolo | `kolo` (`role: kolickove`) | kolíčky zdvižné zvedají kladivo |
| větrník, kladivo, cimbál | `vetrnik`, `kladivko`, `cimbal` | |

```yaml
prvky:
  - { id: zaverka, typ: zaverka, druh: pocitadlo, ustroji: bici, pozn: "výřezy 1+2+…+12 = 78" }
  - { id: zaverna, typ: zaverna-paka, ustroji: bici }
  - { id: vypousteci, typ: vypousteci-paka, ustroji: bici }
vazby:
  - { typ: spousteni, z: jdouci, do: vypousteci, pozn: "kolík v celou hodinu zvedne páku" }
  - { typ: spousteni, z: vypousteci, do: zaverna, pozn: "uvolní závěrnou páku → bije" }
  - { typ: blokuje, z: zaverka, do: zaverna, pozn: "výřezy řídí, kdy nos padne = počet úhozů" }
  - { typ: blokuje, z: zaverna, do: bici, pozn: "nos v hlubokém výřezu = zámek" }
```

Vlastnost: závěrkové kolo **nemá zpětnou vazbu na ručky** — když se přeskočí úhoz, rozejde
se s časem (nutná ruční korekce).

## B — Rack-and-snail · Rechenschlagwerk

Členy:

| prvek | `typ` | role |
|---|---|---|
| stupnice (snail) | `stupnice` | 12 schůdků na hodinové ose; výška schůdku = počet úhozů |
| početník (rack) | `pocetnik` | ozubené rameno, padne na schůdek stupnice |
| západka početníku | `zapadka-pocetniku` | drží početník proti zpětnému pohybu |
| posůvka | `posuvka` | sbírá početník po jednom zubu / úhozu (`sberaci-palec` = synonymum) |
| vypouštěcí páka | `vypousteci-paka` | uvolní v celou hodinu |

```yaml
prvky:
  - { id: stupnice, typ: stupnice, ustroji: bici, pozn: "12 schůdků na hodinové ose" }
  - { id: pocetnik, typ: pocetnik, ustroji: bici }
  - { id: zapadka, typ: zapadka-pocetniku, ustroji: bici }
  - { id: palec, typ: posuvka, ustroji: bici }
  - { id: vypousteci, typ: vypousteci-paka, ustroji: bici }
vazby:
  - { typ: spousteni, z: jdouci, do: vypousteci }
  - { typ: spousteni, z: vypousteci, do: pocetnik, pozn: "početník padne na schůdek" }
  - { typ: blokuje, z: stupnice, do: pocetnik, pozn: "výška schůdku = počet zubů = úhozů" }
  - { typ: spousteni, z: palec, do: pocetnik, pozn: "sbírá po jednom zubu / úhozu" }
  - { typ: blokuje, z: pocetnik, do: bici, pozn: "po vyčerpání zubů → zámek" }
```

Vlastnost: rack je **samočinně korekční** — počet úhozů vždy odpovídá poloze stupnice
(tj. hodinové ručky).

## Vazby regulace

- **`spousteni`** — aktuace / uvolnění (kolík → vypouštěcí páka → závěrná páka /
  početník; posůvka → početník). V elevaci čárkovaně (akcentně).
- **`blokuje`** — zámek (závěrná páka / početník / závěrkové kolo blokuje bicí soukolí).
  Nová hrana ve schématu ([schema](../schema/horonotace.schema.json)).

## Jak se to kreslí v elevaci (implementováno — layout „in-situ")

Klíčové: regulace bití jde do **jednoho** kinematického schématu s jicím
i ukazovacím soukolím, ne zvlášť. Zvolený layout = **in-situ** (každá páka přímo
u svého kola, bez samostatného panelu — mechanicky nejvěrnější):

- Bicí **soukolí** je v elevaci jako schodovité kolo→pastorek (jako jicí).
- **Páky a vačky** (vypouštěcí / závěrná páka, početník, posůvka, kladivo,
  cimbál) jsou **volné prvky** — nejsou v žádné `nese`. Renderer každou umístí
  **k jejímu kolu**: kotvu odvodí ze sousedství přes hrany `spousteni`/`blokuje`
  (přednost má soused **na hřídeli** před volným), umístí glyf mírně nad kolo
  a kolize řeší svislým posunem.
- **Hrany** `spousteni` (čárkovaně) a `blokuje` (tečkovaně + značka zámku) se kreslí
  **sjednoceně** přes funkci `pos2()` (poloha prvku = hřídel / volný in-situ / blok →
  první kolo bloku). Tím se propojí jicí soukolí (kolík minutového kola) → vypouštěcí
  páka → závěrná páka → zámek hnacího kola bicího v jednom obrázku.

Ukázka: [examples/vezni-jici-bici.yaml](../examples/vezni-jici-bici.yaml) →
[render/vezni-jici-bici.svg](../render/vezni-jici-bici.svg). Vypouštěcí páka sedí
u minutového kola, závěrná u hnacího kola bicího (dlouhá spojka = reálná táhlová
vazba), kladivo + cimbál u kolíčkového kola.

Layout byl vybrán ze čtyř variant (A boční panel s diagonálami, B spodní pás,
C in-situ, D boční panel s ortogonální sběrnicí); zvolena **C**.

Známá omezení: u kolíčkového kola se členy (kladivo, cimbál, větrník) shlukují
(daň za in-situ hustotu); volný prvek na hřídeli bez záběru (počitadlo) nedostane
sloupec → jeho hrana `blokuje` se zatím nevykreslí.

## Údržba

Termíny ověřeny v glosáři (Sladkovský 1947: srdcovka, posůvka, stupnice, početník,
západka, základka; Šumavský 1851: zdvihací kolo / Heberad). „Sběrací palec"
je doslovný překlad anglického *gathering pallet* a jde o tutéž součást jako posůvka
(Sladkovský: „posunuje jedním otočením početník vždy o jeden zub"; Encyclopaedia
Britannica 1911: „the gathering pallet gathers up the rack, a tooth for each blow");
de *Schöpfer* dle německých patentů na Rechenschlagwerk. Závěrná páka odpovídá
Sladkovského „raménku zapadacímu“: en *locking-plate detent* (Spon, *Workshop
Receipts* IV: „falls into one of the notches of the locking plate“), de *Einfallhebel*
(patent DE19165C: „In einem dieser Ausschnitte der Scheibe liegt … der Einfallhebel“).
Vypouštěcí kolo: de *Auslösescheibe* (patent AT17552B); en ustálený název nenalezen,
používá se popisné *let-off wheel*. Vypouštěcí páka (Sladkovského „raménko výpustné“): en *lifting piece* (Encyclopaedia
Britannica 1815 a 1911), de *Auslösehebel* (patent DE75344C).
Západka početníku: en *rack hook* (Benson, *Time and Time-Tellers*, 1875), de *Sperrklinke*
(patent DE92235C, v ozubení Stundenrechen).
Stupnice: en *snail* (Encyclopaedia Britannica 1911: „the snail Y, which belongs to the
striking work exclusively“), de *Staffel* (patent DE13237C: „die Staffel r … bildet eine
schneckenförmige Platte, die mit zwölf … Stufen … versehen ist“; DE109730C „Schlagwerk mit
Rechen und Staffel“), řidčeji *Staffelscheibe* (DE92235C).
Početník: en *rack* (Encyclopaedia Britannica 1911: „the rack always drops just as many
teeth as the number of the hour to be struck“), de *Rechen* (Špatný 1882: „Rechen m. početník;
der Rechen fällt aus početník vypadá“; patenty DE92235C, DE548796C). Počitadlo
(`pocitadlo`) je jiná součást: závěrkové kolo, ne početník.
Závěrkové kolo / počitadlo: Sladkovský 1947 „kolo závěrkové“, Procházka 1958 a Horský –
Procházka 1964 „počítadlo“ (orloj), Špatný 1882 „Schlagscheibe f. početnice“. En *count wheel*
(Encyclopaedia Britannica 1815: „the count-wheel commonly goes round once in 12 or 24 hours“)
a *locking plate* (Encyclopaedia Britannica 1911: „the locking-plate system“), de *Schloßscheibe*
(Bassermann-Jordan 1914: „Schlagwerke mit Schloßscheibe“ proti „Schlagwerke mit Rechen und
Staffel“). Německé *Zählrad* se v pramenech pro bicí stroj nenašlo.
Český název součásti je *závěrkové kolo* (Sladkovský 1947, Michal 1987, Skála 2013:
„velké závěrkové kolo, které určuje počet právě odbíjených úderů“). Samotné „závěrka“
se v pramenech pro tuto součást nenašlo; Sušický 1900 tak nazývá vzpěradlo.
Větrník: en *fly* (Encyclopaedia Britannica 1911: „a common striking fly“; Britannica 1815
ještě „a fly or fan“), de *Windfang* (Špatný 1882: „Windfang m. větrník, větrober“; patenty
DE19165C, DE109730C, DE548796C).
Kladivo: en *hammer* (Encyclopaedia Britannica 1911: „before a pin begins to lift the
hammer“), de *Hammer* (Špatný 1882: „Hammer m. kladivo; kleiner H. kladívko“). Česky u věžních
hodin „kladivo“ (Táborský 1570, Procházka 1958), u domácích hodin „kladívko“ (Sladkovský 1947,
Michal 1987).
Cimbál / zvon: en *bell*, de *Glocke* (Špatný 1882: „der Hammer schlägt an die Glocke
kladívko bije na cimbál, na zvonec“; Encyclopaedia Britannica 1911: „strikes the hours on a
bell or gong (… Ger. *Glocke*, a bell)“). *Gong* není překlad cimbálu, ale jiné znějící
těleso (de *Tonfeder*, patent DE92235C).
Kolíčkové kolo bicího soukolí (`role: kolickove`): Špatný 1882 „Hebnägelrad n. kolo kolíčkové“,
Sladkovský 1947 „kolíčky zdvižné“ na „kole zdvižném“. En *pin wheel* (Encyclopaedia Britannica
1815: „the pin-wheel, or striking wheel“), de *Hebnägelrad* (patenty DE13237C, DE48801C,
AT17552B). *Stiftenrad* je u Špatného obecné kolíčkové kolo, v horonotaci krokové
`kolickove-kolo`.
