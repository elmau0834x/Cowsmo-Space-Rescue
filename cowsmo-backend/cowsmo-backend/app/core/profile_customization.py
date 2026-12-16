PROFILE_FRAMES = [
    {"id": "spring", "name": "Primavera", "description": "Flores y brotes nuevos"},
    {"id": "summer", "name": "Verano", "description": "Sol y cielos despejados"},
    {"id": "autumn", "name": "Otoño", "description": "Hojas de tonos cálidos"},
    {"id": "winter", "name": "Invierno", "description": "Copos y cristal de hielo"},
]

PROFILE_BADGES = {
    "first_steps": {
        "id": "first_steps",
        "name": "Inicio de juego",
        "description": "Completaste tu primera etapa en Cowsmo.",
        "icon": "rocket",
    },
    "hidden_champion": {
        "id": "hidden_champion",
        "name": "Logro oculto",
        "description": "Descubriste un desafío difícil de encontrar.",
        "icon": "sparkles",
    },
}

PROFILE_FRAME_IDS = {frame["id"] for frame in PROFILE_FRAMES}
