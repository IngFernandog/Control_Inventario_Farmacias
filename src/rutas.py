"""Interfaz HTTP del inventario. El arranque registra un gestor compartido."""

from dataclasses import asdict
from datetime import date

from flask import Blueprint, Flask, render_template, request, Response
from pymysql import MySQLError

from src.gestor import GestorInventario
from src.modelos import Lote, Medicamento, Sede
from src.persistencia import RegistroDuplicadoError


def _campos(*nombres):
    datos = request.get_json(silent=True)
    if not isinstance(datos, dict):
        raise ValueError("Envía un objeto JSON válido.")
    for nombre in nombres:
        if nombre not in datos:
            raise ValueError(f"Falta el campo {nombre}.")
    return datos


def _lote_json(lote: Lote):
    return {
        "id_lote": lote.id_lote, "id_medicamento": lote.id_medicamento,
        "sede": lote.sede, "vencimiento": lote.vencimiento.isoformat(),
        "cantidad": lote.cantidad, "activo": lote.activo,
    }


def registrar_rutas(app: Flask, gestor: GestorInventario) -> None:
    """Conecta las vistas al gestor que recibió el estado inicial de MySQL."""
    web = Blueprint("inventario", __name__)

    @web.errorhandler(RegistroDuplicadoError)
    def duplicado(error):
        return {"error": f"Registro duplicado: {error}"}, 409

    @web.errorhandler(KeyError)
    def ausente(error):
        return {"error": f"Registro inexistente: {error.args[0]}"}, 404

    @web.errorhandler(TypeError)
    @web.errorhandler(ValueError)
    def entrada_invalida(error):
        return {"error": str(error)}, 400

    @web.errorhandler(MySQLError)
    def fallo_mysql(error):
        app.logger.exception("Fallo de persistencia durante la petición")
        return {"error": "No se pudo completar la operación en MySQL."}, 500

    @web.get("/")
    def inicio():
        return render_template("index.html")

    @web.get("/api/panel")
    def panel():
        estado = gestor.estado_panel()
        estado["lotes"] = [_lote_json(lote) for lote in estado["lotes"]]
        if estado["proximo"] is not None:
            estado["proximo"] = _lote_json(estado["proximo"])
        return estado

    @web.get("/exportar")
    def exportar_resultados():
        """Exporta los lotes actuales del inventario en formato CSV descargable."""
        try:
            lotes = gestor.listar_lotes() if hasattr(gestor, "listar_lotes") else []
            csv_contenido = "ID_Lote,Medicamento,Sede,Vencimiento,Cantidad,Estado\n"
            for lote in lotes:
                csv_contenido += f"{lote.id_lote},{lote.id_medicamento},{lote.sede},{lote.vencimiento},{lote.cantidad},{lote.activo}\n"
            
            return Response(
                csv_contenido,
                mimetype="text/csv",
                headers={"Content-disposition": "attachment; filename=reporte_inventario.csv"}
            )
        except Exception as e:
            return f"Error al exportar: {e}", 500

    @web.post("/api/medicamentos")
    def alta_medicamento():
        d = _campos("id_medicamento", "denominacion")
        med = Medicamento(d["id_medicamento"], d["denominacion"])
        gestor.registrar_medicamento(med)
        return asdict(med), 201

    @web.get("/api/medicamentos/<identificador>")
    def buscar_medicamento(identificador):
        med = gestor.buscar_medicamento(identificador)
        if med is None:
            return {"error": "Medicamento no encontrado."}, 404
        return asdict(med)

    @web.post("/api/sedes")
    def alta_sede():
        sede = Sede(_campos("id")["id"])
        gestor.registrar_sede(sede)
        return asdict(sede), 201

    @web.get("/api/lotes")
    def listar_lotes():
        return {"lotes": [_lote_json(lote) for lote in gestor.listar_lotes()]}

    @web.post("/api/lotes")
    def alta_lote():
        d = _campos("id_lote", "id_medicamento", "sede", "vencimiento", "cantidad")
        try:
            fecha = date.fromisoformat(d["vencimiento"])
            if fecha.isoformat() != d["vencimiento"]:
                raise ValueError
        except (ValueError, TypeError):
            raise ValueError("Usa una fecha válida en formato AAAA-MM-DD.") from None
        lote = Lote(d["id_lote"], d["id_medicamento"], d["sede"], fecha, d["cantidad"])
        gestor.registrar_lote(lote)
        return {"lote": _lote_json(lote)}, 201

    @web.get("/api/lotes/buscar/<path:id_lote>")
    def consultar_lote(id_lote):
        return {"lote": _lote_json(gestor.buscar_lote(id_lote))}

    @web.get("/api/lotes/proximo")
    def proximo_lote():
        lote = gestor.proximo()
        return {"lote": _lote_json(lote) if lote is not None else None}

    @web.patch("/api/lotes/<id_lote>/estado")
    def estado_lote(id_lote):
        activo = _campos("activo")["activo"]
        gestor.cambiar_estado_lote(id_lote, activo)
        return {"id_lote": id_lote, "activo": activo}

    @web.post("/api/movimientos")
    def registrar_movimiento():
        d = _campos("id_op", "id_lote", "delta")
        movimiento = gestor.mover(d["id_op"], d["id_lote"], d["delta"])
        return {"movimiento": asdict(movimiento)}, 201

    @web.get("/api/stock")
    def stock():
        return {"stock": gestor.stock(request.args.get("medicamento", ""), request.args.get("sede", ""))}

    @web.get("/api/alertas")
    def alertas():
        umbral = request.args.get("umbral", type=int)
        if umbral is None:
            raise ValueError("Indica un umbral entero.")
        return {"alertas": [{"medicamento": med, "sede": sede, "stock": saldo}
                            for med, sede, saldo in gestor.alertas(umbral)]}

    @web.post("/api/solicitudes")
    def encolar():
        d = _campos("id", "sede", "medicamento", "cantidad")
        solicitud = gestor.encolar_solicitud(d["id"], d["sede"], d["medicamento"], d["cantidad"])
        return {"solicitud": asdict(solicitud)}, 201

    @web.post("/api/solicitudes/atender")
    def atender():
        solicitud = gestor.atender()
        return {"solicitud": asdict(solicitud) if solicitud is not None else None}

    @web.post("/api/red/conectar")
    def conectar():
        d = _campos("origen", "destino")
        gestor.conectar(d["origen"], d["destino"])
        return {"conectado": True}

    @web.post("/api/red/bloquear")
    def bloquear():
        d = _campos("origen", "destino")
        return {"bloqueado": gestor.bloquear(d["origen"], d["destino"])}

    @web.get("/api/red/bfs/<sede>")
    def bfs(sede):
        return {"recorrido": gestor.bfs(sede)}

    @web.get("/api/red/dfs/<sede>")
    def dfs(sede):
        return {"recorrido": gestor.dfs(sede)}

    @web.get("/api/red/aisladas")
    def aisladas():
        return {"aisladas": gestor.aisladas()}

    app.register_blueprint(web)