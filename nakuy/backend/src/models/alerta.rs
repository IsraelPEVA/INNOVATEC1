use serde::{Deserialize, Serialize};

#[derive(Debug, Serialize, Deserialize)]
pub struct Alerta {
    pub id: Option<i32>,
    pub dispositivo_id: i32,
    pub tipo: String,
    pub mensaje: String,
    pub timestamp: Option<String>,
}
