"""
NakuySystem — App principal
MÁXIMA COMPATIBILIDAD: funciona con Flet 0.1 hasta 0.24+
- Sin ft.Icons (usa strings de iconos)
- Sin NavigationBar (usa Tabs)
- Sin BoxShadow/LinearGradient opcionales (usa try/except)
- Sin src_base64 (gauge SVG en archivo temp)
- Sin mutación de atributos de widgets (todo se recrea)
"""
import flet as ft
import threading
import time
import math
import random
import os
import tempfile
from api.api_client import (
    get_nivel, abrir_valvula, cerrar_valvula,
    get_alertas, simular_dato, get_historial,
)

# ── Paleta DARK INDUSTRIAL ────────────────────────────────────────────────────
# Fondo negro profundo + azul eléctrico + verde neón + turquesa como acento
AZUL        = "#1a8cff"      # azul eléctrico — barras y elementos activos
AZUL_OSC    = "#0d47a1"      # azul profundo — headers
AZUL_CLARO  = "#29b6f6"      # azul cielo — barra de nivel
AZUL_SUPER  = "#0a1628"      # azul muy oscuro — fondos secundarios
FONDO       = "#0d0d0d"      # negro absoluto — fondo principal
BLANCO      = "#e8f4fd"      # blanco frío — texto principal
ROJO        = "#ff3d57"      # rojo neón — alertas y fuga
ROJO_CLARO  = "#1a0a0d"      # rojo muy oscuro — fondo chip fuga
VERDE       = "#00e676"      # verde neón — acciones positivas
VERDE_CLARO = "#0a1a10"      # verde muy oscuro — fondo chip sin fuga
NARANJA     = "#ff9800"      # naranja ámbar — temperatura y nivel bajo
NARANJA_C   = "#1a1100"      # naranja muy oscuro — fondo métrica
GRIS        = "#7a8ba0"      # gris azulado — texto secundario
GRIS_CLARO  = "#1e2d3d"      # gris oscuro — bordes y separadores
GRIS_2      = "#111c28"      # casi negro — filas alternas historial

# ── Nombres de íconos: strings puros (funcionan en TODAS las versiones) ────────
ICO_HOME    = "home"
ICO_NOTIF   = "notifications"
ICO_HISTORY = "history"
ICO_CONFIG  = "settings"
ICO_WATER   = "water_drop"
ICO_THERMO  = "thermostat"
ICO_TODAY   = "today"
ICO_WEEK    = "date_range"
ICO_LOCK    = "lock"
ICO_UNLOCK  = "lock_open"
ICO_WARN    = "warning"
ICO_CHECK   = "check_circle"
ICO_PLAY    = "play_arrow"
ICO_RELOAD  = "restart_alt"
ICO_SCIENCE = "science"
ICO_REMOTE  = "settings_remote"
ICO_SENSOR  = "sensors"
ICO_MEMORY  = "memory"
ICO_API     = "api"
ICO_SYNC    = "sync"
ICO_CLOUD   = "cloud"
ICO_INFO    = "info"
ICO_SCHOOL  = "school"
ICO_SOLAR   = "solar_power"
ICO_LANG    = "language"

# ── Gauge SVG ──────────────────────────────────────────────────────────────────
_gauge_file = None

def _polar(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)

def _arco(cx, cy, r, a0, da):
    x1, y1 = _polar(cx, cy, r, a0)
    x2, y2 = _polar(cx, cy, r, a0 + da)
    lg = 1 if abs(da) > 180 else 0
    sw = 1 if da > 0 else 0
    return f"M{x1:.1f},{y1:.1f} A{r},{r} 0 {lg},{sw} {x2:.1f},{y2:.1f}"

def gauge_color(pct):
    if pct < 0.2: return "#e63946"
    if pct < 0.5: return "#e07b1a"
    return "#00b4d8"

def generar_gauge(pct, nivel, cap=1000.0):
    global _gauge_file
    pct = max(0.0, min(1.0, pct))
    cx, cy, r, sw = 110, 108, 82, 16
    ang_i, ang_t  = 145, 250
    c = gauge_color(pct)
    gota = ("M110,62 C110,62 84,90 84,106 C84,121 97,132 110,132 "
            "C123,132 136,121 136,106 C136,90 110,62 110,62Z")
    fy = 132 - 70 * pct
    fh = 70 * pct
    pb = _arco(cx, cy, r, ang_i, ang_t)
    pf = _arco(cx, cy, r, ang_i, ang_t * pct) if pct > 0.01 else ""
    svg = (
        f'<svg width="220" height="220" viewBox="0 0 220 220" xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="{cx}" cy="{cy}" r="{r+sw//2+6}" fill="#0a1628" opacity="1"/>'
        f'<path d="{pb}" fill="none" stroke="#1e2d3d" stroke-width="{sw}" stroke-linecap="round"/>'
        + (f'<path d="{pf}" fill="none" stroke="{c}" stroke-width="{sw}" stroke-linecap="round"/>' if pf else '')
        + f'<clipPath id="cg"><rect x="84" y="{fy:.1f}" width="52" height="{fh:.1f}"/></clipPath>'
        f'<path d="{gota}" fill="#1e2d3d" opacity="0.5"/>'
        f'<path d="{gota}" fill="{c}" opacity="0.25" clip-path="url(#cg)"/>'
        f'<path d="{gota}" fill="none" stroke="{c}" stroke-width="1.5" opacity="0.7"/>'
        f'<text x="{cx}" y="{cy+6}" text-anchor="middle" dominant-baseline="middle" '
        f'font-family="Arial,sans-serif" font-size="30" font-weight="bold" fill="{c if pct>0 else GRIS}">'
        f'{pct*100:.0f}%</text>'
        f'<text x="{cx}" y="{cy+30}" text-anchor="middle" font-family="Arial,sans-serif" '
        f'font-size="13" fill="{GRIS}">{nivel:.0f} L</text>'
        f'<text x="{cx}" y="{cy+46}" text-anchor="middle" font-family="Arial,sans-serif" '
        f'font-size="11" fill="{GRIS}">de {cap:.0f} L</text>'
        f'<text x="22" y="{cy+r+14}" text-anchor="middle" font-family="Arial,sans-serif" '
        f'font-size="10" fill="{GRIS}">0 L</text>'
        f'<text x="198" y="{cy+r+14}" text-anchor="middle" font-family="Arial,sans-serif" '
        f'font-size="10" fill="{GRIS}">{cap:.0f} L</text>'
        f'</svg>'
    )
    if _gauge_file is None:
        fd, path = tempfile.mkstemp(suffix=".svg", prefix="nakuy_")
        os.close(fd)
        _gauge_file = path
    with open(_gauge_file, "w", encoding="utf-8") as f:
        f.write(svg)
    return _gauge_file


# ── Helper: crear Icon con string (compatible con todas las versiones) ──────────
def ico(name, color=AZUL, size=20):
    return ft.Icon(name=name, color=color, size=size)

# ── Helper: crear Image compatible ─────────────────────────────────────────────
def mk_img(src, w, h):
    try:
        return ft.Image(src=src, width=w, height=h)
    except Exception:
        return ft.Container(width=w, height=h, bgcolor=AZUL_SUPER,
                            border_radius=ft.border_radius.all(w//2))

# ── Helper: sombra opcional ─────────────────────────────────────────────────────
def sombra():
    try:
        return ft.BoxShadow(blur_radius=10, color="#1a00000f", offset=ft.Offset(0, 3))
    except Exception:
        return None

# ── Helper: tarjeta ─────────────────────────────────────────────────────────────
def card(content, borde=None):
    s = sombra()
    return ft.Container(
        content=content,
        bgcolor="#111c28",
        border_radius=16,
        padding=16,
        border=ft.border.all(2, borde) if borde else ft.border.all(1, "#1e2d3d"),
        shadow=s,
    )

# ── Helper: chip de estado ──────────────────────────────────────────────────────
def chip(icon_name, icon_color, label, label_color, bg, border_color):
    return ft.Container(
        content=ft.Row([
            ico(icon_name, icon_color, 15),
            ft.Text(label, size=12, color=label_color, weight=ft.FontWeight.W_600),
        ], spacing=5, tight=True),
        bgcolor=bg, border_radius=20,
        padding=ft.padding.symmetric(horizontal=11, vertical=5),
        border=ft.border.all(1.5, border_color),
    )

# ── Helper: botón secundario ────────────────────────────────────────────────────
def btn_sec(label, icon_name, color, bg, handler):
    return ft.ElevatedButton(
        content=ft.Row([
            ico(icon_name, color, 15),
            ft.Text(label, size=12, color=color, weight=ft.FontWeight.W_600),
        ], spacing=5, tight=True, alignment=ft.MainAxisAlignment.CENTER),
        bgcolor=bg,
        on_click=handler,
        expand=True,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=10),
            side=ft.BorderSide(1.5, color),
            padding=ft.padding.symmetric(horizontal=10, vertical=12),
            elevation=0,
        ),
    )

# ── Helper: tarjeta de métrica ──────────────────────────────────────────────────
def metrica_card(icon_name, icon_color, bg_ico, label, widget_valor):
    return ft.Container(
        content=ft.Column([
            ft.Container(
                content=ico(icon_name, icon_color, 22),
                bgcolor=bg_ico, border_radius=10,
                padding=8, width=42, height=42,
                alignment=ft.alignment.center,
            ),
            ft.Text(label, size=11, color=GRIS),
            widget_valor,
        ], spacing=5, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        bgcolor="#111c28", border_radius=14, padding=14, expand=True,
        shadow=sombra(),
    )

# ── Helper: fila de tile para ajustes ──────────────────────────────────────────
def tile(icon_name, label, valor, color=AZUL):
    return ft.Container(
        content=ft.Row([
            ft.Container(
                content=ico(icon_name, color, 18),
                bgcolor="#0a1628", border_radius=8,
                padding=8, width=36, height=36,
                alignment=ft.alignment.center,
            ),
            ft.Column([
                ft.Text(label, size=11, color=GRIS),
                ft.Text(valor, size=13, color="#e8f4fd", weight=ft.FontWeight.W_600),
            ], spacing=1, expand=True),
        ], spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        padding=ft.padding.symmetric(vertical=4),
    )

def seccion(titulo, items):
    return card(ft.Column([
        ft.Text(titulo, size=13, weight=ft.FontWeight.W_700, color=AZUL),
        ft.Divider(color=GRIS_CLARO, height=14),
        *items,
    ], spacing=8))


# ══════════════════════════════════════════════════════════════════════════════
def main(page: ft.Page):
    page.title    = "NakuySystem"
    page.bgcolor  = FONDO
    page.padding  = 0
    page.scroll   = None

    try:    page.theme_mode = ft.ThemeMode.LIGHT
    except: pass
    try:    page.window.width = 390;  page.window.height = 844
    except:
        try: page.window_width = 390; page.window_height = 844
        except: pass

    # ── Estado ─────────────────────────────────────────────────────────────────
    e = {
        "nivel": 0.0, "pct": 0.0, "flujo": 0.0, "temp": 25.0,
        "fuga": False, "valvula": False, "conectado": False,
        "alertas": [], "historial": [],
        "consumo_hoy": 0.0, "consumo_semana": 0.0,
        "ultima_act": "—", "tab": 0,
    }

    # ── Widgets estáticos ───────────────────────────────────────────────────────
    barra        = ft.ProgressBar(value=0, color=AZUL_CLARO, bgcolor=GRIS_CLARO,
                                  height=12, border_radius=6)
    txt_est      = ft.Text("Sin datos", size=12, color=GRIS, italic=True)
    txt_flujo    = ft.Text("—",     size=17, weight=ft.FontWeight.W_700, color=AZUL)
    txt_temp     = ft.Text("—",     size=17, weight=ft.FontWeight.W_700, color=NARANJA)
    txt_hoy      = ft.Text("0.0 L", size=17, weight=ft.FontWeight.W_700, color=VERDE)
    txt_semana   = ft.Text("0.0 L", size=17, weight=ft.FontWeight.W_700, color=AZUL_OSC)
    dot_conn     = ft.Container(width=8, height=8, border_radius=4, bgcolor=ROJO)
    lbl_conn     = ft.Text("Sin conexión", size=11, color=ROJO)

    # Gauge container (se actualiza recargando src)
    gauge_path   = generar_gauge(0, 0)
    gauge_img    = ft.Container(width=220, height=220)

    def refresh_gauge():
        gauge_img.content = mk_img(gauge_path, 220, 220)

    refresh_gauge()

    # Contenedores dinámicos (chip fuga, chip válvula, botón válvula)
    chip_fuga_c    = ft.Container()
    chip_valvula_c = ft.Container()
    btn_valvula_c  = ft.Container()
    lista_alertas  = ft.ListView(expand=True, spacing=8,  padding=ft.padding.all(12))
    lista_hist     = ft.ListView(expand=True, spacing=6,  padding=ft.padding.all(12))

    snack = ft.SnackBar(content=ft.Text(""), bgcolor=AZUL, duration=2500)
    page.overlay.append(snack)

    def snk(msg, color=AZUL):
        snack.content = ft.Text(msg, color=BLANCO)
        snack.bgcolor = color
        snack.open    = True
        page.update()

    # ── Rebuild dinámicos ───────────────────────────────────────────────────────
    def rebuild():
        fuga    = e["fuga"]
        abierta = e["valvula"]

        chip_fuga_c.content = chip(
            ICO_WARN  if fuga    else ICO_CHECK,
            ROJO      if fuga    else VERDE,
            "¡Fuga!"  if fuga    else "Sin fugas",
            ROJO      if fuga    else VERDE,
            ROJO_CLARO if fuga   else VERDE_CLARO,
            ROJO      if fuga    else VERDE,
        )
        chip_valvula_c.content = chip(
            ICO_UNLOCK if abierta else ICO_LOCK,
            "#00e5ff"  if abierta else "#7a8ba0",
            "Abierta"  if abierta else "Cerrada",
            "#00e5ff"  if abierta else "#7a8ba0",
            "#001a1f"  if abierta else "#111c28",
            "#00e5ff"  if abierta else "#1e2d3d",
        )
        btn_valvula_c.content = ft.ElevatedButton(
            content=ft.Row([
                ico(ICO_LOCK if abierta else ICO_UNLOCK, BLANCO, 18),
                ft.Text(
                    "Cerrar válvula" if abierta else "Abrir válvula",
                    size=14, weight=ft.FontWeight.W_600, color=BLANCO,
                ),
            ], spacing=8, tight=True, alignment=ft.MainAxisAlignment.CENTER),
            bgcolor="#ff3d57" if abierta else "#00c853",
            expand=True,
            on_click=lambda ev: _dispatch_valvula(ev),
            style=ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=12),
                padding=ft.padding.symmetric(horizontal=20, vertical=14),
            ),
        )

    # _dispatch_valvula se define más abajo; rebuild() se llama después

    # ── Actualizar UI ───────────────────────────────────────────────────────────
    def actualizar_ui():
        pct = e["pct"] / 100.0
        # Gauge
        generar_gauge(pct, e["nivel"])
        refresh_gauge()

        # Barra
        barra.value = pct
        barra.color = gauge_color(pct)

        # Estado texto
        if e["nivel"] == 0:
            txt_est.value = "Sin datos"; txt_est.color = GRIS
        elif pct < 0.2:
            txt_est.value = "⚠️ Nivel crítico"; txt_est.color = ROJO
        elif pct < 0.5:
            txt_est.value = "Nivel bajo"; txt_est.color = NARANJA
        else:
            txt_est.value = "✓ Normal";  txt_est.color = VERDE

        txt_flujo.value  = f"{e['flujo']:.1f} lpm"
        txt_temp.value   = f"{e['temp']:.1f} °C"
        txt_hoy.value    = f"{e['consumo_hoy']:.1f} L"
        txt_semana.value = f"{e['consumo_semana']:.1f} L"

        dot_conn.bgcolor = VERDE if e["conectado"] else ROJO
        lbl_conn.value   = e["ultima_act"] if e["conectado"] else "Sin conexión"
        lbl_conn.color   = VERDE if e["conectado"] else ROJO

        rebuild()

    # ── Alertas ─────────────────────────────────────────────────────────────────
    def actualizar_alertas():
        lista_alertas.controls.clear()
        if not e["alertas"]:
            lista_alertas.controls.append(ft.Container(
                content=ft.Column([
                    ico(ICO_NOTIF, GRIS_CLARO, 48),
                    ft.Text("Sin alertas", color=GRIS, size=14),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
                alignment=ft.alignment.center, padding=50,
            ))
            return
        for a in e["alertas"]:
            es = a.get("tipo") == "fuga"
            c  = ROJO if es else NARANJA
            bg = ROJO_CLARO if es else NARANJA_C
            ts = str(a.get("timestamp", ""))[:19].replace("T", " ")
            lista_alertas.controls.append(ft.Container(
                content=ft.Row([
                    ft.Container(content=ico(ICO_WARN, c, 22),
                                 bgcolor=bg, border_radius=10, padding=10),
                    ft.Column([
                        ft.Text("Fuga" if es else "Alerta",
                                size=13, weight=ft.FontWeight.W_700, color="#e8f4fd"),
                        ft.Text(a.get("mensaje", ""), size=12, color=GRIS),
                        ft.Text(ts, size=11, color=GRIS),
                    ], spacing=2, expand=True),
                ], spacing=12, vertical_alignment=ft.CrossAxisAlignment.START),
                bgcolor="#111c28", border_radius=12, padding=14,
                border=ft.border.all(1.5, c),
            ))

    # ── Historial ───────────────────────────────────────────────────────────────
    def actualizar_historial():
        lista_hist.controls.clear()
        if not e["historial"]:
            lista_hist.controls.append(ft.Container(
                content=ft.Column([
                    ico(ICO_HISTORY, GRIS_CLARO, 48),
                    ft.Text("Sin mediciones aún", color=GRIS, size=14),
                    ft.Text("Presiona 'Simular lectura'", color=GRIS, size=12),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
                alignment=ft.alignment.center, padding=50,
            ))
            return
        lista_hist.controls.append(ft.Container(
            content=ft.Row([
                ft.Text("Nivel",  size=11, weight=ft.FontWeight.W_700, color=AZUL_OSC, expand=True),
                ft.Text("Flujo",  size=11, weight=ft.FontWeight.W_700, color=AZUL_OSC, expand=True),
                ft.Text("Temp",   size=11, weight=ft.FontWeight.W_700, color=AZUL_OSC, expand=True),
                ft.Text("Hora",   size=11, weight=ft.FontWeight.W_700, color=AZUL_OSC, expand=2),
            ]),
            bgcolor="#0d2040", border_radius=8,
            padding=ft.padding.symmetric(horizontal=14, vertical=10),
        ))
        for i, h in enumerate(e["historial"][:20]):
            ts = str(h.get("timestamp", ""))[:16].replace("T", " ")
            lista_hist.controls.append(ft.Container(
                content=ft.Row([
                    ft.Text(f"{h.get('nivel_litros') or 0:.0f} L", size=12, expand=True),
                    ft.Text(f"{h.get('flujo_lpm') or 0:.1f}",      size=12, expand=True),
                    ft.Text(f"{h.get('temperatura_c') or 0:.1f}°",  size=12, expand=True),
                    ft.Text(ts, size=11, color=GRIS, expand=2),
                ]),
                bgcolor="#111c28" if i % 2 == 0 else "#0d1620",
                border_radius=8,
                padding=ft.padding.symmetric(horizontal=14, vertical=10),
            ))

    # ── Polling ─────────────────────────────────────────────────────────────────
    def polling():
        nv_ant = None
        while True:
            try:
                d = get_nivel()
                if d:
                    e["conectado"] = True
                    nv = float(d.get("nivel_litros") or 0)
                    e["nivel"] = nv
                    e["pct"]   = float(d.get("porcentaje") or 0)
                    e["flujo"] = float(d.get("flujo_lpm") or 0)
                    e["temp"]  = float(d.get("temperatura_c") or 25)
                    e["fuga"]  = bool(d.get("fuga_detectada", False))
                    if nv_ant is not None and nv < nv_ant:
                        diff = nv_ant - nv
                        e["consumo_hoy"]    += diff
                        e["consumo_semana"] += diff
                    nv_ant = nv
                    ts = str(d.get("timestamp",""))[:19].replace("T"," ")
                    e["ultima_act"] = f"Act. {ts}"
                al = get_alertas()
                if al is not None: e["alertas"]  = al
                hi = get_historial(1)
                if hi is not None: e["historial"] = hi
            except Exception:
                e["conectado"] = False
            try:
                t = e["tab"]
                if t == 0:   actualizar_ui()
                elif t == 1: actualizar_alertas()
                elif t == 2: actualizar_historial()
                page.update()
            except Exception:
                pass
            time.sleep(3)

    # ── Acciones ────────────────────────────────────────────────────────────────
    def on_valvula(ev):
        r = cerrar_valvula() if e["valvula"] else abrir_valvula()
        if r:
            e["valvula"] = r.get("abierta", False)
            actualizar_ui()
            snk("Válvula abierta ✓" if e["valvula"] else "Válvula cerrada ✓",
                VERDE if e["valvula"] else ROJO)
        else:
            snk("Backend no disponible", ROJO)

    # Dispatcher para que rebuild() pueda referenciar on_valvula antes de su definición
    def _dispatch_valvula(ev):
        on_valvula(ev)

    # Llamar rebuild() AQUI, ya que on_valvula ya está definida
    rebuild()

    def on_simular(ev):
        nv = random.uniform(150, 900)
        fl = random.uniform(0.5, 8)
        tmp = random.uniform(19, 30)
        r = simular_dato(nv, fl, tmp)
        if r:
            e.update({"nivel": r.get("nivel_litros", nv), "pct": r.get("porcentaje", 0),
                      "flujo": r.get("flujo_lpm", fl), "temp": r.get("temperatura_c", tmp),
                      "fuga": r.get("fuga_detectada", False), "conectado": True})
            actualizar_ui()
            snk(f"Lectura: {nv:.0f} L  {fl:.1f} lpm", AZUL)
        else:
            snk("Backend no disponible — ejecuta: cargo run", ROJO)

    def on_fuga(ev):
        r = simular_dato(nivel=30.0, flujo=18.0, temperatura=25.0)
        if r:
            e.update({"fuga": True, "nivel": 30.0, "flujo": 18.0,
                      "pct": 3.0, "conectado": True})
            actualizar_ui()
            snk("⚠️ Fuga activa: 18 lpm, 30 L", ROJO)
        else:
            snk("Backend no disponible", ROJO)

    def on_reset(ev):
        e.update({"consumo_hoy": 0.0, "consumo_semana": 0.0})
        actualizar_ui()
        snk("Consumo reiniciado ✓", VERDE)

    # ══════════════════════════════════════════════════════════════════════════
    # CONSTRUCCIÓN DE PANTALLAS
    # ══════════════════════════════════════════════════════════════════════════

    # ── AppBar personalizado (sin usar page.appbar para control total) ─────────
    def appbar_widget(titulo, bg=AZUL):
        return ft.Container(
            content=ft.Row([
                ft.Container(
                    content=mk_img("assets/logo.png", 36, 36),
                    width=36, height=36,
                    border_radius=ft.border_radius.all(18),
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                ),
                ft.Text(titulo, size=17, weight=ft.FontWeight.W_900,
                        color=BLANCO, expand=True),
                ft.Row([dot_conn, lbl_conn], spacing=5),
            ], spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            bgcolor="#0a1628",
            border=ft.border.only(bottom=ft.BorderSide(1, "#1a8cff")),
            padding=ft.padding.symmetric(horizontal=14, vertical=13),
        )

    # ── Pestaña 0: INICIO ──────────────────────────────────────────────────────
    tab_inicio = ft.Column([
        appbar_widget("NakuySystem"),
        ft.Container(
            content=ft.Column([
                ft.Container(height=12),
                # Nivel
                card(ft.Column([
                    ft.Row([
                        ft.Text("Nivel del tinaco", size=13, color=GRIS,
                                weight=ft.FontWeight.W_600),
                        ft.Container(expand=True),
                        txt_est,
                    ]),
                    ft.Container(height=6),
                    ft.Row([gauge_img], alignment=ft.MainAxisAlignment.CENTER),
                    ft.Container(height=8),
                    barra,
                    ft.Container(height=4),
                    ft.Row([
                        ft.Text("0%",   size=10, color=GRIS),
                        ft.Text("50%",  size=10, color=GRIS),
                        ft.Text("100%", size=10, color=GRIS),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ], spacing=0)),
                ft.Container(height=10),
                # Chips
                ft.Row([chip_fuga_c, chip_valvula_c], spacing=10),
                ft.Container(height=10),
                # Métricas
                ft.Row([
                    metrica_card(ICO_WATER,  AZUL_CLARO, "#e0f7fa", "Flujo actual", txt_flujo),
                    metrica_card(ICO_THERMO, NARANJA,    NARANJA_C, "Temperatura",  txt_temp),
                ], spacing=10),
                ft.Container(height=8),
                ft.Row([
                    metrica_card(ICO_TODAY, VERDE,    VERDE_CLARO,      "Consumo hoy",    txt_hoy),
                    metrica_card(ICO_WEEK,  AZUL_OSC, "#0d2040","Consumo semana", txt_semana),
                ], spacing=10),
                ft.Container(height=10),
                # Válvula
                card(ft.Column([
                    ft.Row([
                        ico(ICO_REMOTE, AZUL, 18),
                        ft.Text("Control de electroválvula", size=13,
                                color=AZUL_OSC, weight=ft.FontWeight.W_700),
                    ], spacing=8),
                    ft.Text("Abre o cierra el suministro.", size=11, color=GRIS),
                    ft.Container(height=10),
                    ft.Row([btn_valvula_c]),
                ], spacing=6)),
                ft.Container(height=10),
                # Demo
                card(ft.Column([
                    ft.Row([
                        ft.Container(
                            content=ico(ICO_SCIENCE, AZUL, 18),
                            bgcolor="#0d2040", border_radius=8, padding=6,
                        ),
                        ft.Column([
                            ft.Text("Modo Demo", size=13, color=AZUL_OSC,
                                    weight=ft.FontWeight.W_700),
                            ft.Text("Prueba sin hardware físico", size=11, color=GRIS),
                        ], spacing=1),
                    ], spacing=10),
                    ft.Container(height=10),
                    ft.Row([
                        btn_sec("Simular lectura", ICO_PLAY,    AZUL, AZUL_SUPER+"80", on_simular),
                        btn_sec("Simular fuga",    ICO_WARN,    ROJO, ROJO_CLARO,      on_fuga),
                    ], spacing=10),
                    ft.Container(height=8),
                    btn_sec("Reiniciar consumo", ICO_RELOAD, GRIS, GRIS_CLARO, on_reset),
                ], spacing=0), borde=AZUL_CLARO),
                ft.Container(height=20),
            ], spacing=0, scroll=ft.ScrollMode.AUTO),
            padding=ft.padding.symmetric(horizontal=12),
            expand=True,
        ),
    ], spacing=0, expand=True)

    # ── Pestaña 1: ALERTAS ─────────────────────────────────────────────────────
    tab_alertas = ft.Column([
        appbar_widget(f"Alertas", ROJO),
        ft.Container(content=lista_alertas, expand=True),
    ], spacing=0, expand=True)

    # ── Pestaña 2: HISTORIAL ───────────────────────────────────────────────────
    tab_historial = ft.Column([
        appbar_widget("Historial"),
        ft.Container(content=lista_hist, expand=True),
    ], spacing=0, expand=True)

    # ── Pestaña 3: AJUSTES ─────────────────────────────────────────────────────
    tab_ajustes = ft.Column([
        appbar_widget("Ajustes"),
        ft.Container(
            content=ft.Column([
                ft.Container(height=14),
                # Logo
                card(ft.Column([
                    ft.Row([
                        ft.Container(
                            content=mk_img("assets/logo.png", 80, 80),
                            width=80, height=80,
                            border_radius=ft.border_radius.all(40),
                            clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                        ),
                    ], alignment=ft.MainAxisAlignment.CENTER),
                    ft.Container(height=8),
                    ft.Text("NakuySystem", size=22, weight=ft.FontWeight.W_900,
                            color=AZUL, text_align=ft.TextAlign.CENTER),
                    ft.Text("La herramienta del agua", size=12, color=GRIS,
                            italic=True, text_align=ft.TextAlign.CENTER),
                    ft.Text("Zoque: Në (agua) + -kuy (herramienta)",
                            size=11, color=GRIS, text_align=ft.TextAlign.CENTER),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=4)),
                ft.Container(height=10),
                seccion("Dispositivo", [
                    tile(ICO_WATER,  "Depósito",   "Tinaco Bioplas — 1000 L",  AZUL_CLARO),
                    tile(ICO_SENSOR, "Sensor",     "HLK-LD6001A · Radar 60 GHz", AZUL),
                    tile(ICO_MEMORY, "Procesador", "FPGA Tang Nano 9K · RISC-V", AZUL_OSC),
                ]),
                ft.Container(height=10),
                seccion("Conectividad", [
                    tile(ICO_API,   "Backend",        "http://127.0.0.1:8080", VERDE),
                    tile(ICO_SYNC,  "Actualización",  "Cada 3 segundos",       VERDE),
                    tile(ICO_CLOUD, "Protocolo",      "MQTT over Wi-Fi",       VERDE),
                ]),
                ft.Container(height=10),
                seccion("Acerca de", [
                    tile(ICO_INFO,   "Versión",       "NakuySystem v1.0 · INNOVATEC 2025"),
                    tile(ICO_SCHOOL, "Instituto",     "TecNM · México"),
                    tile(ICO_SOLAR,  "Alimentación",  "Solar + LiFePO4 · 5 días", NARANJA),
                ]),
                ft.Container(height=20),
            ], spacing=0, scroll=ft.ScrollMode.AUTO),
            padding=ft.padding.symmetric(horizontal=12),
            expand=True,
        ),
    ], spacing=0, expand=True)

    # ══════════════════════════════════════════════════════════════════════════
    # BARRA DE NAVEGACIÓN MANUAL (botones, compatible con todas las versiones)
    # ══════════════════════════════════════════════════════════════════════════
    tabs   = [tab_inicio, tab_alertas, tab_historial, tab_ajustes]
    labels = ["Inicio", "Alertas", "Historial", "Ajustes"]
    icons  = [ICO_HOME, ICO_NOTIF, ICO_HISTORY, ICO_CONFIG]

    area = ft.Container(content=tab_inicio, expand=True)

    nav_botones = []

    def mk_nav_btn(idx):
        activo = e["tab"] == idx
        return ft.Container(
            content=ft.Column([
                ico(icons[idx], AZUL if activo else GRIS, 22),
                ft.Text(labels[idx], size=10,
                        color=AZUL if activo else GRIS,
                        weight=ft.FontWeight.W_600 if activo else ft.FontWeight.W_400),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=2),
            expand=True,
            padding=ft.padding.symmetric(vertical=8),
            bgcolor="#0d2040" if activo else "#0a1628",
            border_radius=10,
            on_click=lambda ev, i=idx: navegar(i),
        )

    nav_row_cont = ft.Container()

    def rebuild_nav():
        nav_row_cont.content = ft.Container(
            content=ft.Row(
                [mk_nav_btn(i) for i in range(4)],
                alignment=ft.MainAxisAlignment.SPACE_AROUND,
            ),
            bgcolor="#0a1628",
            padding=ft.padding.symmetric(horizontal=8, vertical=4),
            border=ft.border.only(top=ft.BorderSide(1, "#1a8cff")),
        )

    def navegar(idx: int):
        e["tab"] = idx
        if idx == 1: actualizar_alertas()
        if idx == 2: actualizar_historial()
        area.content = tabs[idx]
        rebuild_nav()
        page.update()

    rebuild_nav()

    page.add(ft.Column([
        ft.Container(content=area, expand=True),
        nav_row_cont,
    ], spacing=0, expand=True))

    navegar(0)
    threading.Thread(target=polling, daemon=True).start()


if __name__ == "__main__":
    ft.app(target=main, assets_dir="assets")
