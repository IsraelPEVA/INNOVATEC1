use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
pub struct Medicion {
    pub dispositivo_id: i32,
    pub nivel_litros: f32,
    pub temperatura_c: f32,
    pub flujo_lpm: f32,
}