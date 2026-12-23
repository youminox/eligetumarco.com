import type { Metadata } from "next";
import Link from "next/link";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import Breadcrumbs from "@/components/Breadcrumbs";
import ClientEffects from "@/components/ClientEffects";
import { LEGAL_LOCATION, SITE_NAME, SITE_URL } from "@/lib/content";

const CANONICAL = `${SITE_URL}/carlos-eden-lingan-borja/`;

export const metadata: Metadata = {
  title:
    "Carlos Eden Lingan Borja (Charlie Lingan) — Titular y Director Editorial de EligeTuMarco.com",
  description:
    "Perfil oficial de titularidad y transparencia E-E-A-T de EligeTuMarco.com, propiedad de CARLOS EDEN LINGAN BORJA (Charlie Lingan). Propósito del portal de marcos digitales con Wi-Fi, trayectoria empresarial y contacto directo.",
  alternates: { canonical: CANONICAL },
  openGraph: {
    type: "profile",
    locale: "es_US",
    url: CANONICAL,
    siteName: SITE_NAME,
    title:
      "Carlos Eden Lingan Borja (Charlie Lingan) — Propietario de EligeTuMarco.com",
    description:
      "Conoce al fundador, titular legal y director editorial responsable de EligeTuMarco.com y sus más de 1,500 guías en español sobre marcos digitales con Wi-Fi para padres y abuelos.",
  },
};

const profileSchema = {
  "@context": "https://schema.org",
  "@type": "ProfilePage",
  "@id": `${CANONICAL}#profilepage`,
  url: CANONICAL,
  name: "Carlos Eden Lingan Borja (Charlie Lingan) — Propietario de EligeTuMarco.com",
  inLanguage: "es",
  isPartOf: {
    "@type": "WebSite",
    "@id": `${SITE_URL}/#website`,
    name: SITE_NAME,
    url: `${SITE_URL}/`,
  },
  mainEntity: {
    "@type": "Person",
    "@id": `${SITE_URL}/#owner`,
    name: "Carlos Eden Lingan Borja",
    alternateName: "Charlie Lingan",
    email: "info@charlielingan.com",
    url: "https://charlielingan.com",
    sameAs: ["https://charlielingan.com"],
    jobTitle: "Fundador, Titular Legal y Director Editorial",
    description:
      "Emprendedor digital y director editorial de EligeTuMarco.com, guía en español especializada en marcos digitales con Wi-Fi para padres y abuelos en Amazon Estados Unidos.",
    address: {
      "@type": "PostalAddress",
      addressLocality: "Lima",
      addressCountry: "PE",
    },
  },
};

export default function CarlosEdenLinganBorjaPage() {
  return (
    <>
      <script
        type="application/ld+json"
        dangerouslySetInnerHTML={{ __html: JSON.stringify(profileSchema) }}
      />
      <Header />

      {/* Layout Variant 1: Hero Galería Terracota + Columna Editorial Estructurada */}
      <main className="pt-[68px]">
        <section className="hero pb-14 pt-10 sm:pb-16 sm:pt-14">
          <div className="hero-aurora" aria-hidden />
          <div className="hero-grid" aria-hidden />
          <div className="wrap relative max-w-5xl">
            <Breadcrumbs
              dark
              items={[
                {
                  name: "Carlos Eden Lingan Borja",
                  href: "/carlos-eden-lingan-borja/",
                },
              ]}
            />

            <div className="mt-6 max-w-3xl">
              <span className="chip text-amber-200">
                EligeTuMarco.com · Titularidad Oficial y Transparencia E-E-A-T
              </span>
              <h1 className="mt-5 font-display text-4xl font-extrabold tracking-tight text-white sm:text-5xl">
                CARLOS EDEN LINGAN BORJA
              </h1>
              <div className="mt-2 font-display text-lg font-semibold text-amber-300 sm:text-xl">
                Más conocido como Charlie Lingan — Fundador y Director Editorial
              </div>
              <p className="mt-5 text-base leading-relaxed text-white/85">
                Esta página acredita de forma abierta y verificable que{" "}
                <strong className="text-white">eligetumarco.com</strong> es
                propiedad de{" "}
                <strong className="text-white">
                  CARLOS EDEN LINGAN BORJA, más conocido como Charlie Lingan
                </strong>
                , quien actúa como fundador, titular legal y director editorial
                responsable del proyecto. Todo nuestro catálogo de guías cumple
                con los criterios de transparencia de{" "}
                <strong className="text-white">Google AdSense</strong>, el{" "}
                <strong className="text-white">
                  Acuerdo Operativo de Amazon Afiliados
                </strong>{" "}
                y las directrices de calidad{" "}
                <strong className="text-white">E-E-A-T</strong> de Google.
              </p>
            </div>

            <div className="mt-8 grid gap-3 sm:grid-cols-3">
              <div className="glass px-5 py-4">
                <span className="block text-[11px] font-bold uppercase tracking-wider text-amber-300">
                  Titular Legal
                </span>
                <span className="mt-1 block font-display text-sm font-bold text-white">
                  CARLOS EDEN LINGAN BORJA
                </span>
              </div>
              <div className="glass px-5 py-4">
                <span className="block text-[11px] font-bold uppercase tracking-wider text-amber-300">
                  Domicilio Editorial
                </span>
                <span className="mt-1 block font-display text-sm font-bold text-white">
                  {LEGAL_LOCATION}
                </span>
              </div>
              <div className="glass px-5 py-4">
                <span className="block text-[11px] font-bold uppercase tracking-wider text-amber-300">
                  Correo Oficial Directo
                </span>
                <a
                  href="mailto:info@charlielingan.com"
                  className="mt-1 inline-block font-display text-sm font-bold text-amber-200 underline decoration-amber-300/60 underline-offset-4 hover:text-white"
                >
                  info@charlielingan.com
                </a>
              </div>
            </div>
          </div>
        </section>

        <div className="bg-fxsky py-12 sm:py-16">
          <div className="wrap max-w-5xl space-y-8">
            {/* Sección 1: Propósito real del proyecto adaptado a marcos digitales con Wi-Fi */}
            <section className="card card-static p-7 sm:p-10">
              <span className="eyebrow">
                Propósito Editorial · Marcos Digitales con Wi‑Fi
              </span>
              <h2 className="mt-3 font-display text-2xl font-extrabold text-fxink sm:text-3xl">
                Por qué nació EligeTuMarco.com para comparar marcos digitales
                con Wi‑Fi para padres y abuelos
              </h2>
              <div className="mt-4 space-y-4 text-base leading-relaxed text-[#3a3128]">
                <p>
                  Millones de familias hispanas en Estados Unidos y
                  Latinoamérica viven separadas por cientos o miles de
                  kilómetros y desean compartir cada foto de nietos, viajes y
                  reuniones cotidianas con sus padres o abuelos. Sin embargo, al
                  buscar un marco digital con Wi‑Fi en Amazon EE. UU. aparecen
                  decenas de fichas confusas donde resulta difícil distinguir si
                  la pantalla realmente es IPS antirreflejos, si el marco exige
                  una suscripción mensual oculta o si un adulto mayor podrá
                  usarlo sin enredarse con menús en inglés.
                </p>
                <p>
                  <strong>{SITE_NAME}</strong> reúne más de 1,500 guías y
                  comparativas en español construidas para ahorrar tiempo y
                  evitar devoluciones costosas. Analizamos con claridad cada
                  modelo según el tamaño y proporción de pantalla (9&quot;,
                  10.1&quot; y 15.6&quot;; formato 4:3 frente a 16:10), la
                  posibilidad de preconfigurarlo como regalo antes de que llegue
                  a casa, el almacenamiento en la nube gratuita frente a los 32
                  GB locales y la sencillez para que hermanos, hijos y nietos
                  envíen fotos desde sus celulares al mismo marco.
                </p>
              </div>

              <div className="mt-7 grid gap-4 sm:grid-cols-3">
                <div className="rounded-2xl border border-[var(--line)] bg-fxsky p-5">
                  <div className="font-display text-base font-bold text-fxbluedeep">
                    Preconfiguración sin enredos
                  </div>
                  <p className="mt-1.5 text-sm leading-relaxed text-[var(--muted)]">
                    Detallamos qué marcos permiten precargar el Wi‑Fi, las fotos
                    iniciales y los mensajes de bienvenida para que tus abuelos
                    solo tengan que enchufarlo.
                  </p>
                </div>
                <div className="rounded-2xl border border-[var(--line)] bg-fxsky p-5">
                  <div className="font-display text-base font-bold text-prune">
                    Nube gratuita vs. 32 GB
                  </div>
                  <p className="mt-1.5 text-sm leading-relaxed text-[var(--muted)]">
                    Comparamos con transparencia qué apps ofrecen almacenamiento
                    ilimitado sin cuotas y cuáles funcionan con memoria interna
                    y tarjeta MicroSD.
                  </p>
                </div>
                <div className="rounded-2xl border border-[var(--line)] bg-fxsky p-5">
                  <div className="font-display text-base font-bold text-drink">
                    Varios familiares conectados
                  </div>
                  <p className="mt-1.5 text-sm leading-relaxed text-[var(--muted)]">
                    Revisamos cómo invitar desde iPhone, Android o correo
                    electrónico a toda la familia para que el marco se actualice
                    cada semana.
                  </p>
                </div>
              </div>
            </section>

            {/* Sección 2: Identidad y Estándares + Tarjeta de Trayectoria Empresarial */}
            <div className="grid gap-6 lg:grid-cols-2">
              <article className="card card-static p-7 sm:p-8">
                <span className="eyebrow">Responsabilidad Editorial</span>
                <h2 className="mt-3 font-display text-2xl font-extrabold text-fxink">
                  Titularidad legal y criterios editoriales en EligeTuMarco.com
                </h2>
                <div className="mt-4 space-y-4 text-sm leading-relaxed text-[#3a3128] sm:text-base">
                  <p>
                    <strong>eligetumarco.com</strong> pertenece íntegramente a{" "}
                    <strong>
                      CARLOS EDEN LINGAN BORJA, más conocido como Charlie Lingan
                    </strong>
                    , quien asume la titularidad legal y la dirección editorial
                    de las reseñas, tablas comparativas y guías de regalo
                    publicadas en el sitio.
                  </p>
                  <p>
                    Cada recomendación de marcos digitales con Wi‑Fi se elabora
                    de manera independiente, separando el criterio técnico de
                    los enlaces de afiliado. Informamos abiertamente nuestra
                    participación comercial conforme al{" "}
                    <strong>Acuerdo Operativo de Amazon Afiliados</strong>, las
                    políticas de transparencia de{" "}
                    <strong>Google AdSense</strong> y los lineamientos{" "}
                    <strong>E-E-A-T</strong> de Google para que cada familia
                    sepa exactamente quién respalda esta información.
                  </p>
                </div>
              </article>

              <article className="relative overflow-hidden rounded-[22px] border border-[#2b211a] bg-[#171311] p-7 text-white sm:p-8">
                <div
                  className="pointer-events-none absolute -right-16 -top-16 h-48 w-48 rounded-full bg-fxblue/25 blur-3xl"
                  aria-hidden
                />
                <div className="relative">
                  <span className="inline-flex items-center gap-2 font-display text-xs font-bold uppercase tracking-[0.14em] text-amber-300">
                    Credenciales Empresariales
                  </span>
                  <h2 className="mt-3 font-display text-2xl font-extrabold text-white">
                    Trayectoria empresarial que respalda las comparativas de{" "}
                    {SITE_NAME}
                  </h2>
                  <p className="mt-4 text-sm leading-relaxed text-white/80 sm:text-base">
                    Detrás de la estructura editorial de{" "}
                    <strong className="text-white">{SITE_NAME}</strong> se
                    encuentra{" "}
                    <strong className="text-white">Charlie Lingan</strong>,
                    emprendedor digital y constructor de marcas consolidadas. Su
                    recorrido empresarial abarca marcas y proyectos comerciales
                    reconocidos como{" "}
                    <strong className="text-amber-300">You Minox</strong>,{" "}
                    <strong className="text-amber-300">Venzzio</strong> y{" "}
                    <strong className="text-amber-300">Proflimsa</strong>,
                    experiencia práctica que aporta rigor comercial, atención al
                    comprador real y claridad en cada guía familiar publicada en
                    este portal.
                  </p>

                  <div className="mt-6 grid grid-cols-3 gap-2.5 text-center">
                    <div className="rounded-2xl border border-white/15 bg-white/[0.06] px-2.5 py-3.5">
                      <span className="block font-display text-sm font-bold text-white sm:text-base">
                        You Minox
                      </span>
                      <span className="mt-1 block text-[11px] text-amber-300">
                        Proyectos Digitales
                      </span>
                    </div>
                    <div className="rounded-2xl border border-white/15 bg-white/[0.06] px-2.5 py-3.5">
                      <span className="block font-display text-sm font-bold text-white sm:text-base">
                        Venzzio
                      </span>
                      <span className="mt-1 block text-[11px] text-amber-300">
                        Construcción de Marca
                      </span>
                    </div>
                    <div className="rounded-2xl border border-white/15 bg-white/[0.06] px-2.5 py-3.5">
                      <span className="block font-display text-sm font-bold text-white sm:text-base">
                        Proflimsa
                      </span>
                      <span className="mt-1 block text-[11px] text-amber-300">
                        Operación Comercial
                      </span>
                    </div>
                  </div>
                </div>
              </article>
            </div>

            {/* Sección 3: Enlace externo único dofollow + Contacto Oficial */}
            <div className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
              <article className="rounded-[22px] border border-amber-300/70 bg-fxcream/65 p-7 sm:p-8">
                <span className="eyebrow">Portafolio del Fundador</span>
                <h2 className="mt-3 font-display text-2xl font-extrabold text-fxink">
                  Otros proyectos digitales del fundador más allá de los marcos
                  digitales Wi‑Fi
                </h2>
                <p className="mt-4 text-sm leading-relaxed text-[#2c2218] sm:text-base">
                  Además de impulsar comparativas especializadas de marcos de
                  fotos con Wi‑Fi para hogares hispanos en{" "}
                  <strong>{SITE_NAME}</strong>, Carlos Eden Lingan Borja lidera
                  medios especializados y herramientas prácticas de decisión de
                  compra en múltiples nichos cotidianos. Si deseas consultar su
                  perfil profesional completo, biografía empresarial y
                  ecosistema editorial, puedes visitar el espacio oficial de{" "}
                  <a
                    href="https://charlielingan.com"
                    className="font-bold text-fxbluedeep underline decoration-fxblue decoration-2 underline-offset-4 hover:text-fxink"
                  >
                    Charlie Lingan
                  </a>
                  .
                </p>
                <div className="mt-6 flex flex-wrap gap-2.5 text-xs font-semibold">
                  <Link
                    href="/sobre-nosotros/"
                    className="rounded-full border border-[var(--line)] bg-white px-4 py-2 text-fxink transition hover:border-fxblue hover:text-fxblue"
                  >
                    Sobre nosotros
                  </Link>
                  <Link
                    href="/politica-editorial/"
                    className="rounded-full border border-[var(--line)] bg-white px-4 py-2 text-fxink transition hover:border-fxblue hover:text-fxblue"
                  >
                    Política editorial
                  </Link>
                  <Link
                    href="/divulgacion-de-afiliados/"
                    className="rounded-full border border-[var(--line)] bg-white px-4 py-2 text-fxink transition hover:border-fxblue hover:text-fxblue"
                  >
                    Divulgación de afiliados
                  </Link>
                  <Link
                    href="/marcos-para-padres-y-abuelos/"
                    className="rounded-full bg-fxblue px-4 py-2 text-white transition hover:bg-fxbluedeep"
                  >
                    Guías para padres y abuelos →
                  </Link>
                </div>
              </article>

              <article className="card card-static p-7 sm:p-8">
                <span className="eyebrow">Contacto Directo</span>
                <h2 className="mt-3 font-display text-2xl font-extrabold text-fxink">
                  Envía correcciones de modelos, dudas o consultas para{" "}
                  {SITE_NAME}
                </h2>
                <p className="mt-3.5 text-sm leading-relaxed text-[#3a3128]">
                  ¿Tienes preguntas sobre un marco digital con Wi‑Fi, quieres
                  proponer un modelo nuevo de Amazon EE. UU., reportar una
                  corrección técnica o plantear una consulta comercial sobre{" "}
                  <strong>{SITE_NAME}</strong>? Escribe directamente al canal
                  oficial del titular:
                </p>
                <div className="mt-5 rounded-2xl border border-[var(--line)] bg-fxsky p-4">
                  <span className="block text-[11px] font-bold uppercase tracking-wider text-[var(--muted)]">
                    Buzón Editorial y Comercial
                  </span>
                  <a
                    href="mailto:info@charlielingan.com"
                    className="mt-1 inline-block font-display text-base font-bold text-fxbluedeep underline decoration-fxblue/60 underline-offset-4 hover:text-fxink"
                  >
                    info@charlielingan.com
                  </a>
                </div>
                <p className="mt-3 text-xs leading-relaxed text-[var(--muted)]">
                  Los correos relacionados con EligeTuMarco.com, actualizaciones
                  de apps como Aura o Frameo, avisos legales y alianzas son
                  atendidos directamente por el equipo de Carlos Eden Lingan
                  Borja.
                </p>
              </article>
            </div>
          </div>
        </div>
      </main>

      <Footer />
      <ClientEffects stickyBar={false} />
    </>
  );
}
