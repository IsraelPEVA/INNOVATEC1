use axum::{
    extract::{State, Path},
    routing::{get, post},
    Json, Router,
};
use std::sync::Arc;
use chrono::Utc;
use serde::{Deserialize, Serialize};

use crate::state::AppState;
use crate::models::medicion::Medicion;
use crate::services::deteccion_fugas::detectar_fuga;

pub fn routes() -> Router<Arc<AppState>> {
    Router::new()
        .route("/", post(guardar_medicion))
        .route("/:id", get(obtener_mediciones))
}

#[derive(Serialize)]
pub struct NivelActual {
    pub nivel_litros: f32,
    pub temperatura_c: f32,
    pub flujo_lpm: f32,
    pub fuga_detectada: bool,
    pub porcentaje: f32,
    pub timestamp: String,
}

#[derive(Deserialize)]
pub struct SimularPayload {
    pub nivel: Option<f32>,
    pub flujo: Option<f32>,
    pub temperatura: Option<f32>,
}

async fn guardar_medicion(
    State(state): State<Arc<AppState>>,
    Json(data): Json<Medicion>,
) -> Json<&'static str> {

    let ts = Utc::now().to_rfc3339();
    let _ = sqlx::query!(
        "INSERT INTO mediciones (dispositivo_id, nivel_litros, temperatura_c, flujo_lpm, timestamp)
        VALUES (?, ?, ?, ?, ?)",
        data.dispositivo_id,
        data.nivel_litros,
        data.temperatura_c,
        data.flujo_lpm,
        ts
    )
    .execute(&state.db)
    .await;

    Json("ok")
}

pub async fn nivel_actual(
    State(state): State<Arc<AppState>>,
) -> Json<NivelActual> {

    // Obtener la última medición del dispositivo 1
    let row = sqlx::query!(
        "SELECT nivel_litros, temperatura_c, flujo_lpm, timestamp
         FROM mediciones WHERE dispositivo_id = 1
         ORDER BY id DESC LIMIT 1"
    )
    .fetch_optional(&state.db)
    .await
    .unwrap_or(None);

    if let Some(r) = row {
        let nivel = r.nivel_litros.unwrap_or(0.0) as f32;
        let flujo = r.flujo_lpm.unwrap_or(0.0) as f32;
        let temp  = r.temperatura_c.unwrap_or(25.0) as f32;
        let fuga  = detectar_fuga(flujo, nivel);
        // Capacidad por defecto 1000L para porcentaje
        let porcentaje = (nivel / 1000.0 * 100.0).min(100.0);
        Json(NivelActual {
            nivel_litros: nivel,
            temperatura_c: temp,
            flujo_lpm: flujo,
            fuga_detectada: fuga,
            porcentaje,
            timestamp: r.timestamp.unwrap_or_default(),
        })
    } else {
        // Sin datos aún — devolver valores de ejemplo
        Json(NivelActual {
            nivel_litros: 0.0,
            temperatura_c: 25.0,
            flujo_lpm: 0.0,
            fuga_detectada: false,
            porcentaje: 0.0,
            timestamp: Utc::now().to_rfc3339(),
        })
    }
}

pub async fn simular_dato(
    State(state): State<Arc<AppState>>,
    Json(payload): Json<SimularPayload>,
) -> Json<NivelActual> {

    let nivel = payload.nivel.unwrap_or(750.0);
    let flujo = payload.flujo.unwrap_or(2.5);
    let temp  = payload.temperatura.unwrap_or(24.0);
    let ts    = Utc::now().to_rfc3339();
    let fuga  = detectar_fuga(flujo, nivel);

    // Asegurar que existe el dispositivo 1
    let _ = sqlx::query!(
        "INSERT OR IGNORE INTO dispositivos (id, tipo, nombre, capacidad_litros) VALUES (1, 'tinaco', 'Tinaco Principal', 1000)"
    )
    .execute(&state.db)
    .await;

    let _ = sqlx::query!(
        "INSERT INTO mediciones (dispositivo_id, nivel_litros, temperatura_c, flujo_lpm, timestamp)
         VALUES (1, ?, ?, ?, ?)",
        nivel, temp, flujo, ts
    )
    .execute(&state.db)
    .await;

    if fuga {
        let msg = format!("Fuga simulada: flujo {} lpm, nivel {} L", flujo, nivel);
        let _ = sqlx::query!(
            "INSERT INTO alertas (dispositivo_id, tipo, mensaje, timestamp) VALUES (1, 'fuga', ?, ?)",
            msg, ts
        )
        .execute(&state.db)
        .await;
    }

    let porcentaje = (nivel / 1000.0 * 100.0).min(100.0);

    Json(NivelActual {
        nivel_litros: nivel,
        temperatura_c: temp,
        flujo_lpm: flujo,
        fuga_detectada: fuga,
        porcentaje,
        timestamp: ts,
    })
}

async fn obtener_mediciones(
    Path(id): Path<i32>,
    State(state): State<Arc<AppState>>,
) -> Json<Vec<serde_json::Value>> {

    let rows = sqlx::query!(
        "SELECT nivel_litros, temperatura_c, flujo_lpm, timestamp
         FROM mediciones
         WHERE dispositivo_id = ?
         ORDER BY id DESC
         LIMIT 20",
        id
    )
    .fetch_all(&state.db)
    .await
    .unwrap_or_default();

    let result: Vec<serde_json::Value> = rows.iter().map(|r| {
        serde_json::json!({
            "nivel_litros": r.nivel_litros,
            "temperatura_c": r.temperatura_c,
            "flujo_lpm": r.flujo_lpm,
            "timestamp": r.timestamp,
        })
    }).collect();

    Json(result)
}
