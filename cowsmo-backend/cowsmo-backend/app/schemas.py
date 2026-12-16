from pydantic import BaseModel, EmailStr, Field, ConfigDict, model_validator
from pydantic import field_validator
from typing import Literal
from urllib.parse import urlparse
from app.core.content_moderation import moderation_error_message
from app.core.social_locations import SOCIAL_LOCATIONS
from app.core.profile_customization import PROFILE_BADGES, PROFILE_FRAME_IDS


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=10, max_length=128)
    username: str = Field(min_length=3, max_length=30, pattern=r"^[a-zA-Z0-9_]+$")
    display_name: str = Field(min_length=1, max_length=60)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    device_id: str | None = None
    device_name: str | None = None
    platform: Literal["pwa", "flutter", "unity_windows", "unity_android"] = "pwa"


class EmailActionRequest(BaseModel):
    email: EmailStr


class OneTimeTokenRequest(BaseModel):
    token: str = Field(min_length=20, max_length=256)


class PasswordResetRequest(OneTimeTokenRequest):
    new_password: str = Field(min_length=10, max_length=128)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=10, max_length=128)

    @model_validator(mode="after")
    def validate_password_change(self):
        if self.current_password == self.new_password:
            raise ValueError("La nueva contraseña debe ser diferente a la actual")
        return self


class RefreshRequest(BaseModel):
    refresh_token: str


class ProfileUpdate(BaseModel):
    display_name: str | None = Field(default=None, min_length=1, max_length=60)
    biography: str | None = Field(default=None, max_length=500)
    avatar_url: str | None = Field(default=None, max_length=3000000)
    equipped_frame: str | None = None
    featured_badges: list[str] | None = Field(default=None, max_length=3)
    language: Literal["es", "en"] | None = None
    theme: Literal["light", "dark", "system"] | None = None
    notifications_enabled: bool | None = None
    social_country: str | None = Field(default=None, max_length=80)
    social_region: str | None = Field(default=None, max_length=100)
    social_language: Literal["Español", "English"] | None = None
    social_zone: Literal["green", "blue"] | None = None
    social_blocked_users: list[str] | None = None
    social_interaction_notifications: bool | None = None
    social_publication_privacy: Literal["public", "followers", "private"] | None = None
    social_content_filter: Literal["strict", "standard", "minimal"] | None = None

    @model_validator(mode="after")
    def validate_social_location(self):
        country = self.social_country
        region = self.social_region
        if country is not None or region is not None:
            if not country or not region or region not in SOCIAL_LOCATIONS.get(country, []):
                raise ValueError("Selecciona un país y una región válidos del catálogo Social")
        return self

    @field_validator("avatar_url")
    @classmethod
    def validate_avatar_url(cls, value: str | None) -> str | None:
        if value is None or not value:
            return value
        if value.startswith(("data:image/png;base64,", "data:image/jpeg;base64,", "data:image/webp;base64,")):
            return value
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("El avatar debe ser una imagen PNG, JPEG, WEBP o una URL HTTP/HTTPS")
        return value

    @model_validator(mode="after")
    def validate_profile_customization(self):
        if self.equipped_frame is not None and self.equipped_frame not in PROFILE_FRAME_IDS:
            raise ValueError("El marco seleccionado no está disponible")
        if self.featured_badges is not None:
            if len(set(self.featured_badges)) != len(self.featured_badges):
                raise ValueError("No puedes destacar una insignia más de una vez")
            if any(badge not in PROFILE_BADGES for badge in self.featured_badges):
                raise ValueError("La insignia seleccionada no está disponible")
        return self


class ProgressUpdate(BaseModel):
    current_world_id: str | None = Field(default=None, min_length=1)
    current_level_id: str | None = Field(default=None, min_length=1)
    completed_levels: list[str] = Field(default_factory=list)
    completed_secret_objectives: list[Literal["cowsmo-hidden-rescue"]] = Field(
        default_factory=list,
        description="Declaraciones del cliente; no constituyen evidencia verificada del objetivo.",
    )
    total_play_time_seconds: int = Field(ge=0, strict=True)
    base_version: int = Field(ge=0, strict=True)

    @field_validator("current_world_id", "current_level_id")
    @classmethod
    def validate_optional_catalog_id(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            raise ValueError("El identificador no puede estar vacío")
        return value

    @field_validator("completed_levels")
    @classmethod
    def validate_completed_level_ids(cls, values: list[str]) -> list[str]:
        normalized = [value.strip() for value in values]
        if any(not value for value in normalized):
            raise ValueError("Los identificadores de nivel no pueden estar vacíos")
        return list(dict.fromkeys(normalized))

    @field_validator("completed_secret_objectives")
    @classmethod
    def deduplicate_secret_objectives(cls, values: list[str]) -> list[str]:
        return list(dict.fromkeys(values))


class ScoreSubmission(BaseModel):
    attempt_id: str = Field(min_length=1)
    world_id: str = Field(min_length=1)
    level_id: str = Field(min_length=1)
    score: int = Field(ge=0, strict=True)
    duration_seconds: int = Field(gt=0, strict=True)
    platform: Literal["unity_windows", "unity_android"]

    @field_validator("attempt_id", "world_id", "level_id")
    @classmethod
    def validate_score_identifiers(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("El identificador no puede estar vacío")
        return value


class FavoriteCreate(BaseModel):
    target_type: Literal["character", "planet", "article", "post"]
    target_id: str


class SocialReportCreate(BaseModel):
    target: Literal["post", "profile"]
    reason: str = Field(min_length=3, max_length=500)

    @field_validator("reason")
    @classmethod
    def validate_reason(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Describe brevemente el motivo del reporte")
        return normalized


class SocialReportResolution(BaseModel):
    status: Literal["approved", "rejected"]
    reported_user_points_change: int = Field(default=0, ge=-120, le=120)
    reporter_points_change: int = Field(default=0, ge=-120, le=120)
    resolution_note: str = Field(default="", max_length=500)

    @field_validator("resolution_note")
    @classmethod
    def normalize_resolution_note(cls, value: str) -> str:
        return value.strip()


class SystemAnnouncement(BaseModel):
    title: str = Field(min_length=3, max_length=120)
    message: str = Field(min_length=1, max_length=1000)

    @field_validator("title", "message")
    @classmethod
    def validate_announcement_text(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Este campo no puede estar vacío")
        return normalized


class SocialHideCreate(BaseModel):
    scope: Literal["post", "author"]


class SocialCommentCreate(BaseModel):
    text: str = Field(min_length=1, max_length=400)
    parent_comment_id: str | None = None

    @field_validator("text")
    @classmethod
    def validate_comment_text(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("El comentario no puede estar vacío")
        return normalized


class WikiDetails(BaseModel):
    record_code: str | None = None
    editorial_note: str | None = None
    subtitle: str | None = None
    description: str | None = None
    image_url: str | None = None
    gallery: list[str] = Field(default_factory=list)
    type: str | None = None
    location: str | None = None
    related_elements: str | None = None
    entry_status: str | None = None
    characteristics: str | None = None
    inhabitants: str | None = None
    environmental_conditions: str | None = None
    natural_resources: str | None = None
    species: str | None = None
    story_role: str | None = None
    personality: str | None = None
    abilities: str | None = None
    equipment: str | None = None
    background: str | None = None
    relationships: str | None = None
    requirement: str | None = None
    unlock_conditions: str | None = None
    related_level: str | None = None
    rarity: str | None = None
    obtained_at: str | None = None
    number: str | None = None
    primary_objective: str | None = None
    secondary_objectives: str | None = None
    characters: str | None = None
    enemies: str | None = None
    mechanics: str | None = None
    tools: str | None = None
    collectibles: str | None = None
    rewards: str | None = None
    badges: str | None = None
    zones: str | None = None
    related_levels: str | None = None
    points_of_interest: str | None = None
    resources: str | None = None
    legend: str | None = None
    act_number: str | None = None
    full_story: str | None = None
    key_events: str | None = None
    related_chapters: str | None = None


class WikiCreate(BaseModel):
    title: str = Field(min_length=3, max_length=160)
    slug: str = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    category: str
    content: str = Field(min_length=1)
    status: Literal["draft", "pending_review", "published"] = "draft"
    details: WikiDetails | None = None


class RoleUpdate(BaseModel):
    role: Literal["user", "admin"]


class StatusUpdate(BaseModel):
    status: Literal["active", "locked", "disabled"]


class SeasonCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    description: str | None = None
    start_date: str
    end_date: str
    status: Literal["scheduled", "active"] = "scheduled"


class SocialPostCreate(BaseModel):
    zone: Literal["green", "blue"]
    privacy: Literal["public", "private"] = "public"
    country: str = Field(min_length=1, max_length=80)
    region: str = Field(min_length=1, max_length=100)
    language: Literal["Español", "English"]
    category: str = Field(min_length=1, max_length=60)
    content: str = Field(min_length=1, max_length=2000)
    media_url: str | None = Field(default=None, max_length=2048)
    media_base64: str | None = Field(default=None, max_length=7000000)
    status: Literal["draft", "published", "hidden"] = "draft"

    @field_validator("country", "region", "category", "content")
    @classmethod
    def validate_nonblank_text(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("Este campo no puede estar vacío")
        return normalized

    @field_validator("media_url")
    @classmethod
    def validate_media_url(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("La imagen debe usar una URL HTTP o HTTPS válida")
        return value

    @model_validator(mode="after")
    def validate_location(self):
        if self.region not in SOCIAL_LOCATIONS.get(self.country, []):
            raise ValueError("Selecciona un país y una región válidos del catálogo Social")
        return self

    @field_validator("media_base64")
    @classmethod
    def validate_update_media_base64(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not value.startswith(("data:image/png;", "data:image/jpeg;", "data:image/webp;", "data:image/gif;")):
            raise ValueError("Formatos de imagen admitidos: PNG, JPEG, WEBP y GIF")
        if ";base64," not in value:
            raise ValueError("La imagen debe enviarse codificada en Base64")
        return value

    @field_validator("media_base64")
    @classmethod
    def validate_media_base64(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if not value.startswith("data:image/") or ";base64," not in value:
            raise ValueError("La imagen debe enviarse como una imagen PNG, JPEG, WEBP o GIF válida")
        if not value.startswith(("data:image/png;", "data:image/jpeg;", "data:image/webp;", "data:image/gif;")):
            raise ValueError("Formatos de imagen admitidos: PNG, JPEG, WEBP y GIF")
        return value


class SocialPostUpdate(BaseModel):
    zone: Literal["green", "blue"] | None = None
    privacy: Literal["public", "private"] | None = None
    country: str | None = Field(default=None, min_length=1, max_length=80)
    region: str | None = Field(default=None, min_length=1, max_length=100)
    language: Literal["Español", "English"] | None = None
    category: str | None = Field(default=None, min_length=1, max_length=60)
    content: str | None = Field(default=None, min_length=1, max_length=2000)
    media_url: str | None = Field(default=None, max_length=2048)
    media_base64: str | None = Field(default=None, max_length=7000000)
    status: Literal["draft", "published", "hidden"] | None = None

    @field_validator("country", "region", "category", "content")
    @classmethod
    def validate_nonblank_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        normalized = value.strip()
        if not normalized:
            raise ValueError("Este campo no puede estar vacío")
        return normalized

    @field_validator("media_url")
    @classmethod
    def validate_media_url(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("La imagen debe usar una URL HTTP o HTTPS válida")
        return value

    @model_validator(mode="after")
    def validate_location(self):
        if self.country is not None or self.region is not None:
            if not self.country or not self.region or self.region not in SOCIAL_LOCATIONS.get(self.country, []):
                raise ValueError("Selecciona un país y una región válidos del catálogo Social")
        return self
