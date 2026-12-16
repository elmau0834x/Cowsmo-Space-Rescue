import { useState } from "react";
import { X } from "lucide-react";
import { Button, Notice } from "./UI";
import { TranslateTree } from "./TranslateTree";
import { SocialPostComposer } from "./SocialPostComposer";
import type { SocialPostComposerDraft } from "./SocialPostComposer";
import { getApiError } from "../lib/api";
import { socialService } from "../lib/socialService";
import type { SocialPost } from "../lib/socialService";
import "./SocialPostEditDialog.css";

interface Props {
  post: SocialPost;
  onClose: () => void;
  onSaved: (post: SocialPost) => void;
}

export function SocialPostEditDialog({ post, onClose, onSaved }: Props) {
  const [draft, setDraft] = useState<SocialPostComposerDraft>({
    zone: post.zone,
    privacy: post.privacy ?? "public",
    country: post.country,
    region: post.region,
    language: post.language,
    category: post.category,
    content: post.content,
    media_url: post.mediaUrl ?? "",
    media_base64: "",
    status: "published",
  });
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const save = async (nextDraft: SocialPostComposerDraft) => {
    setSaving(true);
    setError("");
    try {
      const updated = await socialService.updatePost(post.id, {
        zone: nextDraft.zone,
        privacy: nextDraft.privacy,
        country: nextDraft.country.trim(),
        region: nextDraft.region.trim(),
        language: nextDraft.language,
        category: nextDraft.category.trim(),
        content: nextDraft.content.trim(),
        media_url: nextDraft.media_url.trim() || null,
        media_base64: nextDraft.media_base64 || undefined,
      });
      onSaved(updated);
      onClose();
    } catch (cause) {
      setError(getApiError(cause));
    } finally {
      setSaving(false);
    }
  };

  return <TranslateTree><div className="social-post-edit-overlay">
    <section className="paper-card social-post-edit-dialog" role="dialog" aria-modal="true" aria-labelledby="social-post-edit-title">
      <div className="social-post-edit-heading">
        <div><span className="eyebrow">SOCIAL · EDICIÓN</span><h2 id="social-post-edit-title">Editar publicación</h2></div>
        <Button type="button" variant="ghost" aria-label="Cerrar edición" onClick={onClose}><X size={18}/></Button>
      </div>
      {error && <Notice type="error">{error}</Notice>}
      <SocialPostComposer
        draft={draft}
        editing
        allowStatusChange={false}
        saving={saving}
        noticeTitle="Solo tú puedes editar esta publicación. El filtro de convivencia seguirá activo."
        onChange={setDraft}
        onSubmit={save}
        onCancel={onClose}
      />
    </section>
  </div></TranslateTree>;
}
