# CobrApp Telegram – Automatización de pagos Yape / Plin

Sistema automatizado para registrar pagos enviados por Telegram mediante capturas de pantalla de Yape o Plin.  
El flujo usa **n8n** como orquestador, **FastAPI + Python** para OCR y validación, y **Excel (.xlsx)** para almacenar los registros.

---

## 1. Descripción del proyecto

Este proyecto automatiza el registro de pagos de una academia/gimnasio cuyos clientes envían capturas de pago al grupo de Telegram.

El sistema realiza lo siguiente:

- Recibe imágenes en Telegram.
- Detecta si el mensaje contiene una foto.
- Descarga la imagen.
- La envía a una API en Python.
- Aplica OCR para extraer datos del comprobante.
- Identifica:
  - origen
  - monto
  - fecha
  - número de operación
- Guarda los datos en un archivo Excel.
- Detecta pagos duplicados.
- Envía una confirmación automática al grupo.
- Genera un reporte diario con el total recaudado.

---

## 2. Tecnologías utilizadas

- **n8n**
- **Python**
- **FastAPI**
- **pytesseract**
- **Pillow**
- **openpyxl**
- **Docker**
- **Telegram Bot API**
- **ngrok**

---

## 3. Arquitectura general

### Flujo principal
Telegram → n8n → descarga imagen → FastAPI OCR → validación → Excel → respuesta al grupo

### Flujo de reporte
Schedule Trigger → FastAPI `/reporte` → Telegram

---

## 4. Estructura del proyecto

```bash
CobrApp-Telegram/
│
├── docker-compose.yml
├── README.md
├── workflows/
│   ├── workflow-principal.json
│   └── workflow-reporte-diario.json
│
├── python-api/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py
│       └── excel_service.py
│
└── data/
    └── comprobantes.xlsx