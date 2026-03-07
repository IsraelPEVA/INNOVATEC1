"""
NakuySystem — Cliente HTTP para el backend Rust/Axum
Todos los endpoints que necesita la app Flet
"""
import requests

BASE_URL = "http://127.0.0.1:8080/api"
TIMEOUT  = 5  # segundos


def _get(path: str):
    try:
        r = requests.get(f"{BASE_URL}{path}", timeout=TIMEOUT)
        if r.status_code == 200:
            return r.json()
        return None
    except Exception:
        return None


def _post(path: str, data: dict = None):
    try:
        r = requests.post(f"{BASE_URL}{path}", json=data or {}, timeout=TIMEOUT)
        if r.status_code == 200:
            return r.json()
        return None
    except Exception:
        return None


# ── Nivel actual ───────────────────────────────────────────────────────────────
def get_nivel():
    """Devuelve nivel_litros, porcentaje, flujo_lpm, temperatura_c, fuga_detectada."""
    return _get("/nivel")


# ── Historial de mediciones ────────────────────────────────────────────────────
def get_historial(dispositivo_id=1):
    return _get(f"/mediciones/{dispositivo_id}")


# ── Válvula ────────────────────────────────────────────────────────────────────
def get_estado_valvula():
    return _get("/valvula")


def toggle_valvula():
    return _post("/valvula/toggle")


def abrir_valvula():
    return _post("/valvula/abrir")


def cerrar_valvula():
    return _post("/valvula/cerrar")


# ── Alertas ────────────────────────────────────────────────────────────────────
def get_alertas():
    return _get("/alertas")


# ── Simulador (demo sin hardware) ─────────────────────────────────────────────
def simular_dato(nivel=750.0, flujo=2.5, temperatura=24.0):
    """
    Inserta una medición simulada en el backend.
    Útil para demo en INNOVATEC sin el sensor físico conectado.
    flujo > 10 y nivel < 5  →  el backend detecta fuga automáticamente.
    """
    return _post("/simular", {
        "nivel":       nivel,
        "flujo":       flujo,
        "temperatura": temperatura,
    })


# ── Enviar datos del sensor (cuando el hardware esté conectado) ────────────────
def enviar_dato_sensor(nivel, temperatura, flujo, dispositivo_id=1):
    return _post("/dispositivo", {
        "nivel":         nivel,
        "temperatura":   temperatura,
        "flujo":         flujo,
        "dispositivo_id": dispositivo_id,
    })
