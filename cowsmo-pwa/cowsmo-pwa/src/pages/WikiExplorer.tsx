import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { BookOpen, ChevronRight, Globe2, Map, Medal, Search, Sparkles, UserRound } from "lucide-react";
import { Empty, Loading, Notice, PageTitle } from "../components/UI";
import { useAppLanguage } from "../context/AuthContext";
import { translate } from "../lib/i18n";
import type { WikiArticle, WikiDetails } from "../types";
import "./WikiExplorer.css";

type DetailKey = Exclude<keyof WikiDetails, "gallery">;
type Field = { key: DetailKey; label: string };
const generalFields: Field[] = [
  { key: "type", label: "Tipo" },
  { key: "location", label: "Ubicación" },
  { key: "related_elements", label: "Elementos relacionados" },
  { key: "entry_status", label: "Estado" },
];
const categories = [
  { key: "mundos", label: "Mundos", icon: Globe2, action: "Ver mundo", fields: [
    { key: "characteristics", label: "Características principales" }, { key: "inhabitants", label: "Habitantes" },
    { key: "environmental_conditions", label: "Condiciones ambientales" }, { key: "natural_resources", label: "Recursos naturales" },
  ] },
  { key: "personajes", label: "Personajes", icon: UserRound, action: "Ver personaje", fields: [
    { key: "species", label: "Especie" }, { key: "story_role", label: "Rol en la historia" },
    { key: "personality", label: "Personalidad" }, { key: "abilities", label: "Habilidades" },
    { key: "equipment", label: "Equipamiento" }, { key: "background", label: "Antecedentes" },
    { key: "relationships", label: "Relaciones" },
  ] },
  { key: "insignias", label: "Insignias", icon: Medal, action: "Ver insignia", fields: [
    { key: "requirement", label: "Requisito u objetivo" }, { key: "unlock_conditions", label: "Condiciones de desbloqueo" },
    { key: "related_level", label: "Nivel relacionado" }, { key: "rarity", label: "Rareza" },
    { key: "obtained_at", label: "Fecha de obtención" },
  ] },
  { key: "niveles", label: "Niveles", icon: Sparkles, action: "Explorar nivel", fields: [
    { key: "number", label: "Número de nivel" }, { key: "primary_objective", label: "Objetivo principal" },
    { key: "secondary_objectives", label: "Objetivos secundarios" }, { key: "characters", label: "Personajes" },
    { key: "enemies", label: "Enemigos" }, { key: "mechanics", label: "Mecánicas" },
    { key: "tools", label: "Herramientas" }, { key: "collectibles", label: "Coleccionables" },
    { key: "rewards", label: "Recompensas" }, { key: "badges", label: "Insignias" },
  ] },
  { key: "mapas", label: "Mapas", icon: Map, action: "Ver mapa completo", fields: [
    { key: "zones", label: "Zonas principales" }, { key: "related_levels", label: "Niveles relacionados" },
    { key: "points_of_interest", label: "Puntos de interés" }, { key: "characters", label: "Personajes" },
    { key: "resources", label: "Recursos" }, { key: "legend", label: "Leyenda de símbolos" },
  ] },
  { key: "historia", label: "Historia", icon: BookOpen, action: "Leer historia", fields: [
    { key: "act_number", label: "Número de acto" }, { key: "full_story", label: "Historia completa" },
    { key: "characters", label: "Personajes involucrados" }, { key: "key_events", label: "Acontecimientos clave" },
    { key: "related_chapters", label: "Relación con otros capítulos" },
  ] },
] satisfies { key: string; label: string; icon: typeof BookOpen; action: string; fields: Field[] }[];

type Category = typeof categories[number];
function categoryFor(article: WikiArticle): string {
  const name = (article.category || "").trim().toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  const aliases: Record<string, string> = {
    mundo: "mundos", mundos: "mundos", lugares: "mundos", lugar: "mundos",
    personaje: "personajes", personajes: "personajes", insignia: "insignias", insignias: "insignias",
    nivel: "niveles", niveles: "niveles", mapa: "mapas", mapas: "mapas",
    historia: "historia", universo: "historia",
  };
  return aliases[name] || "historia";
}

function WikiCard({ article, category }: { article: WikiArticle; category: Category }) {
  const language = useAppLanguage();
  const t = (text: string) => translate(text, language);
  const details = article.details;
  const Icon = category.icon;
  const fields = (items: Field[]) => <dl className="wiki-info">{items.map(({ key, label }) => {
    const value = details?.[key];
    return <div key={key}><dt>{t(label)}</dt><dd>{value ? <span data-no-translate>{value}</span> : t("No publicado")}</dd></div>;
  })}</dl>;
  return <article className="wiki-entry" data-category={category.key}>
    <div className="wiki-entry-art">
      {details?.image_url ? <img src={details.image_url} alt={article.title} loading="lazy"/> : <div className="wiki-entry-placeholder"><Icon size={38}/><span>{t("Imagen no disponible")}</span></div>}
      <span className="wiki-entry-category" data-no-translate>{article.category || t(category.label)}</span>
    </div>
    <div className="wiki-entry-body">
      <div className="wiki-entry-id" data-no-translate>ID: {details?.record_code || article.id || article.slug}</div>
      <h3 data-no-translate>{article.title}</h3>
      <p className="wiki-entry-subtitle" data-no-translate>{details?.subtitle || t("Subtítulo no publicado")}</p>
      <p className="wiki-entry-description" data-no-translate>{details?.description || article.content || t("Descripción no publicada")}</p>
      {details?.editorial_note && <p className="wiki-editorial-note" data-no-translate>{details.editorial_note}</p>}
      <h4>{t("Información general")}</h4>
      {fields(generalFields)}
      <details className="wiki-entry-more">
        <summary>{t(category.action)} <span>{t("Ver detalles completos")}</span><ChevronRight size={16}/></summary>
        <div className="wiki-entry-expanded">
          <h4>{t("Datos de la categoría")}</h4>
          {fields(category.fields)}
          <h4>{t("Galería")}</h4>
          {details?.gallery?.length ? <div className="wiki-gallery">{details.gallery.map((url, index) => <img src={url} alt={`${t("Imagen de galería")} ${index + 1}`} loading="lazy" key={`${url}-${index}`}/>)}</div> : <p>{t("No hay imágenes publicadas.")}</p>}
          <Link className="wiki-article-link" to={`/wiki/${encodeURIComponent(article.slug)}`}>{t("Abrir artículo completo")} <ChevronRight size={15}/></Link>
        </div>
      </details>
    </div>
  </article>;
}

export function WikiExplorer({ articles, loading, error }: { articles: WikiArticle[]; loading: boolean; error: string }) {
  const [selected, setSelected] = useState<Category["key"]>("mundos");
  const [query, setQuery] = useState("");
  const language = useAppLanguage();
  const t = (text: string) => translate(text, language);
  const category = categories.find(item => item.key === selected)!;
  const items = useMemo(() => articles.filter(item => categoryFor(item) === selected &&
    `${item.title} ${item.category || ""} ${item.content || ""}`.toLocaleLowerCase().includes(query.trim().toLocaleLowerCase()))
    .sort((a, b) => {
      const first = a.details?.record_code;
      const second = b.details?.record_code;
      if (!first || !second) return first ? -1 : second ? 1 : 0;
      return first.localeCompare(second, undefined, { numeric: true });
    }), [articles, selected, query]);
  return <div className="wiki-explorer">
    <PageTitle eyebrow="PWA-14 · ENCICLOPEDIA" title="Wiki-Cowsmo" description="Conoce los mundos, personajes y las historias del universo Cowsmo." action={<label className="search-box"><Search size={17}/><input aria-label={t("Buscar artículo")} value={query} onChange={event => setQuery(event.target.value)} placeholder={t("Buscar artículo...")}/></label>}/>
    <nav className="settings-nav wiki-nav" aria-label={t("Categorías de Wiki-Cowsmo")}>
      <span className="eyebrow">{t("EXPLORA LA ENCICLOPEDIA")}</span>
      {categories.map(({ key, label, icon: Icon }) => <button key={key} type="button" className={selected === key ? "active" : ""} aria-pressed={selected === key} onClick={() => setSelected(key)}><Icon size={17}/>{t(label)}</button>)}
    </nav>
    <section className="wiki-section" aria-labelledby="wiki-section-heading">
      <div className="wiki-section-heading"><div><span className="eyebrow">{t("ARCHIVO COWSMO")}</span><h2 id="wiki-section-heading">{t(category.label)}</h2><p>{t("Explora los registros publicados de esta categoría.")}</p></div></div>
      {selected === "historia" && <p className="wiki-category-note">{t("Los artículos de Universo y otras categorías también aparecen aquí.")}</p>}
      {loading ? <Loading/> : error ? <Notice type="error">{error}</Notice> : items.length === 0 ?
        <Empty title="No hay artículos disponibles" text={query ? "Prueba con otra búsqueda." : "Aún no hay registros publicados en esta categoría."}/> :
        <div className="wiki-entry-grid">{items.map(item => <WikiCard article={item} category={category} key={item.slug}/>)}</div>}
    </section>
  </div>;
}
