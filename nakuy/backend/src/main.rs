use dotenvy::dotenv;
use axum::{
    routing::{get, post},
    Router,
};
use sqlx::sqlite::SqlitePoolOptions;
use std::sync::Arc;
use tokio::net::TcpListener;
use tower_http::cors::{CorsLayer, Any};

mod config;
mod models;
mod routes;
mod services;
mod state;
mod utils;

use state::AppState;

#[tokio::main]
async fn main() {
    dotenv().ok();

    let pool = SqlitePoolOptions::new()
        .max_connections(5)
        .connect("sqlite:nakuy.db")
        .await
        .expect("Error conectando a SQLite");

    sqlx::migrate!("./migrations")
        .run(&pool)
        .await
        .expect("Error ejecutando migraciones");

    let state = Arc::new(AppState { db: pool });

    let cors = CorsLayer::new()
        .allow_origin(Any)
        .allow_methods(Any)
        .allow_headers(Any);

    let app = Router::new()
        .nest("/api/mediciones", routes::mediciones::routes())
        .nest("/api/valvula", routes::valvula::routes())
        .nest("/api/alertas", routes::alertas::routes())
        .route("/api/dispositivo", post(routes::dispositivo::recibir_datos))
        .route("/api/nivel", get(routes::mediciones::nivel_actual))
        .route("/api/simular", post(routes::mediciones::simular_dato))
        .with_state(state)
        .layer(cors);

    println!("🚀 NakuySystem backend corriendo en http://127.0.0.1:8080");

    let listener = TcpListener::bind("0.0.0.0:8080")
        .await
        .unwrap();

    axum::serve(listener, app)
        .await
        .unwrap();
}