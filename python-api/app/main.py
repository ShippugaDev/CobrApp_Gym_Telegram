from fastapi import FastAPI, UploadFile, File

from app.excel_service import (
    guardar_comprobante,
    obtener_todos_los_pagos,
    obtener_reporte_del_dia,
)
from app.models import ComprobanteData
from app.ocr import extraer_texto_ocr, extraer_texto_zona_superior
from app.parser_pago import construir_resultado_ocr, validar_comprobante

app = FastAPI()


@app.get("/")
def root():
    return {"message": "API Python funcionando"}


@app.post("/procesar-imagen")
async def procesar_imagen(file: UploadFile = File(...)):
    contenido = await file.read()

    texto_crudo = extraer_texto_ocr(contenido)
    texto_superior = extraer_texto_zona_superior(contenido)

    resultado = construir_resultado_ocr(
        file=file,
        contenido=contenido,
        texto_crudo=texto_crudo,
        texto_superior=texto_superior,
    )

    return resultado


@app.post("/guardar-comprobante")
def guardar_comprobante_endpoint(data: ComprobanteData):
    data_dict = data.model_dump()

    validacion = validar_comprobante(data_dict)

    estado = validacion["estado"]
    observacion = validacion["observacion"]
    guardado = validacion["guardado"]

    if estado == "duplicado":
        return {
            "ok": False,
            "guardado": False,
            "duplicado": True,
            "estado": estado,
            "observacion": observacion,
            "mensaje": observacion,
        }

    data_dict["estado"] = estado
    data_dict["observacion"] = observacion

    guardar_comprobante(data_dict)

    return {
        "ok": True,
        "guardado": guardado,
        "duplicado": False,
        "estado": estado,
        "observacion": observacion,
        "mensaje": observacion,
    }


@app.get("/pagos")
def listar_pagos():
    return {
        "ok": True,
        "pagos": obtener_todos_los_pagos(),
    }


@app.get("/reporte")
def obtener_reporte():
    reporte = obtener_reporte_del_dia()
    return {
        "ok": True,
        **reporte,
    }