# 💧 NakuySystem — Guía de instalación y ejecución
**"La herramienta del agua"** · INNOVATEC 2025 · TecNM

---

## ⚡ Requisitos previos

| Herramienta | Versión mínima | Descarga |
|---|---|---|
| Rust | 1.75+ | https://rustup.rs |
| Python | 3.11+ | https://python.org/downloads |
| pip | incluido con Python | — |
| Flutter *(solo para APK)* | 3.19+ | https://flutter.dev/docs/get-started/install |

---

## 🖥️ PASO 1 — Ejecutar el Backend (Rust)

```bash
# Entrar a la carpeta del backend
cd nakuy/backend

# Compilar y ejecutar  (la primera vez tarda ~3-5 min descargando dependencias)
cargo run
```

Verás en la terminal:
```
🚀 NakuySystem backend corriendo en http://127.0.0.1:8080
📡 Esperando conexiones...
```

El backend crea automáticamente `nakuy.db` (SQLite) con todas las tablas.

> **Nota:** Si cargo no está instalado, primero instala Rust desde https://rustup.rs
> Luego abre una terminal nueva y ya estará disponible.

---

## 📱 PASO 2 — Ejecutar la App (Flet / Python)

```bash
# Entrar a la carpeta del frontend
cd nakuy/frontend

# Instalar dependencias de Python
pip install -r requirements.txt

# Ejecutar la app  (abre una ventana de escritorio que simula el móvil)
python main.py
```

La ventana que abre **es exactamente como se ve en el celular**.

---

## 🎮 PASO 3 — Probar funciones sin hardware

Una vez que la app esté abierta y el backend corriendo, en la pantalla principal:

- Botón **"Simular lectura"** → inserta una medición aleatoria (nivel, flujo, temperatura)
- Botón **"Simular fuga"** → inserta nivel bajo + flujo alto, el sistema detecta la fuga y genera alerta
- Botón **"Abrir/Cerrar válvula"** → cambia el estado real en la base de datos
- Pestaña **Alertas** → muestra las fugas detectadas
- Pestaña **Historial** → tabla con todas las mediciones

---

## 📦 PASO 4 — Generar APK para Android

### 4.1 Instalar Flutter
1. Descargar desde https://flutter.dev/docs/get-started/install/windows
2. Extraer y agregar `flutter/bin` al PATH
3. Ejecutar `flutter doctor` para verificar

### 4.2 Instalar Android Studio
1. Descargar desde https://developer.android.com/studio
2. Instalar con el Android SDK incluido
3. En Android Studio → SDK Manager → instalar **Android SDK 33+** y **NDK 25+**

### 4.3 Aceptar licencias de Android
```bash
flutter doctor --android-licenses
# Responder 'y' a todo
```

### 4.4 Construir el APK
```bash
cd nakuy/frontend
flet build apk --project nakuy --product "NakuySystem" --org com.tecnm.nakuy
```

El APK se genera en:
```
nakuy/frontend/build/apk/nakuy.apk
```

Instala el APK en cualquier teléfono Android con:
```bash
adb install build/apk/nakuy.apk
```

O simplemente copia el archivo `.apk` al teléfono y ábrelo desde el administrador de archivos
(necesitas tener activado "Instalar apps de fuentes desconocidas" en ajustes del teléfono).

> ⚠️ **Importante para la presentación:** El APK se conecta a `http://127.0.0.1:8080`.
> Para que el teléfono se conecte al backend corriendo en tu PC, ambos deben estar
> en la misma red Wi-Fi. Cambia en `frontend/api/api_client.py` la línea:
> ```python
> BASE_URL = "http://TU_IP_LOCAL:8080/api"  # ejemplo: http://192.168.1.100:8080/api
> ```

---

## 🗂️ Estructura del proyecto

```
nakuy/
├── backend/               ← Rust (Axum + SQLite)
│   ├── src/
│   │   ├── main.rs        ← Servidor HTTP principal
│   │   ├── routes/
│   │   │   ├── mediciones.rs   ← GET /api/nivel, POST /api/simular
│   │   │   ├── valvula.rs      ← GET/POST /api/valvula
│   │   │   ├── alertas.rs      ← GET /api/alertas
│   │   │   └── dispositivo.rs  ← POST /api/dispositivo (hardware)
│   │   ├── services/
│   │   │   └── deteccion_fugas.rs  ← Lógica: flujo>10 y nivel<5 = fuga
│   │   └── models/
│   ├── migrations/        ← SQL: dispositivos, mediciones, alertas, config
│   └── Cargo.toml
│
├── frontend/              ← Python + Flet
│   ├── main.py            ← App principal (todas las pantallas)
│   ├── api/
│   │   └── api_client.py  ← HTTP client para el backend
│   └── requirements.txt
│
├── deployment/            ← Docker, nginx, systemd
└── docs/
```

---

## 🔌 API del backend (resumen)

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/api/nivel` | Última medición (nivel, flujo, temp, fuga, %) |
| GET | `/api/mediciones/1` | Historial últimas 20 mediciones |
| GET | `/api/valvula` | Estado actual de la válvula |
| POST | `/api/valvula/toggle` | Alternar abierta/cerrada |
| POST | `/api/valvula/abrir` | Abrir válvula |
| POST | `/api/valvula/cerrar` | Cerrar válvula |
| GET | `/api/alertas` | Lista de alertas |
| POST | `/api/simular` | Insertar medición simulada (demo) |
| POST | `/api/dispositivo` | Recibir datos del hardware real |

---

## 🚨 Solución de problemas comunes

**`cargo: command not found`**
→ Instala Rust: https://rustup.rs · Luego abre una terminal nueva.

**`error[E0425]: cannot find function nivel_actual`**
→ Asegúrate de tener el archivo `routes/mediciones.rs` actualizado.

**La app dice "Sin conexión"**
→ Verifica que el backend esté corriendo (`cargo run` en la carpeta `backend`).

**`flet build apk` falla**
→ Ejecuta `flutter doctor` y soluciona los problemas que marque en rojo.

**APK no se conecta desde el teléfono**
→ Cambia `127.0.0.1` por la IP local de tu PC en `api_client.py`.

---

*NakuySystem — Zoque: Në (agua) + -kuy (herramienta) = "La herramienta del agua"*
*Desarrollado con Tectuinno-micro, primer microcontrolador RISC-V mexicano · TecNM*
