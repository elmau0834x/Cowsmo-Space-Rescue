import { useEffect, useMemo, useRef, useState } from "react";
import type { ChangeEvent, FormEvent } from "react";
import { Link, useLocation, useNavigate, useParams, useSearchParams } from "react-router-dom";
import {
  ArrowLeft, ArrowUpRight, BookOpen, Check, ChevronRight, Clock3, Heart, MessageCircle,
  Leaf, Lock, MoreVertical, Pencil, Save, Search, ShieldCheck, Sparkles, Star, Trophy,
  UserRound, Bell, History, Globe2, Settings as SettingsIcon, ExternalLink, Shield, Medal, Plus, Camera,
} from "lucide-react";
import { api, getApiError } from "../lib/api";
import { getSocialPreferences, saveSocialPreferences, socialService } from "../lib/socialService";
import type { SocialPost, SocialPreferencesDraft } from "../lib/socialService";
import { SocialPostEditDialog } from "../components/SocialPostEditDialog";
import { SocialLocationFields } from "../components/SocialLocationFields";
import { TranslateTree } from "../components/TranslateTree";
import "./SocialSettings.css";
import "./SettingsPage.css";
import "./ProfilePage.css";
import "./ProgressPage.css";
import { WikiExplorer } from "./WikiExplorer";
import { useAuth } from "../context/AuthContext";
import { useRealtimeRevision } from "../context/RealtimeContext";
import type { ApiList, NotificationItem, Profile, Progress, WikiArticle } from "../types";
import { Button, Card, Empty, ErrorText, Field, Loading, Notice, PageTitle, Stat, TextAreaField } from "../components/UI";
import { localeFor } from "../lib/i18n";

function useRemote<T>(url: string, enabled = true) {
  const resources = url.startsWith("/wiki/") ? "wiki" :
    url.startsWith("/rankings/") ? "rankings" :
    url.startsWith("/game/progress") ? "progress" :
    url.startsWith("/achievements") ? "achievements" :
    url.startsWith("/favorites") ? "favorites" :
    url.startsWith("/notifications") ? "notifications" :
    url.startsWith("/activity") ? "activity" :
    url.startsWith("/admin/users") ? "admin.users" :
    url.startsWith("/admin/scores") ? "admin.scores" : "catalog";
  const revision = useRealtimeRevision(resources);
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState(enabled);
  const [error, setError] = useState("");
  const [reloadKey, setReloadKey] = useState(0);
  useEffect(() => {
    if (!enabled) { setLoading(false); return; }
    let active = true;
    setLoading(true); setError("");
    api.get<T>(url).then(r=>{if(active)setData(r.data);}).catch(e=>{if(active)setError(getApiError(e));}).finally(()=>{if(active)setLoading(false);});
    return ()=>{active=false;};
  }, [url, enabled, reloadKey, revision]);
  return { data, loading, error, reload: ()=>setReloadKey(x=>x+1), setData };
}

function formatDuration(seconds = 0, language: "es" | "en" = document.documentElement.lang==="en"?"en":"es") {
  const h = Math.floor(seconds / 3600), m = Math.floor((seconds % 3600) / 60);
  if(language==="en")return h?`${h} hr ${m} min`:`${m} min`;
  return h ? `${h} h ${m} min` : `${m} min`;
}
function dateLabel(value?: string) {
  if (!value) return "Sin fecha";
  const date = new Date(value);
  const locale=localeFor(document.documentElement.lang==="en"?"en":"es");
  return Number.isNaN(date.getTime()) ? "Sin fecha" : date.toLocaleDateString(locale, { day: "numeric", month: "short", year: "numeric" });
}

export function HomePage() {
  const { profile, user } = useAuth();
  const progress = useRemote<Progress>("/game/progress");
  const wiki = useRemote<ApiList<WikiArticle>>("/wiki/articles");
  const notices = useRemote<ApiList<NotificationItem>>("/notifications?unread_only=true");
  const completed = progress.data?.completed_levels?.length || 0;
  const language=profile?.preferences?.language||"es";
  return <TranslateTree><div className="dashboard-page">
    <div className="welcome-banner"><div><div className="eyebrow">PWA-09 · CENTRO DE MANDO</div><h1>{language==="en"?"Hello, ":"¡Hola, "}<span data-no-translate>{profile?.display_name || (language==="en"?"explorer":"explorador")}</span>!</h1><p>El universo necesita exploradores que cuiden cada rincón. ¿Listo para continuar?</p><div className="welcome-actions"><Link to="/progress" className="btn btn-light">Ver mi progreso <ArrowUpRight size={16}/></Link><Link to="/wiki" className="welcome-link">Explorar Wiki</Link></div></div><div className="welcome-planet"><img className="welcome-moo-ry" src="/assets/brand/moo-ry.png" alt="Moo-ry, lista para explorar el universo Cowsmo"/><i>✦</i><b>✧</b></div></div>
    <div className="stat-grid">
      <Stat label="Niveles completados" value={progress.loading ? "—" : completed} hint="Según el progreso sincronizado"/>
      <Stat label="Tiempo de juego" value={progress.loading ? "—" : formatDuration(progress.data?.total_play_time_seconds,language)} hint="Tiempo acumulado"/>
      <Stat label="Avisos sin leer" value={notices.loading ? "—" : notices.data?.total || 0} hint="Notificaciones pendientes"/>
      <Stat label="Tu cuenta" value={user?.role === "admin" ? "Admin" : "Jugador"} hint="Cuenta compartida Cowsmo"/>
    </div>
    <div className="section-heading"><div><span className="eyebrow">CONTINÚA TU RECORRIDO</span><h2>Accesos rápidos</h2></div></div>
    <div className="quick-grid">
      <Link to="/progress" className="quick-card"><div className="quick-icon green"><Trophy/></div><b>Mi progreso</b><span>Consulta niveles y estadísticas</span><ChevronRight/></Link>
      <Link to="/wiki" className="quick-card"><div className="quick-icon blue"><BookOpen/></div><b>Wiki-Cowsmo</b><span>Descubre el universo y sus personajes</span><ChevronRight/></Link>
      <Link to="/favorites" className="quick-card"><div className="quick-icon pink"><Heart/></div><b>Favoritos</b><span>Tu colección personal</span><ChevronRight/></Link>
    </div>
    <div className="section-heading"><div><span className="eyebrow">PARA DESCUBRIR</span><h2>Artículos de la Wiki</h2></div><Link to="/wiki">Ver todos <ArrowUpRight size={15}/></Link></div>
    {wiki.loading ? <Loading/> : wiki.error ? <Notice type="warning">{wiki.error}</Notice> : (wiki.data?.items?.length || 0) === 0 ? <Empty title="La Wiki está esperando contenido" text="Cuando se publiquen artículos desde el backend, aparecerán aquí."/> :
      <div className="article-preview-grid">{wiki.data!.items.slice(0,3).map(item=><Link to={`/wiki/${item.slug}`} className="article-preview" key={item.slug}><span className="article-category" data-no-translate>{item.category || "Universo"}</span><h3 data-no-translate>{item.title}</h3><small>Actualizado: {dateLabel(item.updated_at)}</small></Link>)}</div>}
  </div></TranslateTree>;
}

export function ProfilePage({ showActivity = true }: { showActivity?: boolean } = {}) {
  const { profile, reloadProfile, updateProfile } = useAuth();
  const [form, setForm] = useState({ display_name: "", biography: "", avatar_url: "", equipped_frame: "spring", featured_badges: [] as string[] });
  const [editing, setEditing] = useState(false);
  const [section, setSection] = useState<"posts" | "likes" | "favorites">("posts");
  const activityRevision = useRealtimeRevision("social,favorites");
  const [activity, setActivity] = useState<SocialPost[]>([]);
  const [activityLoading, setActivityLoading] = useState(true);
  const [activityError, setActivityError] = useState("");
  const [editingPost, setEditingPost] = useState<SocialPost | null>(null);
  const [openPostMenu, setOpenPostMenu] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  useEffect(()=>{if(profile&&!editing)setForm({display_name:profile.display_name||"",biography:profile.biography||"",avatar_url:profile.avatar_url||"",equipped_frame:profile.equipped_frame||"spring",featured_badges:profile.featured_badges||[]});},[profile,editing]);
  useEffect(()=>{
    if(!showActivity){setActivityLoading(false);return;}
    let active=true;
    setActivityLoading(true);setActivityError("");
    socialService.getActivity(section).then((items)=>{if(active)setActivity(items);}).catch((err)=>{if(active)setActivityError(getApiError(err));}).finally(()=>{if(active)setActivityLoading(false);});
    return()=>{active=false;};
  },[section,profile?.user_id,showActivity,activityRevision]);
  const submit = async (e: FormEvent) => {
    e.preventDefault();setBusy(true);setMessage("");setError("");
    try { await updateProfile(form);setMessage("Perfil actualizado correctamente.");await reloadProfile();setEditing(false); }
    catch(err){setError(getApiError(err));}finally{setBusy(false);}
  };
  const toggleEditor = () => {
    if (editing) {
      setEditing(false);
      return;
    }
    if (profile) {
      setForm({
        display_name: profile.display_name || "",
        biography: profile.biography || "",
        avatar_url: profile.avatar_url || "",
        equipped_frame: profile.equipped_frame || "spring",
        featured_badges: profile.featured_badges || [],
      });
    }
    setError("");
    setMessage("");
    setEditing(true);
  };
  const toggleBadge = (badgeId: string) => {
    setForm((current) => {
      const selected = current.featured_badges.includes(badgeId);
      if (!selected && current.featured_badges.length >= 3) return current;
      return { ...current, featured_badges: selected ? current.featured_badges.filter((id) => id !== badgeId) : [...current.featured_badges, badgeId] };
    });
  };
  const selectAvatar = (event: ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;
    if (!["image/png", "image/jpeg", "image/webp"].includes(file.type)) {
      setError("Usa una imagen PNG, JPEG o WEBP.");
      return;
    }
    if (file.size > 2 * 1024 * 1024) {
      setError("La imagen debe pesar 2 MB o menos.");
      return;
    }
    setError("");
    const reader = new FileReader();
    reader.onload = () => {
      const imageData = reader.result;
      if (typeof imageData === "string") setForm((current) => ({ ...current, avatar_url: imageData }));
    };
    reader.onerror = () => setError("No se pudo leer la imagen seleccionada.");
    reader.readAsDataURL(file);
  };
  const featuredBadges = (profile?.unlocked_badges || []).filter((badge) => (profile?.featured_badges || []).includes(badge.id));
  const sectionLabels = { posts: "Publicaciones", likes: "Me gusta", favorites: "Favoritos" } as const;
  return <TranslateTree><div className="profile-page">{showActivity&&<PageTitle eyebrow="PWA-11 · CUENTA" title="Mi perfil" description="Tu identidad, insignias y actividad en la comunidad Cowsmo."/>}
    <Card variant="featured" className="profile-showcase">
      <div className="profile-showcase-main">
        <div className={`profile-avatar-frame frame-${profile?.equipped_frame || "spring"}`}>
          <div className="profile-avatar">{profile?.avatar_url ? <img src={profile.avatar_url} alt={`Foto de ${profile.display_name || profile.username}`}/> : <span>{(profile?.display_name||"C").slice(0,1).toUpperCase()}</span>}</div>
        </div>
        <div className="profile-identity"><span className="eyebrow">PERFIL DE JUGADOR</span><h2 data-no-translate>{profile?.display_name||(profile?.preferences?.language==="en"?"Player":"Jugador")}</h2><p data-no-translate>@{profile?.username||"usuario"}</p></div>
        <div className="profile-reputation"><Sparkles size={17}/><span><b>{profile?.society_points??100}/120</b><small>Puntos de confianza</small></span></div>
        <Button type="button" variant="secondary" disabled={!profile} onClick={toggleEditor}><UserRound size={16}/>{editing?"Cerrar edición":"Editar perfil"}</Button>
      </div>
      <p className={profile?.biography?.trim()?"profile-biography":"profile-biography"} data-no-translate={Boolean(profile?.biography?.trim())}>{profile?.biography?.trim()||"Este perfil todavía no tiene una biografía."}</p>
      <div className="profile-featured"><div><span className="eyebrow">INSIGNIAS DESTACADAS</span><div className="profile-badge-list">{featuredBadges.length ? featuredBadges.map((badge)=><span className="profile-badge" key={badge.id}><img src="/assets/cowsmo-ui/badges/badge-featured.png" alt="" aria-hidden="true"/><span><b data-no-translate>{badge.name}</b><small data-no-translate>{badge.description}</small></span></span>) : <small className="profile-muted">Aún no has seleccionado insignias para mostrar.</small>}</div></div><div className="profile-frame-label"><span className="eyebrow">MARCO EQUIPADO</span><b>{profile?.profile_frames?.find((frame)=>frame.id===(profile?.equipped_frame||"spring"))?.name||"Primavera"}</b></div></div>
    </Card>
    {message&&<Notice type="success">{message}</Notice>}
    {editing&&<Card variant="featured" className="profile-edit-card"><div className="profile-section-heading"><div><span className="eyebrow">PERSONALIZACIÓN</span><h2>Editar perfil</h2></div><Camera size={20}/></div><form className="form-stack" onSubmit={submit}>
      <Field label="Nombre para mostrar" value={form.display_name} onChange={e=>setForm({...form,display_name:e.target.value})} required maxLength={60}/>
      <TextAreaField label="Biografía" rows={3} value={form.biography} onChange={e=>setForm({...form,biography:e.target.value})} maxLength={500} placeholder="Cuéntanos algo sobre ti..."/>
      <label className="profile-upload"><span><Camera size={16}/>Subir foto de perfil <small>PNG, JPEG o WEBP; máximo 2 MB</small></span><input type="file" accept="image/png,image/jpeg,image/webp" onChange={selectAvatar}/></label>
      <Field label="O usar URL de imagen" value={form.avatar_url.startsWith("data:image/")?"":form.avatar_url} onChange={e=>setForm({...form,avatar_url:e.target.value})} placeholder="https://..."/>
      <label className="profile-select-label">Marco equipado<select value={form.equipped_frame} onChange={(e)=>setForm({...form,equipped_frame:e.target.value})}>{(profile?.profile_frames||[]).map((frame)=><option value={frame.id} key={frame.id}>{frame.name} · {frame.description}</option>)}</select></label>
      <fieldset className="profile-badge-picker"><legend>Insignias destacadas (máximo 3)</legend>{(profile?.unlocked_badges||[]).length ? profile!.unlocked_badges!.map((badge)=><label key={badge.id}><input type="checkbox" checked={form.featured_badges.includes(badge.id)} disabled={!form.featured_badges.includes(badge.id)&&form.featured_badges.length>=3} onChange={()=>toggleBadge(badge.id)}/><span><b>{badge.name}</b><small>{badge.description}</small></span></label>) : <small>Todavia no hay insignias verificables desde el servidor.</small>}</fieldset>
      {error&&<ErrorText>{error}</ErrorText>}
      <div className="profile-edit-actions"><Button type="button" variant="secondary" onClick={()=>setEditing(false)}>Cancelar</Button><Button type="submit" disabled={busy}><Save size={16}/>{busy?"Guardando...":"Guardar cambios"}</Button></div>
    </form></Card>}
    {showActivity&&<section className="profile-activity">
      <div className="profile-section-heading"><div><span className="eyebrow">EN COWSMO SOCIAL</span><h2>Tu actividad</h2></div></div>
      <nav className="profile-activity-tabs" role="tablist" aria-label="Actividad del perfil">{(Object.keys(sectionLabels) as Array<keyof typeof sectionLabels>).map((key)=><button type="button" role="tab" aria-selected={section===key} className={section===key?"active":""} key={key} onClick={()=>setSection(key)}>{key==="posts"?<MessageCircle size={16}/>:key==="likes"?<Heart size={16}/>:<Star size={16}/>} {sectionLabels[key]}</button>)}</nav>
      {activityLoading ? <Loading label="Cargando actividad..."/> : activityError ? <Notice type="error">{activityError}</Notice> : activity.length === 0 ? <Empty title={`Sin ${sectionLabels[section].toLowerCase()} todavía`} text={section === "posts" ? "Tus publicaciones de Social aparecerán aquí." : section === "likes" ? "Las publicaciones que te gusten aparecerán aquí." : "Las publicaciones que guardes como favoritas aparecerán aquí."}/> : <div className="profile-activity-list">{activity.map((post) => <article className="profile-activity-post" key={post.id}>
        <div className="profile-activity-post-head">
          <span className={`profile-activity-zone ${post.zone}`}>{post.zone === "green" ? "Zona Verde" : "Zona Azul"} · {post.category}</span>
          <div className="profile-activity-post-tools">
            <time data-no-translate>{new Date(post.createdAt).toLocaleDateString(localeFor(profile?.preferences?.language||"es"), { day: "numeric", month: "short", year: "numeric" })}</time>
            {section === "posts" && post.source === "api" && post.authorId === profile?.user_id && <button
              type="button"
              className="profile-post-menu-trigger"
              aria-label={`Opciones de la publicación ${post.category}`}
              aria-expanded={openPostMenu === post.id}
              onClick={() => setOpenPostMenu((current) => current === post.id ? null : post.id)}
            ><MoreVertical size={18}/></button>}
          </div>
        </div>
        {openPostMenu === post.id && <div className="profile-post-menu" role="menu" aria-label="Opciones de publicación">
          <button type="button" role="menuitem" onClick={() => { setEditingPost(post); setOpenPostMenu(null); }}><Pencil size={15}/>Editar publicación</button>
        </div>}
        <p data-no-translate>{post.content}</p>
        {post.mediaUrl && <img src={post.mediaUrl} alt="Imagen de la publicación" loading="lazy"/>}
        <small>{post.region}, {post.country} · {post.likes} me gusta</small>
      </article>)}</div>}
    </section>}
    {editingPost && <SocialPostEditDialog
      post={editingPost}
      onClose={() => setEditingPost(null)}
      onSaved={(updatedPost) => {
        setActivity((current) => current.map((post) => post.id === updatedPost.id ? updatedPost : post));
        void reloadProfile();
      }}
    />}
  </div></TranslateTree>;
}

function ProgressSummary() {
  const remote = useRemote<Progress>("/game/progress");
  const progress=remote.data;
  return <TranslateTree><section className="journey-progress" aria-labelledby="progress-heading">
    <div className="journey-section-title"><div><span className="eyebrow">TU AVENTURA</span><h2 id="progress-heading">Mi progreso</h2><p>El progreso mostrado es declarado por el cliente y no verifica una partida; la integracion con Unity esta pendiente.</p></div></div>
    {remote.loading?<Loading/>:remote.error?<Notice type="error">{remote.error}</Notice>:<>
      <div className="stat-grid journey-stats"><Stat label="Niveles completados" value={progress?.completed_levels?.length||0}/><Stat label="Tiempo acumulado" value={formatDuration(progress?.total_play_time_seconds)}/><Stat label="Versión del progreso" value={progress?.version||0}/></div>
      <div className="journey-current"><div><span>Mundo actual</span><b data-no-translate={Boolean(progress?.current_world_id)}>{progress?.current_world_id||"No definido"}</b></div><div><span>Nivel actual</span><b data-no-translate={Boolean(progress?.current_level_id)}>{progress?.current_level_id||"No definido"}</b></div></div>
    </>}
  </section></TranslateTree>;
}

export function AchievementsPage() {
  const remote=useRemote<ApiList<Record<string,unknown>>>("/achievements");
  return <><PageTitle eyebrow="PWA-13 · RECOMPENSAS" title="Mis logros" description="Revisa los reconocimientos que tu cuenta ha desbloqueado en Cowsmo."/>
    {remote.loading?<Loading/>:remote.error?<Notice type="error">{remote.error}</Notice>:(remote.data?.items?.length||0)===0?<Empty title="Todavía no hay logros desbloqueados" text="Los logros aparecerán aquí cuando el backend registre los reconocimientos de tu cuenta."/>:<div className="achievement-grid">{remote.data!.items.map((item,i)=><Card key={String(item.achievement_id||item._id||i)} className="achievement-card"><div className="achievement-medal"><Trophy/></div><span className="eyebrow">{item.award_source === "client_declared" ? "PROGRESO DECLARADO" : item.award_source === "server_verified" ? "LOGRO VERIFICADO" : "REGISTRO PREVIO"}</span><h3 data-no-translate>{String(item.name||item.title||"Logro")}</h3><p data-no-translate>{String(item.description||"Reconocimiento obtenido durante tu aventura.")}</p><small>{item.award_source === "client_declared" ? "Declarado por el cliente; no verifica una partida." : item.award_source === "server_verified" ? "Verificado por el servidor." : "Registro anterior sin evidencia verificable del origen."}</small><small data-no-translate>{dateLabel(String(item.unlocked_at||item.created_at||""))}</small></Card>)}</div>}
  </>;
}

export function WikiPage() {
  const remote=useRemote<ApiList<WikiArticle>>("/wiki/articles");
  return <WikiExplorer articles={remote.data?.items || []} loading={remote.loading} error={remote.error}/>;
}

export function WikiArticlePage() {
  const {slug=""}=useParams();
  const remote=useRemote<WikiArticle>(`/wiki/articles/${encodeURIComponent(slug)}`);
  const { user } = useAuth();
  const [favorite,setFavorite]=useState(false);
  const [busy,setBusy]=useState(false);
  const [message,setMessage]=useState("");
  const add=async()=>{if(!remote.data?.id){setMessage("El backend no devolvió el identificador del artículo.");return;}setBusy(true);try{await api.post("/favorites",{target_type:"article",target_id:remote.data.id});setFavorite(true);setMessage("Artículo agregado a favoritos.");}catch(e){setMessage(getApiError(e));}finally{setBusy(false);}};
  return <TranslateTree><><Link to="/wiki" className="back-link"><ArrowLeft size={15}/> Volver a Wiki-Cowsmo</Link>{remote.loading?<Loading/>:remote.error?<Notice type="error">{remote.error}</Notice>:<article className="article-detail large-card-frame"><div className="eyebrow" data-no-translate>{remote.data?.category||"WIKI-COWSMO"}</div><h1 data-no-translate>{remote.data?.title}</h1><div className="article-meta">Actualizado: <span data-no-translate>{dateLabel(remote.data?.updated_at)}</span></div>{remote.data?.details?.editorial_note&&<Notice type="warning"><span data-no-translate>{remote.data.details.editorial_note}</span></Notice>}<div className="article-content" data-no-translate>{(remote.data?.content||"Este artículo no contiene texto.").split("\n").map((line,i)=><p key={i}>{line}</p>)}</div>{user?<Button variant="secondary" onClick={add} disabled={busy||favorite}><Heart size={16}/>{favorite?"Guardado en favoritos":busy?"Guardando...":"Agregar a favoritos"}</Button>:<Link to="/login" className="btn btn-secondary">Inicia sesión para guardar en favoritos</Link>}{message&&<p className="muted-note">{message}</p>}</article>}</></TranslateTree>;
}

export function SettingsPage() {
  const {user,profile,updateProfile,reloadProfile,signOut}=useAuth();
  const navigate=useNavigate();
  const location=useLocation();
  const [language,setLanguage]=useState<"es"|"en">(profile?.preferences?.language||"es");
  const [theme,setTheme]=useState<"light"|"dark"|"system">(profile?.preferences?.theme||"system");
  const [systemDark,setSystemDark]=useState(()=>window.matchMedia("(prefers-color-scheme: dark)").matches);
  const [notifications,setNotifications]=useState(profile?.preferences?.notifications_enabled??true);
  const [message,setMessage]=useState("");
  const [error,setError]=useState("");
  const [socialPreferences,setSocialPreferences]=useState<SocialPreferencesDraft>(()=>(user?getSocialPreferences(user.id):null)||{zone:"green",country:"",region:"",language:""});
  const [socialMessage,setSocialMessage]=useState("");
  const [socialError,setSocialError]=useState("");
  const [settingsCategory,setSettingsCategory]=useState<"perfil"|"aplicacion"|"seguridad"|"social">("perfil");
  const [blockedUsers,setBlockedUsers]=useState(profile?.social_preferences?.blocked_users||[]);
  const [blockedUserName,setBlockedUserName]=useState("");
  const [interactionNotifications,setInteractionNotifications]=useState(profile?.social_preferences?.interaction_notifications??true);
  const [currentPassword,setCurrentPassword]=useState("");
  const [newPassword,setNewPassword]=useState("");
  const [confirmPassword,setConfirmPassword]=useState("");
  const [passwordBusy,setPasswordBusy]=useState(false);
  const [passwordError,setPasswordError]=useState("");
  const [passwordMessage,setPasswordMessage]=useState("");
  const [savingApplication,setSavingApplication]=useState(false);
  const [savingSocial,setSavingSocial]=useState(false);
  const applicationDirty=useRef(false);
  const socialDirty=useRef(false);
  const socialSetupRequired=Boolean((location.state as {socialSetupRequired?:boolean}|null)?.socialSetupRequired);
  useEffect(()=>{
    const systemTheme=window.matchMedia("(prefers-color-scheme: dark)");
    const updateSystemTheme=()=>setSystemDark(systemTheme.matches);
    updateSystemTheme();
    systemTheme.addEventListener("change",updateSystemTheme);
    return ()=>systemTheme.removeEventListener("change",updateSystemTheme);
  },[]);
  useEffect(()=>{
    if(profile?.preferences&&!applicationDirty.current){setTheme(profile.preferences.theme||"system");setNotifications(profile.preferences.notifications_enabled??true);}
    if(profile?.social_preferences){
      const communityLanguage=profile.social_preferences.language;
      if(!applicationDirty.current) setLanguage(communityLanguage==="English"?"en":communityLanguage==="Español"?"es":profile.preferences?.language||"es");
      if(!socialDirty.current && profile.social_preferences.country && profile.social_preferences.region && profile.social_preferences.language) {
        setSocialPreferences({
          zone: profile.social_preferences.zone || "green",
          country: profile.social_preferences.country,
          region: profile.social_preferences.region,
          language: profile.social_preferences.language,
        });
      }
      if(!socialDirty.current) {
        setBlockedUsers(profile.social_preferences.blocked_users||[]);
        setInteractionNotifications(profile.social_preferences.interaction_notifications??true);
      }
    }
  },[profile]);
  const saveApplicationSettings=async(event:FormEvent)=>{
    event.preventDefault();setError("");setMessage("");setSavingApplication(true);
    try{
      await updateProfile({
        language,
        social_language:language==="en"?"English":"Español",
        theme,
        notifications_enabled:notifications,
      });
      await reloadProfile();
      applicationDirty.current=false;
      setMessage("Preferencias de la aplicación guardadas.");
    }catch(e){setError(getApiError(e));}finally{setSavingApplication(false);}
  };
  const saveSocialSettings=async(event:FormEvent)=>{
    event.preventDefault();setSocialError("");setSocialMessage("");setSavingSocial(true);
    try{
      await updateProfile({
        social_country:socialPreferences.country,
        social_region:socialPreferences.region,
        social_language:language==="en"?"English":"Español",
        social_blocked_users:blockedUsers,
        social_interaction_notifications:interactionNotifications,
      });
      saveSocialPreferences(user?.id||"",{...socialPreferences,language:language==="en"?"English":"Español"});
      await reloadProfile();
      socialDirty.current=false;
      setSocialMessage("Preferencias de Social guardadas.");
      if(socialSetupRequired)navigate("/social",{replace:true,state:null});
    }catch(e){setSocialError(e instanceof Error?e.message:getApiError(e));}finally{setSavingSocial(false);}
  };
  const changePassword=async(event:FormEvent)=>{
    event.preventDefault();setPasswordError("");setPasswordMessage("");
    if(newPassword!==confirmPassword){setPasswordError("La confirmación no coincide con la nueva contraseña.");return;}
    setPasswordBusy(true);
    try{
      await api.post("/auth/change-password",{current_password:currentPassword,new_password:newPassword});
      await signOut();
      navigate("/login",{replace:true,state:{passwordChanged:true}});
    }catch(e){setPasswordError(getApiError(e));setPasswordBusy(false);}
  };
  const categories=[
    {key:"perfil",label:"Perfil",icon:UserRound},
    {key:"aplicacion",label:"Aplicación",icon:SettingsIcon},
    {key:"seguridad",label:"Seguridad",icon:ShieldCheck},
    {key:"social",label:"Social",icon:Leaf},
  ] as const;
  return <TranslateTree><div className="settings-page">
    <PageTitle eyebrow="PWA-15 · PREFERENCIAS" title="Configuración" description="Administra tu perfil, preferencias de aplicación, seguridad y privacidad."/>
    <div className="settings-shell">
      <nav className="settings-nav" aria-label="Secciones de configuración">
        <span className="eyebrow">TU CUENTA</span>
        {categories.map(({key,label,icon:Icon})=><button key={key} type="button" className={settingsCategory===key?"active":""} onClick={()=>setSettingsCategory(key)}><Icon size={17}/>{label}</button>)}
      </nav>
      <div className="settings-content">
        {settingsCategory==="perfil"&&<section className="settings-section"><div className="settings-section-heading"><span className="eyebrow">IDENTIDAD</span><h2>Tu perfil</h2><p>Edita nombre, biografía, foto, marco e insignias destacadas.</p></div><ProfilePage showActivity={false}/></section>}
        {settingsCategory==="aplicacion"&&<section className="settings-section">
          <div className="settings-section-heading"><span className="eyebrow">PREFERENCIAS</span><h2>Aplicación</h2><p>Personaliza el idioma y la apariencia de Cowsmo.</p></div>
          <form className="settings-form" onChangeCapture={()=>{applicationDirty.current=true;}} onSubmit={saveApplicationSettings}>
            <Card variant="featured" className="settings-card"><div className="settings-card-heading"><Globe2 size={19}/><div><h3>Idioma de la aplicación</h3><p>Se usa también como idioma de la comunidad.</p></div></div>
              <label className="field"><span>Idioma</span><select value={language} onChange={event=>setLanguage(event.target.value as "es"|"en")}><option value="es">Español</option><option value="en">English</option></select></label>
            </Card>
            <Card variant="featured" className="settings-card"><div className="settings-card-heading"><Sparkles size={19}/><div><h3>Apariencia</h3><p>Elige cómo se muestra la aplicación en este dispositivo.</p></div></div>
              <div className="setting-row"><div><h3>Sistema</h3><p>Usa el tema del dispositivo.</p></div><input className="settings-system-checkbox" type="checkbox" aria-label="Sistema" checked={theme==="system"} onChange={event=>setTheme(event.target.checked?"system":systemDark?"dark":"light")}/></div>
              <div className="setting-row"><div><h3>Modo oscuro</h3></div><label className="switch"><input type="checkbox" aria-label="Modo oscuro" checked={theme==="system"?systemDark:theme==="dark"} disabled={theme==="system"} onChange={event=>setTheme(event.target.checked?"dark":"light")}/><span/></label></div>
              <div className="setting-row"><div><h3>Notificaciones</h3><p>Recibe avisos importantes de tu cuenta.</p></div><label className="switch"><input type="checkbox" checked={notifications} onChange={event=>setNotifications(event.target.checked)}/><span/></label></div>
            </Card>
            {error&&<Notice type="error">{error}</Notice>}{message&&<Notice type="success">{message}</Notice>}
            <Button type="submit" disabled={savingApplication}><Save size={16}/>{savingApplication?"Guardando...":"Guardar preferencias"}</Button>
          </form>
        </section>}
        {settingsCategory==="seguridad"&&<section className="settings-section">
          <div className="settings-section-heading"><span className="eyebrow">PROTECCIÓN DE CUENTA</span><h2>Seguridad</h2><p>Cambia tu contraseña con tu clave actual. Al terminar, tendrás que iniciar sesión otra vez.</p></div>
          <Card variant="featured" className="settings-card"><div className="settings-card-heading"><Lock size={19}/><div><h3>Cambiar contraseña</h3><p>Usa al menos 10 caracteres.</p></div></div>
            <form className="form-stack" onSubmit={changePassword}>
              <Field label="Contraseña actual" type="password" autoComplete="current-password" value={currentPassword} onChange={event=>setCurrentPassword(event.target.value)} required maxLength={128}/>
              <Field label="Nueva contraseña" type="password" autoComplete="new-password" value={newPassword} onChange={event=>setNewPassword(event.target.value)} required minLength={10} maxLength={128}/>
              <Field label="Confirmar nueva contraseña" type="password" autoComplete="new-password" value={confirmPassword} onChange={event=>setConfirmPassword(event.target.value)} required minLength={10} maxLength={128}/>
              {passwordError&&<ErrorText>{passwordError}</ErrorText>}{passwordMessage&&<Notice type="success">{passwordMessage}</Notice>}
              <Button type="submit" disabled={passwordBusy}><Lock size={16}/>{passwordBusy?"Actualizando...":"Actualizar contraseña"}</Button>
            </form>
          </Card>
        </section>}
        {settingsCategory==="social"&&<section className="settings-section">
          <div className="settings-section-heading"><span className="eyebrow">COMUNIDAD · SOCIAL</span><h2>Control y privacidad</h2><p>Administra tu ubicación, notificaciones y bloqueos de la comunidad.</p></div>
          {socialSetupRequired&&<Notice type="warning">Completa país, región y guarda la configuración para acceder a Social.</Notice>}
          <Card variant="featured" className="social-settings-card"><form className="social-settings-form settings-social-form" onChangeCapture={()=>{socialDirty.current=true;}} onSubmit={saveSocialSettings}>
            <SocialLocationFields country={socialPreferences.country} region={socialPreferences.region} onChange={(country,region)=>setSocialPreferences({...socialPreferences,country,region})}/>
            <div className="setting-row"><div><h3>Notificaciones de interacciones</h3><p>Likes, comentarios y respuestas.</p></div><label className="switch"><input type="checkbox" checked={interactionNotifications} onChange={event=>setInteractionNotifications(event.target.checked)}/><span/></label></div>
            <div className="social-blocked-users"><label className="field"><span>Agregar usuario bloqueado</span><div className="social-blocked-add"><input value={blockedUserName} onChange={event=>setBlockedUserName(event.target.value)} placeholder="Nombre de usuario"/><Button type="button" variant="secondary" onClick={()=>{const name=blockedUserName.trim();if(name&&!blockedUsers.includes(name)){socialDirty.current=true;setBlockedUsers([...blockedUsers,name]);setBlockedUserName("");}}}>Bloquear</Button></div></label>{blockedUsers.length>0&&<div className="social-blocked-list">{blockedUsers.map(name=><span key={name}>{name}<button type="button" aria-label={`Quitar bloqueo de ${name}`} onClick={()=>{socialDirty.current=true;setBlockedUsers(blockedUsers.filter(item=>item!==name));}}>×</button></span>)}</div>}</div>
            <div className="social-settings-submit">{socialError&&<Notice type="error">{socialError}</Notice>}{socialMessage&&<Notice type="success">{socialMessage}</Notice>}<Button type="submit" disabled={savingSocial}><Save size={16}/>{savingSocial?"Guardando...":"Guardar configuración Social"}</Button></div>
          </form></Card>
        </section>}
      </div>
    </div>
  </div></TranslateTree>;
}

export function ActivityPage() {
  const remote=useRemote<ApiList<Record<string,unknown>>>("/activity?limit=50");
  return <TranslateTree><><PageTitle eyebrow="PWA-18 · REGISTRO" title="Historial de actividad" description="Consulta los eventos de actividad asociados a tu cuenta."/>
    {remote.loading?<Loading/>:remote.error?<Notice type="error">{remote.error}</Notice>:(remote.data?.items?.length||0)===0?<Empty title="Sin actividad registrada" text="Cuando existan eventos guardados en tu historial, aparecerán aquí."/>:<div className="activity-list">{remote.data!.items.map((item,i)=><div className="activity-item" key={String(item.id||i)}><div className="activity-icon"><History/></div><div><b data-no-translate>{String(item.title||item.action||item.event_type||"Actividad")}</b><p data-no-translate>{String(item.description||item.detail||"Se registró una actividad en tu cuenta.")}</p><small data-no-translate>{dateLabel(String(item.created_at||""))}</small></div></div>)}</div>}
  </></TranslateTree>;
}

export function FavoritesPage() {
  const remote=useRemote<ApiList<Record<string,unknown>>>("/favorites");
  const [error,setError]=useState("");
  const remove=async(id:string)=>{try{await api.delete(`/favorites/${id}`);remote.reload();}catch(e){setError(getApiError(e));}};
  return <><PageTitle eyebrow="PWA-19 · COLECCIÓN" title="Mis favoritos" description="Accede a los artículos, personajes y planetas que has guardado."/>
    {error&&<Notice type="error">{error}</Notice>}{remote.loading?<Loading/>:remote.error?<Notice type="error">{remote.error}</Notice>:(remote.data?.items?.length||0)===0?<Empty title="Tu colección está vacía" text="Guarda artículos de la Wiki para encontrarlos rápidamente."/>:<div className="favorite-list">{remote.data!.items.map((item,i)=><Card key={String(item.id||i)} className="favorite-row"><div className="quick-icon pink"><Heart/></div><div><b data-no-translate>{String(item.target_type||"Elemento")}</b><small data-no-translate>{String(item.target_id||"Sin identificador")}</small><span data-no-translate>{dateLabel(String(item.created_at||""))}</span></div><Button variant="ghost" onClick={()=>remove(String(item.id))}>Quitar</Button></Card>)}</div>}
  </>;
}

export function NotificationsPage() {
  const remote=useRemote<ApiList<NotificationItem>>("/notifications");
  const [error,setError]=useState("");
  const mark=async(id:string)=>{try{await api.patch(`/notifications/${id}/read`);remote.reload();}catch(e){setError(getApiError(e));}};
  return <><PageTitle eyebrow="PWA-20 · AVISOS" title="Notificaciones" description="Mensajes y avisos relacionados con tu cuenta y actividad."/>
    {error&&<Notice type="error">{error}</Notice>}{remote.loading?<Loading/>:remote.error?<Notice type="error">{remote.error}</Notice>:(remote.data?.items?.length||0)===0?<Empty title="No tienes notificaciones" text="Te avisaremos aquí cuando el backend registre nuevos avisos."/>:<div className="notification-list">{remote.data!.items.map((item,i)=><Card key={String(item.id||i)} className={`notification-card ${item.read?"read":""}`}><div className="notification-icon"><Bell/></div><div className="notification-copy"><b data-no-translate>{item.title||"Notificación de Cowsmo"}</b><p data-no-translate>{item.message||item.body||"Tienes una nueva actualización."}</p><small data-no-translate>{dateLabel(item.created_at)}</small></div>{!item.read&&<Button variant="secondary" onClick={()=>mark(String(item.id))}>Marcar leída</Button>}</Card>)}</div>}
  </>;
}

export function DetailPage() {
  const [params]=useSearchParams();
  const type=params.get("type")||"world";
  const id=params.get("id")||"";
  const requestedName=params.get("name")||"Detalle del universo";
  const endpoint=type==="planet"?"/catalog/planets":type==="character"?"/catalog/characters":type==="level"?"/catalog/levels":"/catalog/worlds";
  const remote=useRemote<ApiList<Record<string,unknown>>>(endpoint);
  const item=remote.data?.items?.find(entry=>String(entry.id)===id);
  const name=String(item?.name||requestedName);
  return <><PageTitle eyebrow="PWA-17 · EXPLORACIÓN" title={name} noTranslateTitle description="Ficha de catálogo del universo Cowsmo."/><Card variant="featured" className="detail-placeholder"><div className="detail-planet">✦</div>{remote.loading?<Loading/>:remote.error?<Notice type="error">{remote.error}</Notice>:item?<><h2 data-no-translate>{name}</h2><p data-no-translate>{String(item.description||"Sin descripción disponible.")}</p>{item.environmental_state&&<p>Estado ambiental: <span data-no-translate>{String(item.environmental_state)}</span></p>}{item.character_type&&<p>Tipo de personaje: <span data-no-translate>{String(item.character_type)}</span></p>}<p>Identificador: <span data-no-translate>{String(item.id)}</span></p></>:<Notice type="warning">No se encontró el elemento solicitado en el catálogo activo.</Notice>}<Link to="/wiki" className="btn btn-secondary">Explorar Wiki-Cowsmo</Link></Card></>;
}


const RANKING_LEVELS = [
  { id: "cowsmo-level-laboratory", name: "Sobrevivir", description: "Aprende a explorar Nébularis y a protegerte de sus peligros." },
  { id: "cowsmo-level-contaminated-lake", name: "Comprender", description: "Descubre las causas del deterioro del planeta y recupera conocimientos." },
  { id: "cowsmo-level-central-base", name: "Recuperar", description: "Aprende a recolectar, clasificar y reutilizar materiales." },
  { id: "cowsmo-level-cowsmo1", name: "Restaurar", description: "Recupera el agua y una fuente de energía limpia." },
  { id: "cowsmo-level-central-station", name: "Superar", description: "Enfréntate a los sistemas industriales y a Recon-X." },
  { id: "cowsmo-level-build-cowsmo-1", name: "Construir", description: "Utiliza los recursos y conocimientos para fabricar el Cowsmo-1." },
  { id: "cowsmo-level-rescue-nebularis", name: "Rescatar", description: "Libera a sus amigos y a los habitantes de Nébularis." },
];

export function ProgressPage() {
  const [tab, setTab] = useState<"global" | "season">("global");
  const seasons = useRemote<ApiList<Record<string, unknown>>>("/rankings/seasons");
  const [seasonId, setSeasonId] = useState("");
  const [levelId, setLevelId] = useState(RANKING_LEVELS[0].id);
  useEffect(() => {
    if (!seasonId && seasons.data?.items.length) {
      const activeSeason = seasons.data.items.find((season) => season.status === "active");
      setSeasonId(String(activeSeason?.id || seasons.data.items[0].id));
    }
  }, [seasonId, seasons.data]);
  const rankingParams = new URLSearchParams({ limit: "100", level_id: levelId });
  const rankingUrl = tab === "global"
    ? `/rankings/global?${rankingParams.toString()}`
    : `/rankings/seasons/${seasonId}?${rankingParams.toString()}`;
  const ranking = useRemote<ApiList<Record<string, unknown>>>(
    rankingUrl,
    tab === "global" || !!seasonId,
  );
  const selectedLevel = RANKING_LEVELS.find((level) => level.id === levelId) || RANKING_LEVELS[0];
  const selectedSeasonIndex = (seasons.data?.items || []).findIndex((season) => String(season.id) === seasonId);

  return <TranslateTree><>
    <PageTitle
      eyebrow="PWA-12 · ESTADÍSTICAS"
      title="Progreso y rankings"
      description="Consulta tu aventura y las clasificaciones globales y de temporada."
    />
    <div className="journey-dashboard">
      <Card variant="featured" className="journey-panel">
      <section className="journey-ranking" aria-labelledby="ranking-heading">
        <div className="journey-section-title"><div><span className="eyebrow">CLASIFICACIÓN</span><h2 id="ranking-heading">Rankings Cowsmo</h2><p>Posiciones globales y de temporada por cada nivel, calculadas con puntuaciones validadas.</p></div></div>
        <div className="journey-filters">
          <label className="field">
            <span>Clasificación</span>
            <select value={tab} onChange={(event) => setTab(event.target.value as "global" | "season")}>
              <option value="global">Global</option>
              <option value="season">Temporada</option>
            </select>
          </label>
          {tab === "season" && <label className="field"><span>Temporada</span><select value={seasonId} onChange={(event) => setSeasonId(event.target.value)}>
            <option value="">Selecciona temporada</option>
            {(seasons.data?.items || []).map((item, index) => (
              <option key={String(item.id || index)} value={String(item.id)}>Temporada {index + 1} · {String(item.name)}</option>
            ))}
          </select></label>}
          <label className="field">
            <span>Nivel</span>
            <select value={levelId} onChange={(event) => setLevelId(event.target.value)}>
              {RANKING_LEVELS.map((level, index) => (
                <option key={level.id} value={level.id}>Nivel {index + 1} · {level.name}</option>
              ))}
            </select>
          </label>
        </div>
        {tab === "season" && seasons.loading ? <Loading/> : tab === "season" && seasons.error ? <Notice type="error">{seasons.error}</Notice> : tab === "season" && !seasonId
          ? <Empty title="No hay temporadas disponibles" text="Las clasificaciones aparecerán cuando haya una temporada disponible."/>
          : <>
            <div className="journey-level"><div><h3>{selectedLevel.name}</h3><p>{selectedLevel.description}</p></div><span>{tab === "global" ? "Global" : `Temporada ${selectedSeasonIndex + 1}`}</span></div>
            {ranking.loading ? <Loading/> : ranking.error ? <Notice type="warning">{ranking.error}</Notice> : !ranking.data?.items?.length
              ? <Empty title="Aún no hay puntuaciones" text="Las puntuaciones de este nivel aparecen cuando han sido validadas por administración."/>
              : <ol className="journey-ranking-list">
                {ranking.data.items.map((item, index) => (
                  <li key={String(item.user_id || index)} className="journey-ranking-item">
                    <div className="quick-icon yellow"><Medal/></div>
                    <div>
                      <b><span data-no-translate>#{String(item.position || index + 1)} · {String(item.display_name || item.username || "Jugador")}</span></b>
                      <small><span data-no-translate>{String(item.total_score || 0)}</span> puntos{item.is_demo ? " · Cuenta de prueba" : ""}</small>
                    </div>
                  </li>
                ))}
              </ol>}
          </>}
      </section>
      </Card>
      <Card variant="featured" className="journey-panel"><ProgressSummary/></Card>
    </div>
  </></TranslateTree>;
}

export function AdminPage() {
 const { user } = useAuth();
 const users=useRemote<Array<Record<string,unknown>>>("/admin/users",user?.role==="admin");
 const pendingScores=useRemote<ApiList<Record<string,unknown>>>("/admin/scores/pending",user?.role==="admin");
 const [article,setArticle]=useState({title:"",slug:"",category:"Universo",content:"",status:"draft"});
 const [season,setSeason]=useState({name:"",description:"",start_date:"",end_date:"",status:"scheduled"});
 const [message,setMessage]=useState(""); const [error,setError]=useState("");
 const submitArticle=async(e:FormEvent)=>{e.preventDefault();setError("");setMessage("");try{await api.post("/admin/wiki/articles",article);setMessage("Artículo creado.");setArticle({title:"",slug:"",category:"Universo",content:"",status:"draft"});}catch(x){setError(getApiError(x));}};
 const submitSeason=async(e:FormEvent)=>{e.preventDefault();setError("");setMessage("");try{await api.post("/admin/seasons",season);setMessage("Temporada creada.");}catch(x){setError(getApiError(x));}};
 const update=async(id:string,field:"role"|"status",value:string)=>{try{await api.patch(`/admin/users/${id}/${field}`,{[field]:value});users.reload();}catch(x){setError(getApiError(x));}};
 const validateScore=async(id:string)=>{try{await api.patch(`/admin/scores/${id}/validate`);pendingScores.reload();setMessage("Puntuación validada.");}catch(x){setError(getApiError(x));}};
 if(user?.role!=="admin") return <Notice type="error">No tienes permisos para acceder al panel administrativo.</Notice>;
 return <><PageTitle eyebrow="ADMINISTRACIÓN" title="Panel administrativo" description="Herramientas disponibles en los endpoints actuales del backend."/><Notice type="info">Esta sección requiere una cuenta con rol admin. Las acciones se validan nuevamente en FastAPI.</Notice>{error&&<Notice type="error">{error}</Notice>}{message&&<Notice type="success">{message}</Notice>}<Card variant="featured"><h2>Usuarios</h2>{users.loading?<Loading/>:users.error?<Notice type="error">{users.error}</Notice>:<div className="activity-list">{(users.data||[]).map(u=><div className="setting-row" key={String(u.id)}><div><b>{String(u.email)}</b><p>{String(u.id)}</p></div><div className="admin-controls"><select value={String(u.role)} onChange={e=>update(String(u.id),"role",e.target.value)}><option value="user">Usuario</option><option value="admin">Admin</option></select><select value={String(u.status)} onChange={e=>update(String(u.id),"status",e.target.value)}><option value="active">Activo</option><option value="locked">Bloqueado</option><option value="disabled">Deshabilitado</option></select></div></div>)}</div>}</Card><Card variant="featured" className="section-gap"><h2>Puntuaciones pendientes</h2>{pendingScores.loading?<Loading/>:pendingScores.error?<Notice type="error">{pendingScores.error}</Notice>:!pendingScores.data?.items?.length?<Empty title="No hay puntuaciones pendientes" text="Las nuevas partidas aparecerán aquí cuando el videojuego las envíe."/>:<div className="activity-list">{pendingScores.data.items.map(score=><div className="setting-row" key={String(score.id)}><div><b>{String(score.display_name||score.username||score.user_id)}</b><p>{String(score.level_id)} · {String(score.score)} puntos · {String(score.duration_seconds)} s</p></div><Button onClick={()=>validateScore(String(score.id))}>Validar</Button></div>)}</div>}</Card><div className="settings-layout section-gap"><Card variant="featured"><h2>Crear artículo Wiki</h2><form onSubmit={submitArticle} className="form-stack"><Field label="Título" required minLength={3} value={article.title} onChange={e=>setArticle({...article,title:e.target.value})}/><Field label="Slug (minúsculas y guiones)" required pattern="[a-z0-9]+(-[a-z0-9]+)*" value={article.slug} onChange={e=>setArticle({...article,slug:e.target.value})}/><Field label="Categoría" required value={article.category} onChange={e=>setArticle({...article,category:e.target.value})}/><TextAreaField label="Contenido" required value={article.content} onChange={e=>setArticle({...article,content:e.target.value})}/><label className="field"><span>Estado</span><select value={article.status} onChange={e=>setArticle({...article,status:e.target.value})}><option value="draft">Borrador</option><option value="pending_review">En revisión</option><option value="published">Publicado</option></select></label><Button type="submit"><Plus size={16}/>Crear artículo</Button></form></Card><Card variant="featured"><h2>Crear temporada</h2><form onSubmit={submitSeason} className="form-stack"><Field label="Nombre" required minLength={3} value={season.name} onChange={e=>setSeason({...season,name:e.target.value})}/><TextAreaField label="Descripción" value={season.description} onChange={e=>setSeason({...season,description:e.target.value})}/> <Field label="Fecha de inicio" type="datetime-local" required value={season.start_date} onChange={e=>setSeason({...season,start_date:e.target.value})}/><Field label="Fin" type="datetime-local" required value={season.end_date} onChange={e=>setSeason({...season,end_date:e.target.value})}/><label className="field"><span>Estado</span><select value={season.status} onChange={e=>setSeason({...season,status:e.target.value})}><option value="scheduled">Programada</option><option value="active">Activa</option></select></label><Button type="submit"><Plus size={16}/>Crear temporada</Button></form></Card></div></>;
}
