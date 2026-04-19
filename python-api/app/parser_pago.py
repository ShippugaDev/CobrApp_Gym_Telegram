import re
from app.excel_service import existe_operacion


def limpiar_texto(texto: str) -> str:
    texto = texto.replace("\n", " ")
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip()


def normalizar_ocr(texto: str) -> str:
    reemplazos = {
        "S|": "S/",
        "$/": "S/",
        "5/": "S/",
        "s/": "S/",
        "S\\": "S/",
        "SI": "S/",
        "sI": "S/",
        "S /": "S/",
        "S/ ": "S/",
        "S//": "S/",
        ",": ".",
    }
    texto_norm = texto
    for origen, destino in reemplazos.items():
        texto_norm = texto_norm.replace(origen, destino)
    return texto_norm


def formatear_numero(valor: str):
    valor = valor.replace(",", ".").replace(" ", "").strip()
    try:
        numero = float(valor)
        if numero > 0:
            if numero.is_integer():
                return str(int(numero))
            return f"{numero:.2f}".rstrip("0").rstrip(".")
    except Exception:
        return None
    return None


def _es_artefacto_ocr(valor_ok: str) -> bool:
    """Detecta si un número es producto de leer S/ como 91 o 51 concatenado con el monto."""
    digitos = valor_ok.replace(".", "")
    if len(digitos) >= 4 and digitos[:2] in ("91", "51"):
        return True
    return False


def extraer_monto(texto_completo: str, texto_superior: str = ""):
    texto_completo = normalizar_ocr(texto_completo)
    texto_superior = normalizar_ocr(texto_superior)

    patrones_prioridad = [
        r"S\s*[\/|\\I]\s*(\d{1,5}(?:[.,]\d{1,2})?)",
        r"S\/\s*(\d{1,5}(?:[.,]\d{1,2})?)",
    ]

    # 1. Buscar primero donde debe estar: arriba
    for patron in patrones_prioridad:
        coincidencias = re.findall(patron, texto_superior, re.IGNORECASE)
        for valor in coincidencias:
            valor_ok = formatear_numero(valor)
            if valor_ok and not _es_artefacto_ocr(valor_ok):
                return valor_ok

    # 2. Buscar en todo el texto
    for patron in patrones_prioridad:
        coincidencias = re.findall(patron, texto_completo, re.IGNORECASE)
        for valor in coincidencias:
            valor_ok = formatear_numero(valor)
            if valor_ok and not _es_artefacto_ocr(valor_ok):
                return valor_ok

    # 3. Respaldo OCR: S/ mal leído como "51", "5I" o "91" (S→9, /→1)
    patrones_misread = [
        r"5[1I]\s*(\d{1,4}(?:[.,]\d{1,2})?)",
        r"9[1lI]\s*(\d{1,4}(?:[.,]\d{1,2})?)",
    ]
    for patron in patrones_misread:
        for fuente in [texto_superior, texto_completo]:
            for valor in re.findall(patron, fuente, re.IGNORECASE):
                valor_ok = formatear_numero(valor)
                if valor_ok:
                    return valor_ok

    # 4. Último recurso: buscar números razonables en ambas fuentes
    fuentes_fallback = []
    if texto_superior.strip():
        fuentes_fallback.append(texto_superior)
    fuentes_fallback.append(texto_completo)

    for fuente in fuentes_fallback:
        coincidencias_fallback = re.findall(r"\b(\d{1,5}(?:[.,]\d{1,2})?)\b", fuente)

        for valor in coincidencias_fallback:
            valor_ok = formatear_numero(valor)
            if not valor_ok:
                continue

            if _es_artefacto_ocr(valor_ok):
                continue

            numero = float(valor_ok)

            if 1 <= numero <= 31 and "." not in valor_ok:
                continue
            if 1900 <= numero <= 2100:
                continue
            if numero < 10 and "." not in valor_ok:
                continue
            if 10 <= numero <= 9999:
                return valor_ok

    return None


def extraer_fecha(texto: str):
    texto = normalizar_ocr(texto)

    patrones = [
        r"\b(\d{2}/\d{2}/\d{4})\b",
        r"\b(\d{2}-\d{2}-\d{4})\b",
        r"\b(\d{2}/\d{2}/\d{2})\b",
        r"\b(\d{1,2}\s+[a-zA-Záéíóúñ]{3,}\.?\s+\d{4})\b",
    ]

    for patron in patrones:
        m = re.search(patron, texto, re.IGNORECASE)
        if m:
            return m.group(1).strip()

    return None


def extraer_hora(texto: str):
    patrones = [
        r"(\d{1,2}:\d{2}\s*[ap]\.?\s*m\.?)",
        r"(\d{1,2}:\d{2})",
    ]

    for patron in patrones:
        m = re.search(patron, texto, re.IGNORECASE)
        if m:
            return m.group(1)

    return None


def extraer_operacion(texto: str):
    patrones = [
        r"nro\.?\s*de\s*operaci[oó]n[:\s]*([A-Z0-9\-]{4,})",
        r"n[úu]mero\s*de\s*operaci[oó]n[:\s]*([A-Z0-9\-]{4,})",
        r"operaci[oó]n[:\s]*([A-Z0-9\-]{4,})",
        r"c[oó]digo[:\s]*([A-Z0-9\-]{4,})",
    ]

    for patron in patrones:
        m = re.search(patron, texto, re.IGNORECASE)
        if m:
            return m.group(1)

    coincidencias = re.findall(r"\b(\d{6,12})\b", texto)
    if coincidencias:
        return coincidencias[-1]

    return None


def detectar_origen(texto: str):
    t = texto.lower()

    if "yape" in t or "yapeaste" in t:
        return "Yape"
    if "plin" in t:
        return "Plin"
    if "bcp" in t:
        return "BCP"
    if "interbank" in t:
        return "Interbank"
    if "scotiabank" in t:
        return "Scotiabank"
    if "bbva" in t:
        return "BBVA"

    return "No identificado"


def construir_resultado_ocr(file, contenido: bytes, texto_crudo: str, texto_superior: str = ""):
    texto_crudo = normalizar_ocr(texto_crudo)
    texto_superior = normalizar_ocr(texto_superior)
    texto_limpio = limpiar_texto(texto_crudo)

    return {
        "ok": True,
        "filename": file.filename,
        "content_type": file.content_type,
        "size_bytes": len(contenido),
        "texto_detectado": texto_limpio,
        "texto_superior": limpiar_texto(texto_superior),
        "monto": extraer_monto(texto_crudo, texto_superior),
        "fecha": extraer_fecha(texto_crudo),
        "hora": extraer_hora(texto_crudo),
        "operacion": extraer_operacion(texto_crudo),
        "origen": detectar_origen(texto_crudo),
    }


def validar_comprobante(data: dict):
    origen = data.get("origen")
    monto = data.get("monto")
    operacion = data.get("operacion")

    if operacion and existe_operacion(operacion):
        return {
            "estado": "duplicado",
            "observacion": "La operación ya existe en el Excel",
            "guardado": False,
        }

    if not monto or not operacion:
        return {
            "estado": "incompleto",
            "observacion": "Faltan campos obligatorios como monto u operación",
            "guardado": True,
        }

    if origen == "No identificado":
        return {
            "estado": "incompleto",
            "observacion": "No se pudo identificar el origen del comprobante",
            "guardado": True,
        }

    return {
        "estado": "valido",
        "observacion": "Comprobante guardado correctamente",
        "guardado": True,
    }