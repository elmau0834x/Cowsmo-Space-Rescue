import { Code2, Leaf, Rocket, ShieldCheck, Users, Globe2 } from "lucide-react";
import { Card, PageTitle } from "../components/UI";
import { TranslateTree } from "../components/TranslateTree";

export function AboutSoftwarePage() {
  return <TranslateTree><div className="standalone-page"><div className="hero-banner"><div className="hero-copy"><div className="eyebrow">PWA-07 · ACERCA DEL SOFTWARE</div><h1>Cowsmo: Space Rescue</h1><p>Una aventura interactiva que conecta entretenimiento, tecnología y educación ambiental.</p><div className="hero-tags"><span>Videojuego 2.5D</span><span>Aplicación móvil</span><span>PWA</span></div></div><div className="hero-mascot"><img src="/assets/brand/moo-ry.png" alt="Moo-ry, personaje de Cowsmo"/></div></div><div className="info-grid">
    <Card><Rocket/><h3>Una misión compartida</h3><p>El ecosistema conecta el videojuego Unity, la aplicación Flutter y esta aplicación web progresiva mediante una cuenta y servicios compartidos.</p></Card>
    <Card><Leaf/><h3>Propósito ambiental</h3><p>Promover la conciencia sobre el consumo responsable, la acción climática y la protección de la vida terrestre.</p></Card>
    <Card><Code2/><h3>Tecnología</h3><p>La PWA está construida con React, Vite y TypeScript. Se conecta a una API desarrollada con Python y FastAPI.</p></Card>
    <Card><ShieldCheck/><h3>Cuenta y progreso</h3><p>La autenticación permite acceder a los datos personales y al progreso compartido del jugador.</p></Card>
  </div><div className="standalone-foot">Cowsmo: Space Rescue · Explora, aprende y protege.</div></div></TranslateTree>;
}

export function AboutTeamPage() {
  const members = [
    { name: "Mauricio Rosales Gabriel", role: "Product Owner · Developer", desc: "Liderazgo del proyecto y desarrollo backend. Representa las necesidades del producto, gestiona y prioriza el Product Backlog, y participa en la implementación del backend y los servicios de integración." },
    { name: "Carlos Daniel García Pluma", role: "Scrum Master · Developer", desc: "Desarrollo frontend y diseño. Facilita la aplicación de Scrum, promueve el cumplimiento de sus principios, coordina al equipo y contribuye al desarrollo de interfaces y a la experiencia de usuario." },
    { name: "Brisa Nallely García Gregorio", role: "Developer", desc: "Documentación y pruebas. Elabora y mantiene la documentación del proyecto, participa en la definición de requisitos, diseña y ejecuta pruebas, registra incidencias y contribuye al aseguramiento de calidad." },
  ];
  return <TranslateTree><div className="standalone-page"><PageTitle eyebrow="PWA-08 · ACERCA DEL EQUIPO" title="Nuestro equipo" description="Conoce a las personas y responsabilidades que hacen posible Cowsmo: Space Rescue."/><div className="team-grid">{members.map((m,i)=><Card key={m.name} className="team-card"><div className="team-avatar">{i===0?<Users/>:i===1?<Code2/>:<Globe2/>}</div><h3 data-no-translate>{m.name}</h3><span data-no-translate>{m.role}</span><p>{m.desc}</p></Card>)}</div></div></TranslateTree>;
}
