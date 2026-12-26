// Explanations use the stable Czech type keys from tools/symboly.py.
const meanings = {
  zavazi: ["Při klesání dodává stroji energii.", "Supplies energy to the movement as it descends."],
  buben: ["Lano závaží se při natahování navíjí na buben.", "Takes up the weight cord when the clock is wound."],
  perovnik: ["Uzavírá tažné pero a přenáší jeho sílu na soukolí.", "Houses the mainspring and transmits its torque to the train."],
  pero: ["Při natažení ukládá energii, kterou při rozvíjení předává stroji.", "Stores energy when wound and drives the movement as it unwinds."],
  snek: ["Kužel s drážkou vyrovnává proměnlivý tah pera.", "A grooved cone compensates for the changing pull of the mainspring."],
  "retizek-snekovy": ["Spojuje pérovník se šnekem.", "Connects the barrel to the fusee."],
  rohatka: ["Zuby dovolují západce přeskočit při natahování a zadržet zpětný pohyb.", "Its teeth let the click slip past during winding and prevent reversal."],
  zapadka: ["Zapadá mezi zuby rohatky a brání jejímu zpětnému otočení.", "Engages the ratchet teeth to prevent the wheel from turning back."],
  klika: ["Pákou s rukojetí se otáčí natahovacím čepem.", "A handle turns the winding arbor."],
  "natahovaci-ctyrhran": ["Na hranatý konec čepu se nasadí klíček nebo klika.", "The square end of the arbor takes a key or crank."],
  klicek: ["Dutým koncem zabírá do natahovacího čtyřhranu.", "Its hollow end fits over the winding square."],
  kolo: ["Delší příčná úsečka. Číslo u ní udává počet zubů.", "The longer crosswise line. Its number gives the tooth count."],
  pastorek: ["Menší ozubený člen v záběru s kolem na sousední hřídeli.", "The smaller member of a gear pair, meshing with a wheel on the next arbor."],
  "cevkovy-pastorek": ["Místo vyřezaných zubů má čepy zasazené mezi dva kotouče.", "Pins between two discs take the place of cut teeth."],
  "krokove-kolo": ["Špičaté zuby se střídavě opírají o palety kotvy.", "Pointed teeth engage the two anchor pallets in turn."],
  "korunove-kolo": ["Zuby vystupují z věnce do strany a zabírají s paletami vřetena.", "Teeth project sideways from the rim to engage the verge pallets."],
  "kolickove-kolo": ["Palety střídavě zachycují a uvolňují kolíčky na kole.", "The pallets alternately arrest and release pins on the wheel."],
  "cylindrove-kolo": ["Zuby procházejí výřezem v dutém válci.", "The teeth pass through a cutout in a hollow cylinder."],
  kotva: ["Při doplňkovém kyvu vrací krokové kolo o malý úhel zpět.", "During the supplementary swing the anchor pushes the escape wheel slightly backwards."],
  "kotva-grahamova": ["Při doplňkovém kyvu drží krokové kolo v klidu.", "Keeps the escape wheel still during the supplementary swing."],
  vreteno: ["Dvě palety na hřídeli střídavě zachycují zuby korunového kola.", "Two pallets on a shaft alternately lock the crown wheel."],
  "kotva-pakova": ["Vidlicí předává popud setrvačce a pak ji nechá volně kývat.", "Its fork gives the balance an impulse and then lets it swing freely."],
  "paleta-kolikova": ["Zachycuje kolíčky krokového kola a nechává je postupně projít.", "Catches the escape wheel pins and lets them pass in turn."],
  cylindr: ["Dutý válec na ose setrvačky přijímá popudy od zubů krokového kola.", "A hollow cylinder on the balance staff receives impulses from the escape wheel teeth."],
  detent: ["Zadržuje krokové kolo chronometru až do odjištění setrvačkou.", "Locks the chronometer escape wheel until released by the balance."],
  paleta: ["Pracovní plocha, na kterou dosedá zub krokového kola.", "The working face against which an escape wheel tooth rests."],
  kyvadlo: ["Pravidelnými kyvy udává rytmus chodu hodin.", "Its regular swings set the rate of the clock."],
  lihyr: ["Příčná tyč se závažími kývá spolu s vřetenem.", "A weighted crossbar oscillates with the verge."],
  setrvacka: ["Otáčí se střídavě na obě strany kolem své osy.", "Oscillates back and forth about its axis."],
  vlasek: ["Jemná pružina vrací setrvačku do rovnovážné polohy.", "A fine spring returns the balance towards its rest position."],
  zaverka: ["Vzdálenost mezi výřezy na obvodu určuje počet úderů.", "The spacing of notches around the rim sets the number of blows."],
  pocetnik: ["Podle polohy stupnice klesne o tolik zubů, kolikrát mají hodiny udeřit.", "Drops by one tooth per blow, as determined by the snail."],
  stupnice: ["Stupně vačky určují, jak hluboko může klesnout početník.", "The steps of the cam limit how far the rack can drop."],
  srdcovka: ["Zářez na obvodu umožňuje zastavit bicí soukolí v určené poloze.", "A notch on the rim lets the striking train stop at a set position."],
  posuvka: ["Při každém úderu posune početník o jeden zub zpět.", "Gathers one tooth of the rack at each blow."],
  "vypousteci-kolo": ["Kolík na kole se při vypouštění bití uvolní ze zarážky.", "A pin on the wheel clears its stop as the strike is released."],
  "vypousteci-paka": ["Kolík jicího soukolí ji zvedne, aby uvolnila bití.", "A pin in the going train lifts this lever to release the strike."],
  "zaverna-paka": ["Když její nos zapadne do výřezu počitadla, bití se zastaví.", "Striking stops when the tip falls into a count wheel notch."],
  "zapadka-pocetniku": ["Přidržuje početník mezi jednotlivými údery.", "Holds the rack in place between blows."],
  "sberaci-palec": ["Palec na otočném kotouči zabírá do zubů početníku.", "A projection on a rotating disc engages the teeth of the rack."],
  vetrnik: ["Odporem vzduchu omezuje rychlost bicího soukolí.", "Air resistance limits the speed of the striking train."],
  kladivko: ["Při spuštění udeří do cimbálu nebo zvonu.", "Strikes the bell when released."],
  cimbal: ["Po úderu kladiva se rozezní.", "Sounds when struck by the hammer."],
  cifernik: ["Nese stupnice, ze kterých se odečítají údaje.", "Carries the scales on which the indications are read."],
  rucka: ["Svou polohou vůči stupnici ukazuje hodnotu.", "Points to a value on the scale."],
  indikace: ["Označuje zobrazovaný údaj, například fázi Měsíce.", "Represents a displayed quantity, such as the phase of the Moon."],
  remontoir: ["Hlavní pohon v intervalech doplňuje energii pomocnému pohonu kroku.", "The main drive periodically replenishes a small secondary source of power for the escapement."],
  "udrzbovy-pohon": ["Udržuje stroj v chodu při natahování.", "Keeps the movement running during winding."]
};

const $ = selector => document.querySelector(selector);
const pins = [...document.querySelectorAll("#drawing button")];
const steps = [...document.querySelectorAll("#legend button")];
const highlights = [...document.querySelectorAll("#highlight path")];
function selectStep(index) {
  steps.forEach((step, i) => {
    step.setAttribute("aria-pressed", i === index);
    pins[i].setAttribute("aria-pressed", i === index);
    highlights[i].classList.toggle("active", i === index);
  });
}
steps.forEach((step, i) => {
  step.id = "step-" + (i+1);
  step.dataset.number = i+1;
  pins[i].setAttribute("aria-describedby", step.id);
  pins[i].onclick = step.onclick = () => selectStep(i);
});
selectStep(0);

const search = $("#find"), group = $("#group"), entries = $("#entries");
const normalize = text => text.toLowerCase().normalize("NFD").replace(/\p{M}/gu,"").replaceAll("-", " ");
const rows = [];
const groups = new Map();
for (const item of symbolCatalogue) {
  const category = item.group[0], key = item.type[0];
  if (!groups.has(category)) {
    const section = document.createElement("section");
    section.innerHTML = "<h3></h3><ul></ul>";
    const option = new Option(category, category);
    group.add(option);
    entries.append(section);
    groups.set(category, {section, option, labels:item.group});
  }
  const row = document.createElement("li");
  // Only the trusted, generated glyph is markup.
  row.innerHTML = item.svg + "<div><strong></strong><p></p><code></code></div>";
  groups.get(category).section.querySelector("ul").append(row);
  const description = meanings[key];
  const keywords = normalize([...item.type, ...item.name, ...description].join(" "));
  rows.push({row, item, category, description, keywords});
}
let language;
function filter() {
  const words = normalize(search.value.trim()).split(/\s+/);
  const visible = new Set();
  let count = 0;
  for (const {row, category, keywords} of rows) {
    row.hidden = (group.value && category !== group.value) || !words.every(word => keywords.includes(word));
    if (!row.hidden) {
      count++;
      visible.add(category);
    }
  }
  for (const [category, {section}] of groups) section.hidden = !visible.has(category);
  $("#matches").textContent = count ? count+" / "+rows.length :
    language === "en" ? "No symbols found." : "Žádné značky neodpovídají.";
  $("#reset").hidden = !search.value && !group.value;
}
search.oninput = group.onchange = filter;
$("#reset").onclick = () => {
  search.value = group.value = "";
  filter();
  search.focus();
};

const style = $("#style"), sheet = $("#sheet-view");
const showSheet = diagramView($(".stage"));
function readStyle() {
  const requested = new URLSearchParams(location.search).get("styl");
  return [...style.options].some(o => o.value === requested) ? requested : "web";
}
style.value = readStyle();
function updateSheet() {
  const dir = style.value === "web" ? "render/" : "render/styly/"+style.value+"/";
  const path = dir + (language === "en" ? "symboly-en.svg" : "symboly.svg");
  $(".stage").href = $("#download").href = $(".stage img").src = path;
  $(".stage img").alt = language === "en" ? "Symbol sheet" : "List symbolů";
  showSheet(language, path);
  rememberView({lang:language, styl:style.value});
}
style.onchange = updateSheet;
function openSheet() {
  if (location.hash === "#sheet-view") sheet.open = true;
}
openSheet();
addEventListener("hashchange", openSheet);
$('a[href="#sheet-view"]').onclick = () => { sheet.open = true; };

const applyLanguage = setupLanguage({
  title:"How to read an elevation", jump:"Catalogue of 48 symbols",
  intro:"An elevation shows a clock movement from the side. Select a number in the drawing to trace the drive from the weight through the gears to the escapement.",
  picture:"Weight-driven going train with three gear meshes and a pendulum",
  drive:"Weight and drum", driveText:"Start at the bottom left. As the weight descends, the cord unwinds from the drum. The drum turns the first arbor and the great wheel.",
  arbor:"Arbor between plates", arborText:"A vertical line represents an arbor. The two heavy horizontal lines represent the plates that support it.",
  mesh:"Wheel and pinion in mesh", meshText:"The long line represents a 96-tooth wheel and the short one a 12-leaf pinion. The slash between them marks the mesh. The pinion turns eight times for each turn of the wheel.",
  joint:"Fixed connection", jointText:"A solid square marks a part fixed to the arbor. The 12-leaf pinion and the 90-tooth wheel below it turn together.",
  escape:"Escapement and pendulum", escapeText:"Sawtooth ends mark the 30-tooth escape wheel. The dotted line leads to the anchor, which locks and releases the wheel in time with the pendulum.",
  example:"Full movement in the gallery", rules:"Elevation conventions · § 6",
  connections:"Wheel mountings and links",
  lines:"The length of a line represents the pitch diameter of the wheel. For gears of the same module it is proportional to the tooth count. Look for the mounting symbol where the line crosses the arbor.",
  fixed:"Fixed mounting", fixedText:"A solid square means the wheel turns with the arbor.",
  friction:"Friction fit", frictionText:"An open circle means friction transmits the drive. The wheel can slip during adjustment.",
  loose:"Loose mounting", looseText:"With no square or circle, the wheel can turn freely on the arbor.",
  tubes:"Concentric tubes", tubesText:"Lines on either side of the axis show the tube walls. Each tube can carry a separate wheel and turn at its own speed.",
  release:"Release", releaseText:"A dashed arrow points to the part being released. The going train can release the striking train this way.",
  lock:"Locking", lockText:"A slash across a dotted line marks a lock. For example, a detent stops the striking train.",
  astro:"Coaxial wheels of the astrolabe", strike:"Strike release in a tower clock",
  catalogue:"Symbol catalogue", guideText:"Each entry explains a symbol and shows its YAML type. You can search in English or Czech.",
  find:"Find a symbol", group:"Group", all:"All", reset:"Clear filters", sheetLink:"Printable symbol sheet",
  sheetTitle:"Symbol sheet for print and slides", style:"Style", web:"Web", mono:"Black and white", colour:"Colour print",
  slides:"Slides", download:"Download SVG", back:"Back to the elevation", more:"Symbols in the specification · § 9"
}, lang => {
  language = lang;
  const en = lang === "en", column = en ? 1 : 0;
  document.title = en ? "Horonotace — elevations and symbols" : "Horonotace — elevace a symboly";
  $("#elevation").setAttribute("width", en ? "844.9" : "821.5");
  $("#elevation").setAttribute("href", "render/ukazka-jednoduchy"+(en?"-en":"")+".svg");
  pins.forEach((pin,i) => pin.setAttribute("aria-label", (i+1)+". "+steps[i].firstElementChild.textContent));
  search.placeholder = en ? "e.g. pinion" : "např. pastorek";
  for (const {section, option, labels} of groups.values()) {
    section.firstElementChild.textContent = option.textContent = labels[column];
  }
  for (const {row, item, description} of rows) {
    row.querySelector("strong").textContent = item.name[column];
    row.querySelector("p").textContent = description[column];
    row.querySelector("code").textContent = (en ? "type: " : "typ: ") + item.type[column];
  }
  filter();
  updateSheet();
});

// Section links create history entries that can have different languages and sheet styles.
addEventListener("popstate", () => {
  const lang = new URLSearchParams(location.search).get("lang") === "en" ? "en" : "cs";
  const restored = readStyle();
  if (lang === language && style.value === restored) return;
  style.value = restored;
  applyLanguage(lang);
});
