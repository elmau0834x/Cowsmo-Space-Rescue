import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { ImagePlus, Send } from "lucide-react";
import { Button, ErrorText, Field, Notice, TextAreaField } from "./UI";
import { SocialLocationFields } from "./SocialLocationFields";
import { TranslateTree } from "./TranslateTree";
import type { CommunityZone, SocialPostPrivacy } from "../lib/socialService";
import "./SocialPostComposer.css";

export type SocialPostStatus = "draft" | "published" | "hidden";

export interface SocialPostComposerDraft {
  zone: CommunityZone;
  privacy: SocialPostPrivacy;
  country: string;
  region: string;
  language: "Español" | "English";
  category: string;
  content: string;
  media_url: string;
  media_base64: string;
  status: SocialPostStatus;
}

interface Props {
  draft: SocialPostComposerDraft;
  editing?: boolean;
  allowStatusChange?: boolean;
  allowPrivacyChange?: boolean;
  saving?: boolean;
  noticeTitle?: string;
  onChange: (draft: SocialPostComposerDraft) => void;
  onSubmit: (draft: SocialPostComposerDraft) => Promise<void>;
  onCancel?: () => void;
}

export function SocialPostComposer({
  draft,
  editing = false,
  allowStatusChange = true,
  allowPrivacyChange = true,
  saving = false,
  noticeTitle,
  onChange,
  onSubmit,
  onCancel,
}: Props) {
  const [error, setError] = useState("");

  useEffect(() => setError(""), [draft.country, draft.region, draft.category, draft.content]);

  const selectImage = (file: File | undefined) => {
    setError("");
    if (!file) {
      onChange({ ...draft, media_url: "", media_base64: "" });
      return;
    }
    if (!["image/png", "image/jpeg", "image/webp", "image/gif"].includes(file.type)) {
      setError("Solo se permiten imágenes PNG, JPEG, WEBP o GIF.");
      return;
    }
    if (file.size > 2 * 1024 * 1024) {
      setError("La imagen debe pesar 2 MB o menos.");
      return;
    }
    const reader = new FileReader();
    reader.onload = () => onChange({
      ...draft,
      media_url: "",
      media_base64: typeof reader.result === "string" ? reader.result : "",
    });
    reader.onerror = () => setError("No se pudo leer la imagen seleccionada.");
    reader.readAsDataURL(file);
  };

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setError("");
    await onSubmit(draft);
  };

  return <TranslateTree><form className="social-composer-form" onSubmit={handleSubmit}>
    {noticeTitle && <Notice type="info">{noticeTitle}</Notice>}
    <label className="field"><span>Zona</span><select value={draft.zone} onChange={(event) => onChange({ ...draft, zone: event.target.value as CommunityZone })}><option value="green">Zona Verde</option><option value="blue">Zona Azul · Gaming</option></select></label>
    {allowPrivacyChange && <label className="field"><span>Privacidad de la publicación</span><select value={draft.privacy} onChange={(event) => onChange({ ...draft, privacy: event.target.value as SocialPostPrivacy })}><option value="public">Pública</option><option value="private">Privada (solo tú)</option></select></label>}
    <Field label="Categoría" value={draft.category} onChange={(event) => onChange({ ...draft, category: event.target.value })} required maxLength={60} placeholder="Ej. Conservación"/>
    <SocialLocationFields country={draft.country} region={draft.region} onChange={(country, region) => onChange({ ...draft, country, region })}/>
    <label className="field"><span>Idioma</span><select value={draft.language} onChange={(event) => onChange({ ...draft, language: event.target.value as "Español" | "English" })}><option value="Español">Español</option><option value="English">English</option></select></label>
    <TextAreaField label="Texto de la publicación" value={draft.content} onChange={(event) => onChange({ ...draft, content: event.target.value })} required minLength={1} maxLength={2000} rows={5} placeholder="Comparte una idea, experiencia o descubrimiento..."/>
    <label className="social-image-field"><span><ImagePlus size={16}/>Imagen (opcional, máximo 2 MB)</span><input type="file" accept="image/png,image/jpeg,image/webp,image/gif" onChange={(event) => selectImage(event.target.files?.[0])}/></label>
    {(draft.media_base64 || draft.media_url) && <img className="social-composer-preview" src={draft.media_base64 || draft.media_url} alt="Vista previa de la publicación"/>}
    {editing && allowStatusChange && <label className="field"><span>Estado</span><select value={draft.status} onChange={(event) => onChange({ ...draft, status: event.target.value as SocialPostStatus })}><option value="draft">Borrador</option><option value="published">Publicar ahora</option><option value="hidden">Oculta</option></select></label>}
    {error && <ErrorText>{error}</ErrorText>}
    <div className="social-composer-actions">
      <Button type="submit" disabled={saving}><Send size={15}/>{saving ? "Guardando..." : editing ? "Guardar cambios" : "Crear publicación"}</Button>
      {editing && onCancel && <Button type="button" variant="ghost" onClick={onCancel}>Cancelar edición</Button>}
    </div>
  </form></TranslateTree>;
}
