import { ArrowLeft } from "lucide-react";
import { Link, NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { translate } from "../lib/i18n";
import { Loading } from "./UI";
import Layout from "./Layout";
import "./PublicPagesLayout.css";

const publicLinks = [
  { to: "/wiki", label: "Wiki-Cowsmo", image: "wiki-cowsmo" },
  { to: "/about-software", label: "Acerca del software", image: "info" },
  { to: "/about-team", label: "Acerca del equipo", image: "social" },
];

export function PublicPagesLayout() {
  const { user, profile, loading } = useAuth();
  if (loading) return <Loading label="Preparando tu expedición..."/>;
  if (user) return <Layout/>;

  const language = profile?.preferences?.language || "es";
  return <div className="public-pages-shell">
    <header className="public-pages-header">
      <Link to="/login" className="public-pages-brand" aria-label="Cowsmo">
        <img className="public-pages-brand-logo" src="/assets/brand/cowsmo-logo.png" alt="Cowsmo: Space Rescue"/>
      </Link>
      <nav className="public-pages-nav" aria-label={translate("Navegación informativa", language)}>
        {publicLinks.map(({ to, label, image }) =>
          <NavLink key={to} to={to} end={to === "/wiki"} className={({ isActive }) => `public-pages-nav-link${isActive ? " active" : ""}`}>
            <img src={`/assets/cowsmo_navigation_assets/icon-${image}-48.png`} alt="" width={18} height={18}/><span>{translate(label, language)}</span>
          </NavLink>
        )}
      </nav>
      <Link to="/login" className="public-pages-back"><ArrowLeft size={16}/>{translate("Atrás", language)}</Link>
    </header>
    <main className="public-pages-content"><Outlet/></main>
  </div>;
}
