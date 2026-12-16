import { useEffect, useId, useRef } from "react";
import type {
  ReactNode,
  ButtonHTMLAttributes,
  InputHTMLAttributes,
  SelectHTMLAttributes,
  KeyboardEvent,
} from "react";
import { AlertCircle, CheckCircle2, LoaderCircle, Sparkles, X } from "lucide-react";
import { TranslateTree } from "./TranslateTree";
import { useAppLanguage } from "../context/AuthContext";
import { translate } from "../lib/i18n";

export function Button({ children, variant = "primary", loading = false, ...props }: ButtonHTMLAttributes<HTMLButtonElement> & { variant?: "primary" | "secondary" | "ghost" | "danger"; loading?: boolean }) {
  return <button className={`btn btn-${variant}${loading ? " is-loading" : ""} ${props.className || ""}`} {...props} disabled={props.disabled || loading} aria-busy={loading || undefined}><TranslateTree>{loading && <LoaderCircle className="spin" size={16}/>} {children}</TranslateTree></button>;
}
export function Field({ label, ...props }: InputHTMLAttributes<HTMLInputElement> & { label: string }) {
  const language = useAppLanguage();
  return <label className="field"><span>{translate(label, language)}</span><input {...props} placeholder={props.placeholder ? translate(props.placeholder, language) : undefined} /></label>;
}
export function TextAreaField({ label, ...props }: React.TextareaHTMLAttributes<HTMLTextAreaElement> & { label: string }) {
  const language = useAppLanguage();
  return <label className="field"><span>{translate(label, language)}</span><textarea {...props} placeholder={props.placeholder ? translate(props.placeholder, language) : undefined} /></label>;
}
export function Card({ children, className = "", variant = "standard" }: { children: ReactNode; className?: string; variant?: "standard" | "featured" | "collection" | "profile" | "information" }) {
  return <section className={`paper-card paper-card--${variant} ${className}`}><TranslateTree>{children}</TranslateTree></section>;
}
export function PageTitle({ eyebrow, title, description, action, noTranslateTitle = false }: { eyebrow?: string; title: string; description?: string; action?: ReactNode; noTranslateTitle?: boolean }) {
  const language = useAppLanguage();
  return <div className="page-title"><div>{eyebrow && <div className="eyebrow">{translate(eyebrow, language)}</div>}<h1>{noTranslateTitle?title:translate(title, language)}</h1>{description && <p>{translate(description, language)}</p>}</div>{action&&<TranslateTree>{action}</TranslateTree>}</div>;
}
export function Notice({ children, type = "info" }: { children: ReactNode; type?: "info" | "success" | "warning" | "error" }) {
  const Icon = type === "success" ? CheckCircle2 : AlertCircle;
  return <div className={`notice notice-${type}`}><Icon size={18}/><div><TranslateTree>{children}</TranslateTree></div></div>;
}
export function Loading({ label = "Cargando..." }: { label?: string }) {
  const language = useAppLanguage();
  return <div className="loading"><LoaderCircle className="spin" size={24}/><span>{translate(label, language)}</span></div>;
}
export function Empty({ title, text }: { title: string; text?: string }) {
  const language = useAppLanguage();
  return <div className="empty-state"><Sparkles size={28}/><strong>{translate(title, language)}</strong>{text && <p>{translate(text, language)}</p>}</div>;
}
export function ErrorText({ children }: { children: ReactNode }) {
  return <p className="error-text"><TranslateTree>{children}</TranslateTree></p>;
}
export function Stat({ label, value, hint }: { label: string; value: string | number; hint?: string }) {
  const language = useAppLanguage();
  return <div className="stat"><span>{translate(label, language)}</span><strong>{typeof value==="string"?translate(value,language):value}</strong>{hint && <small>{translate(hint, language)}</small>}</div>;
}

type ChoiceProps = Omit<InputHTMLAttributes<HTMLInputElement>, "type"> & { label: string };

export function Input(props: InputHTMLAttributes<HTMLInputElement> & { label: string }) {
  return <Field {...props}/>;
}

export function Select({ label, children, ...props }: SelectHTMLAttributes<HTMLSelectElement> & { label: string }) {
  const language = useAppLanguage();
  return <label className="field"><span>{translate(label, language)}</span><select {...props}>{children}</select></label>;
}

export function Checkbox({ label, ...props }: ChoiceProps) {
  const language = useAppLanguage();
  return <label className="choice-field"><input type="checkbox" {...props}/><span>{translate(label, language)}</span></label>;
}

export function RadioButton({ label, ...props }: ChoiceProps) {
  const language = useAppLanguage();
  return <label className="choice-field"><input type="radio" {...props}/><span>{translate(label, language)}</span></label>;
}

export function Switch({ label, ...props }: ChoiceProps) {
  const language = useAppLanguage();
  return <label className="switch-field"><span>{translate(label, language)}</span><span className="ui-switch"><input type="checkbox" {...props}/><span aria-hidden="true"/></span></label>;
}

export function Badge({ children, tone = "neutral", className = "" }: { children: ReactNode; tone?: "neutral" | "success" | "warning" | "error" | "info" | "green" | "blue" | "gold"; className?: string }) {
  return <span className={`badge badge--${tone} ${className}`}><TranslateTree>{children}</TranslateTree></span>;
}

export function Avatar({ name, src, size = "medium", className = "" }: { name: string; src?: string | null; size?: "small" | "medium" | "large"; className?: string }) {
  const initials = name.trim().split(/\s+/).slice(0, 2).map(part => part.charAt(0)).join("").toUpperCase() || "?";
  return <span className={`avatar avatar--${size} ${className}`}>
    {src ? <img src={src} alt={name} loading="lazy"/> : <span aria-hidden="true">{initials}</span>}
  </span>;
}

export function ProfileFrame({ children, variant = "default" }: { children: ReactNode; variant?: "default" | "summer" | "autumn" | "winter" | "ocean" }) {
  return <span className={`profile-frame profile-frame--${variant}`}>{children}</span>;
}

export function UserMiniCard({ name, subtitle, avatarUrl }: { name: string; subtitle?: string; avatarUrl?: string | null }) {
  const language = useAppLanguage();
  return <div className="user-mini-card">
    <ProfileFrame><Avatar name={name} src={avatarUrl} size="small"/></ProfileFrame>
    <span><b data-no-translate>{name}</b>{subtitle && <small>{translate(subtitle, language)}</small>}</span>
  </div>;
}

export function RankingLabel({ rank, label }: { rank: string | number; label?: string }) {
  const language = useAppLanguage();
  return <span className="ranking-label"><b>{rank}</b>{label && <span>{translate(label, language)}</span>}</span>;
}

export function TrustScore({ value, label = "Puntuación de confianza" }: { value: number; label?: string }) {
  const language = useAppLanguage();
  return <span className="trust-score"><b>{value}</b><span>{translate(label, language)}</span></span>;
}

export function ProgressBar({ value, max = 100, label, showValue = false }: { value: number; max?: number; label: string; showValue?: boolean }) {
  const language = useAppLanguage();
  const safeMax = Number.isFinite(max) && max > 0 ? max : 0;
  const safeInput = Number.isFinite(value) ? value : 0;
  const percentage = safeMax > 0 ? Math.max(0, Math.min(safeInput / safeMax * 100, 100)) : 0;
  const safeValue = safeMax > 0 ? Math.max(0, Math.min(safeInput, safeMax)) : 0;
  return <div className="progress-bar">
    <div className="progress-bar-heading"><span>{translate(label, language)}</span>{showValue && <span>{Math.round(percentage)}%</span>}</div>
    <div className="progress-bar-track" role="progressbar" aria-label={translate(label, language)} aria-valuemin={0} aria-valuemax={safeMax || 1} aria-valuenow={safeValue}>
      <span style={{ width: `${percentage}%` }}/>
    </div>
  </div>;
}

export interface TabItem {
  id: string;
  label: string;
  icon?: ReactNode;
}

export function Tabs({ items, value, onChange, label }: { items: TabItem[]; value: string; onChange: (value: string) => void; label: string }) {
  const language = useAppLanguage();
  const onKeyDown = (event: KeyboardEvent<HTMLButtonElement>, currentIndex: number) => {
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    event.preventDefault();
    const direction = event.key === "ArrowRight" ? 1 : -1;
    const nextIndex = (currentIndex + direction + items.length) % items.length;
    const tab = event.currentTarget.parentElement?.querySelectorAll<HTMLButtonElement>('[role="tab"]')[nextIndex];
    tab?.focus();
    if (items[nextIndex]) onChange(items[nextIndex].id);
  };
  return <div className="tabs" role="tablist" aria-label={translate(label, language)}>
    {items.map((item, index) => <button
      type="button"
      role="tab"
      aria-selected={value === item.id}
      tabIndex={value === item.id ? 0 : -1}
      className={value === item.id ? "active" : ""}
      key={item.id}
      onClick={() => onChange(item.id)}
      onKeyDown={event => onKeyDown(event, index)}
    >{item.icon}<span>{translate(item.label, language)}</span></button>)}
  </div>;
}

export function NavigationBar({ children, label }: { children: ReactNode; label: string }) {
  const language = useAppLanguage();
  return <nav className="navigation-bar" aria-label={translate(label, language)}>{children}</nav>;
}

export function PostCard({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <Card variant="collection" className={`post-card ${className}`}>{children}</Card>;
}

export function WikiCard({ children, className = "" }: { children: ReactNode; className?: string }) {
  return <Card variant="information" className={`wiki-card ${className}`}>{children}</Card>;
}

export function NotificationItem({ children, read = false, className = "" }: { children: ReactNode; read?: boolean; className?: string }) {
  return <article className={`notification-item${read ? " is-read" : ""} ${className}`}>{children}</article>;
}

export function ReportStatus({ status, children }: { status: "pending" | "reviewing" | "approved" | "rejected"; children: ReactNode }) {
  const tone = status === "approved" ? "success" : status === "rejected" ? "error" : status === "reviewing" ? "info" : "warning";
  return <Badge tone={tone} className={`report-status report-status--${status}`}>{children}</Badge>;
}

export function CommentThread({ children, label }: { children: ReactNode; label: string }) {
  const language = useAppLanguage();
  return <section className="comment-thread" aria-label={translate(label, language)}>{children}</section>;
}

export function DropdownMenu({ trigger, children, label }: { trigger: ReactNode; children: ReactNode; label?: string }) {
  const language = useAppLanguage();
  return <details className="dropdown-menu">
    <summary aria-label={label ? translate(label, language) : undefined}>{trigger}</summary>
    <div className="dropdown-menu-content">{children}</div>
  </details>;
}

export function Modal({ open, title, onClose, children }: { open: boolean; title: string; onClose: () => void; children: ReactNode }) {
  const titleId = useId();
  const panelRef = useRef<HTMLElement>(null);
  const language = useAppLanguage();
  useEffect(() => {
    if (!open) return;
    const previousFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    const getFocusableElements = () => panelRef.current?.querySelectorAll<HTMLElement>(
      'a[href],button:not(:disabled),input:not(:disabled),select:not(:disabled),textarea:not(:disabled),summary,[tabindex]:not([tabindex="-1"])',
    );
    getFocusableElements()?.[0]?.focus();
    const handleKeyDown = (event: globalThis.KeyboardEvent) => {
      if (event.key === "Escape") {
        onClose();
        return;
      }
      if (event.key !== "Tab") return;
      const focusableElements = getFocusableElements();
      if (!focusableElements?.length) {
        event.preventDefault();
        panelRef.current?.focus();
        return;
      }
      const first = focusableElements[0];
      const last = focusableElements[focusableElements.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    };
    document.addEventListener("keydown", handleKeyDown);
    return () => {
      document.removeEventListener("keydown", handleKeyDown);
      previousFocus?.focus();
    };
  }, [open, onClose]);
  if (!open) return null;
  return <div className="modal-backdrop" onMouseDown={event => { if (event.target === event.currentTarget) onClose(); }}>
    <section ref={panelRef} className="modal-panel" role="dialog" aria-modal="true" aria-labelledby={titleId} tabIndex={-1}>
      <header><h2 id={titleId}>{translate(title, language)}</h2><Button type="button" variant="ghost" aria-label={translate("Cerrar", language)} onClick={onClose}><X size={18}/></Button></header>
      <div>{children}</div>
    </section>
  </div>;
}

export function EmptyState(props: { title: string; text?: string }) {
  return <Empty {...props}/>;
}

export function LoadingState({ label }: { label?: string }) {
  return <Loading label={label}/>;
}

export function ErrorState({ children }: { children: ReactNode }) {
  return <Notice type="error">{children}</Notice>;
}
