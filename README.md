# CobrApp Telegram

Automatización del registro de pagos Yape y Plin enviados a un grupo de Telegram mediante OCR, FastAPI, n8n y Excel.

## Descripción

Este proyecto automatiza el flujo de recepción y registro de comprobantes de pago enviados por Telegram.

El sistema:

- recibe imágenes desde un grupo de Telegram
- valida si el mensaje contiene una foto
- descarga la imagen
- procesa el comprobante con OCR en Python
- extrae datos relevantes del pago
- registra la información en Excel
- detecta comprobantes duplicados o incompletos
- envía una confirmación automática al grupo
- genera un reporte diario con el total recaudado

## Tecnologías utilizadas

- n8n
- Python
- FastAPI
- pytesseract
- Pillow
- openpyxl
- Docker
- Telegram Bot API
- ngrok

## Funcionalidades

- Registro automático de comprobantes desde Telegram
- Extracción OCR de:
  - origen
  - monto
  - fecha
  - hora
  - número de operación
- Validación automática de comprobantes:
  - válido
  - duplicado
  - incompleto
- Almacenamiento en Excel (`.xlsx`)
- Respuesta automática al grupo
- Reporte diario programado

## Estructura del proyecto

```bash
CobrApp-Telegram/
├── docker-compose.yml
├── .env
├── .gitignore
├── README.md
├── pagos/
└── python-api/
    ├── Dockerfile
    ├── requirements.txt
    └── app/
        ├── __init__.py
        ├── main.py
        ├── excel_service.py
        ├── ocr.py
        ├── parser_pago.py
        └── models.py