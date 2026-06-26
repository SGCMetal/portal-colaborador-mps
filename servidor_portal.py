from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from datetime import datetime
import csv
import json
import os
import uuid

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "buzon_colaborador.csv"

CAMPOS = [
    "folio",
    "fecha_hora",
    "tipo",
    "area",
    "modo",
    "nombre",
    "puesto",
    "requiere_atencion",
    "mensaje",
    "estatus_revision",
    "responsable_revision",
    "comentarios_seguimiento"
]

class PortalHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def log_message(self, format, *args):
        # Se desactiva el registro de IP en consola para proteger mejor el anonimato.
        return

    def _send_json(self, status, payload):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/api/buzon":
            self._send_json(404, {"ok": False, "error": "Ruta no encontrada"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length).decode("utf-8")
            payload = json.loads(raw)

            mensaje = (payload.get("mensaje") or "").strip()
            if not mensaje:
                self._send_json(400, {"ok": False, "error": "El mensaje es obligatorio"})
                return

            modo = payload.get("modo", "Anónimo")
            nombre = "" if modo == "Anónimo" else (payload.get("nombre") or "").strip()
            puesto = "" if modo == "Anónimo" else (payload.get("puesto") or "").strip()

            CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
            existe = CSV_PATH.exists()

            registro = {
                "folio": "BUZ-" + datetime.now().strftime("%Y%m%d") + "-" + uuid.uuid4().hex[:6].upper(),
                "fecha_hora": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "tipo": (payload.get("tipo") or "").strip(),
                "area": (payload.get("area") or "").strip(),
                "modo": modo,
                "nombre": nombre,
                "puesto": puesto,
                "requiere_atencion": (payload.get("requiere_atencion") or "").strip(),
                "mensaje": mensaje,
                "estatus_revision": "Pendiente de revisión",
                "responsable_revision": "",
                "comentarios_seguimiento": ""
            }

            with CSV_PATH.open("a", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=CAMPOS)
                if not existe:
                    writer.writeheader()
                writer.writerow(registro)

            self._send_json(200, {"ok": True, "folio": registro["folio"]})

        except Exception as exc:
            self._send_json(500, {"ok": False, "error": str(exc)})

if __name__ == "__main__":
    port = int(os.environ.get("PORTAL_MPS_PORT", "8000"))
    host = "0.0.0.0"
    print("Portal del Colaborador MPS")
    print(f"Abre en esta computadora: http://localhost:{port}")
    print("Para celular, usa la IP de esta computadora en la misma red Wi-Fi.")
    print("Ejemplo: http://192.168.1.25:8000")
    print("Los mensajes del buzón se guardan en: data/buzon_colaborador.csv")
    print("Nota: esta versión no guarda IP de origen en el archivo CSV.")
    ThreadingHTTPServer((host, port), PortalHandler).serve_forever()
