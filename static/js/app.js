"use strict";
const byId = id => document.getElementById(id);
const value = id => {
    const field = byId(id);
    if (!field.value.trim() || !field.checkValidity()) {
        field.focus();
        throw new Error("Revisa el campo " + field.labels[0].textContent + ".");
    }
    return field.value.trim();
};
function number(id) {
    const n = Number(value(id));
    if (!Number.isSafeInteger(n)) throw new Error("Ingresa una cantidad entera.");
    return n;
}
let timer;
function notify(message) {
    const panel = byId("toast");
    panel.textContent = message;
    panel.classList.add("on");
    clearTimeout(timer);
    timer = setTimeout(() => panel.classList.remove("on"), 5500);
}
async function api(path, method = "GET", payload) {
    const response = await fetch("/api/" + path, {
        method, cache: "no-store",
        headers: payload ? {"Content-Type":"application/json"} : {},
        body: payload ? JSON.stringify(payload) : undefined
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "Error HTTP " + response.status);
    return data;
}
function element(tag, text, cls) {
    const node = document.createElement(tag);
    if (text != null) node.textContent = text;
    if (cls) node.className = cls;
    return node;
}
function chips(id, items, empty) {
    byId(id).replaceChildren(...(items.length ? items : [empty]).map(s => element("span", s, "chip")));
}
function table(id, rows, empty, columns) {
    const body = byId(id);
    body.replaceChildren();
    if (!rows.length) {
        const row = body.insertRow();
        const cell = row.insertCell();
        cell.colSpan = columns;
        cell.textContent = empty;
    }
    for (const values of rows) {
        const row = body.insertRow();
        for (const v of values) {
            const cell = row.insertCell();
            if (v instanceof Node) cell.append(v);
            else cell.textContent = v;
        }
    }
}
function next(prefix, lot) {
    byId(prefix+"Id").textContent = lot ? lot.id_lote : "Sin lotes";
    byId(prefix+"Info").textContent = lot ? "Vence el " + lot.vencimiento : "Sin lotes activos con saldo.";
    const list = byId(prefix+"Dl");
    list.replaceChildren();
    if (!lot) return;
    for (const [label, val] of [["Medicamento",lot.id_medicamento],["Sede",lot.sede],["Disponibles",lot.cantidad+" u."],["Estado","Activo"]]) {
        const container = element("div");
        container.append(element("dt",label),element("dd",val));
        list.append(container);
    }
}
function drawNetwork(sedes, enlaces, aisladas) {
    const svg = byId("mapa");
    svg.replaceChildren();
    const height = Math.max(240, sedes.length*25);
    svg.setAttribute("viewBox","0 0 640 "+height);
    const positions = new Map(sedes.map((s,i) => {
        const angle = 2*Math.PI*i/sedes.length;
        return [s,[320+225*Math.cos(angle),height/2+(height/2-38)*Math.sin(angle)]];
    }));
    function shape(tag, attrs, text) {
        const node = document.createElementNS("http://www.w3.org/2000/svg",tag);
        for (const [k,v] of Object.entries(attrs)) node.setAttribute(k,v);
        if (text != null) node.textContent = text;
        svg.append(node);
    }
    for (const {origen,destino,activa} of enlaces) {
        const [x1,y1] = positions.get(origen), [x2,y2] = positions.get(destino);
        shape("line",{x1,y1,x2,y2,stroke:activa?"var(--mut)":"var(--bad)","stroke-width":2,"stroke-dasharray":activa?"none":"6 6"});
    }
    for (const [id,[x,y]] of positions) {
        shape("circle",{cx:x,cy:y,r:24,fill:"var(--sf)",stroke:"var(--acc)","stroke-dasharray":aisladas.includes(id)?"4 4":"none"});
        shape("text",{x,y:y+5,"text-anchor":"middle"},id);
    }
    chips("leyenda", [...enlaces.filter(e=>!e.activa).map(e=>"Bloqueado: "+e.origen+"–"+e.destino),...aisladas.map(s=>"Aislada: "+s)],sedes.length?"Todas las sedes tienen enlaces activos":"Sin sedes registradas");
}
async function refresh() {
    const s = await api("panel");
    table("medT",s.medicamentos.map(m=>[m.id_medicamento,m.denominacion]),"Sin medicamentos",2);
    table("loteT",s.lotes.map(l=>[l.id_lote,l.id_medicamento,l.sede,l.vencimiento,l.cantidad,element("span",l.activo?"Activo":"Inactivo","st "+(l.activo?"a":"i"))]),"Sin lotes",6);
    byId("lcount").textContent = s.lotes.length+" lotes";
    const queue = byId("queue");
    byId("pendientes").textContent = s.solicitudes.length + " pendientes";
    queue.replaceChildren();
    s.solicitudes.forEach((q,i)=>{
        const card = element("div",null,"q");
        card.append(element("small",i?"En espera":"Siguiente"),element("b",q.id),element("small","Sede "+q.sede+" · "+q.medicamento+" · "+q.cantidad+" u."));
        queue.append(card);
    });
    if (!s.solicitudes.length) queue.textContent = "Sin solicitudes pendientes.";
    [s.medicamentos.length,s.lotes.filter(l=>l.activo).length,s.solicitudes.length,s.alertas,s.aisladas.length].forEach((v,i)=>byId("k"+(i+1)).textContent=v);
    next("r0",s.proximo);
    next("r1",s.proximo);
    drawNetwork(s.sedes,s.enlaces,s.aisladas);
}
function go(id) {
    document.querySelectorAll("main section").forEach(s=>s.classList.toggle("on",s.id===id));
    document.querySelectorAll("nav button").forEach(b=>b.classList.toggle("on",b.dataset.t===id));
    window.scrollTo(0,0);
}
for (const b of document.querySelectorAll("[data-t], [data-go]")) b.onclick=()=>go(b.dataset.t || b.dataset.go);
function action(id,run) {
    const button=byId(id);
    button.onclick=async()=>{
        button.disabled=true;
        try { await run(); } catch(error) { notify(error.message); }
        finally { button.disabled=false; }
    };
}
async function change(path, data, message, method="POST") {
    const result=await api(path,method,data);
    notify(typeof message==="function" ? message(result) : message);
    for (const id of ["stRes","alRes","isoRes","recRes"]) byId(id).replaceChildren();
    try { await refresh(); } catch(error) { notify("Operación procesada. Error al actualizar: "+error.message); }
}
action("addMed",()=>change("medicamentos",{id_medicamento:value("mid"),denominacion:value("mden")},"Medicamento registrado."));
action("findMed",async()=>{
    byId("medRes").textContent="";
    const m=await api("medicamentos/"+encodeURIComponent(value("bid")));
    byId("medRes").textContent=m.id_medicamento+" · "+m.denominacion;
});
const hoy = new Date();
byId("lven").min = [hoy.getFullYear(), String(hoy.getMonth()+1).padStart(2,"0"), String(hoy.getDate()).padStart(2,"0")].join("-");
action("buscarLoteBtn",async()=>{
    const result = byId("loteEncontrado");
    result.textContent = "";
    const id = value("buscarLote");
    const {lote} = await api("lotes/buscar/"+encodeURIComponent(id));
    const campos = [
        ["ID del lote", lote.id_lote],
        ["Medicamento", lote.id_medicamento],
        ["Sede", lote.sede],
        ["Vencimiento", lote.vencimiento],
        ["Cantidad", lote.cantidad + " u."],
        ["Estado", lote.activo ? "Activo" : "Inactivo"]
    ];
    const ficha = document.createDocumentFragment();
    for (const [etiqueta, valor] of campos) {
        const campo = element("div");
        campo.append(element("dt", etiqueta), element("dd", valor));
        ficha.append(campo);
    }
    result.replaceChildren(ficha);
});
action("addLote",()=>change("lotes",{id_lote:value("lid"),id_medicamento:value("lmed"),sede:value("lsed"),vencimiento:value("lven"),cantidad:number("lcan")},"Lote registrado."));
action("nextBtn",async()=>next("r1",(await api("lotes/proximo")).lote));
for (const [id,activo] of [["actB",true],["desB",false]]) action(id,()=>change("lotes/"+encodeURIComponent(value("eid"))+"/estado",{activo},activo?"Lote activado.":"Lote desactivado.","PATCH"));
action("movB",()=>change("movimientos",{id_op:value("oid"),id_lote:value("olo"),delta:number("oca")},r=>"Movimiento registrado. Saldo: "+r.movimiento.saldo_anterior+" → "+r.movimiento.saldo_posterior));
action("stB",async()=>{
    byId("stRes").textContent="";
    const r=await api("stock?"+new URLSearchParams({medicamento:value("smed"),sede:value("ssed")}));
    byId("stRes").textContent=r.stock+" unidades";
});
action("alB",async()=>{
    byId("alRes").replaceChildren();
    const r=await api("alertas?umbral="+number("umb"));
    chips("alRes",r.alertas.map(a=>a.medicamento+" · "+a.sede+" · "+a.stock+" u."),"Sin alertas");
});
action("csvB",()=>window.location.assign("/exportar"));
action("encB",()=>change("solicitudes",{id:value("sid"),sede:value("ssd"),medicamento:value("smd"),cantidad:number("sca")},"Solicitud encolada."));
action("atB",()=>change("solicitudes/atender",null,r=>r.solicitud?"Solicitud atendida: "+r.solicitud.id:"Sin solicitudes pendientes."));
action("altaSede",()=>change("sedes",{id:value("nsd")},"Sede registrada."));
action("conectar",()=>change("red/conectar",{origen:value("co"),destino:value("cd")},"Sedes conectadas."));
action("bloquear",()=>change("red/bloquear",{origen:value("ba"),destino:value("bb")},r=>r.bloqueado?"Enlace bloqueado.":"El enlace ya estaba ausente."));
for (const tipo of ["bfs","dfs"]) action(tipo,async()=>{
    for (const id of ["bfs","dfs"]) {
        byId(id).setAttribute("aria-pressed",String(id===tipo));
        byId(id).className = id===tipo ? "btn k" : "btn o";
    }
    byId("recRes").replaceChildren();
    chips("recRes",(await api("red/"+tipo+"/"+encodeURIComponent(value("ro")))).recorrido,"Sin recorrido");
});
action("isoB",async()=>chips("isoRes",(await api("red/aisladas")).aisladas,"Sin sedes aisladas"));
refresh().catch(error=>notify("Error al cargar el inventario: "+error.message));
