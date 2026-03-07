use axum::{
    extract::{State, Path},
    routing::get,
    Router, Json,
};
use std::sync::Arc;
use serde::Serialize;
use crate::state::AppState;

pub fn routes() -> Router<Arc<AppState>> {
    Router::new()
        .route("/", get(listar_alertas))
        .route("/:id", get(alertas_dispositivo))
}

#[derive(Serialize)]
pub struct Alerta {
    pub id: i64,
    pub dispositivo_id: i64,
    pub tipo: String,
    pub mensaje: String,
    pub timestamp: String,
}

pub async fn listar_alertas(
    State(state): State<Arc<AppState>>,
) -> Json<Vec<Alerta>> {

    let rows = sqlx::query!(
        "SELECT id, dispositivo_id, tipo, mensaje, timestamp
         FROM alertas ORDER BY id DESC LIMIT 20"
    )
    .fetch_all(&state.db)
    .await
    .unwrap_or_default();

    let alertas: Vec<Alerta> = rows.iter().map(|r| Alerta {
        id: r.id,
        dispositivo_id: r.dispositivo_id.unwrap_or(0),
        tipo: r.tipo.clone().unwrap_or_default(),
        mensaje: r.mensaje.clone().unwrap_or_default(),
        timestamp: r.timestamp.clone().unwrap_or_default(),
    }).collect();

    Json(alertas)
}

pub async fn alertas_dispositivo(
    Path(id): Path<i32>,
    State(state): State<Arc<AppState>>,
) -> Json<Vec<Alerta>> {

    let rows = sqlx::query!(
        "SELECT id, dispositivo_id, tipo, mensaje, timestamp
         FROM alertas WHERE dispositivo_id = ?
         ORDER BY id DESC LIMIT 10",
        id
    )
    .fetch_all(&state.db)
    .await
    .unwrap_or_default();

    let alertas: Vec<Alerta> = rows.iter().map(|r| Alerta {
        id: r.id,
        dispositivo_id: r.dispositivo_id.unwrap_or(0),
        tipo: r.tipo.clone().unwrap_or_default(),
        mensaje: r.mensaje.clone().unwrap_or_default(),
        timestamp: r.timestamp.clone().unwrap_or_default(),
    }).collect();

    Json(alertas)
}
