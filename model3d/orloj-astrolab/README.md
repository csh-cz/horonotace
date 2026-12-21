# Astroláb se třemi pastorky

[3D model v galerii](../../gallery.html?example=orloj-astrolab&layer=3D&lang=cs) ·
[Samostatný prohlížeč](viewer.html) · [Animované GLB](orloj-astrolab.glb) ·
[Zdrojový zápis](../../examples/orloj-astrolab.yaml)

Jediná hnací hřídel nese tři pastorky po 24 zubech. Každý zabírá do jednoho
z velkých kol. Kola se otáčejí kolem společné osy na třech samostatných trubkách.
Každá trubka nese vlastní ručku. Jde o výukový příklad. Skutečné soukolí
pražského orloje popisuje [jiný zápis](../../examples/praga-orloj.yaml).

[![Tři barevně odlišená kola](nahledy/soukoli.jpg)](nahledy/soukoli.jpg)

## Jak sledovat pohyb

1. V pohledu **Tři pastorky** najděte společnou hnací hřídel.
   Vyberte tlačítkem, případně klepnutím na kolo nebo pastorek, jednu dvojici.
   Ostatní převody se skryjí a dál se otáčejí stejným tempem.
2. V pohledu **Detail záběru** se za 48 sekund přehraje pět minut chodu.
   Značka na pastorku pomáhá sledovat otáčení. Posuvníkem můžete procházet
   zvolený interval oběma směry. Při opuštění detailu se vrátí původní rychlost.
3. Volbou **Všechny** zobrazíte celý mechanismus. V čelním pohledu nastavte
   **1 den**, vraťte čas na začátek a posuňte jezdec až na konec.
   Ručka Slunce se vrátí do původní polohy, zvěrokruh získá přibližně 1°
   a Měsíc se opozdí zhruba o 12,35°. Dlouhé intervaly jsou určeny ke srovnání
   poloh ruček. Při rychlém přehrávání mohou zuby zdánlivě couvat.

Tažením se mění úhel pohledu, kolečkem nebo dvěma prsty přiblížení.
Při zapnutém omezení pohybu je model zpočátku zastavený.
Výběr dvojice se přenáší mezi galerií, samostatným prohlížečem a čelním
pohledem v editoru. Model vychází z publikovaného příkladu a při úpravě YAML
v editoru se nepřestavuje.

[Společná hřídel se třemi pastorky](nahledy/pastorky.jpg) ·
[Detail záběru](nahledy/zaber.jpg)

## Co určuje zápis

| Dvojice v elevaci | Počty zubů | Modul (mm) | Otáčky kola za den |
|---|---:|---:|---:|
| Slunce, horní pastorek | 24 → 366 | 1,0000 | 1 |
| Zvěrokruh, prostřední pastorek | 24 → 365 | 1,0026 | 366/365 |
| Měsíc, dolní pastorek | 24 → 379 | 0,9677 | 366/379 |

Osová vzdálenost je u všech tří dvojic 195 mm. Pro kolo se Z zuby proto
vychází modul 390 / (24 + Z) mm. Pastorky vykonají 15,25 otáčky za den
opačným směrem než velká kola. Navazující 59zubé kolo ukazuje pouze další
záběr bez úplného převodu pro měsíční fáze.

Polohy os, roztečné průměry, počty zubů a vazby vycházejí z YAML. Rychlosti
odvozuje `tools/periody.py` od slunečního dne. Hloubky rovin, paprsky, barvy,
ručky a jejich výchozí polohy jsou ilustrativní. Pro zřetelnost záběru má
model přibližný evolventní profil s úhlem záběru 20° a malou vůlí. Výkres
není určen k výrobě. V GLB je uložen jeden den chodu v délce 48 sekund.
Webový prohlížeč počítá pohyb průběžně z rychlostí hřídelí v GLB.

## Sestavení a kontrola

Z kořene projektu s Pythonem, PyYAML a Blenderem 5.2 spusťte následující příkazy.
Skripty pro Blender patří do samostatného procesu, protože začínají prázdnou scénou.

```sh
python3 model3d/orloj-astrolab/prepare.py
blender -b --factory-startup --python-exit-code 1 --python model3d/orloj-astrolab/build_blender.py
python3 model3d/orloj-astrolab/check_motion.py
blender -b --factory-startup --python-exit-code 1 --python model3d/orloj-astrolab/check_meshes.py
python3 model3d/orloj-astrolab/check_viewer.py
```

První kontrola ověří v GLB vrcholy zubů, hřídele, roviny záběrů a všechny
vzorky animace. Druhá načte export do Blenderu a pro každou dvojici zkontroluje
průniky ozubení ve 24 polohách během jedné rozteče. Poslední použije závislosti
z `app/macos/tests/requirements-web.txt`, Chromium s WebGL a připojení k jsDelivr.
Projde českou i anglickou verzi včetně přechodu mezi vrstvami.

### Samostatná verze bez připojení

V adresáři tohoto modelu sestavte prohlížeč s vloženým GLB a Three.js.

```sh
npm install --prefix ./build/player --no-save three@0.180.0 esbuild@0.28.2
node viewer.mjs
```

Výsledný soubor `build/astrolabe.html` lze otevřít přímo v prohlížeči.
Pro angličtinu přidejte k adrese `?lang=en`.
