"""
NakuySystem — Componente de gráfica de consumo
Reservado para uso futuro con matplotlib o plotly
"""

def generar_datos_grafica(historial: list) -> dict:
    """Prepara datos de historial para graficar consumo."""
    if not historial:
        return {"labels": [], "valores": []}
    labels  = [str(h.get("timestamp", ""))[:16].replace("T", " ") for h in historial]
    valores = [float(h.get("nivel_litros") or 0) for h in historial]
    return {"labels": labels[::-1], "valores": valores[::-1]}
