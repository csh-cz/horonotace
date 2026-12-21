// Keep the textarea as the source of truth for native selection, files and diagnostics.
// This lightweight scanner tolerates incomplete input. PyYAML remains the validator.
function yamlLines(text) {
  let quote = "", block = null;
  return text.split("\n").map(line => {
    const indent = line.match(/^ */)[0].length;
    const tokens = [];
    function add(start, end, kind) {
      tokens.push({start, end, kind, value:line.slice(start,end)});
    }
    const literal = block !== null && (!line.trim() || indent > block);
    if (literal) {
      add(0,line.length,"string");
      return {line,indent,tokens,literal};
    }
    block = null;
    let i = 0;
    while (i < line.length) {
      const start = i, ch = line[i];
      if (!quote && /\s/.test(ch)) { i++; continue; }
      if (!quote && ch === "#" && (!i || /\s/.test(line[i-1]))) {
        add(i,line.length,"comment");
        break;
      }
      if (quote || ch === '"' || ch === "'") {
        if (!quote) quote = line[i++];
        while (i < line.length) {
          const c = line[i++];
          if (c === "\\" && quote === '"') { if (i < line.length) i++; }
          else if (c === quote) {
            if (c === "'" && line[i] === "'") i++;
            else { quote = ""; break; }
          }
        }
        add(start,i,!quote && /^\s*:/.test(line.slice(i)) ? "key" : "string");
      } else if ("{}[],:".includes(ch) || (ch === "-" && (!line[i+1] || /\s/.test(line[i+1])))) {
        add(start,++i,"symbol");
      } else {
        while (i < line.length && !/[\s{}\[\],:]/.test(line[i])) i++;
        const word = line.slice(start,i);
        let kind = "plain";
        if (/^\s*:(?=\s|$|[\[\{])/.test(line.slice(i))) kind = "key";
        else if (/^[>|][+\-\d]*$/.test(word) && /^[ ]*(?:#.*)?$/.test(line.slice(i))) {
          block = indent + (tokens[0]?.value === "-" ? 2 : 0);
          kind = "symbol";
        } else if (/^[&*!]/.test(word)) kind = "alias";
        else if (/^(?:true|false|null|yes|no|on|off|~)$/i.test(word)) kind = "literal";
        else if (/^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(word)) kind = "number";
        add(start,i,kind);
      }
    }
    return {line,indent,tokens,literal};
  });
}

function yamlLanguage(lines, schemas) {
  // A real root key takes precedence over the optional schema comment.
  let hint, depth = 0, rootFlow = false;
  for (const {line,indent,tokens,literal} of lines) {
    if (literal) continue;
    if (/^#\s*yaml-language-server:.*horonotace(\.en)?\.schema\.json/.test(line))
      hint = line.includes(".en.schema.json") ? "en" : "cs";
    for (const token of tokens) {
      if (token.value === "{" || token.value === "[") {
        if (!depth) rootFlow = !indent && token === tokens[0] && token.value === "{";
        depth++;
      } else if (token.value === "}" || token.value === "]") {
        depth = Math.max(0,depth-1);
      } else if (token.kind === "key" && (depth ? rootFlow && depth === 1 : !indent)) {
        const key = token.value.replace(/^['"]|['"]$/g,"");
        for (const code of ["cs","en"])
          if (Object.hasOwn(schemas[code].properties,key) &&
              !Object.hasOwn(schemas[code === "cs" ? "en" : "cs"].properties,key)) return code;
      }
    }
  }
  return hint;
}

// Walk only the prefix up to the caret. Indented mappings and inline flow
// collections both use the same schema properties, items and local references.
function yamlChoices(lines, row, column, schema) {
  const resolve = s => s?.$ref ? schema.$defs[s.$ref.split("/").pop()] : s;
  const blocks = [], flow = [];
  let scope, field, valueMode;
  for (let i=0; i<=row; i++) {
    const {indent,tokens,literal} = lines[i];
    const current = i === row;
    if (literal || tokens[0]?.kind === "comment" || !tokens.length && !current) {
      if (current) return [];
      continue;
    }
    if (!flow.length) {
      const level = current ? Math.min(column,indent) : indent;
      while (blocks.length && blocks.at(-1).indent >= level) blocks.pop();
      scope = blocks.length ? blocks.at(-1).child : schema;
      field = null;
      valueMode = false;
    }
    let depth = indent;
    for (const token of tokens) {
      const {start,end,kind,value} = token;
      if (current && start >= column || kind === "comment") break;
      if (current && end > column) break;
      if (value === "-" && !flow.length) {
        scope = resolve(scope?.items);
        blocks.push({indent,child:scope});
        depth += 2;
      } else if (kind === "key") {
        const name = value.replace(/^['"]|['"]$/g,"");
        field = resolve(scope?.properties?.[name]);
      } else if (value === ":") {
        valueMode = true;
        if (!flow.length) blocks.push({indent:depth,child:field});
      } else if (value === "{" || value === "[") {
        flow.push({scope,field,valueMode});
        scope = valueMode ? field : scope;
        valueMode = value === "[";
        field = valueMode ? resolve(scope?.items) : null;
      } else if (value === "," && flow.length) {
        valueMode = !!scope?.items;
        field = resolve(scope?.items);
      } else if ((value === "}" || value === "]") && flow.length) {
        ({scope,field,valueMode} = flow.pop());
      }
    }
  }
  if (valueMode) {
    const values = field?.enum || (field?.type === "boolean" ? ["true","false"] : field?.examples || []);
    return values.filter(v => typeof v === "string" && /^[\w-]+$/.test(v))
      .map(word => ({word,insert:word}));
  }
  const item = resolve(scope?.items);
  return Object.keys((item || scope)?.properties || {}).map(word => ({
    word, insert:(item ? "- " : "") + word + ": "
  }));
}

function setupYamlEditor(ed, schemas) {
  const paint = document.querySelector("#yamlPaint"), numbers = document.querySelector("#lineNumbers");
  const button = document.querySelector("#suggestYaml"), menu = document.querySelector("#yamlMenu");
  const labels = {
    cs:["Doplnit","Nabídnout klíče a hodnoty YAML (Ctrl+mezerník)","Návrhy YAML"],
    en:["Suggest","Suggest YAML keys and values (Ctrl+Space)","YAML suggestions"]
  };
  let lines, language, lastText, active = -1, choices = [], range;
  const hide = () => {
    menu.hidden = true;
    ed.removeAttribute("aria-activedescendant");
    button.setAttribute("aria-expanded","false");
    active = -1;
  };
  function align() {
    // Match the usable area even when scrollbars take up layout space.
    paint.style.width = ed.clientWidth+"px";
    paint.style.height = numbers.style.height = ed.clientHeight+"px";
    paint.scrollTop = numbers.scrollTop = ed.scrollTop;
    paint.scrollLeft = ed.scrollLeft;
  }
  function refresh() {
    const yaml = syntax === "yaml";
    button.hidden = !yaml;
    ed.parentElement.classList.toggle("yaml",yaml);
    const [name,hint,list] = labels[lang];
    button.title = hint;
    menu.setAttribute("aria-label",list);
    if (!yaml) { hide(); lastText = null; return; }
    if (ed.value !== lastText) {
      hide();
      lastText = ed.value;
      lines = yamlLines(lastText);
      language = yamlLanguage(lines,schemas);
      numbers.textContent = lines.map((_,i)=>i+1).join("\n");
      paint.innerHTML = lines.map(({line,tokens})=>{
        let html = "", pos = 0;
        for (const {kind,start,end,value} of tokens) {
          if (kind === "plain") continue;
          html += esc(line.slice(pos,start)) + '<span class="y-'+kind+'">'+esc(value)+'</span>';
          pos = end;
        }
        return html + esc(line.slice(pos));
      }).join("\n") + "\u200b";
    }
    button.textContent = name + " · " + (language?.toUpperCase() || "CS/EN");
    align();
  }
  function replace(start,end,text) {
    hide();
    ed.focus({preventScroll:true});
    ed.setSelectionRange(start,end);
    // Keep completion and indentation in the browser's native undo history.
    if (!document.execCommand("insertText",false,text)) {
      ed.setRangeText(text,start,end,"end");
      ed.dispatchEvent(new Event("input",{bubbles:true}));
    }
  }
  function position() {
    if (menu.hidden) return;
    const rect = ed.getBoundingClientRect(), css = getComputedStyle(ed);
    const height = parseFloat(css.lineHeight);
    const ctx = document.createElement("canvas").getContext("2d");
    ctx.font = css.fontSize+" "+css.fontFamily;
    const x = rect.left+parseFloat(css.paddingLeft)+ctx.measureText(range.before).width-ed.scrollLeft;
    const y = rect.top+parseFloat(css.paddingTop)+range.row*height-ed.scrollTop;
    const above = y+height+menu.offsetHeight > innerHeight-8 && y > menu.offsetHeight;
    menu.style.left = Math.max(6,Math.min(x,innerWidth-menu.offsetWidth-6))+"px";
    menu.style.top = Math.max(6,Math.min(above ? y-menu.offsetHeight : y+height,innerHeight-menu.offsetHeight-6))+"px";
  }
  function select(index) {
    const items = menu.children;
    if (active >= 0) items[active].setAttribute("aria-selected","false");
    active = (index+items.length)%items.length;
    const item = items[active];
    item.setAttribute("aria-selected","true");
    ed.setAttribute("aria-activedescendant",item.id);
    const top = item.offsetTop, bottom = top + item.offsetHeight;
    if (top < menu.scrollTop) menu.scrollTop = top;
    else if (bottom > menu.scrollTop + menu.clientHeight) menu.scrollTop = bottom - menu.clientHeight;
  }
  function accept(index) {
    const {start,end} = range;
    const {word,insert} = choices[index];
    replace(start,end,/^\s*:/.test(ed.value.slice(end)) ? word : insert);
  }
  function suggest(explicit) {
    hide();
    if (syntax !== "yaml" || ed.disabled || ed.selectionStart !== ed.selectionEnd) return;
    const caret = ed.selectionStart, prefix = ed.value.slice(0,caret).split("\n");
    const row = prefix.length-1, before = prefix[row];
    const {line,tokens,literal} = lines[row];
    if (literal || tokens.some(t=>t.start<before.length && t.end>=before.length &&
        ["comment","string","alias"].includes(t.kind))) return;
    const part = before.match(/[\w-]*$/)[0], column = before.length-part.length;
    if ((!explicit && !part) || !/(?:^\s*|[\[{: ,]\s*)$/.test(before.slice(0,column))) return;
    const end = caret+line.slice(before.length).match(/[\w-]*/)[0].length;
    const available = language ? [language] : ["cs","en"];
    choices = available.flatMap(code=>yamlChoices(lines,row,column,schemas[code]))
      .filter(({word},i,all)=>word.startsWith(part) && all.findIndex(c=>c.word===word)===i);
    if (!choices.length || (!explicit && choices.length === 1 && choices[0].insert === part)) return;
    range = {start:caret-part.length,end,row,before};
    menu.replaceChildren();
    choices.forEach(({word},i)=>{
      const item = document.createElement("li");
      item.id = "yaml-option-"+i;
      item.setAttribute("role","option");
      item.textContent = word;
      item.onmousedown = e=>e.preventDefault();
      item.onclick = ()=>accept(i);
      menu.append(item);
    });
    menu.hidden = false;
    button.setAttribute("aria-expanded","true");
    position();
    select(0);
  }
  button.onclick = ()=>{ ed.focus(); suggest(true); };
  ed.addEventListener("input",e=>{
    refresh();
    if (!e.isComposing && e.inputType==="insertText" && /^[\w-]$/.test(e.data || "")) suggest(false);
  });
  ed.addEventListener("keydown",e=>{
    if (syntax !== "yaml" || e.isComposing) return;
    if (e.ctrlKey && e.code==="Space") { e.preventDefault(); suggest(true); return; }
    if (!menu.hidden) {
      if (["ArrowUp","ArrowDown","Escape","Enter","Tab"].includes(e.key) && !e.shiftKey) {
        e.preventDefault();
        if (e.key==="Escape") hide();
        else if (e.key==="ArrowUp" || e.key==="ArrowDown") select(active+(e.key==="ArrowUp" ? -1 : 1));
        else accept(active);
        return;
      }
      hide();
    }
    if (e.ctrlKey || e.metaKey || e.altKey || e.key!=="Enter") return;
    const start = ed.selectionStart, prefix = ed.value.slice(0,start).split("\n");
    const {tokens,literal} = lines[prefix.length-1];
    let before = prefix.at(-1);
    const comment = tokens.find(t=>t.kind==="comment");
    if (comment) before = before.slice(0,comment.start);
    let pad = before.match(/^ */)[0];
    if (!literal && /^ *-\s/.test(before)) pad += "  ";
    if (!literal && /(?:[:\[{]|[|>][+-]?)\s*$/.test(before)) pad += "  ";
    e.preventDefault();
    replace(start,ed.selectionEnd,"\n"+pad);
  });
  ed.addEventListener("scroll",()=>{ align(); position(); });
  ed.addEventListener("blur",hide);
  ed.addEventListener("pointerdown",hide);
  window.addEventListener("resize",hide);
  window.addEventListener("scroll",hide);
  new ResizeObserver(()=>{align();position();}).observe(ed);
  return refresh;
}
