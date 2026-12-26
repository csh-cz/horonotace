# Horonotace

*Čeština · [English](README.en.md)*

[Úvod a návod](https://csh-cz.github.io/horonotace/) · [Symboly](https://csh-cz.github.io/horonotace/symbols.html?lang=cs) · [Galerie](https://csh-cz.github.io/horonotace/gallery.html) · [Živý editor](https://csh-cz.github.io/horonotace/editor.html) · [Specifikace na webu](https://csh-cz.github.io/horonotace/spec/index.html)

Na stránce [Jak číst elevaci](symbols.html?lang=cs) vyberte číslo ve výkresu.
Zvýrazní se příslušná část stroje a její výklad. Pod výkresem najdete značky
uložení a vazeb. V [katalogu symbolů](symbols.html?lang=cs#catalogue) můžete
hledat česky i anglicky, také bez diakritiky. U každé značky je popis
a hodnota pole `typ` nebo `type` podle jazyka stránky.
[List symbolů](symbols.html?lang=cs#sheet-view) lze stáhnout jako SVG ve čtyřech stylech.

Klepnutím na symbol v katalogu otevřete nový prázdný stroj s předvyplněným
typem součásti. Chcete-li přidat součást do rozpracovaných hodin, použijte
ve formuláři **Z katalogu**. Vyberte značku, doplňte například počet zubů
a potvrďte tlačítkem **Použít**. Tlačítko **Zrušit** ponechá zápis beze změny.
Typ se zapíše v jazyce dokumentu i po přepnutí jazyka editoru.

Na [úvodu](index.html#vrstvy) si porovnáte zápis YAML, lineární zápis a tři
výkresy stejných věžních hodin. V [obrazovém přehledu](gallery.html#collection)
vyberte příklad podle výkresu. Pod ním najdete odkaz na příslušný oddíl
specifikace. Přepínač **CS / EN** zůstává při čtení specifikace na obrazovce
i na telefonu na šířku. Po otočení telefonu zůstane na obrazovce čtený
odstavec nebo řádek slovníku. Přepnutím jazyka otevřete stejnou kapitolu
či podkapitolu. Odkaz **Zpět na obsah** v patičce specifikace rozbalí obsah
a přesune vás na jeho začátek. Klávesou Tab přejdete na první kapitolu.
Při procházení obsahu klávesnicí zůstane po otočení telefonu stejný odkaz
viditelný a vybraný. Dalším stiskem Tab přejdete na následující položku.
Když obsah zavřete klepnutím na záhlaví nebo klávesou Escape, zůstane
při otočení telefonu zavřený i po přesunu do textu nebo na jiný odkaz.
Znovu ho otevřete klepnutím na záhlaví nebo odkazem v patičce.

Když vedle obsahu není pro tabulku dost místa, zobrazí se údaje pod sebou
s popisky ze záhlaví. Ve slovníku tak uvidíte u hesla všechny tři jazyky.

V galerii i v živém editoru přibližte výkres tlačítkem **+**, gestem dvou prstů
nebo kolečkem myši s klávesou Alt. Detail posouvejte tažením. Po výběru
výkresu klávesou Tab fungují také **+**, **−** a šipky. Tlačítko
**Přizpůsobit** nebo klávesa **0** vrátí celý výkres do okna. Režim
**Celá obrazovka** ukončíte klávesou Esc. Export vždy obsahuje celý výkres.

V čelním pohledu **E** v galerii i editoru klepněte na kolo, pastorek nebo
šnek. Když se kola překrývají, klepejte na stejné místo. Postupně projdete
všechny záběry v daném místě a pak se znovu zobrazí celé soukolí. Zkuste
třeba pastorek s 19 zuby v Clusone. Pohání kolo Slunce i kolo Měsíce.
Na těsně sousedící obvody si výkres přibližte. V galerii otevřete původní
SVG klepnutím na pozadí nebo klávesou Enter při zaměření výkresu.

Po výběru záběru sledujte zlatou značku na hnací části a tyrkysovou na
hnané. Při rychlosti **1×** trvá jedna otáčka rychlejší části 8 sekund.
Posuvníkem přehrávání pozastavíte a projdete tuto otáčku ručně.
Tlačítko **↺** vrátí obě značky na začátek. Při zapnutém omezení pohybu
spusťte animaci tlačítkem **Přehrát**.

Pohyb ukazuje převodový poměr podle počtu zubů nebo chodů šneku.
V Clusone sledujete planetová kola vůči kolu Slunce a fázi Měsíce vůči
měsíčnímu kotouči. Když v editoru změníte počty zubů, poměr se přepočítá.
Značky jsou jen v interaktivním náhledu. Exporty zůstávají statické.

V galerii vyberte záběr a klepněte na **Zobrazit ve 3D**. Když v modelu
vyberete jinou dvojici, **Zobrazit v čelním pohledu** zvýrazní právě ji.
U astrolábu, Prahy, Cremony i Clusone zůstane výběr zachovaný i po návštěvě
číselníku nebo elevace. Zrušíte ho volbou **Všechny** nebo změnou příkladu.

Na záložce **Vedle sebe** uvidíte čelní pohled i 3D model současně.
Zkuste [opravu Měsíce v Praze](gallery.html?lang=cs&example=praga-orloj&layer=both&pair=correction-1).
Vyberte záběr v jednom z pohledů. V druhém se zvýrazní stejná dvojice.
Oběma sadami ovladačů můžete pohyb spustit, pozastavit, změnit rychlost
nebo se vrátit na začátek. Na úzké obrazovce jsou pohledy pod sebou.
Z editoru otevřete společný pohled na publikovaný příklad odkazem
**Oba pohledy vedle sebe**.

Tažením dělicí čáry dáte víc místa výkresu nebo modelu. Jsou-li pohledy
pod sebou, táhněte nahoru nebo dolů. Dělicí čáru můžete vybrat klávesou
**Tab** a posouvat šipkami. Dvojklikem nebo klávesou **Enter** obnovíte
výchozí rozložení. Poměr se zachová při přechodu na celou obrazovku
i zpět. Na malém displeji se dočasně upraví, aby zůstalo místo na ovladače.

Tlačítkem **Oba pohledy na celou obrazovku** zvětšíte výkres i model.
Záběr můžete změnit v horní nabídce. Výkres přiblížíte tlačítkem **+**,
model natočíte tažením. Na telefonu na výšku se pohledy řadí pod sebe.
Tlačítkem **Zavřít** nebo klávesou **Esc** se vrátíte do galerie.
Poloha kol, rychlost i stav přehrávání se při přepnutí zachovají.
Pokud prohlížeč celou obrazovku nepovolí, využijí pohledy celé jeho okno.

Při přepnutí mezi **E** a **3D** zůstanou obě kola ve stejné poloze.
Přehrávání po načtení pokračuje stejnou rychlostí. Pokud jste je pozastavili,
zůstane stát. Posuvníky přitom ukazují různé úseky pohybu. V čelním pohledu
jde obvykle o jednu otáčku, ve 3D o zvolený časový interval. U jicího stroje
Staroměstského orloje zkuste ve 3D zvolit **5 min**. I v čelním pohledu pak
uvidíte pět minutových kroků včetně prodlev mezi nimi.

V samostatně otevřeném modelu vede odkaz **Čelní pohled** zpět do galerie.
Z editoru otevřete v nové kartě **Původní záběr ve 3D**. Nová karta převezme
stav přehrávání při otevření a dál ji ovládáte samostatně. Model vychází
z publikovaného příkladu, změny YAML se do něj nepromítají.

V [čelním pohledu Staroměstského orloje](gallery.html?lang=cs&example=praga-orloj&layer=E&pair=correction-1)
lze zvýraznit každý z osmi záběrů. Projděte oba stupně **Opravy Měsíce**
(**157 → 26**, **28 → 169**) a potom zvolte **Měsíc** (**24 → 379**).
Šipka vede od hnacího kola k hnanému. Kroužek označuje místo dotyku.
Výběr se zachová při přechodu do editoru a v exportech SVG, PNG a PDF.
Tlačítko **Všechny** vrátí celé soukolí.

V [3D modelu Staroměstského orloje](gallery.html?lang=cs&example=praga-orloj&layer=3D)
klepněte na ozubené kolo nebo na **Vybrat z 8 záběrů**. Hnací kolo je zlaté,
hnané tyrkysové. Přepínejte mezi celou dvojicí a detailem zubů, posuvníkem
procházejte pohyb. Zkuste [první stupeň opravy Měsíce](gallery.html?lang=cs&example=praga-orloj&layer=3D&pair=correction-1)
a pokračujte přes **28 → 169** až k měsíčnímu pastorku. Výběr se zachová
mezi 3D modelem a čelním pohledem i při otevření editoru. Na číselníku si
můžete během 48 sekund prohlédnout měsíc nebo rok chodu.

V [Cremoně](gallery.html?lang=cs&example=cremona-torrazzo&layer=3D&pair=r16-17)
si prohlédněte devět záběrů včetně šneku, který pohání Draka.
V [Clusone](gallery.html?lang=cs&example=clusone-fanzago&layer=3D&pair=c3-5)
je sedm záběrů. Zkuste přepnout mezi Sluncem a Měsícem. Obě kola pohání
tentýž pastorek s 19 zuby. Tlačítkem **Vybrat záběr** nebo klepnutím na kolo
v soukolí oddělíte zlatou hnací a tyrkysovou hnanou část. Přepínejte mezi
**Celou dvojicí** a **Detailem zubů**. Posuvníkem můžete procházet pohyb
v obou směrech. Odkaz na zvolený záběr funguje i po přepnutí jazyka.

V čelním pohledu [Cremony](gallery.html?lang=cs&example=cremona-torrazzo&layer=E&pair=r16-17)
nebo [Clusone](gallery.html?lang=cs&example=clusone-fanzago&layer=E&pair=c3-4)
vyberte záběr podle názvu a počtů zubů. U šneku udává první číslo počet chodů.
Vlevo najdete dvojici v soukolí, vpravo ji vidíte samostatně v jiném měřítku.
Výběr zůstane při přechodu do 3D i do editoru. V editoru se popisky mění
podle YAML. Do SVG, PNG i PDF se přenese právě zobrazené zvýraznění.

V [čelním pohledu zjednodušeného astrolábu](gallery.html?lang=cs&example=orloj-astrolab&layer=E)
zvolte **Slunce**, **Zvěrokruh** nebo **Měsíc**. Zvýrazní se obě kola v záběru
a místo dotyku. Popisek ukáže počty zubů, identifikátory z YAML a polohu
pastorku v elevaci. Výběr se přenese do editoru i do staženého výkresu.
Volba **Všechny** vrátí úplný pohled.

V [3D modelu astrolábu](gallery.html?lang=cs&example=orloj-astrolab&layer=3D)
vyberte pohled **Tři pastorky** a klepněte na pastorek. V pohledu
**Detail záběru** můžete posuvníkem sledovat, jak jeho zuby zabírají
do velkého kola. Při přepnutí z čelního pohledu do 3D a zpět se výběr zachová.

V galerii stáhnete pod schématem původní YAML ve zvoleném jazyce. [Anglické příklady](examples/en/)
používají [anglické klíče a řízený slovník](schema/horonotace.en.schema.json).
[Přehled klíčů a hodnot CS → EN](spec/yaml-cs-en.md) uvádí překlad pro každé pole zvlášť.
Například `hlavicka.typ: orloj` odpovídá `header.type: astronomical-clock`.
Identifikátory a odkazy zůstávají stejné. Editor ukazuje zkratky v jazyce rozhraní.
Anglický zápis vypíše `python3 tools/terse.py --lang=en examples/en/vezni-jici-bici.yaml`.
Opačný převod do YAML provede `python3 tools/terse.py --lang=en --parse "G: 96/12-90/12-Ew30"`.
Přehled zkratek je v §8.6 [specifikace](spec/specifikace.md).
Anglické schéma obnovíte příkazem `python3 tools/schema_en.py` a obě varianty ověříte
příkazem `python3 tools/test_notation.py`.

Při kontrole zdroje používejte `api.validate_text(text, lang)`. Klíče YAML
určují schéma i cesty k chybám. Parametr `lang` volí jazyk zpráv.
Vlastní typ `worm` v českém souboru odpovídá anglickému `x-worm`.
Předpona chrání význam názvu při převodu. Počet zubů a chodů musí být
kladný. Neznámý počet v YAML i lineárním zápisu vynechte. Při nulovém
počtu editor zastaví náhled a stažení až do opravy.

Hodnoty z pevného seznamu pište v jazyce souboru. Například volné uložení
je česky `ulozeni: volne` a anglicky `mounting: loose`. Při překlepu nebo
záměně jazyků webový editor skryje výpočty a náhled a zakáže stažení
do opravy. Vlastní typy prvků zůstávají povolené.

V českém modelu používejte `zuby`, v anglickém `teeth`. Obě jména jsou
v prvku vyhrazená. Vlastní údaj můžete pojmenovat třeba `x-teeth`.
Klíče nápisů na číselníku mají vlastní pravidlo popsané v §8 specifikace.

### Jak zadat hodiny ve formuláři

V [živém editoru](editor.html) zvolte **Nové hodiny**. Zadejte název
a vyberte **Kolo a pastorek**. Kolo se otočí jednou za hodinu. Při 60 zubech
kola a 12 zubech pastorku se pastorek otočí pětkrát za hodinu. Zkuste změnit
60 na 72 a stiskněte **Vytvořit**. Zobrazí se elevace se dvěma hřídeli.

Editor se otevře ve formuláři. Na součást ve výkresu dvakrát klikněte
myší nebo na ni dvakrát klepněte prstem. Otevře se formulář pro její úpravu
i z režimu **A · YAML**. Stejný formulář otevřete tlačítkem **Upravit**
v seznamu. Změny potvrďte tlačítkem **Použít**.

Pokud se kola překrývají, po každém klepnutí počkejte na zvýraznění
dalšího kola. Jakmile je zvýrazněné to správné, dvakrát na něj klepněte.
V čelním pohledu s výběrem záběrů k tomu přepněte na **Součást ve formuláři**.
Dvojklik i dvojité klepnutí fungují také ve zvětšeném detailu záběru.

Editor aktualizuje zápis, výkres
i výpočty a uloží koncept v prohlížeči. **Zobrazit YAML** otevře zdrojový zápis
a nabídku lineární notace. Z režimu **A · YAML** se vrátíte tlačítkem **Formulář**.
Tlačítkem **Uložit YAML** stáhnete celý soubor.

Pro vlastní uspořádání zvolte **Prázdný stroj**. V nabídce formuláře
postupně přidejte ústrojí, součásti a hřídele. U každé hřídele vyberte
nesené součásti pomocí **Připojit**. Potom ve **Vazbách** vyberte typ
**záběr** a obě součásti. Identifikátor lze nechat prázdný, editor ho
vytvoří. Přejmenováním se upraví i místní odkazy. Před odstraněním součásti
ji nejprve odeberte z hřídelí a vazeb, které na ni odkazují.

Nový stroj používá jazyk rozhraní a verzi 0.3. U otevřeného konceptu
se zachová jazyk zápisu. Formulář upravuje přímo zdrojový text v prohlížeči
a zachovává komentáře u nezměněných údajů. Pokud změnu nelze bezpečně
zapsat, například kvůli sdílené kotvě, upravte ji v YAML.

### Práce se zdrojovým zápisem

[Přímý odkaz na YAML](editor.html?lang=cs&input=yaml) otevře editor
bez formuláře. Při obnovení konceptu v lineární notaci se zachová jeho režim.

V režimu **A · YAML** editor čísluje řádky a barevně rozlišuje klíče, hodnoty
a komentáře. Enter zachová odsazení a po klíči bez hodnoty přidá dvě mezery.
Začněte psát klíč nebo stiskněte **Ctrl+mezerník** či tlačítko **Doplnit**.
Šipkami vyberte návrh, potvrďte ho klávesou Enter nebo Tab, případně nabídku
zavřete klávesou Esc. Zkratka CS nebo EN na tlačítku označuje jazyk YAML.
Dokud ho nelze určit, editor nabízí klíče z obou schémat.

V režimu **A · YAML** klikněte na součást ve výkresu. Editor vybere její
definici a nad výkresem ukáže identifikátor a číslo řádku. Při překrytí
několika součástí je postupně vyberete opakovaným kliknutím na stejné místo.
Na celé obrazovce se po výběru vrátíte do editoru.

V čelním pohledu orlojů zvolte **Vybrat → Definici v YAML**. Klepnutím na
součást pak přejdete do zápisu a přehrávaný záběr se nezmění. Ve zvětšeném
detailu záběru funguje přechod do YAML v obou režimech. Na telefonu se
tlačítkem **Zobrazit ve výkresu** pod YAML vrátíte ke zvýrazněné součásti.

Opačným směrem stačí umístit kurzor do definice součásti nebo na její ID
v odkazu, třeba v seznamu `nese` nebo ve vazbě `zaber`. Výkres zvýrazní
součást a její popisek, pokud mají v pohledu vlastní značku. Kliknutím na
identifikátor nad výkresem přejdete z odkazu přímo na definici. Pokud se
součást v pohledu nezobrazuje, zkuste jinou vrstvu. Například u věžního
stroje vyberte `hlavni-kolo-j` a přepněte z elevace na čelní pohled.
Zvýraznění se neukládá do YAML ani do exportovaného výkresu.

Pod vstupem **A · YAML** otevřete **Diagnostiku**. Kliknutím na hlášení
nebo klávesou Enter vyberete příslušný řádek. Jazyk dokumentu určuje schéma,
jazyk rozhraní určuje jazyk hlášení. Editor kontroluje syntaxi, typy hodnot,
povinná pole, jedinečnost ID a odkazy uvnitř dokumentu. Odkazované soubory
neotevírá. Překlepy v rozšiřitelných polích hlásí jako varování. Pro vlastní
údaje použijte předponu `x-`.

Chyba zablokuje výpočet a export výkresu do opravy. YAML lze uložit vždy.
Varování nezabrání práci s neúplným strojem. Zkuste u věžních hodin změnit
první `zuby: 96` na `zuby: 97`. Panel ukáže nesoulad period u dvou hřídelí.
Kontrola smyslu otáčení i period závisí na známých vazbách a zadaných údajích.

Tlačítkem **Otevřít YAML** načtete soubor `.yaml` nebo `.yml` v UTF-8.
**Uložit YAML** (Ctrl+S nebo ⌘S) stáhne kopii i v případě, že zápis obsahuje
chybu. Původní soubor na disku se tím nepřepíše. Ve vrstvě B zkratka
stáhne právě zobrazený lineární zápis jako text.

Po otevření souboru nebo úpravě příkladu se dokument automaticky ukládá
v tomto prohlížeči. Po obnovení stránky se otevře znovu. V nabídce **Koncepty**
můžete obnovit i starší dokument nebo smazat jeho místní kopii. Před výměnou
rozpracovaného dokumentu si editor vyžádá potvrzení. Vymazáním dat webu
přijdete i o koncepty. Na sdíleném počítači po práci místní kopii smažte.

Ve vstupu **A · YAML** zvolte **YAML do angličtiny** nebo **YAML do češtiny**.
Směr převodu určuje právě otevřený zápis. Jazyk rozhraní se nezmění.
Editor přeloží klíče a řízené hodnoty a upraví název souboru schématu v direktivě
`yaml-language-server`. Zachová komentáře, identifikátory, odkazy i volný text.
Pokud by například sdílená kotva změnila identifikátor, ponechá zápis beze změny.

Ve **Vstupu** vyberte **A · YAML**, **B · CS** nebo **B · EN**. Krátký zápis vychází
z aktuálního YAML. Jakmile ho upravíte, editor si během práce na stejném příkladu
pamatuje rozepsané varianty odděleně. Změny v B se do A nepřenášejí, protože
z krátkého zápisu nelze obnovit například poznámky ani rozměry.

V editoru se při přepnutí jazyka vymění jen neupravený vzor.
Když se příklad nenačte, můžete vložit vlastní YAML. Přepnutí jazyka ho zachová.
Pokud pole zůstalo prázdné, editor zkusí načíst příklad ve zvoleném jazyce.

Nad stejným zápisem můžete přepínat elevaci **C**, číselník **D**, čelní pohled
**E** a **Přehled ústrojí**. Přehled zachycuje vazby mezi ústrojími. Z příkladu
„Přehled ústrojí“ tak můžete po vložení podrobnějšího YAML přejít rovnou
na číselník. Stahuje se právě zobrazený pohled.

Po změně české nebo anglické specifikace v Markdownu spusťte z kořene projektu
`python3 tools/spec_html.py` s nainstalovaným Pandocem. Obě stránky v `spec/`
jsou statické a ke čtení nepotřebují Python ani připojení ke GitHubu.

Nad náhledem v editoru zvolte formát a stiskněte **Stáhnout**. Vektorové **SVG**
má šířku nejvýše 155 mm. Vložte ho do Wordu jako obrázek. V užším sloupci
ho Word může zmenšit. **PNG** má delší stranu 3508 pixelů.
**PDF** obsahuje stejný rastrový obraz na jedné stránce A4.
Pokud pro číselník (D) chybí šablona, tlačítko **Stáhnout** je neaktivní.
U šablony `sablona: prstence` doplňte do seznamu `prstence` alespoň jeden
prstenec. Můžete také zvolit elevaci (C) nebo čelní pohled (E).

Odkaz **Živý editor** v galerii otevře zobrazený styl. Pokud pro vybraný styl
chybí ukázka, galerie zobrazí webovou verzi. Odkaz pod obrázkem otevře
v editoru původně požadovaný styl.

Galerie i editor průběžně zapisují do adresy příklad, vrstvu, jazyk a styl.
Na úvodní stránce obnoví **Zpět** a **Vpřed** jazyk podle adresy i po přechodu
na **Jak začít**. Vybraná vrstva ukázky zůstane otevřená.
I po návštěvě obrazového přehledu obnoví tlačítka **Zpět** a **Vpřed**
odpovídající výkres i odkazy na YAML a editor. Po výběru jiného
výkresu můžete zkopírovat jeho adresu. Sdílený odkaz otevře původní příklad
bez vašich úprav YAML.

Notace pro schématický popis celých hodinových strojů — pohonu, soukolí, kroku,
oscilátoru, bicího ústrojí a ukazovacích (indikačních) prvků. Cílem je zápis, který
je zároveň **strojově čitelný** (vhodný pro práci s AI a pro databáze),
**webově vykreslitelný** (SVG schéma) a **citovatelný v odborném textu**.

Projekt vzniká v kontextu Českého spolku horologického (ČSH).

## Stav

Verze **0.1** — návrh. Jádrem je strukturní datový model (vrstva A, YAML + JSON Schema).
Rozšíření **0.2** a **0.3** (návrhy) jen přidávají a starší soubory platí dál.
Vykreslovací vrstvy existují jako **prototypy**: **C** elevace soukolí, **D** čelní pohled
na číselník, **E** čelní pohled na soukolí (kola jako kružnice). Lineární „terse" zápis
(vrstva **B**, např. `96/12-96/12-90/12-Kk30-Ko`) je ve stadiu **návrhu** s referenčním
kanonizátorem — viz [spec/vrstva-b.md](spec/vrstva-b.md). Přehled vrstev viz [spec/horonotace-0.1.md](spec/horonotace-0.1.md),
oponentní specifikace k připomínkám viz [spec/specifikace.md](spec/specifikace.md).

## Aplikace pro macOS

[Místní verze pro Mac](docs/macos-faze-1.md) umožňuje zadávat stroj formulářem,
upravit zdrojový YAML a sledovat výkres vedle něj i bez sítě. Začněte příkazem
**Ze šablony → ukazka-jednoduchy**. Aplikaci lze sestavit ze zdrojů na Macu
s procesorem Apple. Veřejné vydání čeká na distribuční podpis a notarizaci.

Vedle přepínače **Formulář / YAML** najdete **YAML do angličtiny** nebo
**YAML do češtiny**. Převod zachová komentáře i identifikátory. Jazyk rozhraní
a popisků výkresu se nezmění.

Formulář zachová jazyk otevřeného YAML, jeho komentáře i formátování
mimo upravovaná pole. Názvy klíčů, nabízené hodnoty, cesty k chybám a
lineární zápis odpovídají souboru i po přepnutí jazyka aplikace.

Ve [fázi 2](docs/macos-faze-2.md) můžete vybrat kolo přímo v elevaci nebo čelním
pohledu. V záložce **Výpočty** pod náhledem uvidíte převody, doby otáček, počet
kyvů za hodinu a dobu chodu. Stejné výsledky nabízí webový editor pod textem
YAML a příkaz `python3 tools/vypocty.py examples/vezni-jici-bici.yaml`.

## Proč to vzniká

Důkladná rešerše ([docs/reserse-prior-art.md](docs/reserse-prior-art.md)) ukázala, že
**formální, strojově čitelná notace pro popis kompletních mechanických hodin
neexistuje**. Existují jen dílčí, nepropojené konvence: train-count aritmetika,
blokové „skupinové" schéma (Martínek & Řehoř 1964), německá Schlagwerk taxonomie,
kreslicí norma ISO 2203/3952, terminologické standardy (ISO 6426, Getty AAT) a
caliber databáze bez otevřeného schématu. Žádná z nich nepopíše celý stroj jako
validovatelný, vykreslitelný a počitatelný graf. Horonotace tu mezeru vyplňuje.

## Struktura repozitáře

| Cesta | Obsah |
|---|---|
| [spec/specifikace.md](spec/specifikace.md) | Oponentní specifikace v0.1 (k připomínkám) + `spec/specifikace.docx` |
| [spec/horonotace-0.1.md](spec/horonotace-0.1.md) | Technický model — vrstvy, datový model, výpočty |
| [spec/vrstva-b.md](spec/vrstva-b.md) | Lineární zápis (vrstva B) — návrh gramatiky, značky, kanonický tvar |
| [spec/slovnik-typu.md](spec/slovnik-typu.md) | Řízený slovník `typ`/`role`/`druh` (cs/en/de) |
| [schema/horonotace.schema.json](schema/horonotace.schema.json) | JSON Schema (draft 2020-12) pro validaci |
| [examples/](examples/) | Funkční příklady (věžní stroj, italský stroj, orloj, Táborský 1570, hodiny Jakuba Čecha 1525, orloj na Torrazzu v Cremoně 1583, Fanzagův orloj v Clusone 1583, vymyšlené ukázky planetového soukolí a rozvodu) |
| [tools/](tools/) | Renderery: `render_svg.py` (C), `render_dial.py` (D), `render_front.py` (E), `render_prehled.py` (přehled ústrojí), `symboly.py` (list symbolů); `periody.py` (periody hřídelí v přesných zlomcích a kontrola odkazů mezi soubory); `terse.py` — kanonizátor a parser vrstvy B; `styly.py` (styly vykreslení web / tisk / tisk-barva / prezentace); `check.py` (validace příkladů a porovnání renderů s `render/` i s ukázkami stylů), `overlaps.py` (překryvy popisků v SVG), `spec_docx.py` (Word verze specifikace a článku pandocem) |
| [render/](render/) | Vygenerovaná SVG schémata a list symbolů; [render/styly/](render/styly/) ukázky stylů tisk, tisk-barva a prezentace |
| model3d/ | 3D modely sestavené v Blenderu ze zápisu, každý s GLB, náhledy a skripty: [Staroměstský orloj](model3d/praga-orloj/README.md), [zjednodušený astroláb](model3d/orloj-astrolab/README.md), [orloj na Torrazzu v Cremoně](model3d/cremona-torrazzo/README.md) a [Fanzagův orloj v Clusone](model3d/clusone-fanzago/README.md) |
| [docs/](docs/) | Symboly, kroky, regulace bití, Oechslin/Roegel, rešerše |

## Styly vykreslení

Renderery vrstev C, D, E i list symbolů berou vzhled ze sdíleného modulu
[tools/styly.py](tools/styly.py). Styl se volí přepínačem `--styl=`:

| Styl | Pro co | Vzhled |
|---|---|---|
| `web` (výchozí) | web, galerie | patkové písmo na krémovém papíře, tlumená barevná paleta |
| `tisk` | tištěná publikace | technický styl: tenké bezpatkové písmo (řez 300), tenčí čáry, vlasové pomocné čáry, jen šedé tóny pro černobílý tisk; ústrojí ve vrstvě E se kromě odstínu liší i typem čáry (plná, čárkovaná, tečkovaná …) |
| `tisk-barva` | barevný tisk | stejný technický styl jako `tisk` (písmo, čáry, bílý papír), ale barvy ústrojí, trubek a ciferníku zůstávají jako ve stylu `web`; ústrojí se rozlišují barvou, typ čáry nepotřebují |
| `clanek` | malý obrázek v článku | černobílý jako `tisk`, ale popisky a značky jsou dost velké, aby se daly číst i po zmenšení na šířku sloupce (nejmenší popisek kolem 7 bodů při šířce 16 cm); bez nadpisu a legendy, jicí a bicí soukolí ve vrstvě E vedle sebe |
| `prezentace` | PowerPoint, projektor | větší písmo i značky, silné čáry, vysoký kontrast na bílém podkladu; na snímku širokém 1920 px má nejmenší popisek aspoň 20 px a nejtenčí čára aspoň 2,5 px |

```
python3 tools/render_svg.py examples/cech-1525.yaml out.svg --styl=tisk
python3 tools/render_dial.py examples/cech-1525.yaml out.svg --styl=tisk-barva
python3 tools/render_front.py examples/cech-1525.yaml out.svg --lang=en --styl=prezentace
python3 tools/symboly.py --styl=prezentace --sheet out.svg
```

Styl `prezentace` kvůli čitelnosti vynechává podružné popisky: legendu značek (C, E), razítko
(všechny vrstvy), podtitul s vysvětlivkami (D, E, list symbolů), poznámku o obrysu desky (E),
drobné číslice stupňů na prstenci zvěrokruhu a popisek prstence „ore francesi“ (D) a poznámku
„zuby nedoloženy“ (C). Vrstva E ponechává barevný klíč ústrojí. Bez přepínače se kreslí
styl `web`. Ukázky stylů jsou v [render/styly/](render/styly/)
(Jakub Čech 1525, jednoduchý závažový stroj, list symbolů), ostatní příklady vykreslí
živý editor (volba stylu vedle jazyka).

Ve všech stylech mají popisky podklad (halo) široký asi půl em v barvě plochy pod nimi:
papíru ve vrstvách C a E, prstence ve vrstvě D. Čáry a obrysy, které popiskem procházejí,
tak končí u písmen. Obvody prstenců, značky a ručky zůstávají nad podkladem. Ve vrstvě E se
popisky navíc nekladou přes rameno lihýře, ramena kladiva ani šipky spouštění.

## Rozsah v1

Pokrývá **věžní**, **stolní/nástěnné/skříňové** a **astronomické hodiny / orloje**.
Záměrně zatím neřeší svět kapesních/náramkových strojků a caliber databází.

## Regresní testy

[GitHub Actions](.github/workflows/regressions.yml) spouští pro pull requesty do `main`
tři nezávislé kontroly. Příkazy níže spouštějte z kořene repozitáře ve virtuálním prostředí
s Pythonem 3.13.

**Nástroje** ověřují schéma příkladů, shodu SVG po bajtech, lineární zápis a práci s YAML.
U period jsou přípustné pouze dvě známé odchylky hřídele `h-stredni` v příkladech
`ukazka-jednoduchy.yaml` a `vezni-pocitadlo.yaml`. Změna odchylky nebo porušený odkaz
způsobí chybu. Po opravě příkladu odstraňte příslušnou položku z `KNOWN`.

```sh
python3 -m pip install -r app/macos/requirements.txt
python3 tools/check.py
python3 tools/terse.py --check
python3 tools/test_periody.py
python3 tools/test_vypocty.py
python3 -IB app/macos/tests/test_yaml.py
python3 -IB app/macos/tests/test_form.py
```

**Aplikace pro macOS** se na Macu s čipem Apple sestaví v režimu Release s místním
podpisem. [Postup pro macOS](docs/macos-faze-1.md#sestavení-a-kontrola) zahrnuje
testy přibaleného Pythonu, podpisů, dokumentů, formuláře, exportů a přírůstkového sestavení.
CI spouští aplikaci jednou a kontroluje snímek náhledu a vykreslené vrstvy bez limitu rychlosti.

**Web** se v GitHub Actions ověřuje ve dvou krocích na dočasných místních serverech.
Test `tools/test_site.py` projde v Chromiu úvod, galerii a specifikaci v češtině
i angličtině při jedenácti šířkách od 320 do 1 440 px. Na telefonu na šířku
ověří, že lze jazyk přepnout dotykem přímo uprostřed čtení. V obou směrech
simuluje otočení telefonu u kapitoly 10 a u hesla `kyvadlo` ve slovníku.
Kontroluje čtené místo, aktivní oddíl v obsahu, cíl přepínače jazyka a historii.
Odkaz „Zpět na obsah“ vyzkouší dotykem, myší i klávesnicí. Ověří také
opakovaný návrat, výběr první kapitoly a pohyb historií přes Zpět a Vpřed.
Při otáčení telefonu s otevřeným obsahem kontroluje viditelnost a fokus
odkazů na oddíly 0, 8.6 a 14 i pořadí při pohybu klávesami Tab a Shift+Tab.
U kapitoly 10 ověřuje také zavření obsahu dotykem i klávesou Escape,
přesun fokusu do textu nebo na jiný odkaz a opětovné otevření obsahu.
Po otočení tam a zpět musí zůstat obsah zavřený, nadpis viditelný
a přepínač jazyka musí stále odkazovat na kapitolu 10.
Návrat k jazyku úvodu vyzkouší přes server i v místním HTML. Kontroluje také
historii galerie, sdílené odkazy, popis počitadla podle výkresu a šířku tabulek
včetně slovníku.

Test živého editoru načte a dekóduje všechny obrázky galerie v obou jazycích
a ověří odkazy do editoru.
Po návratu přes **Zpět** test porovná zvolený pohled, náhled a stažené SVG.
Po změně počtu zubů test zkontroluje nový údaj v SVG, porovná PNG s náhledem
a ověří obrázek i jeho umístění na jediné stránce A4 v PDF. Kontroluje také,
že editor při chybě zápisu, chybějící šabloně nebo prázdném seznamu prstenců
stažení zakáže a po opravě ho znovu povolí. Knihovny Pillow a pypdfium2 používá pouze test. Editor
potřebuje připojení k síti pro Pyodide a při prvním exportu PDF pro pdf-lib.

```sh
python3 -m pip install --only-binary=:all: -r app/macos/tests/requirements-web.txt
python3 -m playwright install --only-shell chromium
python3 tools/test_site.py
python3 app/macos/tests/run_web_editor.py
python3 model3d/check_mesh_links.py
```

## Licence

- **Kód a schéma** (`tools/`, `schema/`, `app/macos/`, `.github/workflows/`, `site.js`, `diagram-export.js`): [EUPL-1.2](LICENSES/EUPL-1.2.txt)
- **Dokumentace, příklady a vygenerovaná schémata** (`docs/`, `spec/`, `examples/`, `render/`, `*.html`, `site.css`, `README.md`): [CC-BY-4.0](LICENSES/CC-BY-4.0.txt)

© David Knespl / Český spolek horologický. Repozitář je [REUSE](https://reuse.software/)-kompatibilní
(viz `REUSE.toml`). Autorství: SPDX hlavičky, resp. `REUSE.toml` pro binární/generované soubory.
