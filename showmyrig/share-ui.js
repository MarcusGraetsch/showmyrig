/* Share Studio: use a separate projection, never hide private DOM for export. */
const shareState={selected:new Set(),config:Object.create(null),edges:new Set(),boundary:false,reviewed:false,group:"",page:0};
function shareChange(mutate){mutate();shareState.reviewed=false;render()}
function shareObjectConfig(id){if(!Object.hasOwn(shareState.config,id))shareState.config[id]={fields:[],attributeKeys:[],label:""};return shareState.config[id]}
function shareSetObjects(ids,enabled){shareChange(()=>{for(const id of ids){if(enabled)shareState.selected.add(id);else {shareState.selected.delete(id);delete shareState.config[id]}}shareState.edges.clear()})}
function sharePreset(name){
  const ids=ShareCore.presetIds(filtered(scoped()),name);
  shareChange(()=>{shareState.selected=new Set(ids);shareState.config=Object.create(null);shareState.edges.clear();shareState.boundary=false;shareState.group="";shareState.page=0});
}
function checkbox(label,checked,change,disabled=false){
  const input=h("input",{type:"checkbox",onchange:e=>change(e.target.checked)});
  input.checked=checked;input.disabled=disabled;
  return h("label",{class:"share-check"},input,h("span",{},label));
}
function downloadBlob(name,contents,type){
  const url=URL.createObjectURL(new Blob([contents],{type}));
  const link=h("a",{href:url,download:name});document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),2000);
}
function getProjection(){
  return ShareCore.project(D,{ids:[...shareState.selected],objects:shareState.config,edgeIndexes:[...shareState.edges],boundary:shareState.boundary});
}
function allowedShareEdges(){
  return D.edges.map((e,i)=>({e,i})).filter(({e})=>{const a=shareState.selected.has(e.source),b=shareState.selected.has(e.target);return a&&b||(shareState.boundary&&(a||b))});
}
function shareStudio(){
  const available=filtered(scoped()).filter(o=>!shareState.group||o.group===shareState.group).filter(o=>o.type!=="boundary");
  const pages=Math.max(1,Math.ceil(available.length/30));shareState.page=Math.min(shareState.page,pages-1);
  const items=available.slice(shareState.page*30,(shareState.page+1)*30);
  const model=getProjection();const es=allowedShareEdges();
  const groupSelect=h("select",{"aria-label":"Share object category",onchange:e=>{shareState.group=e.target.value;shareState.page=0;render()}},h("option",{value:""},"All categories"),GROUPS.map(g=>h("option",{value:g[0]},g[1])));
  groupSelect.value=shareState.group;
  const rows=items.map(o=>{
    const yes=shareState.selected.has(o.id),c=shareObjectConfig(o.id);
    const fields=["name","version","status","purpose"];
    const metadata=fields.map(k=>checkbox(k==="name"?"Original name":k,c.fields.includes(k),v=>shareChange(()=>{c.fields=v?[...c.fields,k]:c.fields.filter(x=>x!==k)}),!yes));
    const attrs=Object.keys(o.attributes||{}).sort().map(k=>checkbox(k,c.attributeKeys.includes(k),v=>shareChange(()=>{c.attributeKeys=v?[...c.attributeKeys,k]:c.attributeKeys.filter(x=>x!==k)}),!yes));
    const alias=h("input",{type:"text",placeholder:"Optional public alias (safe label)",value:c.label,"aria-label":"Public alias for "+o.name,onchange:e=>shareChange(()=>{c.label=e.target.value})});alias.disabled=!yes;
    const details=h("details",{},h("summary",{},"Optional details ("+(c.fields.length+c.attributeKeys.length)+")"),h("div",{class:"share-opts"},metadata,attrs),h("div",{class:"muted"},"Selected strings may contain identifiable information. Review the export."));
    return h("div",{class:"share-object"+(yes?" picked":"")},h("div",{class:"share-row"},checkbox(o.name,yes,v=>shareSetObjects([o.id],v)),badge(o.type),h("small",{class:"muted"},o.snapshot)),yes?h("div",{class:"share-obj-details"},alias,details):null);
  });
  const prev=btn("Previous",()=>{shareState.page--;render()}),next=btn("Next",()=>{shareState.page++;render()});prev.disabled=shareState.page===0;next.disabled=shareState.page>=pages-1;
  const edgeRows=es.map(({e,i})=>{
    const a=shareState.selected.has(e.source),b=shareState.selected.has(e.target);
    return h("div",{class:"share-object"},checkbox((a?byId.get(e.source).name:"Outside scope")+" → "+(a&&b?relationLabel(e.type):"generic boundary")+" → "+(b?byId.get(e.target).name:"Outside scope"),shareState.edges.has(i),v=>shareChange(()=>{if(v)shareState.edges.add(i);else shareState.edges.delete(i)})));
  });
  const review=checkbox("I have reviewed the selected labels, attributes and exact export JSON.",shareState.reviewed,v=>{shareState.reviewed=v;render()},model.objects.length===0);
  const downloadJSON=btn("Download shared JSON",()=>{if(!shareState.reviewed||getProjection().objects.length===0)return;downloadBlob("showmyrig-shared.json",JSON.stringify(getProjection(),null,2),"application/json")});
  const downloadHTML=btn("Download standalone HTML",()=>{
    if(!shareState.reviewed||getProjection().objects.length===0)return;
    const safeHead=`<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'none'; base-uri 'none'; form-action 'none'"><title>ShowMyRig · Shared architecture</title>`+$("app-style").outerHTML+`</head>`;
    const parts={head:safeHead,shell:$("app-shell").outerHTML,core:$("share-core").textContent,runtime:$("explorer-runtime").textContent};
    downloadBlob("showmyrig-shared.html",ShareCore.htmlForShare(getProjection(),parts),"text/html;charset=utf-8");
  },"primary");
  downloadHTML.disabled=downloadJSON.disabled=!shareState.reviewed||model.objects.length===0;
  const presets=panel("Selection starters","Replace your draft selection using the current source and search filters. No original labels, fields, relationships or boundary links are included by a starter.",
    h("div",{class:"controls"},btn("Infrastructure only",()=>sharePreset("infrastructure")),btn("Agent stack only",()=>sharePreset("agents")),btn("Workflow objects only",()=>sharePreset("workflows"))),
    h("small",{class:"muted"},"Review the resulting selection, add explicit relationships and choose which metadata to reveal before exporting."));
  const p1=panel("1. Choose components","Only checked objects are exported. Snapshot and search filters help locate objects; they do not silently change the selection.",
      h("div",{class:"subrow"},groupSelect,h("span",{class:"muted"},available.length+" matching objects · "+shareState.selected.size+" selected in total")),
      h("div",{class:"controls"},btn("Select matching objects",()=>shareSetObjects(available.map(o=>o.id),true)),btn("Remove matching objects",()=>shareSetObjects(available.map(o=>o.id),false)),btn("Clear all",()=>shareChange(()=>{shareState.selected.clear();shareState.edges.clear();shareState.config=Object.create(null)}))),
      strip("By default, each chosen object gets a new ID, a generic type-based name and an anonymized source. To reveal its real name or other fields, choose them individually.",true),
      h("div",{class:"share-list"},rows.length?rows:empty("No matching objects","Adjust the source, search or category filters.")),
      h("div",{class:"pager"},"Page "+(shareState.page+1)+" / "+pages,prev,next));
  const p2=panel("2. Choose relationships","Changes to object selection clear relationship selections. Internal and optional boundary links are explicitly opt-in.",
    checkbox("Allow anonymous boundary links to unshared objects",shareState.boundary,v=>shareChange(()=>{shareState.boundary=v;shareState.edges.clear()})),
    h("div",{class:"controls"},btn("Include all internal links",()=>shareChange(()=>{for(const {e,i} of es)if(shareState.selected.has(e.source)&&shareState.selected.has(e.target))shareState.edges.add(i)})),btn("Clear relationships",()=>shareChange(()=>shareState.edges.clear()))),
    h("div",{class:"share-list"},edgeRows.length?edgeRows:empty("No eligible relationships","Select connected objects first.")));
  const p3=panel("3. Review the exact shared model","This is a new document, not a filtered copy of the private one. No private totals, original IDs, evidence, findings, BOM or timestamps are copied.",
    h("div",{class:"metric-grid share-metrics"},metric("Shared objects",model.objects.length,"Including optional generic boundary"),metric("Shared links",model.edges.length,"Explicitly selected"),metric("Shared sources",model.snapshots.length,"New aliases only")),
    simpleTable(["Public label","Type","Source","Revealed metadata"],model.objects.map(o=>[o.name,typeLabel(o.type),o.snapshot,[o.version,o.status,o.purpose,...Object.entries(o.attributes).map(([k,v])=>k+": "+v)].filter(Boolean).join(" · ")||"None"])),
    h("details",{},h("summary",{},"Inspect exact outgoing JSON"),h("pre",{class:"json-preview"},JSON.stringify(model,null,2))),
    strip("Review manually before distribution. Original labels and selected metadata may reveal details about other objects. This feature is not a DLP or anonymization guarantee."),
    review,h("div",{class:"controls"},downloadHTML,downloadJSON));
  return [hero("Share Studio","Create an independent, minimal architecture snapshot to share with someone else."),presets,p1,p2,p3];
}
