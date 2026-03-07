pub fn detectar_fuga(flujo: f32, nivel: f32) -> bool {

    if flujo > 10.0 && nivel < 5.0 {
        return true;
    }

    false
}