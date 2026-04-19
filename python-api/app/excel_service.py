from pathlib import Path
from openpyxl import Workbook, load_workbook
from datetime import datetime

RUTA_EXCEL = Path("data/comprobantes.xlsx")
HOJA = "Comprobantes"


def asegurar_excel():
    RUTA_EXCEL.parent.mkdir(parents=True, exist_ok=True)

    if not RUTA_EXCEL.exists():
        wb = Workbook()
        ws = wb.active
        ws.title = HOJA

        ws.append([
            "usuario",
            "origen",
            "monto",
            "fecha_comprobante",
            "operacion",
            "filename",
            "texto_detectado",
            "estado",
            "observacion",
            "fecha_registro",
        ])

        wb.save(RUTA_EXCEL)


def guardar_comprobante(data: dict):
    asegurar_excel()

    wb = load_workbook(RUTA_EXCEL)
    ws = wb[HOJA]

    ws.append([
        data.get("usuario"),
        data.get("origen"),
        data.get("monto"),
        data.get("fecha_comprobante"),
        data.get("operacion"),
        data.get("filename"),
        data.get("texto_detectado"),
        data.get("estado"),
        data.get("observacion"),
        datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    ])

    wb.save(RUTA_EXCEL)


def existe_operacion(operacion: str) -> bool:
    if not operacion:
        return False

    asegurar_excel()
    wb = load_workbook(RUTA_EXCEL)
    ws = wb[HOJA]

    for row in ws.iter_rows(min_row=2, values_only=True):
        valor_operacion = row[4]
        if str(valor_operacion).strip() == str(operacion).strip():
            return True

    return False


def obtener_todos_los_pagos():
    asegurar_excel()
    wb = load_workbook(RUTA_EXCEL)
    ws = wb[HOJA]

    pagos = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        pagos.append({
            "usuario": row[0],
            "origen": row[1],
            "monto": row[2],
            "fecha_comprobante": row[3],
            "operacion": row[4],
            "filename": row[5],
            "texto_detectado": row[6],
            "estado": row[7],
            "observacion": row[8],
            "fecha_registro": row[9],
        })

    return pagos


def obtener_reporte_del_dia():
    pagos = obtener_todos_los_pagos()
    hoy = datetime.now().strftime("%Y-%m-%d")

    pagos_hoy = []
    total_recaudado = 0.0
    cantidad_validos = 0
    cantidad_duplicados = 0
    cantidad_incompletos = 0

    for pago in pagos:
        fecha_registro = str(pago.get("fecha_registro") or "")
        if not fecha_registro.startswith(hoy):
            continue

        pagos_hoy.append(pago)

        estado = (pago.get("estado") or "").strip().lower()
        monto = pago.get("monto")

        if estado == "valido":
            cantidad_validos += 1
            try:
                total_recaudado += float(str(monto).replace(",", "."))
            except Exception:
                pass
        elif estado == "duplicado":
            cantidad_duplicados += 1
        elif estado == "incompleto":
            cantidad_incompletos += 1

    return {
        "fecha": hoy,
        "total_recaudado": round(total_recaudado, 2),
        "cantidad_pagos": len(pagos_hoy),
        "cantidad_validos": cantidad_validos,
        "cantidad_duplicados": cantidad_duplicados,
        "cantidad_incompletos": cantidad_incompletos,
        "pagos": pagos_hoy,
    }