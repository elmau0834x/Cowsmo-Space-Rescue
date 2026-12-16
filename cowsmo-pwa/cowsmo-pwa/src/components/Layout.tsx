import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  Flag, LogOut, Menu, X, ChevronRight, Shield, Sparkles
} from "lucide-react";
import { useState } from "react";
import { useAuth } from "../context/AuthContext";
import { Button } from "./UI";
import { useRealtime } from "../context/RealtimeContext";
import { translate } from "../lib/i18n";
import "./Layout.css";

const playerNav = [
  { to: "/home", label: "Inicio", image: "home" },
  { to: "/social", label: "Social", image: "social" },
  { to: "/profile", label: "Mi perfil", image: "profile" },
  { to: "/progress", label: "Progreso y rankings", image: "ranking" },
  { to: "/achievements", label: "Logros", image: "achievements" },
  { to: "/wiki", label: "Wiki-Cowsmo", image: "wiki-cowsmo" },
  { to: "/favorites", label: "Favoritos", image: "favorites" },
  { to: "/activity", label: "Actividad y notificaciones", image: "activity-notifications" },
  { to: "/settings", label: "Configuración", image: "settings" },
];
const adminNav = [
  { to: "/admin", label: "Administración", icon: Shield },
  { to: "/admin/social", label: "Publicaciones Social", image: "social" },
  { to: "/admin/conduct", label: "Registro de convivencia", icon: Sparkles },
  { to: "/admin/reports", label: "Reportes Social", icon: Flag },
  { to: "/profile", label: "Mi perfil", image: "profile" },
  { to: "/wiki", label: "Wiki-Cowsmo", image: "wiki-cowsmo" },
  { to: "/activity", label: "Actividad y notificaciones", image: "activity-notifications" },
  { to: "/settings", label: "Configuración", image: "settings" },
];
export default function Layout() {
  const [open, setOpen] = useState(false);
  const [loggingOut, setLoggingOut] = useState(false);
  const { user, profile, signOut } = useAuth();
  const { status } = useRealtime();
  const navigate = useNavigate();
  const visibleNav = user?.role === "admin" ? adminNav : playerNav;
  const language = profile?.preferences?.language || "es";
  const logout = async () => {
    if (loggingOut) return;
    setLoggingOut(true);
    try {
      await signOut();
      navigate("/login", { replace: true });
    } catch {
      navigate("/login", {
        replace: true,
        state: { logoutWarning: "La sesión se cerró en este navegador, pero el servidor no confirmó la revocación del token." },
      });
    } finally {
      setLoggingOut(false);
    }
  };
  return <div className="app-shell">
    <aside className={`sidebar ${open ? "sidebar-open" : ""}`}>
      <div className="brand-lockup"><img className="brand-logo" src="/assets/brand/cowsmo-logo.png" alt="Cowsmo: Space Rescue"/><button className="mobile-close" onClick={() => setOpen(false)} aria-label={translate("Cerrar menú",language)}><X/></button></div>
      <div className="sidebar-caption">{translate("MENÚ PRINCIPAL",language)}</div>
      <nav className="side-nav">
        {visibleNav.map(item => <NavLink key={item.to} to={item.to} onClick={() => setOpen(false)} className={({isActive}) => `nav-link ${isActive ? "active" : ""}`}>{"image" in item && item.image ? <img src={`/assets/cowsmo_navigation_assets/icon-${item.image}-48.png`} alt="" width={24} height={24}/> : "icon" in item && item.icon ? <item.icon size={24}/> : null}<span>{translate(item.label,language)}</span></NavLink>)}
      </nav>
      <div className="sidebar-bottom">
        <div className="profile-mini"><div className="avatar-small">{(profile?.display_name || user?.email || "C").slice(0,1).toUpperCase()}</div><div className="profile-mini-copy"><b>{profile?.display_name || (language==="en"?"Explorer":"Explorador")}</b><small>{translate(user?.role === "admin" ? "Administrador" : "Jugador",language)}</small></div></div>
      </div>
    </aside>
    {open && <button className="sidebar-scrim" onClick={() => setOpen(false)} aria-label={translate("Cerrar menú",language)}/>}
    <main className="main-area">
      <header className="topbar">
        <button className="menu-toggle" onClick={() => setOpen(true)} aria-label={translate("Abrir menú",language)}><Menu/></button>
        <div className="breadcrumb"><span>{translate("Universo Cowsmo",language)}</span><ChevronRight size={14}/><b>{translate("Panel de exploración",language)}</b></div>
        <div className="topbar-right"><span className="online-indicator"/> <span>{translate(status === "connected" ? "En tiempo real" : status === "connecting" ? "Conectando" : "Reconectando",language)}</span><Button variant="ghost" className="topbar-logout" onClick={() => void logout()} disabled={loggingOut} aria-label={translate("Cerrar sesión",language)}><LogOut size={16}/><span className="topbar-logout-text">{translate(loggingOut ? "Cerrando..." : "Cerrar sesión",language)}</span></Button><NavLink to="/about-software" aria-label={translate("Acerca de Cowsmo",language)}><img src="/assets/cowsmo_navigation_assets/icon-info-48.png" alt="" width={18} height={18}/></NavLink></div>
      </header>
      <div className="page-content"><Outlet/></div>
      <footer className="app-footer"><span>© Cowsmo: Space Rescue</span><span>{translate("Explora · Aprende · Protege",language)}</span></footer>
    </main>
  </div>;
}
