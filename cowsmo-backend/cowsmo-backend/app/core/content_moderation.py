import re
import unicodedata


_BLOCKED_TERMS = {
    "asshole", "bastard", "bitch", "bullshit", "cabron", "chingar",
    "dumbass", "estupido", "fuck", "gilipollas", "hijueputa", "imbecil",
    "idiot", "idiota", "joder", "malparido", "maricon", "mierda", "moron",
    "pendejo", "puta", "puto", "shit", "stupid", "verga",
}

_THREAT_PHRASES = {
    "go kill yourself",
    "i will hurt you",
    "i will kill you",
    "kill yourself",
    "te voy a hacer dano",
    "te voy a golpear",
    "te voy a matar",
    "voy a golpearte",
    "voy a matarte",
}


def _normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    without_accents = "".join(char for char in decomposed if not unicodedata.combining(char))
    substitutions = {"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"}
    leetspeak_normalized = without_accents.translate(str.maketrans(substitutions))
    joined_punctuation = re.sub(r"(?<=\w)[^\w\s]+(?=\w)", "", leetspeak_normalized)
    return " ".join(re.findall(r"\w+", joined_punctuation))


def moderation_violation(text: str) -> str | None:
    normalized = _normalize(text)
    words = set(normalized.split())
    if words.intersection(_BLOCKED_TERMS):
        return "lenguaje ofensivo"
    if any(f" {phrase} " in f" {normalized} " for phrase in _THREAT_PHRASES):
        return "amenazas o incitación a la violencia"
    return None


def moderation_error_message(text: str) -> str | None:
    reason = moderation_violation(text)
    if reason:
        return f"Publicación bloqueada por el filtro de convivencia ({reason}). Revisa el texto y vuelve a intentarlo."
    return None


def censor_text(text: str) -> tuple[str, str | None]:
    reason = moderation_violation(text)
    if not reason:
        return text, None
    return "[Contenido censurado por el filtro de convivencia]", reason
