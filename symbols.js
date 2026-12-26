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

let language;
const translateCatalogue = setupSymbolPicker($("#catalogue"));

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
  catalogue:"Symbol catalogue", guideText:"Search in English or Czech. Select a symbol to open a new clock in the editor with the element type filled in.",
  find:"Find a symbol", group:"Group", all:"All", reset:"Clear filters", sheetLink:"Printable symbol sheet",
  sheetTitle:"Symbol sheet for print and slides", style:"Style", web:"Web", mono:"Black and white", colour:"Colour print",
  slides:"Slides", download:"Download SVG", back:"Back to the elevation", more:"Symbols in the specification · § 9"
}, lang => {
  language = lang;
  const en = lang === "en";
  document.title = en ? "Horonotace — elevations and symbols" : "Horonotace — elevace a symboly";
  $("#elevation").setAttribute("width", en ? "844.9" : "821.5");
  $("#elevation").setAttribute("href", "render/ukazka-jednoduchy"+(en?"-en":"")+".svg");
  pins.forEach((pin,i) => pin.setAttribute("aria-label", (i+1)+". "+steps[i].firstElementChild.textContent));
  translateCatalogue(lang);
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
