import { useState } from "react";
import type { FormEvent } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useEffect } from "react";
import { ArrowLeft, KeyRound, LockKeyhole, Mail, ShieldAlert, Sparkles } from "lucide-react";
import { useAuth } from "../context/AuthContext";
import { api, getApiError } from "../lib/api";
import { Button, Card, Field, Notice, PageTitle, TextAreaField, ErrorText } from "../components/UI";
import { TranslateTree } from "../components/TranslateTree";

function AuthFrame({ children, subtitle, title }: { children: React.ReactNode; subtitle: string; title: string }) {
  return <TranslateTree><div className="auth-screen"><div className="auth-stars"/><div className="auth-brand"><img className="auth-brand-logo" src="/assets/brand/cowsmo-logo.png" alt="Cowsmo: Space Rescue"/></div><div className="auth-content"><div className="auth-art"><div className="planet planet-one"/><div className="planet planet-two"/><div className="orbit-ring"/><img className="cow-illustration" src="/assets/brand/moo-ry.png" alt="Moo-ry, la exploradora de Cowsmo"/><span className="floating-star star-a">✦</span><span className="floating-star star-b">✧</span><div className="auth-art-copy"><b>Una galaxia por descubrir.</b><span>Pequeñas acciones, grandes cambios.</span></div></div><div className="auth-panel large-card-frame"><div className="eyebrow">TU AVENTURA COMIENZA AQUÍ</div><h1>{title}</h1><p>{subtitle}</p>{children}</div></div><div className="auth-footer">Cowsmo: Space Rescue · Educación ambiental y aventura</div></div></TranslateTree>;
}

export function LoginPage() {
  const { signIn } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const logoutWarning = (location.state as { logoutWarning?: string } | null)?.logoutWarning;
  const passwordChanged = (location.state as { passwordChanged?: boolean } | null)?.passwordChanged;
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const submit = async (e: FormEvent) => {
    e.preventDefault(); setError(""); setBusy(true);
    try { await signIn(email, password); navigate("/home"); }
    catch (err) { setError(getApiError(err)); }
    finally { setBusy(false); }
  };
  return <AuthFrame title="Qué bueno verte" subtitle="Inicia sesión para continuar tu misión.">
    {logoutWarning && <Notice type="warning">{logoutWarning}</Notice>}
    {passwordChanged && <Notice type="success">Contraseña actualizada. Inicia sesión con tu nueva contraseña.</Notice>}
    <form className="form-stack" onSubmit={submit}>
      <Field label="Correo electrónico" type="email" autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="tu@correo.com" required/>
      <Field label="Contraseña" type="password" autoComplete="current-password" value={password} onChange={e=>setPassword(e.target.value)} placeholder="Tu contraseña" required/>
      {error && <div role="alert"><ErrorText>{error}</ErrorText></div>}
      <div className="form-between"><Link to="/recovery">¿Olvidaste tu contraseña?</Link><span>Acceso seguro</span></div>
      <Button type="submit" disabled={busy}>{busy ? "Ingresando..." : "Entrar a Cowsmo"} <KeyRound size={17}/></Button>
    </form>
    <p className="auth-switch"><Link to="/verify-email/resend">Solicitar un enlace de verificación</Link></p>
    <div className="auth-separator"><span>¿Aún no tienes cuenta?</span></div>
    <Link className="btn btn-secondary btn-full" to="/register">Crear cuenta</Link>
    <Link className="back-link" to="/about-software"><ArrowLeft size={15}/> Conocer el proyecto</Link>
  </AuthFrame>;
}

export function RegisterPage() {
  const { signUp } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ email: "", username: "", display_name: "", password: "", confirm: "" });
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const set = (key: keyof typeof form, value: string) => setForm(old => ({...old, [key]: value}));
  const submit = async (e: FormEvent) => {
    e.preventDefault(); setError("");
    if (form.password !== form.confirm) { setError("Las contraseñas no coinciden."); return; }
    if (form.password.length < 10) { setError("La contraseña debe tener al menos 10 caracteres."); return; }
    setBusy(true);
    try { await signUp({ email: form.email, username: form.username, display_name: form.display_name, password: form.password }); setSubmitted(true); }
    catch (err) { setError(getApiError(err)); }
    finally { setBusy(false); }
  };
  if (submitted) return <AuthFrame title="Revisa tu correo" subtitle="La cuenta queda pendiente hasta verificar el correo.">
    <Notice type="success">La cuenta se creó y el servidor de correo aceptó la solicitud de verificación. Esto no confirma la entrega del mensaje.</Notice>
    <p>Abre el enlace de verificación para iniciar sesión.</p>
    <Link className="btn btn-secondary btn-full" to="/verify-email/resend">Solicitar otro enlace</Link>
    <Link className="back-link" to="/login">Volver al inicio de sesión</Link>
  </AuthFrame>;
  return <AuthFrame title="Únete a la misión" subtitle="Crea tu cuenta y conserva tu progreso en el universo Cowsmo.">
    <form className="form-stack" onSubmit={submit}>
      <Field label="Nombre para mostrar" autoComplete="name" value={form.display_name} onChange={e=>set("display_name",e.target.value)} required maxLength={60}/>
      <Field label="Nombre de usuario" autoComplete="username" value={form.username} onChange={e=>set("username",e.target.value)} required minLength={3} maxLength={30} pattern="[A-Za-z0-9_]+" placeholder="solo_letras_y_numeros"/>
      <Field label="Correo electrónico" type="email" autoComplete="email" value={form.email} onChange={e=>set("email",e.target.value)} required/>
      <Field label="Contraseña (mínimo 10 caracteres)" type="password" autoComplete="new-password" value={form.password} onChange={e=>set("password",e.target.value)} required minLength={10}/>
      <Field label="Confirmar contraseña" type="password" autoComplete="new-password" value={form.confirm} onChange={e=>set("confirm",e.target.value)} required/>
      {error && <div role="alert"><ErrorText>{error}</ErrorText></div>}
      <Button type="submit" disabled={busy}>{busy ? "Creando cuenta..." : "Crear mi cuenta"} <Sparkles size={17}/></Button>
    </form>
    <p className="auth-switch">¿Ya tienes cuenta? <Link to="/login">Inicia sesión</Link></p>
  </AuthFrame>;
}

export function RecoveryPage() {
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const [busy, setBusy] = useState(false);
  const submit = async (event: FormEvent) => {
    event.preventDefault(); setError(""); setBusy(true);
    try { await api.post("/auth/password-recovery", { email }); setSubmitted(true); }
    catch (requestError) { setError(getApiError(requestError)); }
    finally { setBusy(false); }
  };
  return <AuthFrame title="Recuperar cuenta" subtitle="Te ayudaremos a volver a tu aventura.">
    {submitted ? <Notice type="success">Si existe una cuenta activa para ese correo, podrás continuar. La entrega del correo no está confirmada.</Notice> : <form className="form-stack" onSubmit={submit}>
      <Field label="Correo de tu cuenta" type="email" autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="tu@correo.com" required/>
      {error && <div role="alert"><ErrorText>{error}</ErrorText></div>}
      <Button type="submit" disabled={busy}>{busy ? "Solicitando..." : "Solicitar recuperación"}</Button>
    </form>}
    <Link className="back-link" to="/login"><ArrowLeft size={15}/> Volver al inicio de sesión</Link>
  </AuthFrame>;
}

export function VerifyEmailPage() {
  const navigate = useNavigate();
  const [token] = useState(() => new URLSearchParams(window.location.hash.slice(1)).get("token") || "");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [verified, setVerified] = useState(false);
  useEffect(() => { if (token) navigate("/verify-email", { replace: true }); }, [navigate, token]);
  const verify = async () => {
    setBusy(true); setError("");
    try { await api.post("/auth/email-verification", { token }); setVerified(true); }
    catch (requestError) { setError(getApiError(requestError)); }
    finally { setBusy(false); }
  };
  return <AuthFrame title="Verifica tu correo" subtitle="El enlace solo se valida después de que confirmes aquí.">
    {!token ? <Notice type="warning">No se encontró un token. Solicita un nuevo enlace.</Notice> : verified ? <Notice type="success">Correo verificado. Ya puedes iniciar sesión.</Notice> : <>
      <p>Confirma el enlace para completar la verificación.</p>
      {error && <div role="alert"><ErrorText>{error}</ErrorText></div>}
      <Button onClick={() => void verify()} disabled={busy}>{busy ? "Verificando..." : "Verificar correo"}</Button>
    </>}
    <Link className="back-link" to="/login">Ir al inicio de sesión</Link>
  </AuthFrame>;
}

export function ResendVerificationPage() {
  const [email, setEmail] = useState("");
  const [error, setError] = useState("");
  const [submitted, setSubmitted] = useState(false);
  const [busy, setBusy] = useState(false);
  const submit = async (event: FormEvent) => {
    event.preventDefault(); setBusy(true); setError("");
    try { await api.post("/auth/email-verification/resend", { email }); setSubmitted(true); }
    catch (requestError) { setError(getApiError(requestError)); }
    finally { setBusy(false); }
  };
  return <AuthFrame title="Verificación de correo" subtitle="Solicita otro enlace de un solo uso.">
    {submitted ? <Notice type="success">Si la cuenta requiere verificación, podrás usar un enlace por correo. La entrega no está confirmada.</Notice> : <form className="form-stack" onSubmit={submit}>
      <Field label="Correo de tu cuenta" type="email" autoComplete="email" value={email} onChange={event=>setEmail(event.target.value)} required/>
      {error && <div role="alert"><ErrorText>{error}</ErrorText></div>}
      <Button type="submit" disabled={busy}>{busy ? "Solicitando..." : "Solicitar enlace"}</Button>
    </form>}
    <Link className="back-link" to="/login">Volver al inicio de sesión</Link>
  </AuthFrame>;
}

export function ResetPasswordPage() {
  const navigate = useNavigate();
  const [token] = useState(() => new URLSearchParams(window.location.hash.slice(1)).get("token") || "");
  const [password, setPassword] = useState("");
  const [confirm, setConfirm] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const { signOut } = useAuth();
  useEffect(() => { if (token) navigate("/reset-password", { replace: true }); }, [navigate, token]);
  const submit = async (event: FormEvent) => {
    event.preventDefault(); setError("");
    if (password !== confirm) { setError("Las contraseñas no coinciden."); return; }
    setBusy(true);
    try {
      await api.post("/auth/password-reset", { token, new_password: password });
      try { await signOut(); } catch { /* signOut always clears local session state */ }
      navigate("/login", { replace: true, state: { passwordChanged: true } });
    }
    catch (requestError) { setError(getApiError(requestError)); }
    finally { setBusy(false); }
  };
  return <AuthFrame title="Nueva contraseña" subtitle="Elige una contraseña de al menos 10 caracteres.">
    {!token ? <Notice type="warning">No se encontró un token de recuperación válido.</Notice> : <form className="form-stack" onSubmit={submit}>
      <Field label="Nueva contraseña" type="password" autoComplete="new-password" minLength={10} maxLength={128} value={password} onChange={event=>setPassword(event.target.value)} required/>
      <Field label="Confirmar contraseña" type="password" autoComplete="new-password" minLength={10} maxLength={128} value={confirm} onChange={event=>setConfirm(event.target.value)} required/>
      {error && <div role="alert"><ErrorText>{error}</ErrorText></div>}
      <Button type="submit" disabled={busy}>{busy ? "Actualizando..." : "Restablecer contraseña"}</Button>
    </form>}
    <Link className="back-link" to="/login">Volver al inicio de sesión</Link>
  </AuthFrame>;
}

export function LockPage() {
  return <AuthFrame title="Cuenta bloqueada" subtitle="El acceso a esta cuenta no está disponible.">
    <div className="lock-illustration"><ShieldAlert size={52}/></div>
    <Notice type="warning">Si recibiste este estado al iniciar sesión, tu cuenta puede estar bloqueada o desactivada. Contacta al equipo administrador de Cowsmo para revisar el acceso.</Notice>
    <Link className="btn btn-secondary btn-full" to="/login">Volver al inicio</Link>
  </AuthFrame>;
}

export function UnlockPage() {
  return <AuthFrame title="Desbloquear cuenta" subtitle="Verifica tu acceso para regresar a la misión.">
    <Notice type="warning">No existe un flujo de desbloqueo por código. Si tu cuenta fue desactivada, contacta al equipo administrador. La verificación de correo no reactiva cuentas bloqueadas.</Notice>
    <Link className="back-link" to="/login"><ArrowLeft size={15}/> Volver al inicio</Link>
  </AuthFrame>;
}
