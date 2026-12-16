import re
import unicodedata


SOCIAL_LOCATIONS = {
    "México": [
        "Aguascalientes", "Baja California", "Baja California Sur", "Campeche",
        "Chiapas", "Chihuahua", "Ciudad de México", "Coahuila", "Colima",
        "Durango", "Estado de México", "Guanajuato", "Guerrero", "Hidalgo",
        "Jalisco", "Michoacán", "Morelos", "Nayarit", "Nuevo León", "Oaxaca",
        "Puebla", "Querétaro", "Quintana Roo", "San Luis Potosí", "Sinaloa",
        "Sonora", "Tabasco", "Tamaulipas", "Tlaxcala", "Veracruz", "Yucatán",
        "Zacatecas",
    ],
    "Colombia": [
        "Amazonas", "Antioquia", "Arauca", "Atlántico", "Bogotá D.C.",
        "Bolívar", "Boyacá", "Caldas", "Caquetá", "Casanare", "Cauca",
        "Cesar", "Chocó", "Córdoba", "Cundinamarca", "Guainía", "Guaviare",
        "Huila", "La Guajira", "Magdalena", "Meta", "Nariño", "Norte de Santander",
        "Putumayo", "Quindío", "Risaralda", "San Andrés y Providencia",
        "Santander", "Sucre", "Tolima", "Valle del Cauca", "Vaupés", "Vichada",
    ],
    "Chile": [
        "Arica y Parinacota", "Tarapacá", "Antofagasta", "Atacama", "Coquimbo",
        "Valparaíso", "Metropolitana de Santiago", "Libertador General Bernardo O'Higgins",
        "Maule", "Ñuble", "Biobío", "La Araucanía", "Los Ríos", "Los Lagos",
        "Aysén del General Carlos Ibáñez del Campo",
        "Magallanes y de la Antártica Chilena",
    ],
    "Argentina": [
        "Buenos Aires", "Catamarca", "Chaco", "Chubut", "Ciudad Autónoma de Buenos Aires",
        "Córdoba", "Corrientes", "Entre Ríos", "Formosa", "Jujuy", "La Pampa",
        "La Rioja", "Mendoza", "Misiones", "Neuquén", "Río Negro", "Salta",
        "San Juan", "San Luis", "Santa Cruz", "Santa Fe", "Santiago del Estero",
        "Tierra del Fuego", "Tucumán",
    ],
    "Perú": [
        "Amazonas", "Áncash", "Apurímac", "Arequipa", "Ayacucho", "Cajamarca",
        "Callao", "Cusco", "Huancavelica", "Huánuco", "Ica", "Junín", "La Libertad",
        "Lambayeque", "Lima", "Loreto", "Madre de Dios", "Moquegua", "Pasco",
        "Piura", "Puno", "San Martín", "Tacna", "Tumbes", "Ucayali",
    ],
    "Ecuador": [
        "Azuay", "Bolívar", "Cañar", "Carchi", "Chimborazo", "Cotopaxi",
        "El Oro", "Esmeraldas", "Galápagos", "Guayas", "Imbabura", "Loja",
        "Los Ríos", "Manabí", "Morona Santiago", "Napo", "Orellana", "Pastaza",
        "Pichincha", "Santa Elena", "Santo Domingo de los Tsáchilas", "Sucumbíos",
        "Tungurahua", "Zamora Chinchipe",
    ],
    "Bolivia": [
        "Beni", "Chuquisaca", "Cochabamba", "La Paz", "Oruro", "Pando",
        "Potosí", "Santa Cruz", "Tarija",
    ],
    "Venezuela": [
        "Amazonas", "Anzoátegui", "Apure", "Aragua", "Barinas", "Bolívar",
        "Carabobo", "Cojedes", "Delta Amacuro", "Distrito Capital", "Falcón",
        "Guárico", "La Guaira", "Lara", "Mérida", "Miranda", "Monagas",
        "Nueva Esparta", "Portuguesa", "Sucre", "Táchira", "Trujillo",
        "Yaracuy", "Zulia",
    ],
    "Uruguay": [
        "Artigas", "Canelones", "Cerro Largo", "Colonia", "Durazno", "Flores",
        "Florida", "Lavalleja", "Maldonado", "Montevideo", "Paysandú",
        "Río Negro", "Rivera", "Rocha", "Salto", "San José", "Soriano",
        "Tacuarembó", "Treinta y Tres",
    ],
    "Paraguay": [
        "Alto Paraguay", "Alto Paraná", "Amambay", "Boquerón", "Caaguazú",
        "Caazapá", "Canindeyú", "Central", "Concepción", "Cordillera",
        "Guairá", "Itapúa", "Misiones", "Ñeembucú", "Paraguarí", "Presidente Hayes",
        "San Pedro", "Asunción",
    ],
    "Costa Rica": [
        "Alajuela", "Cartago", "Guanacaste", "Heredia", "Limón", "Puntarenas",
        "San José",
    ],
    "Panamá": [
        "Bocas del Toro", "Chiriquí", "Coclé", "Colón", "Darién", "Herrera",
        "Los Santos", "Panamá", "Panamá Oeste", "Veraguas", "Emberá-Wounaan",
        "Guna Yala", "Ngäbe-Buglé", "Naso Tjër Di", "Kuna de Madungandí",
        "Kuna de Wargandí",
    ],
    "Guatemala": [
        "Alta Verapaz", "Baja Verapaz", "Chimaltenango", "Chiquimula", "El Progreso",
        "Escuintla", "Guatemala", "Huehuetenango", "Izabal", "Jalapa", "Jutiapa",
        "Petén", "Quetzaltenango", "Quiché", "Retalhuleu", "Sacatepéquez",
        "San Marcos", "Santa Rosa", "Sololá", "Suchitepéquez", "Totonicapán",
        "Zacapa",
    ],
    "Honduras": [
        "Atlántida", "Choluteca", "Colón", "Comayagua", "Copán", "Cortés",
        "El Paraíso", "Francisco Morazán", "Gracias a Dios", "Intibucá",
        "Islas de la Bahía", "La Paz", "Lempira", "Ocotepeque", "Olancho",
        "Santa Bárbara", "Valle", "Yoro",
    ],
    "El Salvador": [
        "Ahuachapán", "Cabañas", "Chalatenango", "Cuscatlán", "La Libertad",
        "La Paz", "La Unión", "Morazán", "San Miguel", "San Salvador",
        "San Vicente", "Santa Ana", "Sonsonate", "Usulután",
    ],
    "Nicaragua": [
        "Boaco", "Carazo", "Chinandega", "Chontales", "Estelí", "Granada",
        "Jinotega", "León", "Madriz", "Managua", "Masaya", "Matagalpa",
        "Nueva Segovia", "Río San Juan", "Rivas", "Costa Caribe Norte",
        "Costa Caribe Sur",
    ],
    "España": [
        "Andalucía", "Aragón", "Asturias", "Islas Baleares", "Canarias",
        "Cantabria", "Castilla-La Mancha", "Castilla y León", "Cataluña",
        "Comunidad Valenciana", "Extremadura", "Galicia", "La Rioja",
        "Comunidad de Madrid", "Región de Murcia", "Navarra", "País Vasco",
        "Ceuta", "Melilla",
    ],
    "Brasil": [
        "Acre", "Alagoas", "Amapá", "Amazonas", "Bahía", "Ceará", "Distrito Federal",
        "Espírito Santo", "Goiás", "Maranhão", "Mato Grosso", "Mato Grosso do Sul",
        "Minas Gerais", "Pará", "Paraíba", "Paraná", "Pernambuco", "Piauí",
        "Rio de Janeiro", "Rio Grande do Norte", "Rio Grande do Sul", "Rondônia",
        "Roraima", "Santa Catarina", "São Paulo", "Sergipe", "Tocantins",
    ],
    "Estados Unidos": [
        "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado",
        "Connecticut", "Delaware", "Florida", "Georgia", "Hawaii", "Idaho",
        "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana", "Maine",
        "Maryland", "Massachusetts", "Michigan", "Minnesota", "Mississippi",
        "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire", "New Jersey",
        "New Mexico", "New York", "North Carolina", "North Dakota", "Ohio",
        "Oklahoma", "Oregon", "Pennsylvania", "Rhode Island", "South Carolina",
        "South Dakota", "Tennessee", "Texas", "Utah", "Vermont", "Virginia",
        "Washington", "West Virginia", "Wisconsin", "Wyoming", "District of Columbia",
    ],
    "Canadá": [
        "Alberta", "Columbia Británica", "Isla del Príncipe Eduardo", "Manitoba",
        "Nuevo Brunswick", "Nueva Escocia", "Nunavut", "Ontario", "Quebec",
        "Saskatchewan", "Territorios del Noroeste", "Terranova y Labrador", "Yukón",
    ],
}


LOCATION_SEED_COPY = {
    "green": {
        "Español": [
            ("Cuidado del agua", "Desde {region}, {country}: ¿qué hábito sencillo podríamos probar esta semana para ahorrar agua?"),
            ("Flora y fauna", "En {region}, {country}, ¿qué planta o animal te gustaría aprender a reconocer durante un paseo?"),
            ("Reutilización", "Reto para {region}, {country}: convierte un envase limpio en algo útil y comparte tu idea."),
            ("Acción comunitaria", "¿Qué espacio de {region}, {country}, agradecería una pequeña jornada de limpieza organizada con cuidado?"),
            ("Reciclaje", "En {region}, {country}, separa los residuos de casa por un día: ¿qué materiales podrían tener otro uso?"),
            ("Áreas verdes", "Imagina un rincón con sombra y plantas para {region}, {country}. ¿Qué dibujarías en tu propuesta?"),
            ("Menos residuos", "¿Dónde podríamos evitar empaques de un solo uso en la rutina diaria de {region}, {country}?"),
            ("Clima", "Lleva un diario del clima de {region}, {country} durante tres días y dibuja los cambios que observes."),
        ],
        "English": [
            ("Water conservation", "From {region}, {country}: what simple habit could we try this week to save water?"),
            ("Plants and wildlife", "In {region}, {country}, what plant or animal would you like to learn to recognize on a walk?"),
            ("Reuse", "A challenge for {region}, {country}: turn a clean container into something useful and share your idea."),
            ("Community action", "What place in {region}, {country}, could use a small, carefully planned community clean-up?"),
            ("Recycling", "In {region}, {country}, sort household waste for one day: which materials could be used again?"),
            ("Green spaces", "Picture a shady, plant-filled corner for {region}, {country}. What would you include in your design?"),
            ("Less waste", "Where could people avoid single-use packaging in everyday life around {region}, {country}?"),
            ("Weather", "Keep a three-day weather journal for {region}, {country}, and sketch the changes you notice."),
        ],
    },
    "blue": {
        "Español": [
            ("Niveles y desafíos", "Reto de Cowsmo para {region}, {country}: supera una sección del nivel sin perder estrellas. ¿Qué ruta probarías?"),
            ("Estrategias de juego", "En una partida de Cowsmo desde {region}, {country}, ¿prefieres practicar los saltos o planear primero la ruta?"),
            ("Diseño de niveles", "Propón un obstáculo nuevo para un nivel de Cowsmo inspirado en {region}, {country}. ¿Cómo se superaría?"),
            ("Juego cooperativo", "Reto cooperativo de Cowsmo para {region}, {country}: una persona observa los obstáculos y otra planea el siguiente movimiento."),
            ("Consejos de juego", "Antes de empezar un nivel de Cowsmo, ¿qué revisarías primero si juegas desde {region}, {country}?"),
            ("Avatares", "Diseña una apariencia para tu avatar de Cowsmo inspirada en algo que te guste de {region}, {country}."),
            ("Progreso en el juego", "¿Qué meta pequeña te pondrías en tu próxima partida de Cowsmo desde {region}, {country}?"),
            ("Mecánicas de juego", "Inventa una habilidad especial para un juego de Cowsmo y cuéntanos cómo ayudaría a jugadores de {region}, {country}."),
        ],
        "English": [
            ("Levels and challenges", "Cowsmo challenge for {region}, {country}: clear part of a level without losing stars. Which route would you try?"),
            ("Game strategies", "In a Cowsmo match from {region}, {country}, would you practice the jumps or plan your route first?"),
            ("Level design", "Suggest a new obstacle for a Cowsmo level inspired by {region}, {country}. How could players beat it?"),
            ("Co-op gameplay", "Cowsmo co-op challenge for {region}, {country}: one player watches for obstacles while the other plans the next move."),
            ("Gaming tips", "Before starting a Cowsmo level, what would you check first if you were playing from {region}, {country}?"),
            ("Avatars", "Design a Cowsmo avatar look inspired by something you like about {region}, {country}."),
            ("Game progress", "What small goal would you set for your next Cowsmo session from {region}, {country}?"),
            ("Game mechanics", "Invent a special ability for a Cowsmo game and explain how it could help players in {region}, {country}."),
        ],
    },
}


def build_location_seed_posts():
    posts = []
    for country_index, (country, regions) in enumerate(SOCIAL_LOCATIONS.items()):
        for region_index, region in enumerate(regions):
            for zone in ("green", "blue"):
                for language in ("Español", "English"):
                    copy_options = LOCATION_SEED_COPY[zone][language]
                    copy_index = (country_index + region_index) % len(copy_options)
                    category, template = copy_options[copy_index]
                    content = template.format(region=region, country=country)
                    slug = unicodedata.normalize("NFKD", f"{country}-{region}-{zone}-{language}")
                    slug = "".join(char for char in slug if not unicodedata.combining(char)).lower()
                    slug = re.sub(r"[^a-z0-9]+", "-", slug).strip("-")
                    posts.append({
                        "_id": f"seed-social-location-{slug}",
                        "zone": zone,
                        "country": country,
                        "region": region,
                        "language": language,
                        "category": category,
                        "content": content,
                        "days_ago": 1,
                    })
    return posts
