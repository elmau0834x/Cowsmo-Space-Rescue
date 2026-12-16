import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { FormEvent } from "react";
import {
  Bookmark, Check, Earth, Flag, Heart, Leaf, MessageCircle, MoreVertical, Pencil, Plus, Send, Share2, Sparkles, Sprout, Star, Users, UserRound, EyeOff, X,
} from "lucide-react";
import { Link, Navigate } from "react-router-dom";
import { useAppLanguage, useAuth } from "../context/AuthContext";
import { useRealtime, useRealtimeRevision } from "../context/RealtimeContext";
import { Button, Card, Empty, Loading, Notice, PageTitle } from "../components/UI";
import { TranslateTree } from "../components/TranslateTree";
import { SocialPostEditDialog } from "../components/SocialPostEditDialog";
import { SocialPostComposer } from "../components/SocialPostComposer";
import type { SocialPostComposerDraft } from "../components/SocialPostComposer";
import { getApiError } from "../lib/api";
import { localeFor } from "../lib/i18n";
import {
  getSocialPreferences, saveSocialPreferences, socialService,
} from "../lib/socialService";
import type {
  CommunityZone, SocialComment, SocialPost, SocialPreferences, SocialProfilePreview,
} from "../lib/socialService";
import "./SocialPage.css";

function CommunityZoneSelector({
  zone,
  onChange,
}: {
  zone: CommunityZone | "both";
  onChange: (value: CommunityZone | "both") => void;
}) {
  return <TranslateTree><div className="social-zones" role="tablist" aria-label="Zona de comunidad">
    <button type="button" className={`social-zone-tab social-zone-both ${zone === "both" ? "selected" : ""}`} role="tab" aria-selected={zone === "both"} onClick={() => onChange("both")}><span className="social-zone-art"><Leaf size={21}/><Star size={14}/></span><span><b>Ambas zonas</b><small>Vista predeterminada de tu región</small></span>{zone === "both" && <Check className="social-zone-check" size={18}/>}</button>
    <button
      className={`social-zone-tab social-zone-green ${zone === "green" ? "selected" : ""}`}
      type="button"
      role="tab"
      aria-selected={zone === "green"}
      onClick={() => onChange("green")}
    >
      <span className="social-zone-art"><Leaf size={27}/><Sprout size={17}/></span>
      <span><b>Zona Verde</b><small>Ideas para cuidar nuestro planeta</small></span>
      {zone === "green" && <Check className="social-zone-check" size={18}/>}
    </button>
    <button
      className={`social-zone-tab social-zone-blue ${zone === "blue" ? "selected" : ""}`}
      type="button"
      role="tab"
      aria-selected={zone === "blue"}
      onClick={() => onChange("blue")}
    >
      <span className="social-zone-art"><Star size={25}/><Sparkles size={16}/></span>
      <span><b>Zona Azul</b><small>Gaming, niveles y desafíos</small></span>
      {zone === "blue" && <Check className="social-zone-check" size={18}/>}
    </button>
  </div></TranslateTree>;
}

function PostActions({
  liked,
  likeCount,
  commentCount,
  commentsOpen,
  onLike,
  onComment,
  onShare,
}: {
  liked: boolean;
  likeCount: number;
  commentCount: number;
  commentsOpen: boolean;
  onLike: () => void;
  onComment: () => void;
  onShare: () => void;
}) {
  return <TranslateTree><div className="social-post-actions">
    <button type="button" className={liked ? "social-liked" : ""} aria-pressed={liked} onClick={onLike}><Heart size={17} fill={liked ? "currentColor" : "none"}/><span>{liked ? "Te gusta" : "Me gusta"} <b>{likeCount}</b></span></button>
    <button type="button" className={commentsOpen ? "social-action-selected" : ""} aria-expanded={commentsOpen} onClick={onComment}><MessageCircle size={17}/><span>Comentar <b>{commentCount}</b></span></button>
    <button type="button" onClick={onShare}><Share2 size={17}/><span>Compartir</span></button>
  </div></TranslateTree>;
}

function PostCard({
  post,
  liked,
  commentsOpen,
  comments,
  currentUser,
  currentUserId,
  shareMessage,
  commentsLoading,
  commentsError,
  onLike,
  onComment,
  onAddComment,
  onShare,
  onFavorite,
  onHide,
  onReport,
  onEdit,
}: {
  post: SocialPost;
  liked: boolean;
  commentsOpen: boolean;
  comments: SocialComment[];
  currentUser: string;
  currentUserId: string;
  shareMessage: string;
  commentsLoading: boolean;
  commentsError: string;
  onLike: () => void;
  onComment: () => void;
  onAddComment: (text: string, parentCommentId?: string) => Promise<string>;
  onShare: () => void;
  onFavorite: () => Promise<void>;
  onHide: (scope: "post" | "author") => Promise<void>;
  onReport: (target: "post" | "profile", reason: string) => Promise<void>;
  onEdit: (post: SocialPost) => void;
}) {
  const language = useAppLanguage();
  const locale = localeFor(language);
  const [draft, setDraft] = useState("");
  const [commentError, setCommentError] = useState("");
  const [menuOpen, setMenuOpen] = useState(false);
  const [reportTarget, setReportTarget] = useState<"post" | "profile" | null>(null);
  const [reportReason, setReportReason] = useState("");
  const [actionBusy, setActionBusy] = useState(false);
  const [actionMessage, setActionMessage] = useState("");
  const [commentBusy, setCommentBusy] = useState(false);
  const [commentMessage, setCommentMessage] = useState("");
  const [profilePreview, setProfilePreview] = useState<SocialProfilePreview | null>(null);
  const [profilePreviewLoading, setProfilePreviewLoading] = useState(false);
  const [profilePreviewError, setProfilePreviewError] = useState("");
  const isGreen = post.zone === "green";
  const submitComment = async (event: FormEvent) => {
    event.preventDefault();
    const text = draft.trim();
    if (!text) {
      setCommentError("Escribe un comentario antes de publicarlo.");
      return;
    }
    setCommentBusy(true);
    setCommentError("");
    setCommentMessage("");
    try {
      setCommentMessage(await onAddComment(text));
      setDraft("");
    } catch (error) {
      setCommentError(getApiError(error));
    } finally {
      setCommentBusy(false);
    }
  };
  const toggleProfilePreview = async () => {
    if (!post.authorId) return;
    if (profilePreview) {
      setProfilePreview(null);
      return;
    }
    setProfilePreviewLoading(true);
    setProfilePreviewError("");
    try {
      setProfilePreview(await socialService.getProfilePreview(post.authorId));
    } catch (error) {
      setProfilePreviewError(getApiError(error));
    } finally {
      setProfilePreviewLoading(false);
    }
  };
  const submitReply = async (text: string, parentCommentId: string) => onAddComment(text, parentCommentId);
  const runAction = async (action: () => Promise<void>, successMessage: string) => {
    setActionBusy(true);
    setActionMessage("");
    try {
      await action();
      setActionMessage(successMessage);
      setMenuOpen(false);
      setReportTarget(null);
    } catch (error) {
      setActionMessage(getApiError(error));
    } finally {
      setActionBusy(false);
    }
  };
  const submitReport = (event: FormEvent) => {
    event.preventDefault();
    if (!reportTarget || reportReason.trim().length < 3) {
      setActionMessage("Describe el motivo del reporte (mínimo 3 caracteres).");
      return;
    }
    void runAction(() => onReport(reportTarget, reportReason.trim()), "Reporte enviado para revisión.");
  };

  return <TranslateTree><article className={`social-post social-post-${post.zone}`}>
    <div className="social-post-topline"><span className="social-post-zone">{isGreen ? <Leaf size={13}/> : <Star size={13}/>} Zona {isGreen ? "Verde" : "Azul"}</span><time dateTime={post.createdAt} data-no-translate>{new Date(post.createdAt).toLocaleDateString(locale, { day: "numeric", month: "short", year: "numeric" })}</time></div>
    <div className="social-post-author">
      <button type="button" className="social-post-avatar" aria-label={`Ver perfil de ${post.author}`} disabled={!post.authorId || profilePreviewLoading} onClick={() => void toggleProfilePreview()}><span data-no-translate>{post.avatar}</span>{post.avatarUrl && <img src={post.avatarUrl} alt="" onError={(event) => { event.currentTarget.style.display = "none"; }}/>}</button>
      <span className="social-post-author-copy"><button type="button" data-no-translate disabled={!post.authorId || profilePreviewLoading} onClick={() => void toggleProfilePreview()}>{post.author}</button><small data-no-translate><Earth size={12}/>{post.region}, {post.country} · {post.language}</small></span>
      <button type="button" className="social-post-menu-trigger" aria-label="Más opciones de la publicación" aria-expanded={menuOpen} onClick={() => setMenuOpen((open) => !open)}><MoreVertical size={18}/></button>
      <span className="social-demo-label">{post.privacy === "private" ? (post.moderationCensored ? "Privada · Censurado" : "Privada") : post.source === "demo" ? "Demo" : post.moderationCensored ? "Censurado" : "Publicado"}</span>
    </div>
    {profilePreview && <aside className="social-profile-preview" aria-label={`Vista previa de ${profilePreview.display_name}`}>
      <button type="button" className="social-profile-preview-close" aria-label="Cerrar vista previa" onClick={() => setProfilePreview(null)}><X size={15}/></button>
      <span className={`social-profile-preview-avatar frame-${profilePreview.equipped_frame || "spring"}`} data-no-translate>{profilePreview.avatar_url ? <img src={profilePreview.avatar_url} alt=""/> : profilePreview.display_name.slice(0, 1).toUpperCase()}</span>
      <div className="social-profile-preview-copy"><b data-no-translate>{profilePreview.display_name}</b><small data-no-translate>@{profilePreview.username} · {profilePreview.society_points} puntos de confianza</small>{profilePreview.biography && <p data-no-translate>{profilePreview.biography}</p>}</div>
      {profilePreview.featured_badges.length > 0 && <div className="social-profile-preview-badges">{profilePreview.featured_badges.map((badge) => <span key={badge.id} data-no-translate>{badge.name}</span>)}</div>}
    </aside>}
    {profilePreviewLoading && <p className="social-inline-message" role="status">Cargando vista previa del perfil...</p>}
    {profilePreviewError && <p className="social-inline-error" role="alert">{profilePreviewError}</p>}
    {menuOpen && <div className="social-post-menu" role="menu" aria-label="Opciones de publicación">
      {post.source === "api" && post.authorId === currentUserId && <button type="button" role="menuitem" disabled={actionBusy} onClick={() => { setMenuOpen(false); onEdit(post); }}><Pencil size={15}/>Editar publicación</button>}
      <button type="button" role="menuitem" disabled={post.source !== "api" || actionBusy} onClick={() => void runAction(onFavorite, "Publicación agregada a favoritos.")}><Bookmark size={15}/>Agregar a favoritos</button>
      <button type="button" role="menuitem" disabled={post.source !== "api" || actionBusy} onClick={() => void runAction(() => onHide("post"), "Publicación oculta de tu feed.")}><EyeOff size={15}/>Ocultar publicación</button>
      <button type="button" role="menuitem" disabled={post.source !== "api" || actionBusy} onClick={() => void runAction(() => onHide("author"), "Publicaciones de este perfil ocultas.")}><UserRound size={15}/>Ocultar este perfil</button>
      <button type="button" role="menuitem" disabled={post.source !== "api" || actionBusy} onClick={() => { setReportTarget("post"); setActionMessage(""); }}><Flag size={15}/>Reportar publicación</button>
      <button type="button" role="menuitem" disabled={post.source !== "api" || actionBusy} onClick={() => { setReportTarget("profile"); setActionMessage(""); }}><Flag size={15}/>Reportar perfil</button>
      {post.source === "demo" && <small>Conecta con el backend para usar estas acciones.</small>}
    </div>}
    {reportTarget && <form className="social-report-form" onSubmit={submitReport}>
      <label htmlFor={`report-${post.id}`}>Motivo para reportar {reportTarget === "post" ? "la publicación" : "el perfil"}</label>
      <textarea id={`report-${post.id}`} value={reportReason} maxLength={500} required minLength={3} onChange={(event) => setReportReason(event.target.value)} />
      <div><button type="button" disabled={actionBusy} onClick={() => setReportTarget(null)}>Cancelar</button><button type="submit" disabled={actionBusy}>{actionBusy ? "Enviando..." : "Enviar reporte"}</button></div>
    </form>}
    {actionMessage && <p className="social-inline-message" role="status">{actionMessage}</p>}
    <div className={`social-post-media social-media-${post.zone}`}>
      <span className="social-media-orbit" aria-hidden="true"/>
      <span className="social-media-icon" aria-hidden="true">{isGreen ? "🌿" : "🪐"}</span>
      {post.mediaUrl && <img className="social-post-photo" src={post.mediaUrl} alt={post.media} loading="lazy" onError={(event) => { event.currentTarget.style.display = "none"; }}/>}
      <span className="social-media-caption" data-no-translate>{post.media}</span>
      <span className="social-media-sparkle" aria-hidden="true">{isGreen ? "✿" : "✦"}</span>
    </div>
    <div className="social-post-copy">
      <span className={`social-post-category ${isGreen ? "green" : "blue"}`} data-no-translate>{post.category}</span>
      <p data-no-translate>{post.content}</p>
    </div>
    <PostActions
      liked={liked}
      likeCount={post.likes}
      commentCount={post.commentsCount ?? post.comments.length}
      commentsOpen={commentsOpen}
      onLike={onLike}
      onComment={onComment}
      onShare={onShare}
    />
    {shareMessage && <p className="social-inline-message" role="status">{shareMessage}</p>}
    {commentsOpen && <div className="social-comments">
      {commentsLoading ? <Loading label="Cargando comentarios..."/> : commentsError ? <p className="social-inline-error" role="alert">{commentsError}</p> : comments.length > 0 && <div className="social-comment-list">{comments.map((comment) => <CommentThread key={comment.id} comment={comment} disabled={post.source !== "api"} onReply={submitReply}/>)}</div>}
      {post.source === "api" ? <form className="social-comment-form" onSubmit={submitComment}>
        <label className="social-sr-only" htmlFor={`comment-${post.id}`}>Escribe un comentario</label>
        <input id={`comment-${post.id}`} value={draft} maxLength={400} disabled={commentBusy} onChange={(event) => { setDraft(event.target.value); setCommentError(""); }} placeholder={language==="en"?`Comment as ${currentUser}...`:`Comenta como ${currentUser}...`}/>
        <button type="submit" aria-label="Añadir comentario" disabled={commentBusy || !draft.trim()}><Send size={16}/></button>
      </form> : <small className="social-local-note">Los comentarios están deshabilitados en publicaciones de demostración sin conexión.</small>}
      {commentError && <p className="social-inline-error" role="alert">{commentError}</p>}
      {commentMessage && <p className="social-inline-message" role="status">{commentMessage}</p>}
    </div>}
  </article></TranslateTree>;
}

function CommentThread({
  comment,
  disabled,
  onReply,
}: {
  comment: SocialComment;
  disabled: boolean;
  onReply: (text: string, parentCommentId: string) => Promise<string>;
}) {
  const language = useAppLanguage();
  const locale = localeFor(language);
  const [replyOpen, setReplyOpen] = useState(false);
  const [replyDraft, setReplyDraft] = useState("");
  const [replyError, setReplyError] = useState("");
  const [replyMessage, setReplyMessage] = useState("");
  const [replyBusy, setReplyBusy] = useState(false);
  const submit = async (event: FormEvent) => {
    event.preventDefault();
    const text = replyDraft.trim();
    if (!text) {
      setReplyError("Escribe una respuesta antes de publicarla.");
      return;
    }
    setReplyBusy(true);
    setReplyError("");
    try {
      setReplyMessage(await onReply(text, comment.id));
      setReplyDraft("");
      setReplyOpen(false);
    } catch (error) {
      setReplyError(getApiError(error));
    } finally {
      setReplyBusy(false);
    }
  };
  return <TranslateTree><div className="social-comment-thread">
    <div className={`social-comment ${comment.moderationCensored ? "censored" : ""}`}>
      <span data-no-translate>{comment.author.slice(0, 1).toUpperCase()}</span>
      <div className="social-comment-body"><p><b data-no-translate>{comment.author}</b><span data-no-translate>{comment.text}</span></p>
        <div className="social-comment-meta">{comment.createdAt && <time data-no-translate>{new Date(comment.createdAt).toLocaleString(locale, { dateStyle: "short", timeStyle: "short" })}</time>}{comment.moderationCensored && <small>Contenido censurado</small>}<button type="button" disabled={disabled} onClick={() => setReplyOpen((open) => !open)}>Responder</button></div>
      </div>
    </div>
    {replyOpen && <form className="social-comment-form social-reply-form" onSubmit={submit}>
      <label className="social-sr-only" htmlFor={`reply-${comment.id}`}>{language==="en"?"Reply to":"Responder a"} {comment.author}</label>
      <input id={`reply-${comment.id}`} value={replyDraft} maxLength={400} disabled={replyBusy} onChange={(event) => { setReplyDraft(event.target.value); setReplyError(""); }} placeholder={language==="en"?`Reply to ${comment.author}...`:`Responder a ${comment.author}...`}/>
      <button type="submit" aria-label="Enviar respuesta" disabled={replyBusy || !replyDraft.trim()}><Send size={15}/></button>
    </form>}
    {replyError && <p className="social-inline-error" role="alert">{replyError}</p>}
    {replyMessage && <p className="social-inline-message" role="status">{replyMessage}</p>}
    {!!comment.replies?.length && <div className="social-comment-replies">{comment.replies.map((reply) => <CommentThread key={reply.id} comment={reply} disabled={disabled} onReply={onReply}/>)}</div>}
  </div></TranslateTree>;
}

function PostList({
  posts,
  likedPosts,
  openComments,
  commentsByPost,
  commentsLoading,
  commentsErrors,
  currentUser,
  currentUserId,
  shareMessages,
  onLike,
  onComment,
  onAddComment,
  onShare,
  onFavorite,
  onHide,
  onReport,
  onEdit,
}: {
  posts: SocialPost[];
  likedPosts: Set<string>;
  openComments: Set<string>;
  commentsByPost: Record<string, SocialComment[]>;
  commentsLoading: Set<string>;
  commentsErrors: Record<string, string>;
  currentUser: string;
  currentUserId: string;
  shareMessages: Record<string, string>;
  onLike: (id: string) => void;
  onComment: (id: string) => void;
  onAddComment: (id: string, text: string, parentCommentId?: string) => Promise<string>;
  onShare: (post: SocialPost) => void;
  onFavorite: (post: SocialPost) => Promise<void>;
  onHide: (post: SocialPost, scope: "post" | "author") => Promise<void>;
  onReport: (post: SocialPost, target: "post" | "profile", reason: string) => Promise<void>;
  onEdit: (post: SocialPost) => void;
}) {
  if (!posts.length) return <Empty title="No hay publicaciones con estos filtros" text="Prueba con otro país o idioma, o restablece los filtros para ver más historias." />;
  return <div className="social-post-list">{posts.map((post) => <PostCard
    key={post.id}
    post={post}
    liked={likedPosts.has(post.id)}
    commentsOpen={openComments.has(post.id)}
    comments={commentsByPost[post.id] ?? post.comments}
    commentsLoading={commentsLoading.has(post.id)}
    commentsError={commentsErrors[post.id] ?? ""}
    currentUser={currentUser}
    currentUserId={currentUserId}
    shareMessage={shareMessages[post.id] ?? ""}
    onLike={() => onLike(post.id)}
    onComment={() => onComment(post.id)}
    onAddComment={(text, parentCommentId) => onAddComment(post.id, text, parentCommentId)}
    onShare={() => onShare(post)}
    onFavorite={() => onFavorite(post)}
    onHide={(scope) => onHide(post, scope)}
    onReport={(target, reason) => onReport(post, target, reason)}
    onEdit={onEdit}
  />)}</div>;
}

function buildCommentThreads(comments: SocialComment[]): SocialComment[] {
  const byId = new Map(comments.map((comment) => [comment.id, { ...comment, replies: [] as SocialComment[] }]));
  const roots: SocialComment[] = [];
  byId.forEach((comment) => {
    const parent = comment.parentCommentId ? byId.get(comment.parentCommentId) : undefined;
    if (parent) parent.replies?.push(comment);
    else roots.push(comment);
  });
  return roots;
}

export function SocialPage() {
  const { user, profile, reloadProfile } = useAuth();
  const { subscribe } = useRealtime();
  const socialRevision = useRealtimeRevision("social");
  const profilePreferences = useMemo<SocialPreferences | null>(() => {
    const saved = profile?.social_preferences;
    if (!saved?.country?.trim() || !saved.region?.trim() || (saved.language !== "Español" && saved.language !== "English")) return null;
    return {
      zone: saved.zone === "blue" ? "blue" : "green",
      country: saved.country,
      region: saved.region,
      language: saved.language,
    };
  }, [profile?.social_preferences]);
  const [preferences, setPreferences] = useState(() => (user ? getSocialPreferences(user.id) : null) ?? profilePreferences);
  const configuredPreferences = preferences ?? profilePreferences;
  const [posts, setPosts] = useState<SocialPost[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [postsSource, setPostsSource] = useState<"api" | "demo">("demo");
  const [demoWarning, setDemoWarning] = useState("");
  const [reloadKey, setReloadKey] = useState(0);
  const [zone, setZone] = useState<CommunityZone | "both">(configuredPreferences ? "both" : "green");
  const [likedPosts, setLikedPosts] = useState<Set<string>>(new Set());
  const [openComments, setOpenComments] = useState<Set<string>>(new Set());
  const [commentsByPost, setCommentsByPost] = useState<Record<string, SocialComment[]>>({});
  const [commentsLoading, setCommentsLoading] = useState<Set<string>>(new Set());
  const [commentsErrors, setCommentsErrors] = useState<Record<string, string>>({});
  const [shareMessages, setShareMessages] = useState<Record<string, string>>({});
  const [socialActionError, setSocialActionError] = useState("");
  const [composerOpen, setComposerOpen] = useState(false);
  const [composerBusy, setComposerBusy] = useState(false);
  const [composerMessage, setComposerMessage] = useState("");
  const [composerDraft, setComposerDraft] = useState<SocialPostComposerDraft>({
    zone: configuredPreferences?.zone ?? "green",
    privacy: "public",
    country: configuredPreferences?.country ?? "",
    region: configuredPreferences?.region ?? "",
    language: configuredPreferences?.language ?? "Español",
    category: "",
    content: "",
    media_url: "",
    media_base64: "",
    status: "published",
  });
  const [editingPost, setEditingPost] = useState<SocialPost | null>(null);
  const requestVersions = useRef<Record<string, number>>({});
  const postsRef = useRef(posts);
  const commentsRef = useRef(commentsByPost);
  const mountedRef = useRef(false);

  useEffect(() => {
    mountedRef.current = true;
    return () => { mountedRef.current = false; };
  }, []);
  useEffect(() => { postsRef.current = posts; }, [posts]);
  useEffect(() => { commentsRef.current = commentsByPost; }, [commentsByPost]);

  const refreshComments = useCallback(async (id: string, showLoading = false) => {
    const version = (requestVersions.current[id] ?? 0) + 1;
    requestVersions.current[id] = version;
    if (showLoading) setCommentsLoading((current) => new Set(current).add(id));
    try {
      const { comments, total } = await socialService.getComments(id);
      if (!mountedRef.current || requestVersions.current[id] !== version) return;
      setCommentsByPost((current) => ({ ...current, [id]: buildCommentThreads(comments) }));
      setPosts((current) => current.map((post) => post.id === id ? { ...post, commentsCount: total } : post));
      setCommentsErrors((current) => ({ ...current, [id]: "" }));
    } catch (error) {
      if (mountedRef.current && requestVersions.current[id] === version) {
        setCommentsErrors((current) => ({ ...current, [id]: getApiError(error) }));
      }
    } finally {
      if (mountedRef.current && requestVersions.current[id] === version) {
        setCommentsLoading((current) => {
          const next = new Set(current);
          next.delete(id);
          return next;
        });
      }
    }
  }, []);

  useEffect(() => subscribe((event) => {
    if (event.type !== "social.comments.changed" || typeof event.post_id !== "string") return;
    if (postsRef.current.some((post) => post.id === event.post_id && post.source === "api")) {
      void refreshComments(event.post_id);
    }
  }), [refreshComments, subscribe]);

  useEffect(() => {
    if (!user || !profile?.social_preferences) return;
    const saved = profile.social_preferences;
    if (!saved.country?.trim() || !saved.region?.trim() || !saved.language) return;
    const synced = saveSocialPreferences(user.id, {
      zone: saved.zone || "green",
      country: saved.country,
      region: saved.region,
      language: saved.language,
    });
    setPreferences(synced);
  }, [user, profile]);

  useEffect(() => {
    if (!preferences && profilePreferences) setZone("both");
  }, [preferences, profilePreferences]);

  useEffect(() => {
    let active = true;
    setLoading(postsRef.current.length === 0);
    setLoadError("");
    socialService.getPosts(configuredPreferences ? {
      country: configuredPreferences.country,
      region: configuredPreferences.region,
      language: configuredPreferences.language,
    } : undefined)
      .then((result) => {
        if (active) {
          setPosts(result.posts);
          setLikedPosts(new Set(result.posts.filter((post) => post.likedByUser).map((post) => post.id)));
          setPostsSource(result.source);
          setDemoWarning(result.warning ?? "");
          const apiPostIds = new Set(result.posts.filter((post) => post.source === "api").map((post) => post.id));
          Object.keys(commentsRef.current).filter((id) => apiPostIds.has(id)).forEach((id) => {
            void refreshComments(id);
          });
        }
      })
      .catch((error) => { if (active) setLoadError(getApiError(error)); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [reloadKey, configuredPreferences, refreshComments, socialRevision]);

  const visiblePosts = useMemo(() => posts.filter((post) =>
    zone === "both" || post.zone === zone
  ), [posts, zone]);
  const currentUser = profile?.display_name || profile?.username || "Explorador";
  const toggleLike = async (id: string) => {
    const wasLiked = likedPosts.has(id);
    const post = posts.find((item) => item.id === id);
    if (!post) return;
    setSocialActionError("");
    setLikedPosts((current) => {
      const next = new Set(current);
      if (wasLiked) next.delete(id);
      else next.add(id);
      return next;
    });
    setPosts((current) => current.map((item) => item.id === id ? { ...item, likes: Math.max(0, item.likes + (wasLiked ? -1 : 1)) } : item));
    try {
      if (post.source === "api") {
        if (wasLiked) await socialService.unlikePost(id);
        else await socialService.likePost(id);
      }
    } catch (error) {
      setLikedPosts((current) => {
        const next = new Set(current);
        if (wasLiked) next.add(id);
        else next.delete(id);
        return next;
      });
      setPosts((current) => current.map((item) => item.id === id ? { ...item, likes: Math.max(0, item.likes + (wasLiked ? 1 : -1)) } : item));
      setSocialActionError(getApiError(error));
    }
  };
  const toggleComments = async (id: string) => {
    const wasOpen = openComments.has(id);
    setOpenComments((current) => {
      const next = new Set(current);
      if (wasOpen) next.delete(id);
      else next.add(id);
      return next;
    });
    if (wasOpen || (id in commentsByPost && !commentsErrors[id])) return;
    const post = posts.find((item) => item.id === id);
    if (!post || post.source !== "api") {
      setCommentsByPost((current) => ({ ...current, [id]: post?.comments ?? [] }));
      return;
    }
    await refreshComments(id, true);
  };
  const addComment = async (id: string, text: string, parentCommentId?: string): Promise<string> => {
    const post = posts.find((item) => item.id === id);
    if (!post || post.source !== "api") throw new Error("Los comentarios requieren una conexión con el backend.");
    const result = await socialService.createComment(id, text, parentCommentId);
    await refreshComments(id);
    if (result.moderation_censored) await reloadProfile();
    return result.moderation_message;
  };
  const sharePost = async (post: SocialPost) => {
    const shareData = { title: `Cowsmo Social · ${post.category}`, text: post.content, url: window.location.href };
    try {
      if (navigator.share) await navigator.share(shareData);
      else if (navigator.clipboard) await navigator.clipboard.writeText(`${shareData.text} ${shareData.url}`);
      else throw new Error("Compartir no está disponible en este navegador.");
      setShareMessages((current) => ({ ...current, [post.id]: "Enlace de la comunidad listo para compartir." }));
    } catch (error) {
      if (error instanceof Error && error.name === "AbortError") return;
      setShareMessages((current) => ({ ...current, [post.id]: error instanceof Error ? error.message : "No se pudo compartir esta publicación." }));
    }
  };
  const favoritePost = async (post: SocialPost) => socialService.favoritePost(post.id);
  const hidePost = async (post: SocialPost, scope: "post" | "author") => {
    await socialService.hidePost(post.id, scope);
    setReloadKey((key) => key + 1);
  };
  const reportPost = (post: SocialPost, target: "post" | "profile", reason: string) => socialService.reportPost(post.id, target, reason);
  const submitComposer = async (draft: SocialPostComposerDraft) => {
    setComposerBusy(true);
    setComposerMessage("");
    try {
      const result = await socialService.createPost({
        zone: draft.zone,
        privacy: draft.privacy,
        country: draft.country,
        region: draft.region,
        language: draft.language,
        category: draft.category,
        content: draft.content,
        media_url: draft.media_url || null,
        media_base64: draft.media_base64 || null,
      });
      await reloadProfile();
      setComposerMessage(result.moderation_message);
      setComposerDraft({
        ...draft,
        privacy: "public",
        category: "",
        content: "",
        media_url: "",
        media_base64: "",
      });
      setComposerOpen(false);
      setReloadKey((key) => key + 1);
    } catch (error) {
      setComposerMessage(getApiError(error));
    } finally {
      setComposerBusy(false);
    }
  };

  if (!user) return <><PageTitle eyebrow="COMUNIDAD COWSMO" title="Social" description="Comparte experiencias, aprende y conecta con otras personas de la comunidad Cowsmo."/><Notice type="warning">Inicia sesión con tu cuenta Cowsmo para entrar a Social. <Link to="/login">Ir a iniciar sesión</Link></Notice></>;
  if (!configuredPreferences) return <><Navigate to="/settings" replace state={{ socialSetupRequired: true }}/></>;

  return <TranslateTree><div className="social-page">
    <PageTitle eyebrow="COMUNIDAD COWSMO · DEMOSTRACIÓN" title="Social" description="Comparte experiencias, aprende y conecta con otras personas de la comunidad Cowsmo."/>
    <section className="social-welcome">
      <span className="social-welcome-stars" aria-hidden="true">✦　✧　✦</span>
      <div><span className="social-welcome-label"><Users size={14}/> ESPACIO DE COMUNIDAD</span><h2>Dos mundos, una comunidad</h2><p>Ideas para cuidar la Tierra y aventuras para explorar el universo.</p></div>
      <div className="social-welcome-user"><span data-no-translate>{(currentUser.slice(0, 1) || "E").toUpperCase()}</span><small>Conectado como<br/><b data-no-translate>{currentUser}</b><br/>Puntos de confianza: <b data-no-translate>{profile?.society_points ?? 100}/120</b></small></div>
    </section>
    <Card variant="featured" className="social-composer">
      <div className="social-composer-heading">
        <div><span className="eyebrow">PUBLICAR COMO JUGADOR</span><h2>Comparte con tu comunidad</h2></div>
        <Button type="button" variant="secondary" onClick={() => setComposerOpen((open) => !open)}>
          {composerOpen ? "Cerrar" : <><Plus size={15}/>Crear publicación</>}
        </Button>
      </div>
      {composerMessage && <Notice type={composerMessage.includes("censurado") ? "warning" : "success"}>{composerMessage}</Notice>}
      {composerOpen && <SocialPostComposer
        draft={composerDraft}
        saving={composerBusy}
        noticeTitle="Mismos campos de publicación para jugadores y administradores."
        onChange={setComposerDraft}
        onSubmit={submitComposer}
      />}
    </Card>
    <CommunityZoneSelector zone={zone} onChange={setZone}/>
    <div className="social-feed-heading">
      <div><span className="social-feed-eyebrow">{zone === "both" ? <Users size={14}/> : zone === "green" ? <Leaf size={14}/> : <Star size={14}/>} COMUNIDAD {zone === "both" ? "VERDE Y AZUL" : zone === "green" ? "VERDE" : "AZUL"}</span><h2>{zone === "both" ? "Publicaciones de tu país" : zone === "green" ? "Historias que hacen crecer" : "Aventuras de la galaxia"}</h2></div>
      <span className="social-post-count">{visiblePosts.length} {visiblePosts.length === 1 ? "publicación" : "publicaciones"}</span>
    </div>
    {postsSource === "demo" && <Notice type="warning"><b>Publicaciones de demostración.</b> El feed de FastAPI no está disponible{demoWarning ? ` (${demoWarning})` : ""}. Las acciones de interacción no están disponibles sin conexión.</Notice>}
    {socialActionError && <Notice type="error">{socialActionError}</Notice>}
    {loadError && <div className="social-load-error"><Notice type="error">{loadError}</Notice><Button type="button" variant="secondary" onClick={() => setReloadKey((key) => key + 1)}>Intentar de nuevo</Button></div>}
    {loading ? <Loading label="Preparando la comunidad..."/> : <PostList
      posts={visiblePosts}
      likedPosts={likedPosts}
      openComments={openComments}
      commentsByPost={commentsByPost}
      commentsLoading={commentsLoading}
      commentsErrors={commentsErrors}
      currentUser={currentUser}
      currentUserId={user.id}
      shareMessages={shareMessages}
      onLike={toggleLike}
      onComment={toggleComments}
      onAddComment={addComment}
      onShare={sharePost}
      onFavorite={favoritePost}
      onHide={hidePost}
      onReport={reportPost}
      onEdit={setEditingPost}
    />}
    {editingPost && <SocialPostEditDialog
      post={editingPost}
      onClose={() => setEditingPost(null)}
      onSaved={() => {
        setEditingPost(null);
        setReloadKey((key) => key + 1);
        void reloadProfile();
      }}
    />}
    <p className="social-account-note"><Users size={15}/> Se utiliza tu perfil actual de Cowsmo y la conexión WebSocket global mantiene activa la sesión.</p>
  </div></TranslateTree>;
}
