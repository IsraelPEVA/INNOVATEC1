use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
pub struct Dispositivo {
    pub id: Option<i32>,
    pub tipo: String,
    pub nombre: Option<String>,
    pub capacidad_litros: Option<f32>,
}
