// Lazily load the desktop form engine into the editor's existing Pyodide FS.
// A missing resource must leave the YAML and linear editors usable.
async function loadFormEngine() {
  const paths = ["app/macos/core/model_yaml.py", "app/macos/core/source_edit.py",
    "app/macos/core/form.py", "spec/slovnik-typu.md", "tools/web_form.py"];
  // A stalled optional download must not leave the editor behind its loading screen.
  const signal = AbortSignal.timeout(15000);
  const files = await Promise.all(paths.map(async path => {
    const response = await fetch(path, {signal});
    if (!response.ok) throw Error(path);
    return response.text();
  }));
  py.FS.mkdirTree("/core");
  py.FS.mkdirTree("/spec");
  paths.forEach((path, i) => py.FS.writeFile("/" + path.replace("app/macos/", ""), files[i]));
  return py.runPython("import sys\nsys.path.insert(0, '/core')\nimport web_form\nweb_form.request");
}

function setupClockForm() {
  const section = $("#clockForm"), pane = section.closest(".pane"), toggle = $("#formToggle");
  const ed = $("#ed"), rows = $("#clockRows"), group = $("#clockGroup"), add = $("#addRecord");
  const dialog = $("#recordDialog"), form = $("#recordForm"), fields = $("#recordFields");
  const picker = $("#symbolDialog"), pick = $("#pickSymbol");
  const catalogueAvailable = typeof symbolCatalogue !== "undefined" && typeof setupSymbolPicker === "function";
  let translatePicker;
  const remove = $("#removeRecord"), errors = $("#recordErrors");
  const say = (cs,en) => lang === "cs" ? cs : en;
  const kinds = {
    hlavicka:["Popis hodin","Clock details"], konstrukce:["Konstrukce","Frame"],
    ustroji:["Ústrojí","Assemblies"], prvek:["Součásti","Elements"], hridel:["Hřídele","Arbors"],
    vazba:["Vazby","Links"], prstenec:["Prstence","Rings"], znacka:["Značky","Marks"],
    reference:["Prameny","References"]
  };
  const names = {
    hlavicka:["Popis hodin","Clock details"], konstrukce:["Konstrukce","Frame"],
    ustroji:["Ústrojí","Assembly"], prvek:["Součást","Element"], hridel:["Hřídel","Arbor"],
    vazba:["Vazba","Link"], prstenec:["Prstenec","Ring"], znacka:["Značka","Mark"],
    reference:["Pramen","Reference"]
  };
  const lists = {ustroji:"stroj/ustroji",prvek:"stroj/prvky",hridel:"stroj/hridele",
    vazba:"stroj/vazby",reference:"reference"};
  const labels = {
    horonotace:["Verze notace","Notation version"], nazev:["Název","Name"], autor:["Autor","Maker"],
    misto:["Místo","Place"], datace:["Datace","Date"], typ:["Typ","Type"], funkce:["Funkce","Functions"],
    inv:["Inventární číslo","Inventory number"], sbirka:["Sbírka","Collection"], wikidata:["Wikidata","Wikidata"],
    pozn:["Poznámka","Note"], material:["Materiál","Material"], prumer:["Průměr","Diameter"],
    pohled:["Pohled","View"], id:["Identifikátor","Identifier"], umisteni:["Umístění","Location"],
    pohon:["Pohon","Drive"], popis:["Popis","Description"], soubor:["Soubor","File"], jistota:["Jistota","Certainty"],
    doklad:["Doklad","Evidence"], role:["Úloha","Role"], ustroji:["Ústrojí","Assembly"], zuby:["Počet zubů","Teeth"],
    chody:["Počet chodů","Worm starts"], zuby_segmentu:["Zuby segmentu","Sector teeth"],
    "odkud/soubor":["Zdrojový soubor","Source file"], "odkud/prvek":["Zdrojová součást","Source element"],
    "kam/soubor":["Cílový soubor","Target file"], "kam/prvek":["Cílová součást","Target element"],
    zuby_nejistota:["Nejistota počtu zubů","Tooth count uncertainty"], ozubeni:["Ozubení","Toothing"],
    ulozeni:["Uložení","Mounting"], roztecny_prumer:["Roztečný průměr","Pitch diameter"],
    vnejsi_prumer:["Vnější průměr","Outer diameter"], delka:["Délka","Length"], zavity:["Závity","Coils"],
    otacky:["Otáčky","Turns"], lano:["Lano","Rope"], druh:["Druh","Kind"], perioda:["Perioda","Period"],
    kompenzace:["Kompenzace","Compensation"], ukazuje:["Ukazuje","Shows"], pocet:["Počet","Count"],
    poloha:["Poloha","Position"], "cte/stupnice":["Stupnice","Scale"], "cte/ukazatel":["Ukazatel","Pointer"],
    nastaveni:["Nastavení","Setting"], cil:["Cíl","Target"], sablona:["Šablona","Template"],
    nese:["Nesené součásti","Carried elements"], osa:["Osa","Axis"], unasec:["Unášeč","Carrier"],
    pohyb:["Pohyb","Motion"], smysl:["Smysl otáčení","Rotation sense"], smer:["Směr","Direction"],
    azimut:["Azimut","Azimuth"], vyska:["Výška","Height"], z:["Z","From"], do:["Do","To"],
    uhel:["Úhel","Angle"], pres:["Přes","Via"], prvek:["Součást","Element"], vnejsi:["Vnější průměr","Outer diameter"],
    vnitrni:["Vnitřní průměr","Inner diameter"], nosic:["Nosič","Carrier"], cislice:["Číslice","Numerals"],
    opakovani:["Opakování","Repeats"], cislovani:["Číslování","Numbering"], deleni:["Dělení","Division"],
    stupnice_zapadu:["Stupnice západu","Sunset scale"], nahore:["Nahoře","Top"], texty:["Nápisy","Inscriptions"],
    hranice:["Hranice","Boundaries"], vystrednost:["Výstřednost","Eccentricity"],
    vystrednost_uhel:["Úhel výstřednosti","Eccentricity angle"], apsidy:["Apsidy","Apsides"],
    znak:["Znak","Symbol"], hmatniky:["Hmatníky","Touch pins"], u:["U čísla","At number"],
    reference:["Pramen","Reference"]
  };
  const references = {
    ustroji:["ustroji"], nese:["prvek"], unasec:["hridel"], pres:["prvek"],
    z:["ustroji","prvek","hridel"], do:["ustroji","prvek","hridel"],
    prvek:["prvek"], nosic:["prvek"], "cte/stupnice":["prvek"], "cte/ukazatel":["prvek"]
  };
  const primary = ["nazev","typ","role","id","ustroji","zuby","nese","perioda","z","do","druh","pozn"];
  let engine, pending = false, model, source, ui, selectedPath, editing;
  const active = () => !section.hidden;
  function element(tag, text, cls) {
    const el = document.createElement(tag);
    if (text != null) el.textContent = text;
    if (cls) el.className = cls;
    return el;
  }
  function button(text, fn, cls) {
    const b = element("button",text,cls);
    b.type = "button";
    b.onclick = fn;
    return b;
  }
  function request(op, params={}) {
    return JSON.parse(engine(JSON.stringify({op,lang,text:ed.value,...params})));
  }
  function controls() {
    toggle.hidden = syntax !== "yaml";
    toggle.disabled = $("#newClock").disabled = pending || loading || !ready;
    toggle.textContent = pending ? say("Načítám…","Loading…") :
      active() ? say("Zobrazit YAML","Show YAML") : say("Formulář","Form");
    toggle.setAttribute("aria-expanded",String(active()));
    section.inert = loading;
  }
  function translate() {
    pick.hidden = !catalogueAvailable;
    pick.textContent = say("Z katalogu","From catalogue");
    pick.title = say("Přidat součást z katalogu","Add an element from the catalogue");
    $("#symbolTitle").textContent = say("Přidat součást","Add element");
    $("#closeSymbols").textContent = say("Zavřít","Close");
    $("#findLabel").textContent = say("Hledat symbol","Find a symbol");
    $("#groupLabel").textContent = say("Skupina","Group");
    $("#group option").textContent = say("Všechny","All");
    $("#reset").textContent = say("Zrušit filtr","Clear filters");
    $("#symbolGuide").textContent = say("Jak číst elevaci ↗","How to read an elevation ↗");
    $("#symbolGuide").href = "symbols.html?lang="+lang;
    $("#newClock").textContent = say("Nové hodiny","New clock");
    section.setAttribute("aria-label",say("Formulář hodin","Clock form"));
    group.setAttribute("aria-label",say("Část formuláře","Form section"));
    controls();
  }
  function close() {
    section.hidden = true;
    pane.classList.remove("form-active");
    controls();
    refreshSource?.();
    partLinks.syncMode();
  }
  function reset() {
    source = model = selectedPath = null;
    $("#formError").textContent = "";
    group.replaceChildren();
    rows.replaceChildren();
  }
  function open() {
    pane.classList.add("form-active");
    section.hidden = false;
    refresh();
    if (active()) partLinks.syncMode();
  }
  async function start({create = false, editId, symbol} = {}) {
    if (!ready || loading || pending) return;
    $("#formError").textContent = "";
    pending = true;
    controls();
    const id = requestId, original = ed.value, language = lang, mode = syntax;
    try {
      engine ??= await loadFormEngine();
      if (requestId !== id || ed.value !== original || language !== lang || mode !== syntax) return;
      if (symbol) {
        // A public catalogue link starts an independent clock. Save only on Apply.
        const result = request("new", {name:say("Moje hodiny","My clock")});
        if (!result.text) throw Error("Cannot start a new clock");
        layer = "C";
        applyTabs();
        installSource({yaml:result.text, fileName:say("moje-hodiny.yaml","my-clock.yaml")});
        open();
        if (active()) {
          group.value = "prvek";
          group.onchange();
          addSymbol(symbol);
        }
      } else if (create) newClock();
      else {
        const id = partLinks.current();
        if (editId && id !== editId) return;
        selectedPath = null;
        open();
        if (id && locate(id)) {
          if (editId) edit(selected());
        } else mark();
      }
    } catch (error) {
      console.error(error);
      close();
      $("#formError").textContent = say("Formulář se nepodařilo načíst. Zkuste to znovu.",
        "Could not load the form. Try again.");
    } finally { pending = false; controls(); }
  }
  $("#newClock").onclick = () => start({create:true});
  toggle.onclick = () => {
    if (!active()) return start();
    const id = selected()?.values.id;
    close();
    if (id) partLinks.go(id);
  };
  function selected() {
    return model?.records?.find(row => row.path === selectedPath);
  }
  function highlight() {
    if (active()) partLinks.highlight(selected()?.values.id);
  }
  function locate(id) {
    if (!active() || !model || loading) return false;
    const row = model.records.find(item => item.values.id === id);
    if (!row) return false;
    selectedPath = row.path;
    group.value = row.kind;
    draw();
    const item = rows.querySelector(".current button");
    item?.focus({preventScroll:true});
    item?.scrollIntoView({block:"nearest"});
    return true;
  }
  function refresh() {
    if (!ready || loading) return;
    controls();
    if (!active()) {
      $("#formError").textContent = "";
      return;
    }
    if (syntax !== "yaml") return close();
    if (source === ed.value && ui === lang && model) return;
    let result;
    try { result = request("inspect"); } catch (e) { console.error(e); }
    if (!result?.records?.length) {
      close();
      $("#formError").textContent = say("Zkontrolujte zápis YAML a znovu otevřete formulář.",
        "Check the YAML and reopen the form.");
      return;
    }
    source = ed.value;
    ui = lang;
    model = result;
    $("#formHeading").textContent = say("Formulář","Form")+" · YAML "+(model.english?"EN":"CS");
    $("#formError").textContent = "";
    const current = group.value || (model.records.some(row => row.kind === "prvek") ? "prvek" : "hlavicka");
    group.replaceChildren();
    for (const [kind,label] of Object.entries(kinds)) {
      const count = model.records.filter(row => row.kind === kind).length;
      if (!count && !lists[kind]) continue;
      group.add(new Option(say(...label) + (kind in lists || count>1 ? " · "+count : ""),kind));
    }
    group.value = Array.from(group.options).some(o=>o.value===current) ? current : "prvek";
    draw();
  }
  function summary(row) {
    const v = row.values;
    const field = model.fields[row.kind].find(f=>f.key==="typ" || f.key==="druh");
    const type = v.typ || v.druh;
    const role = model.fields[row.kind].find(f=>f.key==="role");
    const describe = (spec, value) => spec && Object.hasOwn(spec.labels, value) ? spec.labels[value] : value;
    const detail = [describe(field,type),describe(role,v.role),v.ustroji,v.nese,v.perioda,v.datace,v.material];
    if (v.zuby) detail.unshift(v.zuby + say(" zubů"," teeth"));
    if (row.kind==="prstenec" || row.kind==="znacka") {
      const parent = model.records.find(r => row.path.startsWith(r.path+"/") && r.kind==="prvek");
      detail.unshift(parent?.values.id);
    }
    return {title:v.nazev || v.id || v.reference || [v.z,v.do].filter(Boolean).join(" → ") ||
        (v.u ? "№ "+v.u : say(...names[row.kind])),
      detail:[v.nazev && v.id,...detail].filter(Boolean).join(" · ")};
  }
  function draw() {
    const kind = group.value;
    add.hidden = !lists[kind];
    add.textContent = say("+ Přidat","+ Add");
    const records = model.records.filter(r => r.kind === kind);
    rows.replaceChildren();
    if (!records.length) rows.append(element("p",say("Zatím tu nic není. Začněte tlačítkem Přidat.",
        "Nothing here yet. Choose Add to get started.")));
    for (const row of records) {
      const box = element("div",null,"clock-row");
      box.dataset.path = row.path;
      const {title,detail} = summary(row);
      const pick = button("",() => {
        if (!row.values.id) return edit(row);
        selectedPath = row.path;
        mark();
        highlight();
      },"pick-record");
      pick.append(element("strong",title));
      if (detail) pick.append(element("span",detail));
      const change = button(say("Upravit","Edit"),()=>edit(row));
      change.setAttribute("aria-label",change.textContent+" · "+title);
      box.append(pick,change);
      const canAddRing = row.kind==="prvek" && (["cifernik","dial"].includes(row.values.typ) ||
        row.values.sablona || model.records.some(r=>r.path.startsWith(row.path+"/prstence/")));
      if (canAddRing || row.kind==="prstenec") {
        const ring = canAddRing;
        box.append(button(ring ? say("+ Prstenec","+ Ring") : say("+ Značka","+ Mark"),
          ()=>edit({kind:ring?"prstenec":"znacka",path:row.path+(ring?"/prstence":"/znacky"),values:{}},true)));
      }
      rows.append(box);
    }
    mark();
  }
  function mark() {
    for (const row of rows.children) {
      const current = !!selectedPath && row.dataset.path === selectedPath;
      row.classList.toggle("current",current);
      row.querySelector("button")?.setAttribute("aria-current",String(current));
    }
  }
  group.onchange = () => {
    selectedPath = null;
    draw();
    rows.scrollTop = 0;
    highlight();
  };
  add.onclick = () => edit({kind:group.value, path:lists[group.value], values:{}},true);

  function addSymbol(item) {
    // The interface and the source can use different languages.
    const typ = item.type[model.english ? 1 : 0];
    edit({kind:"prvek", path:lists.prvek, values:{typ}}, true);
  }
  function showPicker() {
    translatePicker ??= setupSymbolPicker(picker, item => {
      picker.close();
      addSymbol(item);
    });
    translatePicker(lang);
    picker.showModal();
    $("#entries").scrollTop = 0;
  }
  pick.onclick = showPicker;
  $("#closeSymbols").onclick = () => picker.close();
  $("#nSymbols").onclick = async event => {
    if (!catalogueAvailable || syntax !== "yaml" || !ready ||
        event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (pending || loading) return;
    if (!active()) await start();
    if (active()) showPicker();
  };

  function inputFor(spec, initial) {
    const {key,type,required} = spec;
    const label = element("div",null,"record-field");
    if (["pozn","popis","texty","reference","nese"].includes(key)) label.classList.add("wide");
    const caption = (labels[key] ? say(...labels[key]) : spec.sourceKey) + (required && key !== "id" ? " *" : "");
    const titleLabel = element("label",caption);
    label.append(titleLabel);
    if (spec.help) label.title = spec.help;
    const targets = references[key];
    const options = targets ? model.records.filter(r=>targets.includes(r.kind)).map(r=>r.values.id).filter(Boolean)
                            : spec.options;
    const multi = type === "array";
    const custom = options.length && !targets && !spec.closed && !multi;
    const text = element(["pozn","texty","popis"].includes(key) || initial.includes("\n") ? "textarea" : "input");
    text.value = initial;
    text.autocomplete = "off";
    text.spellcheck = false;
    if (key === "id") text.placeholder = say("Automaticky","Automatic");
    else if (multi) text.placeholder = say("Oddělte čárkou","Separate with commas");
    else if (type === "object") text.placeholder = say("klíč = text, jeden pár na řádek","key = text, one per line");
    else if (key === "perioda") text.placeholder = "1 h";
    if (type === "integer" || type === "number") text.inputMode = type==="integer" ? "numeric" : "decimal";
    const select = element("select");
    select.add(new Option(multi ? say("+ Připojit","+ Append") : "—",""));
    for (const value of options) {
      const title = type==="boolean" ? (value==="true"?say("Ano","Yes"):say("Ne","No")) :
          Object.hasOwn(spec.labels,value) ? spec.labels[value] : value;
      select.add(new Option(title,value));
    }
    const useList = !multi && (options.length || targets);
    if (useList) {
      if (initial && !options.includes(initial)) select.add(new Option(initial, initial));
      if (custom) select.add(new Option(say("Jiná hodnota…","Other value…"),"__other__"));
      select.value = initial;
      label.append(select);
      if (custom) {
        text.hidden = true;
        text.setAttribute("aria-label",caption);
        select.onchange = () => {
          text.hidden = select.selectedIndex !== select.options.length - 1;
          if (!text.hidden) text.focus();
        };
        label.append(text);
      }
    } else {
      label.append(text);
      if (multi && options.length) {
        select.setAttribute("aria-label",say("Připojit","Append")+" · "+caption);
        select.onchange = () => {
          const values = text.value.split(",").map(s=>s.replace(/^[ \t]+|[ \t]+$/g,"")).filter(Boolean);
          if (select.value && !values.includes(select.value)) values.push(select.value);
          text.value = values.join(", ");
          select.value = "";
        };
        label.append(select);
      }
    }
    const control = useList ? select : text;
    titleLabel.htmlFor = control.id = "field-" + key.replace("/", "-");
    control.name = key;
    control.required = required && key !== "id";
    const read = () => {
      const value = useList && (!custom || text.hidden) ? select.value : text.value;
      return type==="number" ? value.replace(",",".") : value;
    };
    return {label,control,read};
  }

  function begin(title,create=false) {
    $("#recordTitle").textContent = title;
    $("#cancelRecord").textContent = say("Zrušit","Cancel");
    $("#applyRecord").textContent = create ? say("Vytvořit","Create") : say("Použít","Apply");
    remove.textContent = say("Odstranit","Remove");
    remove.hidden = true;
    errors.textContent = "";
    fields.replaceChildren();
    form.oninput = () => { errors.textContent = ""; };
    editing = {text:ed.value,lang};
  }
  function showDialog() {
    dialog.showModal();
    fields.querySelector("input:not([hidden]),select,textarea")?.focus();
    fields.scrollTop = 0;
  }
  function cancel() {
    dialog.close();
  }
  $("#cancelRecord").onclick = cancel;
  function showIssues(result) {
    if (result?.issues?.length) {
      errors.textContent = result.issues.map(issue=>issue.path+" · "+issue.message).join("\n");
      return true;
    }
    if (!result || typeof result.text !== "string") {
      errors.textContent = result?.message || say("Změnu nelze bezpečně zapsat. Zkontrolujte YAML.",
        "Cannot apply this change safely. Check the YAML.");
      return true;
    }
    return false;
  }
  function submit(action) {
    if (editing.text !== ed.value || editing.lang !== lang || loading) {
      errors.textContent = say("Dokument se změnil. Otevřete formulář znovu.","Document changed. Reopen the form.");
      return;
    }
    try { action(); } catch (error) { console.error(error); showIssues(null); }
  }
  function newClock() {
    begin(say("Nové hodiny","New clock"),true);
    const name=element("input"), starter=element("select");
    name.name="name";
    name.required=true;
    name.value=say("Moje hodiny","My clock");
    starter.name="starter";
    starter.add(new Option(say("Kolo a pastorek","Wheel and pinion"),"pair"));
    starter.add(new Option(say("Prázdný stroj","Empty movement"),"blank"));
    function field(parent, caption, input) {
      const label=element("label",null,parent===fields?"wide":"");
      label.append(element("span",caption),input);
      parent.append(label);
    }
    field(fields,say("Název hodin","Clock name"),name);
    field(fields,say("Výchozí model","Starting model"),starter);
    const pair = element("div",null,"pair-fields wide");
    const counts = ["wheel","pinion"].map((key,i)=>{
      const input=element("input");
      input.type="number"; input.min="1"; input.max=String(Number.MAX_SAFE_INTEGER); input.step="1"; input.required=true;
      input.name=key; input.value=i?"12":"60";
      field(pair,i?say("Zuby pastorku","Pinion teeth"):say("Zuby kola","Wheel teeth"),input);
      return input;
    });
    const ratio = element("p",null,"wide");
    pair.append(ratio);
    fields.append(pair);
    function describe() {
      pair.hidden=starter.value!=="pair";
      for (const input of counts) input.disabled=pair.hidden;
      ratio.textContent=counts.every(i=>i.validity.valid) ?
        say("Kolo se otočí jednou za hodinu. Otáčky pastorku za hodinu","The wheel turns once an hour. Pinion turns per hour")
        + " · " + (counts[0].value/counts[1].value).toLocaleString(lang) : "";
    }
    for (const input of [starter,...counts]) input.oninput=describe;
    describe();
    form.onsubmit = event => {
      event.preventDefault();
      submit(()=>{
        if (!name.value.trim()) {
          errors.textContent = say("Zadejte název hodin.","Enter a clock name.");
          name.focus();
          return;
        }
        const result=request("new",{name:name.value.trim(),teeth:pair.hidden ? null : counts.map(i=>i.valueAsNumber)});
        if (showIssues(result) || !canReplace()) return;
        dialog.close();
        meshes.value="";
        layer="C";
        applyTabs();
        const slug = name.value.normalize("NFD").replace(/\p{M}/gu,"").toLowerCase()
          .replace(/[^a-z0-9]+/g,"-").slice(0,80).replace(/^-|-$/g,"");
        installSource({yaml:result.text,fileName:(slug || say("moje-hodiny","my-clock"))+".yaml"});
        autosave();
        open();
        group.value=pair.hidden?"ustroji":"prvek";
        group.onchange();
      });
    };
    showDialog();
    name.select();
  }

  function edit(row,create=false) {
    const {kind,path,values} = row;
    begin((create?say("Přidat","Add"):say("Upravit","Edit"))+" · "+say(...names[kind]));
    const more = element("details",null,"wide");
    more.append(element("summary",say("Další vlastnosti","More properties")));
    const additional = element("div",null,"extra-fields");
    more.append(additional);
    const changes = [];
    const specs = model.fields[kind];
    const order = spec => primary.includes(spec.key) ? primary.indexOf(spec.key) : primary.length;
    for (const spec of [...specs].sort((a,b)=>order(a)-order(b))) {
      const original=values[spec.key] ?? "";
      const {label,read}=inputFor(spec,original);
      const common = spec.required || primary.includes(spec.key) || Object.hasOwn(values,spec.key);
      (common?fields:additional).append(label);
      changes.push({key:spec.key,read,initial:create ? "" : read()});
    }
    if (additional.children.length) fields.append(more);
    if (specs.some(s=>s.key==="id")) {
      fields.append(element("p",say("Prázdný identifikátor se vytvoří automaticky. Přejmenováním se upraví i odkazy.",
        "Leave the identifier blank to generate one. Renaming also updates references."),"wide"));
    }
    function apply(action) {
      const patch = {};
      for (const {key,read,initial} of changes) if (read() !== initial) patch[key]=read();
      if (action==="save" && !create && !Object.keys(patch).length) return cancel();
      const result=request("edit",{change:{action,path,values:patch}});
      if (showIssues(result)) return;
      dialog.close();
      ed.value=yamlText=result.text;
      autosave();
      selectedPath=action==="remove"?null:result.path;
      update();
      const current = selected();
      if (current && group.value!==current.kind) {
        group.value=current.kind;
        draw();
      }
      rows.querySelector(".current")?.scrollIntoView({block:"nearest"});
    }
    remove.hidden=create || ["hlavicka","konstrukce"].includes(kind);
    remove.onclick=()=>{
      if (confirm(say("Odstranit položku?","Remove record?")+" "+summary(row).title)) submit(()=>apply("remove"));
    };
    form.onsubmit=event=>{
      event.preventDefault();
      submit(()=>apply("save"));
    };
    showDialog();
  }
  return {reset, controls, refresh, translate, locate, highlight, close, active,
    fromCatalogue:symbol=>start({symbol}), show:()=>start(), editPart:editId=>start({editId})};
}
