// The source document is independent of the renderer and of the UI language.
// A history entry remembers only a local key. Shared URLs never contain user data.
const documentLabels = {
  cs: {
    open:"Otevřít YAML", save:"Uložit YAML", linear:"Uložit text B", list:"Koncepty",
    close:"Zavřít", restore:"Obnovit", remove:"Smazat", empty:"Žádné uložené koncepty.",
    local:"Koncept uložen v tomto prohlížeči", warning:"Koncept se neuložil. Stáhněte si soubor.",
    replace:"Nahradit rozpracovaný dokument? Zůstane uložený v Konceptech v tomto prohlížeči.",
    lose:"Koncept se neuložil. Pokračováním ztratíte změny. Přesto pokračovat?",
    forget:"Smazat místní kopii konceptu? Text v editoru zůstane beze změny.",
    fileError:"Soubor se nepodařilo otevřít. Vyberte soubor .yaml nebo .yml v UTF-8.",
    storageError:"Koncepty nejsou dostupné. Zkontrolujte úložiště prohlížeče.",
    hint:"Koncepty jsou uložené jen v tomto prohlížeči. Pro trvalou kopii si stáhněte soubor.",
    current:"Otevřený dokument", copy:"Stáhnout kopii aktuálního zápisu"
  },
  en: {
    open:"Open YAML", save:"Save YAML", linear:"Save B text", list:"Drafts",
    close:"Close", restore:"Restore", remove:"Delete", empty:"No saved drafts.",
    local:"Draft saved in this browser", warning:"Draft not saved. Download your file.",
    replace:"Replace the current document? It will remain in Drafts in this browser.",
    lose:"Draft not saved. Continuing will discard your changes. Continue anyway?",
    forget:"Delete this local draft? The text in the editor will stay unchanged.",
    fileError:"Could not open the file. Choose a UTF-8 .yaml or .yml file.",
    storageError:"Drafts unavailable. Check your browser storage.",
    hint:"Drafts are kept only in this browser. Download a file for a permanent copy.",
    current:"Current document", copy:"Download a copy of the current source"
  }
};

const draftPrefix = "horonotace:editor:v1:";
let draftKey = null, lastSnapshot = null, unsaved = false;
let fileName = "", bom = false, newline = "\n";
function sourceName(){
  return fileName || EX[exi].id + ".yaml";
}
function documentControls(){
  const t = documentLabels[lang];
  $("#openYaml").textContent = t.open;
  $("#saveYaml").textContent = syntax === "yaml" ? t.save : t.linear;
  $("#saveYaml").title = t.copy;
  $("#showDrafts").textContent = $("#draftTitle").textContent = t.list;
  $("#closeDrafts").textContent = t.close;
  $("#draftHint").textContent = t.hint;
  const status = $("#draftStatus");
  status.textContent = unsaved ? t.warning : draftKey ? t.local : "";
  status.classList.toggle("warning", unsaved);
  for(const button of document.querySelectorAll("#documents button")) button.disabled = loading;
  clockForm.controls();
}
// Some browsers drop history state on an immediate reload. Only resume a
// tab's fallback on reload, never when following a new example link.
const resumeKey = "horonotace:resume";
function resumeDraft(){
  if(restoreDraft(history.state?.draftKey)) return true;
  if(performance.getEntriesByType("navigation")[0]?.type !== "reload") return false;
  try { return restoreDraft(sessionStorage.getItem(resumeKey)); }
  catch { return false; }
}
function setDraft(key, raw){
  draftKey = key;
  lastSnapshot = raw;
  unsaved = false;
  try {
    if(key) sessionStorage.setItem(resumeKey, key);
    else sessionStorage.removeItem(resumeKey);
  } catch {}
  if(history.state?.draftKey !== key){
    try { history.replaceState({...history.state, draftKey:key}, ""); } catch {}
  }
  documentControls();
}
function snapshot(){
  const lines = {...drafts};
  if(syntax !== "yaml"){
    if($("#ed").value === initialLine) delete lines[syntax];
    else lines[syntax] = $("#ed").value;
  }
  return {example:EX[exi].id, fileName, bom, newline, syntax, lines,
          yaml:syntax === "yaml" ? $("#ed").value : yamlText, time:Date.now()};
}
function autosave(){
  const raw = JSON.stringify(snapshot());
  try {
    // Fork on concurrent changes instead of overwriting another tab's work.
    let key = draftKey;
    if(!key || localStorage.getItem(key) !== lastSnapshot)
      key = draftPrefix + crypto.getRandomValues(new Uint32Array(4)).join("-");
    localStorage.setItem(key, raw);
    setDraft(key, raw);
  } catch {
    unsaved = true;
    documentControls();
  }
}
function canReplace(){
  const t = documentLabels[lang];
  return unsaved ? confirm(t.lose) : !draftKey || confirm(t.replace);
}
function selectSource(){
  const select = $("#ex");
  select.querySelector('[value="file"]')?.remove();
  if(fileName) select.add(new Option(fileName, "file"));
  select.value = fileName ? "file" : exi;
}
function installSource(doc, key = null, raw = null){
  clockForm.reset();
  fileName = doc.fileName || "";
  bom = !!doc.bom;
  newline = doc.newline || "\n";
  exi = Math.max(0, EX.findIndex(e => e.id === doc.example));
  selectSource();
  $("#syntax").disabled = loading;
  syntax = $("#syntax").value = "yaml";
  drafts = doc.lines || {};
  $("#ed").value = doc.yaml;
  yamlText = $("#ed").value;
  setDraft(key, raw);
  if(doc.syntax && doc.syntax !== "yaml"){
    $("#syntax").value = doc.syntax;
    changeSyntax(false);
  } else update();
}
function restoreDraft(key){
  if(typeof key !== "string" || !key.startsWith(draftPrefix)) return false;
  try {
    const raw = localStorage.getItem(key);
    const doc = JSON.parse(raw);
    if(typeof doc?.yaml !== "string" || !["yaml","en","cs"].includes(doc.syntax)) return false;
    installSource(doc, key, raw);
    return true;
  } catch { return false; }
}
function showDrafts(){
  const t = documentLabels[lang], list = $("#draftList");
  list.replaceChildren();
  try {
    const entries = [];
    for(const key of Object.keys(localStorage).filter(k => k.startsWith(draftPrefix))){
      try {
        const doc = JSON.parse(localStorage.getItem(key));
        if(typeof doc?.yaml === "string") entries.push({key, doc});
      } catch {} // A damaged record must not hide other drafts.
    }
    for(const {key, doc} of entries.sort((a,b) => b.doc.time - a.doc.time)){
      const row = document.createElement("div"), name = document.createElement("span");
      const open = document.createElement("button"), remove = document.createElement("button");
      name.textContent = (doc.fileName || doc.example+".yaml") + " · " +
        new Date(doc.time).toLocaleString(lang);
      open.textContent = key === draftKey && !unsaved ? t.current : t.restore;
      open.disabled = key === draftKey && !unsaved;
      open.onclick = () => {
        if(!canReplace()) return;
        if(restoreDraft(key)) $("#draftDialog").close();
        else alert(t.storageError);
      };
      remove.textContent = t.remove;
      remove.onclick = () => {
        if(!confirm(t.forget)) return;
        try {
          localStorage.removeItem(key);
          if(key === draftKey){
            setDraft(null, null);
            unsaved = true;
            documentControls();
          }
          showDrafts();
        } catch { alert(t.storageError); }
      };
      row.append(name, open, remove);
      list.append(row);
    }
    if(!entries.length) list.textContent = t.empty;
  } catch { list.textContent = t.storageError; }
  if(!$("#draftDialog").open) $("#draftDialog").showModal();
}
async function openSource(file){
  if(!file || loading) return;
  let text;
  try {
    if(!/\.ya?ml$/i.test(file.name)) throw Error();
    text = new TextDecoder("utf-8", {fatal:true, ignoreBOM:true}).decode(await file.arrayBuffer());
    if(text.includes("\0")) throw Error();
  } catch { alert(documentLabels[lang].fileError); return; }
  if(loading || !canReplace()) return;
  const hasBom = text.startsWith("\uFEFF");
  installSource({fileName:file.name, bom:hasBom, newline:text.match(/\r\n?|\n/)?.[0],
                 yaml:hasBom ? text.slice(1) : text});
  autosave();
}
function saveSource(){
  const yaml = syntax === "yaml";
  const name = yaml ? sourceName() : sourceName().replace(/\.ya?ml$/i, "-B-"+syntax+".txt");
  const text = yaml ? (bom ? "\uFEFF" : "") + $("#ed").value.replaceAll("\n", newline) : $("#ed").value;
  saveFile(new Blob([text], {type:yaml ? "application/yaml;charset=utf-8" : "text/plain;charset=utf-8"}), name);
}
function setupDocuments(){
  $("#openYaml").onclick = () => $("#yamlFile").click();
  $("#yamlFile").onchange = e => {
    const file = e.target.files[0];
    e.target.value = "";
    openSource(file);
  };
  $("#saveYaml").onclick = saveSource;
  $("#showDrafts").onclick = showDrafts;
  $("#closeDrafts").onclick = () => $("#draftDialog").close();
  $("#ed").addEventListener("input", autosave);
  window.addEventListener("storage", e => {
    if(draftKey && (e.key === draftKey || e.key === null) && e.newValue !== lastSnapshot){
      // Another tab replaced or removed the saved copy. Protect the local text.
      unsaved = true;
      documentControls();
    }
  });
  window.addEventListener("beforeunload", e => {
    if(unsaved){ e.preventDefault(); e.returnValue = true; }
  });
  document.addEventListener("keydown", e => {
    if((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "s" && !e.altKey && !e.shiftKey){
      e.preventDefault();
      if(ready && !loading && !document.querySelector("dialog[open]")) saveSource();
    }
  });
}
