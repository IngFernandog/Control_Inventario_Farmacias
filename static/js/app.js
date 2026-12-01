/**
 * Comunicación común con Flask y manejadores de vistas.
 * Responsable: Marciano
 */

//  UTILIDAD COMÚN DE MENSAJES Y HTTP (para todo el equipo) 

function mostrarEstado(texto, tipo = "info") {
    const panel = document.getElementById("panel-mensajes");
    if (!panel) return;
    panel.textContent = texto;
    panel.className = `mensaje mensaje-${tipo}`;
}


async function apiFetch(url, metodo = "GET", cuerpo = null) {
    const opciones = {
        method: metodo,
        headers: { "Content-Type": "application/json" },
    };

    if (cuerpo !== null) {
        opciones.body = JSON.stringify(cuerpo);
    }

    try {
        const respuesta = await fetch(url, opciones);
        let datos = {};
        try {
            datos = await respuesta.json();
        } catch {
            datos = {};
        }

        if (!respuesta.ok) {
            const detalle = datos.error || datos.mensaje || `Error HTTP ${respuesta.status}`;
            mostrarEstado(`[${respuesta.status}] ${detalle}`, "error");
            return { ok: false, status: respuesta.status, datos };
        }

        return { ok: true, status: respuesta.status, datos };
    } catch (err) {
        mostrarEstado("No se pudo conectar con el servidor Flask.", "error");
        return { ok: false, status: 0, datos: { error: err.message } };
    }
}

// CATÁLOGO (M1) 

function initCatalogoM1() {
    const formAlta = document.getElementById("form-med-alta");
    const formBuscar = document.getElementById("form-med-buscar");
    const salida = document.getElementById("resultado-med");

    if (formAlta) {
        formAlta.addEventListener("submit", async (e) => {
            e.preventDefault();
            const id_medicamento = document.getElementById("input-med-id").value.trim();
            const denominacion = document.getElementById("input-med-nombre").value.trim();

            const res = await apiFetch("/api/medicamentos", "POST", {
                id_medicamento,
                denominacion,
            });

            if (res.ok) {
                mostrarEstado(`Medicamento ${id_medicamento} registrado.`, "exito");
                if (salida) salida.textContent = JSON.stringify(res.datos);
                formAlta.reset();
            }
        });
    }

    if (formBuscar) {
        formBuscar.addEventListener("submit", async (e) => {
            e.preventDefault();
            const id = document.getElementById("input-med-buscar-id").value.trim();
            if (!id) return;

            const res = await apiFetch(`/api/medicamentos/${encodeURIComponent(id)}`, "GET");
            if (res.ok) {
                mostrarEstado(`Medicamento ${id} encontrado.`, "exito");
                if (salida) {
                    salida.textContent = `${res.datos.id_medicamento} - ${res.datos.denominacion}`;
                }
            } else if (salida) {
                salida.textContent = "Sin resultados.";
            }
        });
    }
}

// BLOQUE: SOLICITUDES (FIFO) 

function initSolicitudes() {
    const formEncolar = document.getElementById("form-solicitud-encolar");
    const btnAtender = document.getElementById("btn-solicitud-atender");
    const salida = document.getElementById("resultado-solicitud");

    if (formEncolar) {
        formEncolar.addEventListener("submit", async (e) => {
            e.preventDefault();
            const payload = {
                id: document.getElementById("input-sol-id").value.trim(),
                sede: document.getElementById("input-sol-sede").value.trim(),
                medicamento: document.getElementById("input-sol-med").value.trim(),
                cantidad: Number(document.getElementById("input-sol-cant").value),
            };

            const res = await apiFetch("/api/solicitudes", "POST", payload);
            if (res.ok) {
                mostrarEstado(`Solicitud ${payload.id} encolada.`, "exito");
                if (salida) salida.textContent = `Encolada: ${payload.id}`;
                formEncolar.reset();
            }
        });
    }

    if (btnAtender) {
        btnAtender.addEventListener("click", async () => {
            const res = await apiFetch("/api/solicitudes/atender", "POST");
            if (res.ok) {
                if (!res.datos.solicitud) {
                    mostrarEstado("No hay solicitudes pendientes en la cola.", "info");
                    if (salida) salida.textContent = "Cola vacía.";
                } else {
                    const s = res.datos.solicitud;
                    mostrarEstado(`Solicitud ${s.id} atendida (FIFO).`, "exito");
                    if (salida) {
                        salida.textContent = `Atendida: ${s.id} | Sede: ${s.sede} | Med: ${s.medicamento} (${s.cantidad})`;
                    }
                }
            }
        });
    }
}

// BLOQUE: RED DE SEDES (BFS, DFS, BLOQUEO, AISLADAS) 

function initRedSedes() {
    const btnBfs = document.getElementById("btn-red-bfs");
    const btnDfs = document.getElementById("btn-red-dfs");
    const formBloquear = document.getElementById("form-red-bloquear");
    const btnAisladas = document.getElementById("btn-red-aisladas");
    const salidaRecorrido = document.getElementById("resultado-red-recorrido");
    const salidaAisladas = document.getElementById("resultado-red-aisladas");

    async function ejecutarRecorrido(tipo) {
        const sede = document.getElementById("input-red-origen").value.trim();
        if (!sede) {
            mostrarEstado("Ingresa una sede de origen.", "error");
            return;
        }
        const res = await apiFetch(`/api/red/${tipo}/${encodeURIComponent(sede)}`, "GET");
        if (res.ok) {
            const ruta = (res.datos.recorrido || []).join(" -> ");
            mostrarEstado(`${tipo.toUpperCase()} desde ${sede} completado.`, "exito");
            if (salidaRecorrido) salidaRecorrido.textContent = `${tipo.toUpperCase()}: ${ruta}`;
        }
    }

    if (btnBfs) btnBfs.addEventListener("click", () => ejecutarRecorrido("bfs"));
    if (btnDfs) btnDfs.addEventListener("click", () => ejecutarRecorrido("dfs"));

    if (formBloquear) {
        formBloquear.addEventListener("submit", async (e) => {
            e.preventDefault();
            const origen = document.getElementById("input-red-bloq-a").value.trim();
            const destino = document.getElementById("input-red-bloq-b").value.trim();

            const res = await apiFetch("/api/red/bloquear", "POST", { origen, destino });
            if (res.ok) {
                const msg = res.datos.bloqueado
                    ? `Enlace ${origen} <-> ${destino} bloqueado.`
                    : `No existía enlace entre ${origen} y ${destino}.`;
                mostrarEstado(msg, res.datos.bloqueado ? "exito" : "info");
                formBloquear.reset();
            }
        });
    }

    if (btnAisladas) {
        btnAisladas.addEventListener("click", async () => {
            const res = await apiFetch("/api/red/aisladas", "GET");
            if (res.ok) {
                const lista = res.datos.aisladas || [];
                const texto = lista.length > 0 ? lista.join(", ") : "Ninguna sede aislada.";
                mostrarEstado("Consulta de sedes aisladas actualizada.", "exito");
                if (salidaAisladas) salidaAisladas.textContent = texto;
            }
        });
    }
}


// LOTES (Harold): GET /api/lotes -> {lotes: [...]}, ya en orden AVL.
function initLotes() {
    const form = document.getElementById("form-lote-alta");
    const boton = document.getElementById("btn-lotes-listar");
    const tabla = document.getElementById("tabla-lotes");
    const estado = document.getElementById("estado-lotes");
    if (!form || !boton || !tabla || !estado) return;

    async function listar() {
        boton.disabled = true;
        estado.textContent = "Consultando lotes…";
        try {
            const res = await apiFetch("/api/lotes");
            if (!res.ok) {
                estado.textContent = "No se pudo actualizar el listado. Intenta nuevamente.";
                return;
            }
            if (!res.datos || !Array.isArray(res.datos.lotes)) {
                mostrarEstado("La respuesta del listado de lotes no es válida.", "error");
                estado.textContent = "No se pudo actualizar el listado.";
                return;
            }
            tabla.replaceChildren();
            for (const lote of res.datos.lotes) {
                const fila = document.createElement("tr");
                for (const valor of [lote.id_lote, lote.id_medicamento, lote.sede,
                        lote.vencimiento, lote.cantidad, lote.activo ? "Activo" : "Inactivo"]) {
                    const celda = document.createElement("td");
                    celda.textContent = String(valor);
                    fila.appendChild(celda);
                }
                tabla.appendChild(fila);
            }
            estado.textContent = res.datos.lotes.length
                ? `${res.datos.lotes.length} lotes, ordenados mediante AVL.`
                : "No hay lotes registrados.";
        } finally {
            boton.disabled = false;
        }
    }

    boton.addEventListener("click", listar);
    form.addEventListener("submit", async (e) => {
        e.preventDefault();
        if (!form.reportValidity()) return;
        const campos = new FormData(form);
        const cantidad = Number(campos.get("cantidad"));
        if (!Number.isSafeInteger(cantidad) || cantidad < 0) {
            mostrarEstado("La cantidad debe ser un entero no negativo.", "error");
            return;
        }
        const payload = {
            id_lote: campos.get("id_lote").trim(),
            id_medicamento: campos.get("id_medicamento").trim(),
            sede: campos.get("sede").trim(),
            vencimiento: campos.get("vencimiento"),
            cantidad,
        };
        const enviar = form.querySelector('button[type="submit"]');
        enviar.disabled = true;
        try {
            const res = await apiFetch("/api/lotes", "POST", payload);
            if (res.ok) {
                mostrarEstado(`Lote ${payload.id_lote} registrado.`, "exito");
                form.reset();
                document.dispatchEvent(new Event("lote:actualizado"));
                await listar();
            }
        } finally {
            enviar.disabled = false;
        }
    });
}

// VENCIMIENTOS (Inmundo): consulta HeapVencimientos.proximo().
function initVencimientos() {
    const boton = document.getElementById("btn-lote-proximo");
    const estado = document.getElementById("estado-proximo");
    const detalle = document.getElementById("detalle-proximo");
    if (!boton || !estado || !detalle) return;

    async function consultar() {
        boton.disabled = true;
        estado.className = "estado-seccion";
        estado.textContent = "Consultando el inventario…";
        detalle.hidden = true;
        try {
            const res = await apiFetch("/api/lotes/proximo");
            if (!res.ok) {
                estado.textContent = "No se pudo consultar el próximo vencimiento.";
                return;
            }

            const lote = res.datos && res.datos.lote;
            if (!lote) {
                estado.classList.add("estado-vacio");
                estado.textContent = "No hay lotes activos con unidades disponibles.";
                mostrarEstado("Consulta de vencimientos actualizada.", "info");
                return;
            }

            const valores = {
                "proximo-id": lote.id_lote,
                "proximo-medicamento": lote.id_medicamento,
                "proximo-sede": lote.sede,
                "proximo-fecha": lote.vencimiento,
                "proximo-cantidad": lote.cantidad,
            };
            for (const [id, valor] of Object.entries(valores)) {
                const campo = document.getElementById(id);
                if (campo) campo.textContent = String(valor);
            }
            detalle.hidden = false;
            estado.classList.add("estado-ok");
            estado.textContent = "Próximo lote elegible: " + lote.id_lote + ".";
            mostrarEstado("Próximo vencimiento actualizado.", "exito");
        } finally {
            boton.disabled = false;
        }
    }

    boton.addEventListener("click", consultar);
    document.addEventListener("lote:actualizado", consultar);
    void consultar();
}

// GESTIÓN DE MOVIMIENTOS, STOCK Y ALERTAS (Garrido / Fernandito)
function initMovimientosStockAlertas() {
    const formMov = document.getElementById("form-movimiento");
    const formStock = document.getElementById("form-stock");
    const formAlertas = document.getElementById("form-alertas");

    const salidaMov = document.getElementById("resultado-movimiento");
    const salidaStock = document.getElementById("resultado-stock");
    const salidaAlertas = document.getElementById("resultado-alertas");

    if (formMov) {
        formMov.addEventListener("submit", async (e) => {
            e.preventDefault();
            const payload = {
                id_op: document.getElementById("input-mov-op").value.trim(),
                id_lote: document.getElementById("input-mov-lote").value.trim(),
                delta: Number(document.getElementById("input-mov-delta").value)
            };

            const res = await apiFetch("/api/movimientos", "POST", payload);
            if (res.ok) {
                mostrarEstado(`Movimiento ${payload.id_op} registrado con éxito.`, "exito");
                const mov = res.datos.movimiento;
                if (salidaMov) {
                    salidaMov.textContent = `Operación: ${mov.id_op} | Lote: ${mov.id_lote} | Saldo Anterior: ${mov.saldo_anterior} -> Nuevo Saldo: ${mov.saldo_posterior}`;
                }
                formMov.reset();
            }
        });
    }

    if (formStock) {
        formStock.addEventListener("submit", async (e) => {
            e.preventDefault();
            const medicamento = document.getElementById("input-stock-med").value.trim();
            const sede = document.getElementById("input-stock-sede").value.trim();

            const res = await apiFetch(`/api/stock?medicamento=${encodeURIComponent(medicamento)}&sede=${encodeURIComponent(sede)}`, "GET");
            if (res.ok) {
                mostrarEstado(`Stock consultado para ${medicamento} en sede ${sede}.`, "exito");
                if (salidaStock) {
                    salidaStock.textContent = `Stock disponible: ${res.datos.stock} unidades.`;
                }
            }
        });
    }

    if (formAlertas) {
        formAlertas.addEventListener("submit", async (e) => {
            e.preventDefault();
            const umbral = document.getElementById("input-alerta-umbral").value.trim();

            const res = await apiFetch(`/api/alertas?umbral=${encodeURIComponent(umbral)}`, "GET");
            if (res.ok) {
                const alertas = res.datos.alertas || [];
                mostrarEstado(`Se encontraron ${alertas.length} alertas con umbral <= ${umbral}.`, "exito");
                if (salidaAlertas) {
                    if (alertas.length === 0) {
                        salidaAlertas.textContent = "No hay alertas de stock bajo.";
                    } else {
                        let html = "<ul>";
                        for (const a of alertas) {
                            html += `<li>Medicamento: <strong>${a.medicamento}</strong> | Sede: <strong>${a.sede}</strong> | Saldo: ${a.stock}</li>`;
                        }
                        html += "</ul>";
                        salidaAlertas.innerHTML = html;
                    }
                }
            }
        });
    }
}

document.addEventListener("DOMContentLoaded", () => {
    initLotes();
    initCatalogoM1();
    initSolicitudes();
    initRedSedes();
    initVencimientos();
    initMovimientosStockAlertas(); 
});
