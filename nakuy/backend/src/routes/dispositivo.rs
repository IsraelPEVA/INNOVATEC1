use axum::{Json, extract::State};
use serde::{Deserialize, Serialize};
use std::sync::Arc;
use chrono::Utc;

use crate::state::AppState;
use crate::services::deteccion_fugas::detectar_fuga;

#[derive(Deserialize)]
pub struct SensorData {
    pub nivel: f32,
    pub temperatura: f32,
    pub flujo: f32,
    pub dispositivo_id: Option<i32>,
}

#[derive(Serialize)]
pub struct ApiResponse {
    pub status: String,
    pub fuga_detectada: bool,
}

pub async fn recibir_datos(
    State(state): State<Arc<AppState>>,
    Json(data): Json<SensorData>,
) -> Json<ApiResponse> {

    let dispositivo_id = data.dispositivo_id.unwrap_or(1);
    let fuga = detectar_fuga(data.flujo, data.nivel);
    let ts = Utc::now().to_rfc3339();

    let _ = sqlx::query!(
        "INSERT INTO mediciones (dispositivo_id, nivel_litros, temperatura_c, flujo_lpm, timestamp)
         VALUES (?, ?, ?, ?, ?)",
        dispositivo_id,
        data.nivel,
        data.temperatura,
        data.flujo,
        ts
    )
    .execute(&state.db)
    .await;

    if fuga {
        let msg = format!("Fuga detectada — flujo: {} lpm, nivel: {} L", data.flujo, data.nivel);
        let _ = sqlx::query!(
            "INSERT INTO alertas (dispositivo_id, tipo, mensaje, timestamp) VALUES (?, 'fuga', ?, ?)",
            dispositivo_id,
            msg,
            ts
        )
        .execute(&state.db)
        .await;
    }

    println!("📡 Datos recibidos → nivel: {}L  flujo: {} lpm  fuga: {}", data.nivel, data.flujo, fuga);

    Json(ApiResponse {
        status: "ok".into(),
        fuga_detectada: fuga,
    })
}
