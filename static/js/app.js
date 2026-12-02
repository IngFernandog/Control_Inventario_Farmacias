/**
 * Comunicación común con Flask y manejadores de vistas.
 * Responsable: Marciano
 */

// Utilidad común de mensajes y HTTP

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

            return {
                ok: false,
                status: respuesta.status,
                datos
            };
        }

        return {
            ok: true,
            status: respuesta.status,
            datos
        };

    } catch (err) {
        mostrarEstado("No se pudo conectar con el servidor Flask.", "error");

        return {
            ok: false,
            status: 0,
            datos: { error: err.message }
        };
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
                denominacion
            });

            if (res.ok) {
                mostrarEstado(`Medicamento ${id_medicamento} registrado.`, "exito");

                if (salida) {
                    salida.textContent = `${res.datos.id_medicamento} - ${res.datos.denominacion}`;
                }

                formAlta.reset();
            }
        });
    }

    if (formBuscar) {
        formBuscar.addEventListener("submit", async (e) => {
            e.preventDefault();

            const id = document.getElementById("input-med-buscar-id").value.trim();

            if (!id) return;

            const res = await apiFetch(
                `/api/medicamentos/${encodeURIComponent(id)}`
            );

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


// SOLICITUDES (FIFO)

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
                cantidad: Number(document.getElementById("input-sol-cant").value)
            };

            const res = await apiFetch("/api/solicitudes", "POST", payload);

            if (res.ok) {
                mostrarEstado(`Solicitud ${payload.id} encolada.`, "exito");

                if (salida) {
                    salida.textContent = `Encolada: ${payload.id}`;
                }

                formEncolar.reset();
            }
        });
    }

    if (btnAtender) {
        btnAtender.addEventListener("click", async () => {
            btnAtender.disabled = true;

            try {
                const res = await apiFetch("/api/solicitudes/atender", "POST");

                if (res.ok) {
                    if (!res.datos.solicitud) {
                        mostrarEstado("No hay solicitudes pendientes en la cola.", "info");

                        if (salida) {
                            salida.textContent = "Cola vacía.";
                        }

                    } else {
                        const s = res.datos.solicitud;

                        mostrarEstado(`Solicitud ${s.id} atendida (FIFO).`, "exito");

                        if (salida) {
                            salida.textContent = `Atendida: ${s.id} | Sede: ${s.sede} | Med: ${s.medicamento} (${s.cantidad})`;
                        }
                    }
                }

            } finally {
                btnAtender.disabled = false;
            }
        });
    }
}


// RED DE SEDES (BFS, DFS, BLOQUEO Y AISLADAS)

function initRedSedes() {
    const btnBfs = document.getElementById("btn-red-bfs");
    const btnDfs = document.getElementById("btn-red-dfs");
    const formBloquear = document.getElementById("form-red-bloquear");
    const btnAisladas = document.getElementById("btn-red-aisladas");

    const salidaRecorrido = document.getElementById("resultado-red-recorrido");
    const salidaAisladas = document.getElementById("resultado-red-aisladas");

    let ultimoRecorrido = null;
    let aisladasConsultadas = false;

    async function ejecutarRecorrido(
        tipo,
        sede = document.getElementById("input-red-origen").value.trim(),
        avisar = true
    ) {
        if (!sede) {
            mostrarEstado("Ingresa una sede de origen.", "error");
            return;
        }

        const res = await apiFetch(
            `/api/red/${tipo}/${encodeURIComponent(sede)}`
        );

        if (res.ok) {
            const ruta = (res.datos.recorrido || []).join(" → ");

            ultimoRecorrido = { tipo, sede };

            if (avisar) {
                mostrarEstado(`${tipo.toUpperCase()} desde ${sede} completado.`, "exito");
            }

            if (salidaRecorrido) {
                salidaRecorrido.textContent = `${tipo.toUpperCase()} desde ${sede}: ${ruta}`;
            }

        } else if (salidaRecorrido) {
            ultimoRecorrido = null;
            salidaRecorrido.textContent = "No se pudo consultar el recorrido.";
        }
    }

    async function consultarAisladas(avisar = true) {
        const res = await apiFetch("/api/red/aisladas");

        if (res.ok) {
            const lista = res.datos.aisladas || [];

            const texto = lista.length > 0
                ? lista.join(", ")
                : "Ninguna sede aislada.";

            aisladasConsultadas = true;

            if (avisar) {
                mostrarEstado("Consulta de sedes aisladas actualizada.", "exito");
            }

            if (salidaAisladas) {
                salidaAisladas.textContent = texto;
            }

        } else if (salidaAisladas) {
            salidaAisladas.textContent = "No se pudo consultar las sedes aisladas.";
        }
    }

    async function actualizarRed() {
        if (ultimoRecorrido) {
            await ejecutarRecorrido(
                ultimoRecorrido.tipo,
                ultimoRecorrido.sede,
                false
            );
        }

        if (aisladasConsultadas) {
            await consultarAisladas(false);
        }
    }

    if (btnBfs) {
        btnBfs.addEventListener("click", () => ejecutarRecorrido("bfs"));
    }

    if (btnDfs) {
        btnDfs.addEventListener("click", () => ejecutarRecorrido("dfs"));
    }

    if (btnAisladas) {
        btnAisladas.addEventListener("click", () => consultarAisladas());
    }

    if (formBloquear) {
        formBloquear.addEventListener("submit", async (e) => {
            e.preventDefault();

            const origen = document.getElementById("input-red-bloq-a").value.trim();
            const destino = document.getElementById("input-red-bloq-b").value.trim();

            const boton = formBloquear.querySelector('button[type="submit"]');

            boton.disabled = true;

            try {
                const res = await apiFetch("/api/red/bloquear", "POST", {
                    origen,
                    destino
                });

                if (res.ok) {
                    const msg = res.datos.bloqueado
                        ? `Enlace ${origen} ↔ ${destino} bloqueado.`
                        : `No existía enlace entre ${origen} y ${destino}.`;

                    mostrarEstado(msg, res.datos.bloqueado ? "exito" : "info");

                    formBloquear.reset();

                    if (res.datos.bloqueado) {
                        await actualizarRed();
                    }
                }

            } finally {
                boton.disabled = false;
            }
        });
    }

    // Actualización tras registrar o conectar sedes.

    document.addEventListener("red:actualizada", actualizarRed);
}


// LOTES (Harold): listado ordenado mediante AVL.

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
                estado.textContent = "No se pudo actualizar el listado.";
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

                const valores = [
                    lote.id_lote,
                    lote.id_medicamento,
                    lote.sede,
                    lote.vencimiento,
                    lote.cantidad,
                    lote.activo ? "Activo" : "Inactivo"
                ];

                for (const [indice, valor] of valores.entries()) {
                    const celda = document.createElement("td");

                    celda.textContent = String(valor);

                    if (indice === 4 && lote.cantidad === 0) {
                        celda.classList.add("cantidad-cero");
                    }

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

    document.addEventListener("lote:actualizado", listar);

    void listar();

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
            cantidad
        };

        const enviar = form.querySelector('button[type="submit"]');

        enviar.disabled = true;

        try {
            const res = await apiFetch("/api/lotes", "POST", payload);

            if (res.ok) {
                mostrarEstado(`Lote ${payload.id_lote} registrado.`, "exito");

                form.reset();

                document.dispatchEvent(new Event("lote:actualizado"));
            }

        } finally {
            enviar.disabled = false;
        }
    });
}


// VENCIMIENTOS (Inmundo): consulta mediante Min-Heap.

function initVencimientos() {
    const boton = document.getElementById("btn-lote-proximo");
    const estado = document.getElementById("estado-proximo");
    const detalle = document.getElementById("detalle-proximo");

    if (!boton || !estado || !detalle) return;

    async function consultar(avisar = true) {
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

                if (avisar) {
                    mostrarEstado("Consulta de vencimientos actualizada.", "info");
                }

                return;
            }

            const valores = {
                "proximo-id": lote.id_lote,
                "proximo-medicamento": lote.id_medicamento,
                "proximo-sede": lote.sede,
                "proximo-fecha": lote.vencimiento,
                "proximo-cantidad": lote.cantidad
            };

            for (const [id, valor] of Object.entries(valores)) {
                const campo = document.getElementById(id);

                if (campo) {
                    campo.textContent = String(valor);
                }
            }

            detalle.hidden = false;

            estado.classList.add("estado-ok");
            estado.textContent = "Próximo lote elegible: " + lote.id_lote + ".";

            if (avisar) {
                mostrarEstado("Próximo vencimiento actualizado.", "exito");
            }

        } finally {
            boton.disabled = false;
        }
    }

    boton.addEventListener("click", () => consultar());

    document.addEventListener("lote:actualizado", () => consultar(false));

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

    let ultimoStock = null;
    let ultimoUmbral = null;


    // Consulta de stock por medicamento y sede.

    async function consultarStock(medicamento, sede, avisar = true) {
        const res = await apiFetch(
            `/api/stock?medicamento=${encodeURIComponent(medicamento)}&sede=${encodeURIComponent(sede)}`
        );

        if (res.ok) {
            ultimoStock = { medicamento, sede };

            if (avisar) {
                mostrarEstado(`Stock consultado para ${medicamento} en sede ${sede}.`, "exito");
            }

            salidaStock.textContent = `${medicamento} | Sede ${sede}: ${res.datos.stock} unidades disponibles.`;

        } else {
            ultimoStock = null;
            salidaStock.textContent = "No se pudo consultar el stock.";
        }
    }


    // Consulta de alertas según el umbral.

    async function consultarAlertas(umbral, avisar = true) {
        const res = await apiFetch(
            `/api/alertas?umbral=${encodeURIComponent(umbral)}`
        );

        if (!res.ok) {
            ultimoUmbral = null;
            salidaAlertas.textContent = "No se pudieron consultar las alertas.";
            return;
        }

        ultimoUmbral = umbral;

        const alertas = res.datos.alertas || [];

        if (avisar) {
            mostrarEstado(`Se encontraron ${alertas.length} alertas con umbral <= ${umbral}.`, "exito");
        }

        salidaAlertas.replaceChildren();

        if (alertas.length === 0) {
            salidaAlertas.textContent = "No hay alertas de stock bajo.";

        } else {
            const lista = document.createElement("ul");

            for (const a of alertas) {
                const item = document.createElement("li");

                item.textContent = `${a.medicamento} | Sede ${a.sede} | Saldo: ${a.stock}`;

                lista.appendChild(item);
            }

            salidaAlertas.appendChild(lista);
        }
    }


    // Registro de entradas y salidas.

    if (formMov) {
        formMov.addEventListener("submit", async (e) => {
            e.preventDefault();

            const payload = {
                id_op: document.getElementById("input-mov-op").value.trim(),
                id_lote: document.getElementById("input-mov-lote").value.trim(),
                delta: Number(document.getElementById("input-mov-delta").value)
            };

            if (!Number.isSafeInteger(payload.delta) || payload.delta === 0) {
                mostrarEstado("La cantidad debe ser un entero distinto de cero.", "error");
                return;
            }

            const boton = formMov.querySelector('button[type="submit"]');

            boton.disabled = true;

            try {
                const res = await apiFetch("/api/movimientos", "POST", payload);

                if (res.ok) {
                    const mov = res.datos.movimiento;

                    mostrarEstado(`Movimiento ${payload.id_op} registrado con éxito.`, "exito");

                    salidaMov.textContent = `Operación: ${mov.id_op} | Lote: ${mov.id_lote} | Saldo anterior: ${mov.saldo_anterior} → Nuevo saldo: ${mov.saldo_posterior}`;

                    formMov.reset();

                    document.dispatchEvent(new Event("lote:actualizado"));
                }

            } finally {
                boton.disabled = false;
            }
        });
    }

    if (formStock) {
        formStock.addEventListener("submit", async (e) => {
            e.preventDefault();

            const medicamento = document.getElementById("input-stock-med").value.trim();
            const sede = document.getElementById("input-stock-sede").value.trim();

            await consultarStock(medicamento, sede);
        });
    }

    if (formAlertas) {
        formAlertas.addEventListener("submit", async (e) => {
            e.preventDefault();

            const umbral = document.getElementById("input-alerta-umbral").value.trim();

            await consultarAlertas(umbral);
        });
    }


    // Actualización automática de las consultas.

    document.addEventListener("lote:actualizado", async () => {
        if (ultimoStock) {
            await consultarStock(
                ultimoStock.medicamento,
                ultimoStock.sede,
                false
            );
        }

        if (ultimoUmbral !== null) {
            await consultarAlertas(ultimoUmbral, false);
        }
    });
}


// ADMINISTRACIÓN DE SEDES Y LOTES

function initAdministracion() {
    const formSede = document.getElementById("form-sede-alta");
    const formConexion = document.getElementById("form-red-conectar");
    const formEstado = document.getElementById("form-lote-estado");

    const salidaSede = document.getElementById("resultado-sede");
    const salidaConexion = document.getElementById("resultado-conexion");
    const salidaEstado = document.getElementById("resultado-estado-lote");


    // Registrar una nueva farmacia.

    if (formSede) {
        formSede.addEventListener("submit", async (e) => {
            e.preventDefault();

            const id = document.getElementById("input-sede-id").value.trim();

            if (!id) {
                mostrarEstado("Ingresa el ID de la sede.", "error");
                return;
            }

            const boton = formSede.querySelector('button[type="submit"]');

            boton.disabled = true;

            try {
                const res = await apiFetch("/api/sedes", "POST", {
                    id
                });

                if (res.ok) {
                    mostrarEstado(`Sede ${res.datos.id} registrada.`, "exito");

                    salidaSede.textContent = `La sede ${res.datos.id} fue incorporada a la red.`;

                    formSede.reset();

                    document.dispatchEvent(new Event("red:actualizada"));

                } else {
                    salidaSede.textContent = "No se pudo registrar la sede.";
                }

            } finally {
                boton.disabled = false;
            }
        });
    }


    // Conectar o recuperar un enlace entre farmacias.

    if (formConexion) {
        formConexion.addEventListener("submit", async (e) => {
            e.preventDefault();

            const origen = document.getElementById("input-red-con-a").value.trim();
            const destino = document.getElementById("input-red-con-b").value.trim();

            if (!origen || !destino) {
                mostrarEstado("Ingresa las dos sedes.", "error");
                return;
            }

            if (origen === destino) {
                mostrarEstado("No se puede conectar una sede consigo misma.", "error");
                return;
            }

            const boton = formConexion.querySelector('button[type="submit"]');

            boton.disabled = true;

            try {
                const res = await apiFetch("/api/red/conectar", "POST", {
                    origen,
                    destino
                });

                if (res.ok && res.datos.conectado === true) {
                    mostrarEstado(`Enlace ${origen} ↔ ${destino} habilitado.`, "exito");

                    salidaConexion.textContent = `Las sedes ${origen} y ${destino} están conectadas.`;

                    formConexion.reset();

                    document.dispatchEvent(new Event("red:actualizada"));

                } else {
                    salidaConexion.textContent = "No se pudo establecer la conexión.";
                }

            } finally {
                boton.disabled = false;
            }
        });
    }


    // Activar o desactivar un lote.

    if (formEstado) {
        formEstado.addEventListener("submit", async (e) => {
            e.preventDefault();

            const id_lote = document.getElementById("input-estado-lote").value.trim();
            const accion = e.submitter?.value;

            if (!id_lote) {
                mostrarEstado("Ingresa el ID del lote.", "error");
                return;
            }

            if (accion !== "activar" && accion !== "desactivar") {
                mostrarEstado("Selecciona Activar o Desactivar.", "error");
                return;
            }

            const activo = accion === "activar";

            const botones = formEstado.querySelectorAll('button[type="submit"]');

            botones.forEach(boton => boton.disabled = true);

            try {
                const res = await apiFetch(
                    `/api/lotes/${encodeURIComponent(id_lote)}/estado`,
                    "PATCH",
                    { activo }
                );

                if (res.ok) {
                    const estado = res.datos.activo ? "Activo" : "Inactivo";

                    mostrarEstado(`Estado del lote ${id_lote} actualizado.`, "exito");

                    salidaEstado.textContent = `Lote ${id_lote} | Estado actual: ${estado}`;

                    document.dispatchEvent(new Event("lote:actualizado"));

                } else {
                    salidaEstado.textContent = "No se pudo cambiar el estado del lote.";
                }

            } finally {
                botones.forEach(boton => boton.disabled = false);
            }
        });
    }
}


// Inicialización de las funciones de la página.

document.addEventListener("DOMContentLoaded", () => {
    initLotes();
    initCatalogoM1();
    initSolicitudes();
    initRedSedes();
    initVencimientos();
    initMovimientosStockAlertas();
    initAdministracion();
});