use axum::{
    routing::{get, post},
    Router, Json,
    extract::State,
};
use std::sync::Arc;
use serde::Serialize;
use crate::state::AppState;

pub fn routes() -> Router<Arc<AppState>> {
    Router::new()
        .route("/", get(estado_valvula))
        .route("/toggle", post(control_valvula))
        .route("/abrir", post(abrir_valvula))
        .route("/cerrar", post(cerrar_valvula))
}

#[derive(Serialize)]
pub struct EstadoValvula {
    pub abierta: bool,
    pub estado: String,
}

// Estado de la válvula guardado en SQLite (tabla config)
pub async fn estado_valvula(
    State(state): State<Arc<AppState>>,
) -> Json<EstadoValvula> {
    let row = sqlx::query!(
        "SELECT valor FROM config WHERE clave = 'valvula_abierta' LIMIT 1"
    )
    .fetch_optional(&state.db)
    .await
    .unwrap_or(None);

    let abierta = row
        .and_then(|r| r.valor)
        .map(|v| v == "1")
        .unwrap_or(false);

    Json(EstadoValvula {
        abierta,
        estado: if abierta { "abierta".into() } else { "cerrada".into() },
    })
}

pub async fn control_valvula(
    State(state): State<Arc<AppState>>,
) -> Json<EstadoValvula> {
    // Leer estado actual y alternarlo
    let row = sqlx::query!(
        "SELECT valor FROM config WHERE clave = 'valvula_abierta' LIMIT 1"
    )
    .fetch_optional(&state.db)
    .await
    .unwrap_or(None);

    let actual = row.and_then(|r| r.valor).map(|v| v == "1").unwrap_or(false);
    let nuevo = if actual { "0" } else { "1" };

    let _ = sqlx::query!(
        "INSERT INTO config (clave, valor) VALUES ('valvula_abierta', ?)
         ON CONFLICT(clave) DO UPDATE SET valor = excluded.valor",
        nuevo
    )
    .execute(&state.db)
    .await;

    let abierta = nuevo == "1";
    println!("🚰 Válvula → {}", if abierta { "ABIERTA" } else { "CERRADA" });

    Json(EstadoValvula {
        abierta,
        estado: if abierta { "abierta".into() } else { "cerrada".into() },
    })
}

pub async fn abrir_valvula(
    State(state): State<Arc<AppState>>,
) -> Json<EstadoValvula> {
    let _ = sqlx::query!(
        "INSERT INTO config (clave, valor) VALUES ('valvula_abierta', '1')
         ON CONFLICT(clave) DO UPDATE SET valor = '1'"
    )
    .execute(&state.db)
    .await;

    println!("🚰 Válvula → ABIERTA");
    Json(EstadoValvula { abierta: true, estado: "abierta".into() })
}

pub async fn cerrar_valvula(
    State(state): State<Arc<AppState>>,
) -> Json<EstadoValvula> {
    let _ = sqlx::query!(
        "INSERT INTO config (clave, valor) VALUES ('valvula_abierta', '0')
         ON CONFLICT(clave) DO UPDATE SET valor = '0'"
    )
    .execute(&state.db)
    .await;

    println!("🚰 Válvula → CERRADA");
    Json(EstadoValvula { abierta: false, estado: "cerrada".into() })
}
