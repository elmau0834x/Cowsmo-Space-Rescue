import { useEffect, useState } from "react";
import { Edit3, Eye, EyeOff, ImagePlus, Leaf, RefreshCw, Star, Trash2 } from "lucide-react";
import { api, getApiError } from "../lib/api";
import { Button, Card, Empty, Loading, Notice, PageTitle } from "../components/UI";
import { TranslateTree } from "../components/TranslateTree";
import { SocialPostComposer } from "../components/SocialPostComposer";
import type { SocialPostComposerDraft, SocialPostStatus } from "../components/SocialPostComposer";
import type { CommunityZone } from "../lib/socialService";
import type { SocialPostPrivacy } from "../lib/socialService";
import { useAuth } from "../context/AuthContext";
import { useRealtimeRevision } from "../context/RealtimeContext";
import "./AdminSocialPage.css";

type PostStatus = SocialPostStatus;
type StatusFilter = "" | PostStatus;

interface AdminSocialPost {
  id: string;
  author_id?: string;
  privacy: SocialPostPrivacy;
  zone: CommunityZone;
  author: string;
  country: string;
  region: string;
  language: "Español" | "English";
  category: string;
  content: string;
  media_url: string | null;
  status: PostStatus;
}

const emptyDraft: SocialPostComposerDraft = {
  zone: "green",
  privacy: "public",
  country: "",
  region: "",
  language: "Español",
  category: "",
  content: "",
  media_url: "",
  media_base64: "",
  status: "draft",
};

function statusLabel(status: PostStatus): string {
  if (status === "published") return "Publicada";
  if (status === "hidden") return "Oculta";
  return "Borrador";
}

export function AdminSocialPage() {
  const { user } = useAuth();
  const revision = useRealtimeRevision("admin.social");
  const [posts, setPosts] = useState<AdminSocialPost[]>([]);
  const [statusFilter, setStatusFilter] = useState<StatusFilter>("");
  const [draft, setDraft] = useState<SocialPostComposerDraft>(emptyDraft);
  const [editingId, setEditingId] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    api.get<{ items: AdminSocialPost[] }>("/admin/social/posts", {
      params: statusFilter ? { status: statusFilter } : {},
    })
      .then((response) => { if (active) setPosts(response.data.items); })
      .catch((cause) => { if (active) setError(getApiError(cause)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [statusFilter, reloadKey, revision]);

  const clearEditor = () => {
    setEditingId("");
    setDraft(emptyDraft);
  };

  const editPost = (post: AdminSocialPost) => {
    setEditingId(post.id);
    setDraft({
      zone: post.zone,
      privacy: post.privacy,
      country: post.country,
      region: post.region,
      language: post.language,
      category: post.category,
      content: post.content,
      media_url: post.media_url ?? "",
      media_base64: "",
      status: post.status,
    });
    setMessage("");
    setError("");
  };

  const savePost = async (nextDraft: SocialPostComposerDraft) => {
    setSaving(true);
    setError("");
    setMessage("");
    const { privacy, media_base64, ...postFields } = nextDraft;
    const canChangePrivacy = !editingId || posts.find((post) => post.id === editingId)?.author_id === user?.id;
    const payload = {
      ...postFields,
      ...(canChangePrivacy ? { privacy } : {}),
      country: nextDraft.country.trim(),
      region: nextDraft.region.trim(),
      category: nextDraft.category.trim(),
      content: nextDraft.content.trim(),
      media_url: nextDraft.media_url.trim() || null,
      ...(media_base64 ? { media_base64 } : {}),
    };
    try {
      if (editingId) {
        await api.patch(`/admin/social/posts/${encodeURIComponent(editingId)}`, payload);
        setMessage("Publicación actualizada.");
      } else {
        await api.post("/admin/social/posts", payload);
        setMessage("Publicación creada.");
      }
      clearEditor();
      setReloadKey((key) => key + 1);
    } catch (cause) {
      setError(getApiError(cause));
    } finally {
      setSaving(false);
    }
  };

  const updateStatus = async (post: AdminSocialPost) => {
    const status: PostStatus = post.status === "published" ? "hidden" : "published";
    setError("");
    setMessage("");
    try {
      await api.patch(`/admin/social/posts/${encodeURIComponent(post.id)}`, { status });
      setMessage(`Publicación ${statusLabel(status).toLowerCase()}.`);
      setReloadKey((key) => key + 1);
    } catch (cause) {
      setError(getApiError(cause));
    }
  };

  const deletePost = async (post: AdminSocialPost) => {
    if (!window.confirm(`¿Eliminar la publicación “${post.category}”? Esta acción no se puede deshacer.`)) return;
    setError("");
    setMessage("");
    try {
      await api.delete(`/admin/social/posts/${encodeURIComponent(post.id)}`);
      if (editingId === post.id) clearEditor();
      setMessage("Publicación eliminada.");
      setReloadKey((key) => key + 1);
    } catch (cause) {
      setError(getApiError(cause));
    }
  };

  return <TranslateTree><div className="admin-social-page">
    <PageTitle eyebrow="ADMINISTRACIÓN · SOCIAL" title="Publicaciones de Social" description="Crea contenido, revisa su estado y administra lo que aparece en las comunidades Verde y Azul."/>
    <Notice type="info">Las publicaciones publicadas se guardan en MongoDB y aparecen en el feed. Solo las cuentas administradoras pueden crearlas, editarlas, ocultarlas o eliminarlas.</Notice>
    {(error || message) && <div className="admin-social-feedback">{error ? <Notice type="error">{error}</Notice> : <Notice type="success">{message}</Notice>}</div>}
    <div className="admin-social-layout">
      <Card variant="featured" className="admin-social-editor">
        <div className="admin-social-card-heading"><span className="quick-icon green"><ImagePlus size={19}/></span><div><h2>{editingId ? "Editar publicación" : "Crear publicación"}</h2><p>Elige una comunidad y completa el contenido.</p></div></div>
        <SocialPostComposer
          draft={draft}
          editing={Boolean(editingId)}
          allowPrivacyChange={!editingId || posts.find(post => post.id === editingId)?.author_id === user?.id}
          saving={saving}
          noticeTitle="El filtro censura automáticamente contenido ofensivo al guardar o publicar."
          onChange={setDraft}
          onSubmit={savePost}
          onCancel={clearEditor}
        />
      </Card>
      <section className="admin-social-list-section">
        <div className="admin-social-list-heading"><div><span className="eyebrow">CONTENIDO EN MONGODB</span><h2>Publicaciones</h2></div><div className="admin-social-list-tools"><select aria-label="Filtrar publicaciones por estado" value={statusFilter} onChange={(event) => setStatusFilter(event.target.value as StatusFilter)}><option value="">Todos los estados</option><option value="published">Publicadas</option><option value="draft">Borradores</option><option value="hidden">Ocultas</option></select><Button type="button" variant="secondary" onClick={() => setReloadKey((key) => key + 1)} aria-label="Actualizar publicaciones"><RefreshCw size={15}/></Button></div></div>
        {loading ? <Loading label="Cargando publicaciones..."/> : error && !posts.length ? <Notice type="error">{error}</Notice> : posts.length === 0 ? <Empty title="No hay publicaciones" text="Crea una publicación para iniciar la comunidad o cambia el filtro de estado."/> :
          <div className="admin-social-list">{posts.map((post) => <Card className="admin-social-item" key={post.id}>
            <div className="admin-social-item-top"><span className={`admin-social-zone ${post.zone}`}>{post.zone === "green" ? <Leaf size={13}/> : <Star size={13}/>} Zona {post.zone === "green" ? "Verde" : "Azul"}</span><span className={`admin-social-status ${post.status}`}>{statusLabel(post.status)}</span></div>
            <h3 data-no-translate>{post.category}</h3><p className="admin-social-item-meta" data-no-translate>{post.author} · {post.region}, {post.country} · {post.language}</p><p className="admin-social-item-content" data-no-translate>{post.content}</p>
            <div className="admin-social-item-actions"><Button type="button" variant="secondary" onClick={() => editPost(post)}><Edit3 size={14}/>Editar</Button>{post.status === "published" ? <Button type="button" variant="ghost" onClick={() => updateStatus(post)}><EyeOff size={14}/>Ocultar</Button> : <Button type="button" variant="ghost" onClick={() => updateStatus(post)}><Eye size={14}/>Publicar</Button>}<Button type="button" variant="danger" onClick={() => void deletePost(post)}><Trash2 size={14}/>Eliminar</Button></div>
          </Card>)}</div>}
      </section>
    </div>
  </div></TranslateTree>;
}
