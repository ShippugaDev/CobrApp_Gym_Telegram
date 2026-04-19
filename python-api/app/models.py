from pydantic import BaseModel


class ComprobanteData(BaseModel):
    usuario: str | None = None
    origen: str | None = None
    monto: str | None = None
    fecha_comprobante: str | None = None
    operacion: str | None = None
    filename: str | None = None
    texto_detectado: str | None = None