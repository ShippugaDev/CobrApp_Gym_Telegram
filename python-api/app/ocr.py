from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import pytesseract
import io


def preprocesar_imagen_para_ocr(contenido: bytes):
    imagen = Image.open(io.BytesIO(contenido)).convert("L")

    ancho, alto = imagen.size
    imagen = imagen.resize((ancho * 2, alto * 2))

    imagen = ImageEnhance.Contrast(imagen).enhance(2.8)
    imagen = imagen.filter(ImageFilter.SHARPEN)
    imagen = ImageOps.autocontrast(imagen)
    imagen = imagen.point(lambda x: 255 if x > 160 else 0)

    return imagen


def extraer_texto_ocr(contenido: bytes) -> str:
    imagen = preprocesar_imagen_para_ocr(contenido)

    texto = pytesseract.image_to_string(
        imagen,
        lang="spa",
        config="--psm 6"
    )

    return texto


def extraer_texto_zona_superior(contenido: bytes) -> str:
    imagen = preprocesar_imagen_para_ocr(contenido)

    ancho, alto = imagen.size

    # Recorta la parte superior donde normalmente aparece el monto
    zona_superior = imagen.crop((0, 0, ancho, int(alto * 0.50)))

    # --psm 4: columna única con fuentes de tamaño variable (ideal para montos grandes)
    texto = pytesseract.image_to_string(
        zona_superior,
        lang="spa",
        config="--psm 4"
    )

    # Si no se detectó nada útil, reintentar con --psm 6
    if not texto.strip():
        texto = pytesseract.image_to_string(
            zona_superior,
            lang="spa",
            config="--psm 6"
        )

    return texto