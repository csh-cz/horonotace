# Staroměstský orloj ve 3D

[Otevřít v galerii](../../gallery.html?example=praga-orloj&layer=3D&lang=cs) ·
[English](../../gallery.html?example=praga-orloj&layer=3D&lang=en) ·
[Animovaný model GLB](praga-orloj.glb)

![Astronomický číselník a stroj](nahledy/celek.jpg)

## Co zkusit

- Klepněte na ozubené kolo nebo zvolte **Vybrat z 8 záběrů**. Uvidíte pouze
  vybranou dvojici. Zlaté kolo pohání tyrkysové. Čísla udávají počet zubů
  nebo cev. Tlačítka **Celá dvojice** a **Detail zubů** mění přiblížení
  bez přerušení pohybu. **Všechny** vrátí celý stroj.
- Zkuste [první stupeň opravy](../../gallery.html?example=praga-orloj&layer=3D&lang=cs&pair=correction-1)
  a pak zvolte **28 → 169** a **Měsíc**. Stejně můžete projít pohon Slunce,
  zvěrokruhu i tři záběry jicího soukolí. Vybraný záběr najdete také
  v odkazu na model, v čelním pohledu a po přechodu do editoru.
- V detailu se za 48 sekund přehraje pět minut chodu u astronomických kol
  a opravy Měsíce, jedna minuta u jicího soukolí. Posuvníkem můžete
  sledovat průchod jednotlivých zubů. V pohledu **Tři souosá kola**
  vyberte tlačítkem celou větev pohonu.
- **Oprava Měsíce** ukazuje dva stupně převodu z roku 1866. Měděná barva
  označuje záběr 157 → 26, tyrkysová 28 → 169. Spodní dvojice se otáčí společně.
- V pohledu **Jicí soukolí** předvede interval 1 min jednu otáčku větrníku.
  Volba 5 min ukáže pět samostatných spuštění s názorně prodlouženým rozběhem.
- Na **číselníku** zvolte 30 dní pro fáze Měsíce nebo 365 dní pro pohyb Slunce
  ve zvěrokruhu. V obou případech se odečítá denní otáčení, takže porovnáváte
  polohy ve stejnou sluneční hodinu. Návrat k soukolí zaokrouhlí uplynulý
  interval na celé dny. Kratší intervaly ukazují plynulý chod.

Každý interval trvá 48 sekund. Tažením scénu otočíte, kolečkem nebo dvěma
prsty přiblížíte. Posuvník pohyb zastaví. Tlačítkem ↺ obnovíte výchozí čas.
Při nastaveném omezení pohybu se přehrávání spouští ručně.

| [Číselník](nahledy/cifernik.jpg) | [Soukolí](nahledy/soukoli.jpg) | [Oprava Měsíce](nahledy/oprava.jpg) |
| --- | --- | --- |
| ![Číselník](nahledy/cifernik.jpg) | ![Kola](nahledy/soukoli.jpg) | ![Převod](nahledy/oprava.jpg) |

## Podklady a výpočet

Příprava 3D modelu čte z [českého zápisu YAML](../../examples/praga-orloj.yaml)
počty zubů, záběry, uložení kol na hřídelích a počet chodů šroubu v kouli.
[Anglická verze](../../examples/en/praga-orloj.yaml) popisuje stejný stroj.
Zapojení po opravě z let 1864–1866 vychází ze zprávy
[K. J. Erbena, Zpráva o starobylém orloji na radnici Starého města Pražského,
rukopis 3412 z roku 1867, část III](https://orloj.eu/download/rkp.3412_Erben.pdf#page=29).
Čísla ve sloupci převodu jsou počty zubů nebo cev. Směry platí při pohledu z náměstí.

| Část | Převod | Výsledek |
| --- | --- | --- |
| Závažní hřídel | 366 / 24 | 15,25 otáčky za den proti směru hodinových ruček |
| Zvěrokruh | 24 → 365 | 366/365 otáčky za den po směru ruček |
| Slunce | 24 → 366 | jedna otáčka za 24 hodin po směru ruček |
| Měsíc | 157 → 26, 28 → 169, 24 → 379 | jedna otáčka za 1,035048 dne po směru ruček |
| Větrník | 112 → 7, 72 → 12, 60 → 61 | 1 440 otáček za den |

[Fotografie a popis hlavního stroje](https://www.orloj.eu/cs/orloj_jici.htm)
dokládají stejný průměr 116 cm, trojúhelníkové pilované zuby a protizávaží
zvěrokruhu. [Detail soustředných hřídelí](https://www.orloj.eu/img/stroje/jici/f/09_osa.jpg)
ukazuje pořadí od středu ven. Zvěrokruh je na plné hřídeli, Slunce na první
trubce a Měsíc na druhé. Jde o tři nezávislé pohyby.

[Opravný převod](https://www.orloj.eu/img/stroje/jici/f/08_oprav_mes.jpg)
navrhl Čeněk Daněk a spočítal Gustav Schmidt. Na závažní hřídeli je pevné
kolo se 157 zuby. Přes dvě spojené kladnice na spodním čepu pohání kolo
se 169 zuby na volné trubce s měsíčním pastorkem. Pastorek tak získá oproti
přímému pohonu poměr 4396/4394. Z rozdílu rychlostí Měsíce a zvěrokruhu
vychází oběh za 27,321685 dne, shodně s [Erbenovým výpočtem](https://orloj.eu/download/rkp.3412_Erben.pdf#page=32).
U větrníku se Erbenův slovní popis rozchází s jeho rovnicí. Používáme
60 zubů v posledním hnacím kole podle rovnice, která dává jednu otáčku za minutu.

[Polostříbřená koule](https://www.orloj.eu/cs/orloj_mesic.htm) o průměru 13 cm
se otočí kolem vlastní osy o 2/57 otáčky na oběh měsíční ručky. To dává
29,498868 dne na celý cyklus. Model počítá výsledný pohyb, vnitřní gravitační
strojek koule není rozkreslený.

## Meze rekonstrukce

Model se soustředí na astronomický a jicí stroj. Klec, ložiska, šířky kol,
rozteče os, profily zubů a umístění regulační větve jsou schematické.
Barvy rozlišují převody. Číselník je vlastní kresba se stereografickou projekcí
pro Prahu. Na pevné desce za ručkami je namalovaná Země se
[sítí poledníků a rovnoběžek](https://www.orloj.eu/cs/povetron.htm) po 18°.
Značky Slunce a Měsíce jsou pro čitelnost posunuté od průsečíku
s ekliptikou o 86 mm ke středu. Počáteční polohy jsou ilustrativní.
Pohyb samostatného čtyřiadvacetníku přibližuje výpočet západu Slunce.
Model nezahrnuje jeho vačku, vlastní Božkův chronometr, bicí stroj, apoštoly
ani kalendárium. Rozměry nejsou určeny k výrobě.

## Sestavení a kontrola

V této složce spusťte následující příkazy. Příprava textur vyžaduje PyYAML,
Pillow a písma uvedená v [textures.py](../textures.py). Export byl ověřen
v Blenderu 5.2.2. Pro test prohlížeče je potřeba Pillow a Playwright s Chromium.

```sh
python prepare.py
blender -b --factory-startup --python-exit-code 1 --python build_blender.py
blender -b --factory-startup --python-exit-code 1 --python check_meshes.py
python check_viewer.py
```

GLB obsahuje hodinu chodu za 48 sekund. Webový prohlížeč používá rychlosti
uložené na hřídelích v GLB a přepočítává pohyb pro vybraný interval.
Kontrola v Blenderu načte vyexportovaný soubor a zkouší každou dvojici
ve 24 polohách během jedné rozteče. Kontrola v Chromium spustí obě jazykové
verze v galerii přes místní server. U každého z osmi záběrů sleduje
pohyb obou barevně odlišených kol a ověří přepnutí na celou dvojici
i návrat do čelního pohledu. Web načítá Three.js z jsDelivr.

Samostatnou verzi pro použití bez sítě vytvoříte do `build/prague.html`.

```sh
npm install --ignore-scripts --prefix ./build/player --no-save three@0.180.0 esbuild@0.28.2
node viewer.mjs
```
