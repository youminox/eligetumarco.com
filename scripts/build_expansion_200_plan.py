#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generador y Validador del Plan Maestro de Expansión (200 Artículos Nuevos Sin Canibalización)
para eligetumarco.com.
Salida: data/expansion-200-plan.json (formato compacto de 1 línea por objeto artículo).
"""
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

STOPWORDS = {
    "a", "al", "ante", "bajo", "con", "contra", "de", "del", "desde", "durante",
    "e", "el", "ella", "ellas", "ellos", "en", "entre", "esa", "ese", "eso",
    "esta", "este", "esto", "guia", "hacia", "hasta", "la", "las", "le", "les",
    "lo", "los", "mas", "mi", "mis", "o", "para", "pero", "por", "que", "quien",
    "se", "sin", "sobre", "su", "sus", "tu", "tus", "u", "un", "una", "uno",
    "unos", "unas", "y", "ya", "como", "cual", "cuando", "donde", "mejor",
    "mejores", "resena", "comparativa", "amazon", "ee", "uu", "estados", "unidos",
}


def norm_text(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    s = re.sub(r"[^a-z0-9\s-]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def tokens(s: str) -> set[str]:
    parts = re.split(r"[\s-]+", norm_text(s))
    return {p for p in parts if len(p) >= 2 and p not in STOPWORDS}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def make_art(
    art_id: int,
    art_type: str,
    cluster: str,
    is_new_cluster: bool,
    slug: str,
    primary_kw: str,
    intent: str,
    title: str,
    links: list[str],
    amz_focus: str,
    visual_brief: str,
) -> dict:
    return {
        "id": art_id,
        "type": art_type,
        "cluster": cluster,
        "isNewCluster": is_new_cluster,
        "slug": slug,
        "primaryKeyword": primary_kw,
        "searchIntentSummary": intent,
        "title": title,
        "linksToExistingSlugs": links,
        "amazonProductFocus": amz_focus,
        "uniqueVisualBrief": visual_brief,
        "status": "planned",
    }


def build_articles() -> list[dict]:
    articles: list[dict] = []
    idx = 1

    # Slugs existentes verificados por categoría
    L_ABUELOS = "mejores-marcos-digitales-wifi-para-padres-y-abuelos-amazon"
    L_AURA_VS_FRAMEO = "aura-carver-vs-frameo-10-pulgadas-cual-elegir-para-abuelos"
    L_AURA_CARVER = "aura-carver-10-pulgadas-marco-digital-wifi-resena"
    L_AURA_MASON = "aura-mason-9-pulgadas-2k-marco-digital-formato-4-3-resena"
    L_FRAMEO_10 = "frameo-10-1-pulgadas-32gb-marco-digital-tactil-resena"
    L_SKYLIGHT = "skylight-frame-10-pulgadas-envio-por-email-resena"
    L_TAMANO_15 = "mejores-marcos-digitales-grandes-15-pulgadas-para-pared-y-abuelos"
    L_PRECONFIG = "como-preconfigurar-un-marco-digital-wifi-para-regalar-a-distancia"
    L_FAMILIARES = "como-varios-familiares-pueden-enviar-fotos-al-mismo-marco-digital"
    L_PANTALLA_43 = "proporcion-4-3-vs-16-10-en-marcos-digitales-fotos-de-celular"
    L_ALMACEN = "cuantas-fotos-caben-en-16gb-32gb-y-64gb-en-un-marco-digital"
    L_WIFI_FIX = "que-hacer-si-el-marco-digital-de-tus-padres-no-conecta-al-wifi"
    L_ESCANEAR = "como-escanear-fotos-antiguas-de-los-abuelos-con-el-celular-para-el-marco-digital"

    # =========================================================================
    # CLUSTER 1: marcos-para-cuidado-y-accesibilidad (NUEVO - 40: 25 info + 15 trans)
    # =========================================================================
    c1 = "marcos-para-cuidado-y-accesibilidad"
    c1_info = [
        ("terapia-de-reminiscencia-con-marcos-digitales-alzheimer", "terapia reminiscencia marcos digitales alzheimer", "Explicar cómo usar fotos familiares cronológicas en marcos Wi-Fi para estimular memoria en Alzheimer", "Terapia de Reminiscencia con Marcos Digitales Wi‑Fi en Pacientes con Alzheimer", [L_ABUELOS, L_ESCANEAR], "Aura Carver 10.1\" / Frameo 15.6\" Full HD", "Warm assisted-living room table where an elderly mother smiles at vintage family photos on a 10.1-inch matte oak digital frame"),
        ("como-configurar-marco-digital-para-demencia-senil", "configurar marco digital demencia senil", "Guía paso a paso para ajustar ritmo lento, subtítulos claros y cero botones en demencia senil", "Cómo Configurar un Marco Digital Wi‑Fi para Adultos Mayores con Demencia Senil", [L_PRECONFIG, L_ABUELOS], "Frameo 15.6\" Full HD 32GB", "Close-up of a caregiver's hand adjusting simple large-font Spanish captions on a touchscreen digital photo frame"),
        ("reloj-de-orientacion-temporal-en-marcos-para-mayores", "reloj orientacion temporal marcos digitales mayores", "Mostrar cómo activar fecha, día de la semana y franja horaria legible para evitar desorientación", "Reloj de Orientación Temporal y Fecha Grande en Marcos Digitales para Mayores", [L_ABUELOS, L_FRAMEO_10], "Dragon Touch Classic 10 / Echo Show 8", "Digital Wi-Fi photo frame on a bedside table showing clear morning daylight and a large readable day-and-date corner widget"),
        ("marcos-digitales-en-residencias-geriatricas-sin-wifi-abierto", "marcos digitales residencias geriatricas wifi portal cautivo", "Soluciones de conectividad LTE/hotspot o MicroSD cuando la residencia tiene red con portal web", "Cómo Usar un Marco Digital en Residencias Geriátricas con Wi‑Fi Restringido", [L_WIFI_FIX, L_ALMACEN], "Frameo 10.1\" 32GB + SanDisk MicroSD", "Cozy private senior residence room with a 10.1-inch digital photo frame running offline via internal 32GB memory"),
        ("fotos-y-subtitulos-para-deterioro-cognitivo-leve", "subtitulos fotos deterioro cognitivo leve", "Cómo redactar nombres, parentescos y lugares en cada foto para reforzar reconocimiento familiar", "Cómo Escribir Subtítulos y Nombres en Fotos para Personas con Deterioro Cognitivo", [L_FAMILIARES, L_ABUELOS], "Frameo 10.1\" 32GB / Aura Carver", "Portrait of grandchildren with large clear bottom caption displayed on an anti-glare digital frame on a dining sideboard"),
        ("marcos-digitales-para-adultos-mayores-con-cataratas", "marcos digitales adultos mayores cataratas", "Qué nivel de contraste, brillo en nits y acabado mate elegir cuando hay cataratas", "Marcos Digitales para Abuelos con Cataratas: Brillo, Contraste y Pantalla Mate", [L_TAMANO_15, L_PANTALLA_43], "Aura Walden 15\" Mate / Frameo 15.6\"", "Sunlit armchair corner where a senior with glasses clearly views a high-contrast anti-glare 15-inch digital photo frame"),
        ("como-elegir-marco-digital-con-degeneracion-macular", "marco digital degeneracion macular", "Criterios de tamaño de pantalla 15.6\"–21.5\" y distancia óptima para degeneración macular", "Guía para Elegir un Marco Digital si tus Abuelos Tienen Degeneración Macular", [L_TAMANO_15, L_ABUELOS], "Frameo 15.6\" / 21.5\" Full HD", "Large 15.6-inch Full HD digital frame mounted at eye level on a cream wall opposite a comfortable living room sofa"),
        ("ajustar-pantalla-ips-para-glaucoma-y-sensibilidad-luz", "ajustar pantalla ips glaucoma sensibilidad luz", "Cómo calibrar brillo suave y evitar deslumbramiento nocturno en personas con glaucoma", "Cómo Ajustar el Brillo de un Marco Digital para Personas con Glaucoma o Fotofobia", [L_PANTALLA_43, L_PRECONFIG], "Aura Mason 9\" 2K", "Softly lit bedroom nightstand with a warm-calibrated 9-inch 2K digital frame displaying gentle evening tones"),
        ("luz-azul-e-insomnio-en-marcos-digitales-de-dormitorio", "luz azul insomnio marcos digitales dormitorio", "Impacto de la luz azul nocturna y cómo programar apagado total o modo cálido al dormir", "Luz Azul e Insomnio: Cómo Evitar que el Marco Digital Afecte el Sueño de tus Padres", [L_PRECONFIG, L_PANTALLA_43], "Aura Carver 10.1\" (Sensor de Luz)", "Darkened bedroom at night where a digital photo frame has automatically powered off its screen via ambient light sensor"),
        ("marcos-digitales-en-habitaciones-de-hospital-y-rehabilitacion", "marcos digitales habitaciones hospital rehabilitacion", "Cómo llevar compañía visual familiar durante estancias hospitalarias o recuperación física", "Cómo Usar un Marco Digital en Hospitales y Centros de Rehabilitación para Acompañar", [L_ABUELOS, L_WIFI_FIX], "Frameo 10.1\" 32GB (Modo Offline)", "Bright hospital recovery bedside table featuring a compact 10.1-inch digital photo frame showing smiling family portraits"),
        ("como-compartir-videos-familiares-para-abuelos-con-hipoacusia", "videos familiares abuelos hipoacusia", "Consejos para grabar videos lentos, bien iluminados y con texto en pantalla para hipoacusia", "Cómo Enviar Videos con Subtítulos Claros a Abuelos con Hipoacusia o Pérdida Auditiva", [L_FAMILIARES, L_ABUELOS], "Frameo 15.6\" Full HD / Aura Mason", "Grandfather smiling at a short video clip with clear on-screen greeting text on a tabletop digital photo frame"),
        ("paleta-de-colores-y-contraste-para-daltonismo-en-marcos", "contraste daltonismo marcos digitales", "Cómo evitar combinaciones de texto y fondo ilegibles al enviar dedicatorias a personas con daltonismo", "Daltonismo y Marcos Digitales: Cómo Elegir Fotos y Textos con Alto Contraste", [L_PANTALLA_43, L_FAMILIARES], "Aura Mason 9\" 2K", "Macro close-up of a vibrant 2K IPS digital photo frame displaying crisp high-contrast family outdoor photography"),
        ("orden-cronologico-vs-aleatorio-para-estimulacion-cognitiva", "orden cronologico vs aleatorio estimulacion cognitiva", "Cuándo conviene secuencia cronológica de vida frente a reproducción aleatoria en mayores", "Orden Cronológico vs Aleatorio en el Marco Digital para Estimulación Cognitiva", [L_ESCANEAR, L_ALMACEN], "Aura Carver 10.1\" / Frameo 32GB", "Chronological photo collection arranged beside a 10.1-inch Wi-Fi digital frame showing a wedding anniversary memory"),
        ("frecuencia-ideal-de-fotos-nuevas-para-mayores-con-ansiedad", "frecuencia fotos nuevas mayores ansiedad", "Evitar sobreestimulación eligiendo intervalos lentos de 5 a 15 minutos entre diapositivas", "Cuántas Fotos Enviar y Qué Intervalo Elegir para No Saturar a Adultos Mayores", [L_PRECONFIG, L_ABUELOS], "Aura Carver 10.1\"", "Peaceful sunlit reading nook with a digital photo frame displaying a single calm family portrait at slow slideshow speed"),
        ("protocolo-familiar-para-mantener-activo-el-marco-de-abuelos", "protocolo familiar mantener activo marco abuelos", "Organizar turnos semanales entre hijos y nietos para que siempre lleguen fotos nuevas", "Cómo Organizar Turnos entre Hijos y Nietos para Enviar Fotos Cada Semana", [L_FAMILIARES, L_ABUELOS], "Aura Carver / Frameo 10.1\"", "Family calendar note next to a smartphone sending a weekly Sunday photo update to grandparents"),
        ("uso-de-marcos-digitales-en-cuidados-paliativos-y-hogar", "marcos digitales cuidados paliativos hogar", "Selección de recuerdos reconfortantes, música suave y fotografías significativas en casa", "Marcos Digitales como Apoyo Emocional en Cuidados Domiciliarios y Acompañamiento", [L_ABUELOS, L_ESCANEAR], "Aura Mason 9\" 2K / Echo Show 8", "Quiet home sanctuary table with a warm wooden digital frame showing peaceful multi-generation family moments"),
        ("evitar-reflejos-y-deslumbramiento-para-ojos-sensibles", "evitar reflejos ojos sensibles marcos digitales", "Ubicación angular y altura exacta para adultos mayores con sensibilidad ocular", "Dónde Ubicar el Marco Digital para Proteger Ojos Sensibles de Reflejos y Ventanas", [L_PANTALLA_43, L_TAMANO_15], "Aura Walden 15\" Mate", "Side-angle living room view showing a matte anti-glare digital frame placed perpendicular to a bright window"),
        ("por-que-desactivar-pantalla-tactil-en-mayores-con-temblor", "desactivar pantalla tactil mayores temblor", "Ventajas de la barra táctil superior o control 100% remoto si hay Parkinson o temblores", "Marcos sin Menús Táctiles Complejos para Adultos Mayores con Parkinson o Temblor", [L_AURA_CARVER, L_PRECONFIG], "Aura Carver 10.1\" (Barra Táctil Superior)", "Clean minimalist digital photo frame with top touch bar and zero on-screen clutter on an oak console"),
        ("etiquetas-de-parentesco-en-fotos-para-familias-numerosas", "etiquetas parentesco fotos familias numerosas", "Sistema simple para identificar nietos, bisnietos y yernos en las fotos enviadas", "Cómo Etiquetar con Parentesco Cada Foto para que los Abuelos Reconozcan a Todos", [L_FAMILIARES, L_ABUELOS], "Frameo 10.1\" 32GB", "Digital photo frame displaying a smiling toddler portrait with clear Spanish family label at the bottom"),
        ("como-combinar-marco-digital-con-recordatorios-de-rutina", "marco digital recordatorios rutina mayores", "Integrar fotos familiares con avisos visuales suaves de comidas, paseos o visitas", "Cómo Usar Marcos Digitales y Calendarios Inteligentes para Rutinas de Adultos Mayores", [L_ABUELOS, L_PRECONFIG], "Skylight Calendar 15\" / Echo Show 8", "Kitchen counter with a 15-inch digital family calendar and photo frame showing daily morning reminders"),
        ("como-usar-amazon-echo-show-modo-cuidador-para-padres", "amazon echo show modo cuidador padres", "Configurar Drop In respetuoso y álbum continuo de Amazon Photos para padres que viven solos", "Guía del Modo Cuidador en Echo Show: Fotos Familiares y Videollamadas sin Contestar", [L_ABUELOS, L_WIFI_FIX], "Amazon Echo Show 8 / Echo Show 15", "Elderly mother waving happily during a hands-free Drop In video call on an Echo Show displaying family photos"),
        ("seguridad-electrica-y-cables-antitropiezos-para-abuelos", "seguridad electrica cables antitropiezos marcos abuelos", "Cómo fijar el cable tras el mueble y evitar tropiezos en habitaciones de adultos mayores", "Seguridad en Casa de los Abuelos: Cómo Ocultar Cables del Marco para Evitar Tropiezos", [L_PRECONFIG, L_TAMANO_15], "Kit Canaleta Ocultacables + Aura Carver", "Neat living room sideboard with concealed white power cord routed cleanly along the baseboard behind a digital frame"),
        ("fotos-de-voz-y-saludos-cortos-para-abuelos-con-soledad", "videos saludos cortos abuelos soledad", "Cómo los saludos matutinos de 15 segundos de los nietos reducen el aislamiento en mayores", "Videos Cortos de Saludo desde el Celular: Cómo Reducir la Soledad de los Abuelos", [L_FAMILIARES, L_ABUELOS], "Aura Mason 9\" 2K / Frameo 15.6\"", "Grandmother laughing in her living room while watching a 15-second video greeting from her granddaughter"),
        ("como-preparar-album-terapeutico-con-fotos-de-juventud", "album terapeutico fotos juventud abuelos", "Estructurar bloques de infancia, juventud, boda e hijos antes de enviar el marco de regalo", "Cómo Crear un Álbum Terapéutico de Vida en el Marco Digital de tus Abuelos", [L_ESCANEAR, L_ALMACEN], "Frameo 10.1\" 32GB + MicroSD", "Hands organizing scanned sepia wedding and childhood photos on a laptop to load onto a 32GB digital frame"),
        ("accesibilidad-en-espanol-tamanos-de-fuente-y-menus", "accesibilidad espanol tamanos fuente marcos digitales", "Qué marcas ofrecen menús reales en español neutro y tipografía grande para mayores", "Accesibilidad en Español: Qué Marcos Digitales Tienen Letras Grandes y Menús Claros", [L_FRAMEO_10, L_ABUELOS], "Frameo 15.6\" Full HD / Aura Carver", "Close-up of a digital photo frame setup menu in clear Spanish with high-contrast large typography"),
    ]
    for s, kw, intent, title, links, amz, vis in c1_info:
        articles.append(make_art(idx, "informational", c1, True, s, kw, intent, title, links, amz, vis))
        idx += 1

    c1_trans = [
        ("mejores-marcos-digitales-para-abuelos-con-alzheimer-y-demencia", "mejores marcos digitales alzheimer demencia", "Comparativa de compra de marcos sin botones confusos, reloj de día y control remoto total", "Los 5 Mejores Marcos Digitales Wi‑Fi para Personas con Alzheimer o Demencia en Amazon", [L_ABUELOS, L_AURA_CARVER], "Aura Carver 10.1\" / Echo Show 8", "Studio lineup of simple button-free digital photo frames designed for seniors with memory care needs"),
        ("mejores-marcos-digitales-con-reloj-calendario-para-mayores", "mejores marcos digitales reloj calendario mayores", "Ranking de modelos con pantalla grande que muestran hora, día completo y fotos a la vez", "Mejores Marcos Digitales con Reloj y Calendario Grande para Adultos Mayores en Amazon", [L_ABUELOS, L_FRAMEO_10], "Dragon Touch Classic 10 / Skylight Calendar", "Digital photo frame on a wooden desk displaying a warm family photo alongside a crisp Spanish day-date-clock overlay"),
        ("skylight-calendar-15-pulgadas-para-padres-y-cuidadores-resena", "skylight calendar 15 pulgadas padres cuidadores", "Reseña transaccional del Skylight Calendar 15\" como organizador de citas médicas y marco familiar", "Skylight Calendar 15\" Wi‑Fi: Reseña para Rutinas Médicas, Cuidadores y Fotos en Familia", [L_SKYLIGHT, L_TAMANO_15], "Skylight Calendar 15\" Touch", "15-inch touchscreen wall-mounted Skylight Calendar showing color-coded family schedules and photo screensaver"),
        ("mejores-marcos-digitales-mate-para-abuelos-con-cataratas", "mejores marcos digitales mate cataratas", "Selección de pantallas mate antirreflejos de alto contraste para cataratas y baja visión", "Mejores Marcos Digitales Mate Antirreflejos para Abuelos con Cataratas en Amazon EE. UU.", [L_TAMANO_15, L_PANTALLA_43], "Aura Walden 15\" Mate / Cozyla 15.6\"", "Close-up of a matte anti-glare 15-inch digital frame displaying bright high-contrast family portraits in daylight"),
        ("mejores-marcos-digitales-de-15-6-pulgadas-para-baja-vision", "mejores marcos digitales 15 6 pulgadas baja vision", "Top marcos Full HD de 15.6\" con subtítulos grandes y soporte de pared o mesa", "Top Marcos Digitales de 15.6\" Full HD para Adultos Mayores con Baja Visión en Amazon", [L_TAMANO_15, L_ABUELOS], "Frameo 15.6\" Full HD 32GB", "Large 15.6-inch Full HD Frameo digital picture frame on a living room table visible clearly from a sofa"),
        ("mejores-marcos-sin-pantalla-tactil-control-remoto-total", "mejores marcos sin pantalla tactil control remoto", "Modelos manejados al 100% desde el celular del hijo para evitar desconfiguraciones", "Mejores Marcos Digitales sin Menús Táctiles (Control 100 % Remoto para Abuelos)", [L_AURA_CARVER, L_PRECONFIG], "Aura Carver 10.1\" / Aura Mason 9\" 2K", "Minimalist digital frame with zero touchscreen icons, controlled entirely from a daughter's smartphone"),
        ("marcos-digitales-para-residencias-y-clinicas-con-memoria-interna", "marcos digitales residencias clinicas memoria interna", "Marcos con 32 GB y ranura MicroSD ideales para habitaciones sin Wi‑Fi estable", "Mejores Marcos Digitales con Memoria Interna 32 GB para Residencias y Clínicas en Amazon", [L_FRAMEO_10, L_ALMACEN], "Frameo 10.1\" 32GB / Dragon Touch 10", "Compact 10.1-inch 32GB Wi-Fi and MicroSD digital photo frame resting on an assisted living bedside stand"),
        ("mejores-marcos-con-reproduccion-de-video-y-voz-para-mayores", "mejores marcos video voz mayores", "Modelos con altavoz frontal nítido para escuchar mensajes de hijos y nietos", "Mejores Marcos Digitales con Altavoz Claro para Escuchar Videos de los Nietos en Amazon", [L_AURA_MASON, L_FAMILIARES], "Aura Mason 9\" 2K / Frameo 15.6\"", "Digital photo frame with integrated speaker playing a smiling baby video on a warm wooden sideboard"),
        ("amazon-echo-show-15-como-marco-y-asistente-para-mayores", "amazon echo show 15 marco asistente mayores", "Análisis de compra del Echo Show 15 de pared como marco digital y videollamada Drop In", "Amazon Echo Show 15 para Padres Mayores: Marco Digital Familiar y Videollamadas en Pared", [L_TAMANO_15, L_ABUELOS], "Amazon Echo Show 15", "Wall-mounted 15.6-inch smart display in a bright kitchen showing family photos and large Spanish time widget"),
        ("mejores-marcos-digitales-con-sensor-de-movimiento-y-luz", "mejores marcos sensor movimiento luz", "Comparativa de marcos que se encienden al entrar a la habitación y se apagan al dormir", "Mejores Marcos Digitales con Sensor de Presencia y Apagado Nocturno Automático en Amazon", [L_PRECONFIG, L_AURA_CARVER], "Nixplay 10.1\" / Aura Carver 10.1\"", "Hallway console with a smart digital photo frame waking automatically as someone walks into the room"),
        ("mejores-marcos-de-21-5-pulgadas-para-salas-de-abuelos", "mejores marcos 21 5 pulgadas salas abuelos", "Guía de compra de pantallas murales gigantes de 21.5\" para visibilidad a más de 4 metros", "Mejores Marcos Digitales Gigantes de 21.5\" Full HD para Salas Amplias y Baja Visión", [L_TAMANO_15, L_ABUELOS], "Frameo 21.5\" Full HD 32GB/64GB", "Giant 21.5-inch Full HD digital frame hung above a living room credenza displaying a crisp multi-generation portrait"),
        ("relojes-digitales-para-demencia-vs-marcos-wifi-con-reloj", "relojes demencia vs marcos wifi reloj", "Comparativa transaccional entre relojes médicos de día y marcos digitales Wi-Fi con reloj", "Reloj de Demencia Tradicional vs Marco Digital Wi‑Fi con Reloj: ¿Cuál Comprar?", [L_ABUELOS, L_AURA_VS_FRAMEO], "Dragon Touch Classic 10 / Echo Show 8", "Side-by-side view of a standard dementia day clock and a Wi-Fi digital photo frame showing date and family photo"),
        ("mejores-marcos-digitales-resistentes-con-soporte-antivuelco", "mejores marcos soporte antivuelco mayores", "Modelos pesados de base ancha o montaje en pared seguros si hay andadores o mascotas", "Mejores Marcos Digitales con Base Estable o Anclaje a Pared para Casas de Mayores", [L_TAMANO_15, L_AURA_MASON], "Aura Mason 9\" 2K / Aura Walden 15\"", "Heavy-base freestanding 9-inch digital frame resting securely on a sturdy oak end table"),
        ("kit-regalo-para-abuelos-marco-32gb-mas-microsd-precargada", "kit regalo abuelos marco 32gb microsd", "Paquete recomendado de marco Frameo 32 GB + tarjeta SanDisk 64 GB para entrega lista", "Pack Recomendado para Abuelos: Marco Digital 32 GB + MicroSD SanDisk Pre-cargada en Amazon", [L_FRAMEO_10, L_ALMACEN], "Frameo 10.1\" 32GB + SanDisk Ultra 64GB", "Gift bundle featuring a 10.1-inch Frameo Wi-Fi frame paired with a 64GB SanDisk microSD card and velvet ribbon"),
        ("mejores-marcos-digitales-faciles-para-cuidadores-y-enfermeros", "mejores marcos faciles cuidadores enfermeros", "Opciones donde la familia administra todo a distancia sin pedir ayuda al personal cuidador", "Los Mejores Marcos Digitales para Familias que Cuidan a sus Padres a Distancia en Amazon", [L_ABUELOS, L_PRECONFIG], "Aura Carver 10.1\" / Echo Show 8", "Daughter managing her elderly father's digital photo frame remotely from her smartphone app"),
    ]
    for s, kw, intent, title, links, amz, vis in c1_trans:
        articles.append(make_art(idx, "transactional", c1, True, s, kw, intent, title, links, amz, vis))
        idx += 1

    # =========================================================================
    # CLUSTER 2: resenas-marcos-digitales-wifi (EXISTENTE - 35 transaccionales nuevos)
    # =========================================================================
    c2 = "resenas-marcos-digitales-wifi"
    c2_trans = [
        ("pix-star-10-pulgadas-marco-digital-wifi-resena", "pix star 10 pulgadas marco digital wifi", "Reseña del Pix-Star 10\" 4:3 con radio web, email propio y nube sin suscripción", "Pix‑Star 10\" (Formato 4:3) Marco Digital Wi‑Fi: Reseña, Email Propio y Nube Gratis", [L_ABUELOS, L_PANTALLA_43], "Pix-Star 10\" Wi-Fi Digital Photo Frame", "Black 10-inch 4:3 Pix-Star digital photo frame on a wooden desk displaying a full-bleed family portrait"),
        ("pix-star-15-pulgadas-marco-digital-4-3-resena", "pix star 15 pulgadas marco digital 4 3", "Análisis del Pix-Star 15\" formato 4:3 con control remoto físico para adultos mayores", "Pix‑Star 15\" Wi‑Fi: Reseña del Marco 4:3 Grande con Control Remoto para Abuelos", [L_TAMANO_15, L_PANTALLA_43], "Pix-Star 15\" Wi-Fi Digital Frame", "15-inch 4:3 digital photo frame with classic physical remote control resting on a living room credenza"),
        ("pexar-11-pulgadas-2k-lexar-marco-digital-resena", "pexar 11 pulgadas 2k lexar marco digital", "Reseña del marco Pexar (fabricado por Lexar) de 11\" 2K antirreflejos y 32 GB internos", "Pexar 11\" 2K (by Lexar) Marco Digital Wi‑Fi: Reseña de Pantalla Mate y 32 GB", [L_FRAMEO_10, L_PANTALLA_43], "Pexar 11\" 2K Digital Photo Frame (Lexar)", "Sleek 11-inch 2K anti-glare digital photo frame on a modern walnut desk showing vivid travel photos"),
        ("pexar-10-1-soporte-magnetico-frameo-resena", "pexar 10 1 soporte magnetico frameo", "Análisis de la versión estándar de 10.1\" de Pexar con app Frameo y soporte magnético", "Pexar 10.1\" Wi‑Fi (32 GB): Reseña del Marco con Soporte Magnético y App Frameo", [L_FRAMEO_10, L_ALMACEN], "Pexar 10.1\" Digital Photo Frame", "10.1-inch Pexar digital picture frame with minimalist magnetic stand on a white bookshelf"),
        ("uhale-10-1-pulgadas-marco-digital-wifi-32gb-resena", "uhale 10 1 pulgadas marco digital wifi 32gb", "Reseña del ecosistema Uhale 10.1\" táctil 32 GB con envío de fotos por web y app", "Uhale 10.1\" (32 GB) Marco Digital Wi‑Fi: Reseña de su App, Envío Web y Pantalla IPS", [L_FRAMEO_10, L_FAMILIARES], "Uhale 10.1\" Wi-Fi Digital Photo Frame", "10.1-inch touchscreen Uhale digital photo frame beside a laptop browser sending batch family photos"),
        ("uhale-15-6-pulgadas-full-hd-marco-digital-resena", "uhale 15 6 pulgadas full hd marco digital", "Análisis del marco grande Uhale 15.6\" 1080p para pared y regalos familiares", "Uhale 15.6\" Full HD Wi‑Fi: Reseña del Marco Grande 32 GB con Envío Múltiple", [L_TAMANO_15, L_ALMACEN], "Uhale 15.6\" Full HD Digital Frame", "15.6-inch Full HD Uhale digital photo frame mounted on a warm beige living room wall"),
        ("bsimb-10-1-pulgadas-marco-digital-wifi-resena", "bsimb 10 1 pulgadas marco digital wifi", "Reseña del popular Bsimb 10.1\" IPS táctil con app VPhoto/Frameo y 32 GB", "Bsimb 10.1\" Wi‑Fi IPS Táctil: Reseña, Almacenamiento 32 GB y Opiniones en Amazon", [L_FRAMEO_10, L_ABUELOS], "Bsimb 10.1\" Wi-Fi Digital Frame", "10.1-inch wooden-finish Bsimb digital frame displaying a smiling family barbecue photo"),
        ("bsimb-15-6-pulgadas-full-hd-pared-resena", "bsimb 15 6 pulgadas full hd pared", "Evaluación del Bsimb 15.6\" Full HD de pared/mesa con soporte para MicroSD y USB", "Bsimb 15.6\" Full HD Wi‑Fi: Reseña para Pared, Baja Visión y Eventos Familiares", [L_TAMANO_15, L_ABUELOS], "Bsimb 15.6\" Full HD Digital Frame", "15.6-inch Bsimb Full HD digital frame standing on an entryway table with warm afternoon light"),
        ("aluratek-10-pulgadas-marco-digital-wifi-resena", "aluratek 10 pulgadas marco digital wifi", "Reseña del Aluratek 10\" Wi-Fi touchscreen disponible en Amazon EE. UU.", "Aluratek 10\" Wi‑Fi Touchscreen: Reseña, Memoria Interna y Facilidad para Padres", [L_FRAMEO_10, L_ALMACEN], "Aluratek 10\" Wi-Fi Digital Photo Frame", "Classic 10-inch Aluratek digital photo frame with black bezel on a home study desk"),
        ("netgear-meural-canvas-ii-21-27-pulgadas-resena", "netgear meural canvas ii marco digital", "Reseña del Netgear Meural Canvas II de 21.5\" y 27\" con acabado mate de museo", "Netgear Meural Canvas II (21.5\" y 27\"): Reseña del Marco Galería Mate de Lujo", [L_TAMANO_15, L_PANTALLA_43], "Netgear Meural Canvas II", "21.5-inch museum-grade Netgear Meural Canvas II hanging on a gallery wall displaying fine family photography"),
        ("netgear-meural-wifi-15-6-pulgadas-resena", "netgear meural wifi 15 6 pulgadas", "Análisis de la versión de mesa/pared Netgear Meural WiFi Photo Frame 15.6\"", "Netgear Meural WiFi Photo Frame 15.6\": Reseña, Sensor de Gestos y App Familiar", [L_TAMANO_15, L_FAMILIARES], "Netgear Meural WiFi 15.6\"", "15.6-inch Netgear Meural WiFi frame on a modern oak credenza with anti-glare TrueArt display"),
        ("loop-family-frame-10-pulgadas-resena", "loop family frame 10 pulgadas", "Reseña del Loop Family Frame con diseño retro-moderno y álbumes privados en la nube", "Loop Family Frame: Reseña del Marco Wi‑Fi con Canales Privados para Padres", [L_AURA_CARVER, L_FAMILIARES], "Loop Family Digital Frame", "Minimalist walnut Loop digital photo frame on a coffee table showing family travel snapshots"),
        ("google-nest-hub-2da-gen-como-marco-digital-resena", "google nest hub 2da gen marco digital", "Reseña del Google Nest Hub (2.ª Gen) usado como marco digital continuo con Google Fotos", "Google Nest Hub (2.ª Gen) como Marco Digital Wi‑Fi con Google Fotos: Reseña", [L_ABUELOS, L_FAMILIARES], "Google Nest Hub 2nd Gen", "7-inch fabric-base Google Nest Hub on a kitchen island displaying a bright Google Photos family album"),
        ("aura-ink-marco-digital-tinta-electronica-resena", "aura ink marco digital tinta electronica", "Reseña de marcos de tinta electrónica E-Ink a color sin cables y batería de meses", "Marcos Digitales de Tinta Electrónica a Color (E‑Ink): Reseña, Autonomía y Uso Real", [L_PANTALLA_43, L_AURA_MASON], "Aura Ink / E-Ink Color Digital Frame", "Cord-free color E-Ink digital photo frame resting on a sunlit shelf looking indistinguishable from printed matte paper"),
        ("marco-digital-con-bateria-recargable-sin-cables-resena", "marco digital bateria recargable sin cables", "Análisis de marcos Wi-Fi portátiles con batería interna para mover por toda la casa", "Marcos Digitales Wi‑Fi con Batería Recargable (Sin Cables): Reseña y Autonomía Real", [L_FRAMEO_10, L_ABUELOS], "Wireless Battery Wi-Fi Digital Frame 10.1\"", "Cordless 10.1-inch Wi-Fi digital photo frame sitting freely on a patio breakfast table without any power cord"),
        ("samsung-the-frame-como-marco-familiar-wifi-resena", "samsung the frame marco familiar wifi", "Evaluación de Samsung The Frame (32\"/43\") para familias que quieren un cuadro gigante", "Samsung The Frame como Marco Digital Familiar en la Sala: Reseña y Costo Real", [L_TAMANO_15, L_PANTALLA_43], "Samsung The Frame 32\" / 43\" QLED", "32-inch Samsung The Frame mounted flush on a living room wall displaying a family portrait with matte finish"),
        ("marco-digital-acrilico-transparente-con-video-resena", "marco digital acrilico transparente video", "Reseña de bloques acrílicos digitales de 5\" y 7\" para escritorio con memoria interna", "Marcos Digitales Acrílicos con Video (5\" y 7\"): Reseña para Escritorio y Regalo", [L_ALMACEN, L_PRECONFIG], "Acrylic Video Photo Frame 5\"/7\"", "Clear thick acrylic 7-inch digital video frame on an office desk playing a crisp baby milestone clip"),
        ("kodak-10-pulgadas-con-bateria-integrada-resena", "kodak 10 pulgadas bateria integrada", "Reseña específica del modelo Kodak RCF-1012W con batería recargable de 4000 mAh", "KODAK RCF‑1012W 10\" con Batería Integrada y Wi‑Fi: Reseña para Llevar de Mesa en Mesa", [L_FRAMEO_10, L_ALMACEN], "KODAK RCF-1012W 10\" Wi-Fi Frame", "10-inch wooden-trimmed KODAK wireless photo frame standing cordlessly on a dining table"),
        ("aura-carver-luxe-10-1-pulgadas-resena", "aura carver luxe 10 1 pulgadas", "Reseña de la edición Carver Luxe con pantalla Full HD 1920×1200 y acabados premium", "Aura Carver Luxe 10.1\" Full HD: Reseña frente al Carver Estándar en Amazon", [L_AURA_CARVER, L_PANTALLA_43], "Aura Carver Luxe 10.1\"", "Stone-finish Aura Carver Luxe 10.1-inch frame showing ultra-crisp 1920x1200 paired vertical photos"),
        ("skyzoo-frameo-10-1-pulgadas-32gb-resena", "skyzoo frameo 10 1 pulgadas 32gb", "Reseña de los modelos Skyzoo con Frameo 32 GB, bisel delgado y envío rápido Prime", "Skyzoo Frameo 10.1\" (32 GB) Wi‑Fi: Reseña de Brillo IPS y Relación Calidad‑Precio", [L_FRAMEO_10, L_ALMACEN], "Skyzoo 10.1\" Frameo 32GB", "Slim-bezel 10.1-inch Skyzoo digital frame on a bright wooden bookshelf displaying vacation snapshots"),
        ("moonka-10-1-pulgadas-marco-digital-wifi-resena", "moonka 10 1 pulgadas marco digital wifi", "Reseña del marco Moonka 10.1\" IPS táctil con app Frameo en Amazon Estados Unidos", "Moonka 10.1\" Frameo Wi‑Fi (32 GB): Reseña, Accesorios Incluidos y Veredicto", [L_FRAMEO_10, L_ABUELOS], "Moonka 10.1\" Wi-Fi Digital Frame", "10.1-inch Moonka digital frame with detachable desk stand and warm wood frame border"),
        ("fullja-10-1-y-15-6-marco-digital-wifi-resena", "fullja marco digital wifi 10 15 pulgadas", "Reseña de la marca Fullja con app VPhoto, envío por email y almacenamiento en la nube", "Fullja 10.1\" y 15.6\" Wi‑Fi (App VPhoto + Email): Reseña Completa en Amazon", [L_SKYLIGHT, L_TAMANO_15], "Fullja 10.1\" / 15.6\" Wi-Fi Frame", "10.1-inch Fullja touchscreen frame next to an open email client sending family photos"),
        ("feelcare-10-1-pulgadas-marco-digital-wifi-resena", "feelcare 10 1 pulgadas marco digital wifi", "Reseña del Feelcare 10.1\" con almacenamiento de 16/32 GB y enfoque en padres mayores", "Feelcare 10.1\" Wi‑Fi (App Frameo / Uhale): Reseña para Regalar a Mamá y Papá", [L_FRAMEO_10, L_ABUELOS], "Feelcare 10.1\" Wi-Fi Digital Frame", "10.1-inch Feelcare digital photo frame with classic dark wood border on a living room table"),
        ("echo-show-5-3ra-gen-como-mini-marco-de-mesa-resena", "echo show 5 3ra gen mini marco mesa", "Reseña del Echo Show 5 (3.ª Gen) usado como mini marco digital de mesita de noche", "Amazon Echo Show 5 (3.ª Gen) como Mini Marco Digital de Mesa de Noche: Reseña", [L_ABUELOS, L_PRECONFIG], "Amazon Echo Show 5 (3rd Gen)", "Compact 5.5-inch Echo Show 5 on a bedside table displaying a warm family photo and morning clock"),
        ("tarjeta-microsd-sandisk-extreme-vs-ultra-para-marcos", "microsd sandisk extreme vs ultra marcos digitales", "Reseña técnica de qué tarjeta MicroSD comprar en Amazon para 10+ años de fotos y videos", "SanDisk Ultra vs Extreme MicroSD para Marcos Digitales Frameo: Cuál Comprar en Amazon", [L_ALMACEN, L_FRAMEO_10], "SanDisk Ultra 64GB / 128GB microSDXC", "Close-up of SanDisk Ultra and Extreme 64GB microSD cards beside a digital frame memory slot"),
        ("soporte-de-pared-sin-taladrar-para-marcos-digitales", "soporte pared sin taladrar marcos digitales", "Reseña de tiras Command de alta resistencia y ganchos sin clavos para marcos de 10\"–15\"", "Mejores Soportes y Tiras de Pared sin Taladrar para Marcos Digitales (10\" a 15.6\")", [L_TAMANO_15, L_ESCANEAR], "3M Command Picture Hanging Strips Heavy", "Clean wall-mounted 10.1-inch digital photo frame installed using damage-free heavy-duty hanging strips"),
        ("canaletas-ocultacables-blancas-para-marcos-de-pared", "canaletas ocultacables marcos digitales pared", "Reseña de kits de canaletas pintables para ocultar el cable de corriente en la pared", "Mejores Kits Ocultacables para Marcos Digitales de Pared en Amazon: Reseña y Medidas", [L_TAMANO_15, L_ESCANEAR], "Cord Hider Concealer Kit Paintable", "Living room wall with a flush-mounted digital photo frame and slim paintable cord concealer running neatly down"),
        ("cable-de-alimentacion-largo-repuesto-para-marcos-wifi", "cable alimentacion largo repuesto marcos wifi", "Reseña de cables de extensión DC de 3 metros compatibles con Aura, Frameo y Skylight", "Cables de Extensión y Cargadores de Repuesto (5V / 12V) para Marcos Digitales en Amazon", [L_WIFI_FIX, L_TAMANO_15], "DC Power Extension Cable 10ft 5V/12V", "Long 10-foot white power extension cable neatly coiled next to a digital photo frame power adapter"),
        ("protector-de-sobretension-compacto-para-marcos-abuelos", "protector sobretension compacto marcos abuelos", "Reseña de supresores de picos de un enchufe para proteger el marco de tus padres", "Protectores de Voltaje Compactos para Marcos Digitales de Padres y Abuelos en Amazon", [L_WIFI_FIX, L_ABUELOS], "Belkin / APC Single Outlet Surge Protector", "Compact single-outlet surge protector plugged into a wall socket powering a digital photo frame"),
        ("enchufe-inteligente-wifi-para-reiniciar-marco-a-distancia", "enchufe inteligente wifi reiniciar marco distancia", "Reseña de smart plugs (Kasa / Tapo) para apagar y encender el marco de tus abuelos desde tu país", "Enchufes Inteligentes Wi‑Fi para Reiniciar el Marco Digital de tus Padres a Distancia", [L_WIFI_FIX, L_PRECONFIG], "TP-Link Tapo / Kasa Smart Plug", "Compact Wi-Fi smart plug in a wall outlet controlled remotely via smartphone app to power-cycle a digital frame"),
        ("kit-de-limpieza-sin-alcohol-para-pantallas-ips-mate", "kit limpieza sin alcohol pantallas ips mate", "Reseña de paños de microfibra y sprays sin amoniaco seguros para recubrimientos antirreflejos", "Mejores Kits de Limpieza sin Alcohol para Pantallas Táctiles y Mate de Marcos Digitales", [L_PANTALLA_43, L_FRAMEO_10], "WHOOSH! Screen Cleaner Kit", "Microfiber cloth and alcohol-free screen cleaner mist bottle next to a spotless 10.1-inch touchscreen frame"),
        ("funda-rigida-de-transporte-para-marcos-de-10-pulgadas", "funda rigida transporte marcos 10 pulgadas", "Reseña de estuches acolchados EVA para llevar un marco preconfigurado en maleta o avión", "Mejores Fundas Rígidas de Viaje para Llevar un Marco Digital de 10.1\" en Avión", [L_PRECONFIG, L_ABUELOS], "EVA Hard Travel Case 10-11 Inch", "Zippered EVA protective hard case open on a bed holding a pre-configured 10.1-inch digital photo frame"),
        ("lector-de-tarjetas-sd-usb-c-para-iphone-y-android", "lector tarjetas sd usb c iphone android", "Reseña de adaptadores USB-C para pasar fotos del celular a una MicroSD para el marco", "Mejores Lectores MicroSD USB‑C para Pasar Fotos del Celular al Marco Digital en Amazon", [L_ALMACEN, L_FAMILIARES], "Anker USB-C SD/MicroSD Card Reader", "Compact aluminum USB-C microSD card reader plugged into a smartphone transferring family albums"),
        ("escaner-portatil-de-fotos-antiguas-para-marcos-digitales", "escaner portatil fotos antiguas marcos digitales", "Reseña del escáner rápido Epson FastFoto vs app de celular para digitalizar álbumes de abuelos", "Escáner de Fotos Antiguas para Marcos Digitales (Epson FastFoto vs Apps): Reseña", [L_ESCANEAR, L_ALMACEN], "Epson FastFoto FF-680W / Photomyne", "Stack of vintage printed family photos feeding smoothly through a compact desktop photo scanner"),
        ("marcos-digitales-reacondicionados-amazon-renewed-resena", "marcos digitales reacondicionados amazon renewed", "Análisis de compra de marcos Aura, Skylight y Echo Show reacondicionados con garantía Amazon", "Marcos Digitales Reacondicionados en Amazon Renewed: ¿Conviene Comprar para Regalar?", [L_AURA_CARVER, L_SKYLIGHT], "Amazon Renewed Certified Digital Frames", "Certified refurbished digital photo frame unboxed cleanly on a desk with protective screen film"),
    ]
    for s, kw, intent, title, links, amz, vis in c2_trans:
        articles.append(make_art(idx, "transactional", c2, False, s, kw, intent, title, links, amz, vis))
        idx += 1

    # =========================================================================
    # CLUSTER 3: comparativas-marcos-digitales (EXISTENTE - 30 transaccionales nuevos)
    # =========================================================================
    c3 = "comparativas-marcos-digitales"
    c3_trans = [
        ("frameo-vs-uhale-cual-app-y-marco-digital-elegir", "frameo vs uhale cual elegir", "Duelo de los dos sistemas Wi-Fi con 32 GB más vendidos en Amazon EE. UU.", "Frameo vs Uhale: ¿Qué Sistema de Marco Digital de 32 GB Funciona Mejor?", [L_FRAMEO_10, L_FAMILIARES], "Frameo 10.1\" 32GB vs Uhale 10.1\"", "Side-by-side comparison of Frameo and Uhale 10.1-inch touchscreen interfaces on a light oak table"),
        ("pix-star-vs-skylight-frame-envio-por-email", "pix star vs skylight frame email", "Comparativa de los dos mejores marcos con dirección de correo propia y formato 4:3 vs 16:10", "Pix‑Star 10\" vs Skylight Frame 10\": Comparativa de Envío por Email y Costos", [L_SKYLIGHT, L_PANTALLA_43], "Pix-Star 10\" vs Skylight Frame 10\"", "Pix-Star 4:3 frame next to Skylight 16:10 frame showing emailed family photos"),
        ("pexar-11-2k-vs-aura-mason-9-2k", "pexar 11 2k vs aura mason 9 2k", "Duelo de nitidez 2K: almacenamiento local 32 GB (Pexar/Frameo) vs nube ilimitada (Aura)", "Pexar 11\" 2K (Lexar) vs Aura Mason 9\" 2K: Pantalla Mate 32 GB vs Nube Ilimitada", [L_AURA_MASON, L_FRAMEO_10], "Pexar 11\" 2K vs Aura Mason 9\" 2K", "Two 2K high-resolution digital photo frames side by side comparing 11-inch landscape vs 9-inch 4:3"),
        ("google-nest-hub-vs-amazon-echo-show-como-marco-digital", "google nest hub vs amazon echo show marco digital", "Comparativa entre pantallas inteligentes de Google y Amazon usadas como portarretratos Wi-Fi", "Google Nest Hub vs Amazon Echo Show como Marco Digital para Padres: ¿Cuál Conviene?", [L_ABUELOS, L_FAMILIARES], "Google Nest Hub vs Echo Show 8", "Google Nest Hub and Amazon Echo Show 8 side by side on a kitchen counter displaying family photos"),
        ("ipad-viejo-como-marco-digital-vs-marco-wifi-dedicado", "ipad viejo vs marco digital wifi dedicado", "Por qué un marco dedicado supera a una tablet reciclada en brillo, batería, cables y sencillez", "Usar un iPad Viejo como Marco Digital vs Comprar un Marco Wi‑Fi Dedicado", [L_AURA_CARVER, L_ABUELOS], "Aura Carver 10.1\" / Frameo 10.1\"", "Old tablet in a charging dock next to a dedicated matte oak Wi-Fi digital photo frame"),
        ("marco-tinta-electronica-e-ink-vs-pantalla-ips-lcd", "marco tinta electronica e ink vs ips lcd", "Comparativa visual entre marcos E-Ink sin luz propia y pantallas IPS retroiluminadas", "Marco Digital de Tinta Electrónica (E‑Ink) vs Pantalla IPS Retroiluminada: Diferencias", [L_PANTALLA_43, L_AURA_MASON], "E-Ink Frame vs Aura Mason IPS", "Color E-Ink paper-like photo frame next to a bright backlit IPS digital photo frame"),
        ("marco-digital-con-bateria-vs-marco-enchufado-a-corriente", "marco digital bateria vs enchufado corriente", "Ventajas de portabilidad frente a funcionamiento continuo 24/7 para abuelos", "Marco Digital Wi‑Fi con Batería Recargable vs Enchufado a la Corriente", [L_PRECONFIG, L_ABUELOS], "Kodak RCF-1012W vs Frameo 10.1\"", "Cordless battery digital frame on a patio table contrasted with a plugged-in living room frame"),
        ("skylight-frame-vs-skylight-calendar-cual-comprar", "skylight frame vs skylight calendar", "Diferencias entre el marco solo de fotos y el calendario táctil familiar de Skylight", "Skylight Frame vs Skylight Calendar: ¿Solo Fotos o Organizador Familiar?", [L_SKYLIGHT, L_TAMANO_15], "Skylight Frame 10\" vs Skylight Calendar 15\"", "10-inch Skylight photo frame beside a 15-inch Skylight Calendar displaying weekly tasks"),
        ("netgear-meural-canvas-vs-aura-walden-15", "netgear meural canvas vs aura walden 15", "Duelo de gama alta de pared: Meural Canvas vs Aura Walden 15\" mate", "Netgear Meural Canvas vs Aura Walden 15\": Duelo de Marcos de Galería para Pared", [L_TAMANO_15, L_PANTALLA_43], "Meural Canvas II vs Aura Walden 15\"", "Two large wall-mounted matte gallery digital frames side by side in a sunlit living room"),
        ("pix-star-vs-aura-carver-para-abuelos", "pix star vs aura carver abuelos", "Comparativa entre control remoto físico + email (Pix-Star) vs app + Smart Pairing (Aura)", "Pix‑Star 10\" vs Aura Carver 10.1\": ¿Mejor Control Remoto y 4:3 o App Moderna?", [L_AURA_CARVER, L_ABUELOS], "Pix-Star 10\" vs Aura Carver 10.1\"", "Pix-Star frame with physical remote next to sleek buttonless Aura Carver frame"),
        ("bsimb-vs-dragon-touch-marcos-economicos", "bsimb vs dragon touch marcos economicos", "Comparativa de dos marcas económicas de entrada por menos de US$70 en Amazon", "Bsimb 10.1\" vs Dragon Touch Classic 10: Comparativa de Marcos Económicos en Amazon", [L_FRAMEO_10, L_ALMACEN], "Bsimb 10.1\" vs Dragon Touch Classic 10", "Two affordable 10.1-inch wooden and black digital photo frames on a student bookshelf"),
        ("aluratek-vs-frameo-10-pulgadas", "aluratek vs frameo 10 pulgadas", "Duelo entre Aluratek Wi-Fi y marcos con sistema Frameo de 32 GB", "Aluratek 10\" Wi‑Fi vs Frameo 10.1\" (32 GB): Cuál Tiene Mejor App y Pantalla", [L_FRAMEO_10, L_AURA_VS_FRAMEO], "Aluratek 10\" vs Frameo Akimart 10.1\"", "Aluratek 10-inch frame next to a Frameo 32GB touchscreen frame on a birch desk"),
        ("uhale-vs-dragon-touch-app-y-memoria", "uhale vs dragon touch app memoria", "Comparativa entre el ecosistema Uhale y OurPhoto de Dragon Touch", "Uhale vs Dragon Touch (OurPhoto): Comparativa de Envío Múltiple y Almacenamiento", [L_FRAMEO_10, L_FAMILIARES], "Uhale 10.1\" vs Dragon Touch Classic 10", "Two smartphones testing Uhale and OurPhoto sharing apps next to their respective 10.1-inch frames"),
        ("aura-mason-vs-pix-star-formato-4-3", "aura mason vs pix star formato 4 3", "Comparativa pura de marcos 4:3 para fotos verticales y horizontales de celular", "Aura Mason 9\" 2K vs Pix‑Star 10\" (4:3): Cuál Aprovecha Mejor las Fotos del Celular", [L_AURA_MASON, L_PANTALLA_43], "Aura Mason 9\" 2K vs Pix-Star 10\"", "Portrait 4:3 Aura Mason 2K beside landscape 4:3 Pix-Star frame on a walnut console"),
        ("aura-aspen-12-vs-aura-carver-10-1", "aura aspen 12 vs aura carver 10 1", "Comparativa dentro de la familia Aura entre el bisel fino de 12\" y el Carver de 10.1\"", "Aura Aspen 12\" vs Aura Carver 10.1\": ¿Vale la Pena Subir de Tamaño en Aura?", [L_AURA_CARVER, L_TAMANO_15], "Aura Aspen 12\" vs Aura Carver 10.1\"", "12-inch Aura Aspen slim bezel frame beside a 10.1-inch Aura Carver frame"),
        ("aura-carver-luxe-vs-aura-carver-estandar", "aura carver luxe vs aura carver estandar", "Diferencias reales de resolución (1920×1200 vs 1280×800) y acabados en la línea Carver", "Aura Carver Luxe vs Aura Carver Estándar: ¿Se Nota el Salto a Full HD?", [L_AURA_CARVER, L_PANTALLA_43], "Aura Carver Luxe vs Aura Carver", "Close-up comparing Full HD Luxe screen sharpness against standard HD Carver on an oak table"),
        ("frameo-15-6-vs-skylight-frame-15", "frameo 15 6 vs skylight frame 15", "Comparativa de pantallas de 15\"+ entre 32 GB sin cuotas (Frameo) y email directo (Skylight)", "Frameo 15.6\" (32 GB) vs Skylight Frame 15\": Duelo de Pantallas Grandes para Abuelos", [L_TAMANO_15, L_SKYLIGHT], "Frameo 15.6\" FHD vs Skylight 15\"", "Two 15-inch large digital photo frames displaying family portraits side by side"),
        ("cozyla-15-6-vs-frameo-15-6-pulgadas", "cozyla 15 6 vs frameo 15 6 pulgadas", "Comparativa de marcos grandes con integración Google Fotos (Cozyla) vs MicroSD (Frameo)", "Cozyla 15.6\" vs Frameo 15.6\" Full HD: Google Fotos y Alexa vs 32 GB + MicroSD", [L_TAMANO_15, L_ALMACEN], "Cozyla 15.6\" vs Frameo 15.6\"", "Cozyla 15.6-inch smart frame and Frameo 15.6-inch frame on a modern credenza"),
        ("marco-digital-wifi-vs-album-fotografico-impreso", "marco digital wifi vs album impreso", "Análisis de costo y emoción a largo plazo entre un marco Wi-Fi y álbumes de papel", "Marco Digital con Wi‑Fi vs Álbum de Fotos Impreso: ¿Qué Emociona Más a los Abuelos?", [L_ABUELOS, L_ESCANEAR], "Aura Carver 10.1\" / Frameo 10.1\"", "Traditional leather-bound photo album resting next to a glowing Wi-Fi digital photo frame"),
        ("marco-digital-wifi-vs-televisor-con-chromecast-para-mayores", "marco digital wifi vs televisor chromecast mayores", "Por qué un marco dedicado consume menos y es mucho más fácil que encender la TV", "Marco Digital Wi‑Fi vs Televisor Smart TV con Fotos: Consumo y Facilidad para Mayores", [L_ABUELOS, L_PANTALLA_43], "Aura Walden 15\" / Frameo 15.6\"", "Cozy living room showing a sleek 15-inch digital frame on a shelf while the large TV remains off"),
        ("amazon-photos-echo-show-vs-aura-frames", "amazon photos echo show vs aura frames", "Comparativa entre usar Amazon Prime Photos en Echo Show o comprar un marco dedicado Aura", "Echo Show (Amazon Photos) vs Aura Frames: ¿Cuál es Mejor Marco Digital para Padres?", [L_AURA_CARVER, L_ABUELOS], "Echo Show 8 vs Aura Carver 10.1\"", "Amazon Echo Show 8 next to an Aura Carver 10.1-inch frame comparing photo display quality"),
        ("marco-nuevo-vs-reacondicionado-amazon-renewed", "marco nuevo vs reacondicionado amazon renewed", "Comparativa de precio, empaque de regalo y garantía entre nuevo y reacondicionado", "Marco Digital Nuevo vs Reacondicionado (Amazon Renewed): Riesgos y Ahorro Real", [L_AURA_CARVER, L_FRAMEO_10], "Aura Carver / Skylight Renewed", "Brand new sealed digital frame box next to an Amazon Renewed certified box on a wooden table"),
        ("aura-mason-luxe-9-7-vs-netgear-meural-wifi-15", "aura mason luxe 9 7 vs netgear meural wifi 15", "Comparativa entre el marco de escritorio 2K Aura Mason Luxe y el cuadro inteligente Meural 15.6\"", "Aura Mason Luxe 9.7\" 2K vs Netgear Meural WiFi 15.6\": Escritorio 2K o Cuadro de Pared", [L_AURA_MASON, L_PANTALLA_43], "Aura Mason Luxe 9.7\" vs Netgear Meural 15.6\"", "A 9.7-inch tabletop 2K frame compared next to a 15.6-inch wall-mounted smart art frame"),
        ("marco-con-paspartu-blanco-vs-marco-de-madera-natural", "marco paspartu blanco vs madera natural", "Comparativa estética y visual: cómo afecta el borde físico a la percepción del color", "Marco Digital con Paspartú Blanco vs Moldura de Madera Natural: Cuál Luce Mejor", [L_AURA_CARVER, L_FRAMEO_10], "Aura Carver Mat vs Frameo Madera", "White matted digital frame beside a warm oak wood bezel digital frame on a console"),
        ("envio-por-app-vs-envio-por-navegador-web-en-marcos", "envio app vs navegador web marcos digitales", "Comparativa entre Frameo (app móvil), Uhale (app + web) y Aura (app + web + email)", "Enviar Fotos por App Móvil vs Navegador Web en PC: Comparativa de Ecosistemas", [L_FAMILIARES, L_SKYLIGHT], "Aura Carver / Uhale / Skylight", "Laptop displaying a web photo uploader alongside a smartphone app and digital photo frame"),
        ("marco-vertical-9-pulgadas-vs-doble-foto-vertical-10-pulgadas", "marco vertical 9 pulgadas vs doble foto 10 pulgadas", "Comparativa específica para familias que toman 90% de fotos en vertical", "Marco Vertical de 9\" (4:3) vs Marco de 10.1\" con Doble Foto Vertical (Smart Pairing)", [L_PANTALLA_43, L_AURA_MASON], "Aura Mason 9\" vs Aura Carver 10.1\"", "Portrait-oriented 9-inch frame showing 1 vertical photo vs 10.1-inch frame showing 2 paired vertical photos"),
        ("sandisk-microsd-64gb-vs-128gb-para-marcos-frameo", "microsd 64gb vs 128gb marcos frameo", "Comparativa de compatibilidad (FAT32 vs exFAT) y límite real de archivos en marcos Frameo", "Tarjeta MicroSD de 64 GB vs 128 GB en Marcos Frameo: Compatibilidad y Límite Real", [L_ALMACEN, L_FRAMEO_10], "SanDisk Ultra 64GB vs 128GB", "64GB and 128GB microSD cards next to an SD adapter and a Frameo 10.1-inch touchscreen frame"),
        ("cargador-original-vs-cable-usb-c-generico-en-marcos", "cargador original vs cable usb c marcos", "Comparativa de seguridad eléctrica y amperaje en marcos alimentados por USB-C vs barril DC", "Alimentación por USB‑C vs Conector DC Tradicional en Marcos Digitales: Ventajas", [L_WIFI_FIX, L_FRAMEO_10], "Frameo USB-C / Cable Extension", "Close-up comparing a modern USB-C power port and a round DC barrel jack on digital frames"),
        ("aura-walden-15-vs-samsung-the-frame-32", "aura walden 15 vs samsung the frame 32", "Comparativa entre un marco dedicado de 15\" (nube gratis) y un TV-cuadro de 32\"", "Aura Walden 15\" vs Samsung The Frame 32\": ¿Qué Conviene Más para Fotos Familiares?", [L_TAMANO_15, L_PANTALLA_43], "Aura Walden 15\" vs Samsung The Frame", "15-inch Aura Walden frame contrasted with a larger 32-inch wall art display in a living room"),
        ("marco-de-8-pulgadas-vs-10-1-pulgadas-para-mesita-de-noche", "marco 8 pulgadas vs 10 1 mesita de noche", "Comparativa de espacio ocupado en mesas pequeñas de dormitorio de abuelos", "Marco Digital de 8\" vs 10.1\" para la Mesa de Noche de los Abuelos: Espacio y Lectura", [L_AURA_MASON, L_ABUELOS], "Echo Show 8 / Aura Mason 9\" vs Frameo 10.1\"", "Compact 8-inch frame next to a 10.1-inch frame on a small wooden bedside nightstand with lamp"),
    ]
    for s, kw, intent, title, links, amz, vis in c3_trans:
        articles.append(make_art(idx, "transactional", c3, False, s, kw, intent, title, links, amz, vis))
        idx += 1

    # =========================================================================
    # CLUSTER 4: envios-internacionales-y-viajes (NUEVO - 35 informacionales)
    # =========================================================================
    c4 = "envios-internacionales-y-viajes"
    c4_info = [
        ("marcos-digitales-de-amazon-usa-son-110v-o-220v-multivoltaje", "marcos digitales amazon usa 110v 220v multivoltaje", "Verificar etiquetas 100-240V ~ 50/60Hz en cargadores de Aura, Frameo y Skylight antes de enviar", "¿Los Marcos Digitales de Amazon EE. UU. Son 110V o Multivoltaje (100–240V) para 220V?", [L_ABUELOS, L_PRECONFIG], "Aura Carver 10.1\" / Frameo 10.1\"", "Close-up of a digital photo frame power adapter label clearly showing 100-240V universal input"),
        ("que-adaptador-de-enchufe-necesitas-en-espana-y-latinoamerica", "adaptador enchufe marco digital espana latinoamerica", "Guía de clavijas tipo A/B (EE. UU.) a tipo C/F (España, Perú, Chile, Argentina)", "Qué Adaptador de Enchufe Necesita un Marco Comprado en Amazon EE. UU. según tu País", [L_PRECONFIG, L_ABUELOS], "Universal Travel Plug Adapter / Frameo", "US two-prong power plug beside European and South American plug adapters on a travel packing table"),
        ("como-llevar-un-marco-digital-en-equipaje-de-mano-en-avion", "llevar marco digital equipaje de mano avion", "Consejos de embalaje acolchado, control TSA y reglas para llevarlo en cabina sin daños", "Cómo Llevar un Marco Digital en tu Equipaje de Mano en el Avión sin que Se Dañe", [L_PRECONFIG, L_FRAMEO_10], "EVA Hard Travel Case 10-11 Inch", "Carry-on suitcase open showing a digital photo frame safely cushioned inside a padded hard case"),
        ("reglas-tsa-y-aerolineas-para-marcos-con-bateria-interna", "reglas tsa aerolineas marcos bateria interna", "Normativa de baterías de litio en cabina vs bodega al viajar con marcos inalámbricos", "Reglas de Aerolíneas y TSA para Viajar con Marcos Digitales que Tienen Batería", [L_ALMACEN, L_PRECONFIG], "Wireless Battery Digital Frame", "Airport security tray and carry-on bag holding a cordless battery-powered digital photo frame"),
        ("como-enviar-marco-digital-de-usa-a-peru-por-courier-o-casillero", "enviar marco digital usa a peru courier casillero", "Requisitos aduaneros SUNAT, límite de US$200 libre de impuestos y embalaje seguro a Lima", "Cómo Enviar un Marco Digital Comprado en Amazon EE. UU. a Perú (Aduana y Casillero)", [L_ABUELOS, L_PRECONFIG], "Aura Carver 10.1\" / Frameo 10.1\" 32GB", "Amazon shipping box with protective bubble wrap prepared for international courier shipment to Peru"),
        ("como-enviar-marco-digital-de-amazon-usa-a-mexico", "enviar marco digital amazon usa a mexico", "Envío directo AmazonGlobal vs importación a México, impuestos de aduana y 110V compatible", "Cómo Comprar un Marco Digital en Amazon EE. UU. y Enviarlo a Padres en México", [L_ABUELOS, L_PRECONFIG], "Aura Carver / Frameo 10.1\" 32GB", "Gift-wrapped digital photo frame box ready for cross-border delivery to a Mexican family home"),
        ("como-enviar-marco-digital-de-amazon-usa-a-colombia", "enviar marco digital amazon usa a colombia", "Regla de exención bajo US$200 en Colombia, envío gratis Amazon y voltaje 110V", "Cómo Enviar un Marco Digital de Amazon Estados Unidos a Padres en Colombia", [L_ABUELOS, L_PRECONFIG], "Frameo 10.1\" 32GB / Aura Carver", "Cozy Colombian living room sideboard with a newly unboxed 10.1-inch Wi-Fi digital photo frame"),
        ("como-enviar-marco-digital-de-amazon-usa-a-argentina-y-chile", "enviar marco digital amazon usa a argentina chile", "Consideraciones de 220V, adaptadores tipo I/L y courier puerta a puerta en Cono Sur", "Enviar un Marco Digital desde EE. UU. a Argentina y Chile: Voltaje 220V y Aduanas", [L_PRECONFIG, L_WIFI_FIX], "Frameo 10.1\" 32GB / Aura Mason", "Digital photo frame power plug with Type I and Type L adapters on a wooden desk"),
        ("como-enviar-marco-digital-de-usa-a-espana-o-europa", "enviar marco digital usa a espana europa", "Por qué conviene comprar con tag eligetumarco-21 en Amazon.es vs importar desde EE. UU.", "Comprar Marco Digital en Amazon EE. UU. vs Amazon España para Padres en Europa", [L_AURA_CARVER, L_SKYLIGHT], "Aura Carver / Frameo (Amazon.es)", "Two shipping labels comparing Amazon US and Amazon Spain regional delivery for family gifts"),
        ("como-funciona-amazon-global-shipping-para-marcos-digitales", "amazon global shipping marcos digitales", "Cómo calcular depósito de aduanas garantizado al enviar directo desde Amazon.com a otro país", "AmazonGlobal: Cómo Funciona el Envío Directo de Marcos Digitales a Latinoamérica", [L_ABUELOS, L_PRECONFIG], "Aura Carver 10.1\" / Frameo 10.1\"", "Amazon checkout summary concept showing international shipping and estimated import fees deposit"),
        ("garantia-de-marcos-aura-y-frameo-fuera-de-estados-unidos", "garantia marcos aura frameo fuera de estados unidos", "Qué cubre la garantía si compras en Amazon EE. UU. y el marco vive en otro país", "Cómo Funciona la Garantía de Aura, Frameo y Skylight Fuera de Estados Unidos", [L_AURA_CARVER, L_FRAMEO_10], "Aura Carver 10.1\" / Frameo 10.1\"", "Digital photo frame warranty card and protective packaging on a wooden desk"),
        ("preconfigurar-idioma-y-zona-horaria-antes-de-viajar-con-el-marco", "preconfigurar idioma zona horaria antes viajar marco", "Ajustar huso horario local y formato 12h/24h antes de meter el marco en la maleta", "Checklist Pre‑Viaje: Cómo Dejar Listo el Marco Digital Antes de Subir al Avión", [L_PRECONFIG, L_FAMILIARES], "Frameo 10.1\" 32GB", "Traveler packing a pre-configured digital photo frame next to a smartphone and passport"),
        ("como-usar-un-marco-digital-en-cruceros-o-casas-de-vacaciones", "usar marco digital cruceros casas vacaciones", "Uso en modo offline con 32 GB o MicroSD en cabañas, casas de campo o cruceros sin Wi-Fi", "Cómo Usar un Marco Digital en Casas de Campo o Vacaciones sin Internet Fijo", [L_ALMACEN, L_FRAMEO_10], "Frameo 10.1\" 32GB + MicroSD", "Rustic wooden cabin table with a 10.1-inch digital photo frame displaying family photos offline"),
        ("enviar-fotos-entre-paises-sin-costos-de-roaming-ni-cuotas", "enviar fotos entre paises sin costos roaming", "Confirmar que las apps funcionan por internet normal sin SMS ni cargos internacionales", "¿Cuesta Dinero Enviar Fotos a Otro País desde el Celular al Marco de tus Abuelos?", [L_FAMILIARES, L_ABUELOS], "Aura Carver / Frameo 10.1\"", "World map backdrop on a desk with a smartphone sending a photo wirelessly to a digital frame"),
        ("peso-volumetrico-y-medidas-de-cajas-de-marcos-en-courier", "peso volumetrico medidas cajas marcos courier", "Comparativa de peso y dimensiones de cajas de 9\", 10.1\" y 15.6\" para calcular flete aéreo", "Peso y Medidas de Cajas de Marcos Digitales (9\", 10.1\" y 15.6\") para Envíos Courier", [L_TAMANO_15, L_AURA_MASON], "Aura Mason 9\" / Frameo 15.6\"", "Three neatly stacked retail boxes of 9-inch, 10.1-inch and 15.6-inch digital frames with tape measure"),
        ("proteger-pantalla-de-marco-de-15-pulgadas-en-mudanzas", "proteger pantalla marco 15 pulgadas mudanzas", "Cómo embalar paneles IPS grandes de 15\"–21\" con cartón doble y protector de esquinas", "Cómo Embalar y Proteger un Marco Digital de 15\" o 21\" en una Mudanza Internacional", [L_TAMANO_15, L_WIFI_FIX], "Frameo 15.6\" / Aura Walden 15\"", "15-inch digital frame wrapped carefully in foam sleeves and corner protectors inside a moving box"),
        ("diferencias-de-frecuencia-wifi-canales-12-y-13-en-europa-y-usa", "frecuencia wifi canales 12 13 europa usa marcos", "Por qué un marco comprado en EE. UU. puede no ver el canal 12/13 de un router europeo o latino", "Canales Wi‑Fi 12 y 13 en Europa y Latinoamérica: Por Qué el Marco de EE. UU. No Ve la Red", [L_WIFI_FIX, L_PRECONFIG], "Frameo 10.1\" / Aura Carver", "Home router settings concept next to a Wi-Fi digital photo frame connecting cleanly on channel 6"),
        ("como-enviar-marco-a-ecuador-costa-rica-panama-y-caribe", "enviar marco ecuador costa rica panama caribe", "Guía rápida de casilleros en Miami, voltaje 110V/120V idéntico al de EE. UU. y entrega", "Enviar un Marco Digital de Amazon EE. UU. a Centroamérica, Panamá, Ecuador y Caribe", [L_ABUELOS, L_PRECONFIG], "Aura Carver 10.1\" / Frameo 10.1\"", "Packaged digital photo frame gift box ready for air freight from Miami to Central America"),
        ("que-hacer-si-el-cargador-se-dana-fuera-de-usa-reemplazo-local", "cargador dana fuera usa reemplazo local marco", "Cómo leer amperaje, polaridad positiva al centro y tamaño de conector DC en ferreterías locales", "Cómo Conseguir un Cargador Compatible si el Original Falla en Otro País (Voltaje y Polaridad)", [L_WIFI_FIX, L_ALMACEN], "Cable / Adaptador 5V 2A / 12V 2A", "Close-up of DC barrel power tips and voltage polarity diagram beside a digital frame"),
        ("como-desactivar-actualizaciones-pesadas-en-internet-satelital-o-movil", "desactivar actualizaciones internet satelital movil marcos", "Ahorrar megabytes en casas rurales con internet limitado o planes de datos móviles", "Cómo Usar un Marco Digital Wi‑Fi con Internet Rural o Datos Móviles Limitados", [L_WIFI_FIX, L_ALMACEN], "Frameo 10.1\" 32GB", "Rural farmhouse window view with a 10.1-inch Frameo frame connected efficiently to a 4G/LTE home router"),
        ("marcos-digitales-para-familias-emigrantes-en-estados-unidos", "marcos digitales familias emigrantes estados unidos", "Cómo mantener presentes a los nietos nacidos en EE. UU. en la sala de los abuelos en su país", "Mantener Unidos a Abuelos e Hijos Migrantes: Guía Completa de Marcos Digitales a Distancia", [L_ABUELOS, L_FAMILIARES], "Aura Carver 10.1\" / Frameo 10.1\"", "Multigenerational video call and digital photo frame bridging grandparents abroad with grandchildren in the US"),
        ("como-llevar-fotos-en-microsd-en-la-cartera-si-visitas-sin-internet", "llevar fotos microsd visita sin internet", "Truco de llevar una MicroSD de bolsillo para actualizar el marco de un pueblo sin Wi-Fi", "El Truco de la Tarjeta MicroSD de Bolsillo para Actualizar el Marco cuando Visitas un Pueblo", [L_ALMACEN, L_FRAMEO_10], "SanDisk Ultra 64GB microSDXC", "Hand holding a tiny 64GB microSD card ready to insert into grandparents' digital frame during a visit"),
        ("que-pasa-con-la-hora-de-verano-dst-en-marcos-enviados-al-extranjero", "hora de verano dst marcos extranjero", "Cómo evitar que el apagado nocturno se desfase al cambiar de país o horario de verano", "Cambio de Horario y Zona Horaria en Marcos Digitales Enviados al Extranjero", [L_PRECONFIG, L_WIFI_FIX], "Aura Carver / Frameo 10.1\"", "Digital photo frame on a sideboard displaying accurate local time after crossing time zones"),
        ("como-evitar-que-la-aduana-abra-el-marco-preconfigurado-de-regalo", "evitar aduana abra marco preconfigurado regalo", "Consejos de declaración de contenido y empaque protector para regalos preconfigurados", "Cómo Empacar un Marco Preconfigurado para Inspección Aduanal sin Dañar el Regalo", [L_PRECONFIG, L_ABUELOS], "EVA Hard Case / Aura Carver", "Neatly packed protective foam box with clear gift label and tamper-safe sleeve around a digital frame"),
        ("usar-un-router-de-viaje-gl-inet-con-tu-marco-en-hoteles", "router viaje hotel marco digital", "Cómo conectar un marco digital a redes de hotel con portal cautivo usando un mini router", "Cómo Conectar un Marco Digital en Hoteles o Airbnb Usando un Mini Router de Viaje", [L_WIFI_FIX, L_PRECONFIG], "Frameo 10.1\" 32GB", "Compact travel router beside a portable 10.1-inch digital photo frame on a hotel desk"),
        ("comprar-en-amazon-usa-con-tarjeta-internacional-para-familia", "comprar amazon usa tarjeta internacional familia", "Consejos sobre pago en dólares vs moneda local y envío como regalo sin factura visible", "Cómo Pagar en Amazon EE. UU. con Tarjeta Internacional y Enviar el Marco sin Precio", [L_ABUELOS, L_PRECONFIG], "Aura Carver 10.1\" / Frameo 10.1\"", "Laptop screen concept showing Amazon gift checkout options next to a wrapped digital frame"),
        ("diferencias-entre-marcos-con-enchufe-usb-c-vs-clavija-fija", "marcos enchufe usb c vs clavija fija viaje", "Por qué los modelos alimentados por USB-C facilitan conseguir cargador en cualquier país", "Por Qué Elegir un Marco Digital con Alimentación USB‑C si Viajará al Extranjero", [L_WIFI_FIX, L_FRAMEO_10], "Frameo USB-C / Power Adapter", "USB-C braided cable plugged cleanly into the back of a slim digital photo frame"),
        ("como-enviar-el-marco-a-un-familiar-en-espana-desde-amazon-es", "enviar marco familiar espana amazon es", "Ventajas de usar Amazon.es (IVA incluido, enchufe europeo Tipo C/F y entrega 24h)", "Guía para Comprar y Enviar un Marco Digital en Amazon España sin Trámites de Aduana", [L_AURA_CARVER, L_SKYLIGHT], "Aura Carver / Frameo (Amazon.es)", "European Type-C power adapter beside a sleek 10.1-inch digital photo frame on a Madrid apartment table"),
        ("como-funciona-el-sensor-de-humedad-y-calor-en-climas-tropicales", "cuidado marcos digitales climas tropicales humedad", "Precauciones para marcos IPS en zonas costeras o muy húmedas de Latinoamérica y Florida", "Cuidado de Marcos Digitales Wi‑Fi en Climas Húmedos y Costeros: Ventilación y Ubicación", [L_WIFI_FIX, L_PANTALLA_43], "Frameo 10.1\" / Aura Carver", "Airy tropical veranda living room with a digital photo frame positioned away from direct dampness"),
        ("enviar-marco-digital-a-republica-dominicana-y-puerto-rico", "enviar marco digital republica dominicana puerto rico", "Guía específica para Puerto Rico (envío doméstico USPS/Amazon) y Rep. Dominicana (couriers)", "Cómo Enviar un Marco Digital de Amazon EE. UU. a Puerto Rico y República Dominicana", [L_ABUELOS, L_PRECONFIG], "Aura Carver 10.1\" / Frameo 10.1\"", "Bright Caribbean home console featuring a 10.1-inch Wi-Fi digital frame showing family beach portraits"),
        ("como-preparar-un-segundo-marco-para-tu-casa-cuando-viajas", "segundo marco digital casa viajero", "Tener un marco espejo en tu casa y otro en la de tus padres sincronizados con el mismo álbum", "Cómo Tener Dos Marcos Sincronizados: Uno en tu Casa y Otro en la de tus Padres Lejos", [L_FAMILIARES, L_ABUELOS], "Pack de 2 Marcos Frameo / Aura", "Two identical 10.1-inch digital frames displaying the same family portrait in two different living rooms"),
        ("devoluciones-internacionales-de-amazon-si-el-marco-llega-danado", "devoluciones internacionales amazon marco danado", "Pasos para reclamar reembolso o reemplazo desde el extranjero si la pantalla llega rota", "Qué Hacer si un Marco Comprado en Amazon EE. UU. Llega Dañado al Extranjero", [L_WIFI_FIX, L_ABUELOS], "Aura / Frameo Amazon Support", "Opened shipping box inspecting an intact digital frame screen on a table"),
        ("como-usar-power-bank-con-marco-digital-usb-c-en-apagones", "usar power bank marco digital usb c apagones", "Cómo mantener encendido un marco USB-C durante cortes eléctricos usando una batería portátil", "Cómo Conectar un Marco Digital USB‑C a un Power Bank Durante Cortes de Luz", [L_WIFI_FIX, L_ALMACEN], "Anker Power Bank + Frameo USB-C", "Portable USB-C power bank neatly connected to a 10.1-inch digital photo frame on a table"),
        ("cuanto-tarda-en-llegar-una-foto-enviada-entre-continentes", "cuanto tarda llegar foto entre continentes marco", "Latencia real (5 a 20 segundos) usando servidores en la nube de Aura, Frameo y Skylight", "¿Cuánto Tarda en Aparecer una Foto Enviada desde América a Europa o Viceversa?", [L_FAMILIARES, L_AURA_CARVER], "Aura Carver 10.1\" / Frameo 10.1\"", "Split lifestyle scene showing a smartphone sending a photo and a digital frame displaying it seconds later"),
        ("guia-de-regalo-para-familias-bilingues-espanol-ingles", "marcos digitales familias bilingues espanol ingles", "Cómo usar apps en inglés para nietos nacidos en EE. UU. y menús en español para abuelos", "Marcos Digitales para Familias Bilingües (App en Inglés para Nietos, Menú en Español)", [L_FAMILIARES, L_ABUELOS], "Frameo 10.1\" 32GB / Aura Carver", "Bilingual family gathering photo displayed on a 10.1-inch digital frame with Spanish greeting"),
    ]
    for s, kw, intent, title, links, amz, vis in c4_info:
        articles.append(make_art(idx, "informational", c4, True, s, kw, intent, title, links, amz, vis))
        idx += 1

    # =========================================================================
    # CLUSTER 5: enviar-fotos-desde-el-celular-y-familia (EXISTENTE - 30 info nuevos)
    # =========================================================================
    c5 = "enviar-fotos-desde-el-celular-y-familia"
    c5_info = [
        ("como-enviar-fotos-de-telegram-al-marco-digital-de-abuelos", "enviar fotos telegram marco digital abuelos", "Flujo rápido para guardar y enviar imágenes desde canales familiares de Telegram al marco", "Cómo Enviar Fotos Recibidas en Telegram Directamente al Marco Digital de tus Abuelos", [L_FAMILIARES, L_PRECONFIG], "Frameo 10.1\" / Aura Carver", "Smartphone showing a family Telegram chat exporting photos to a digital frame companion app"),
        ("como-pasar-fotos-de-instagram-al-marco-digital-wifi", "pasar fotos instagram marco digital wifi", "Cómo descargar publicaciones propias de Instagram en alta resolución y enviarlas al marco", "Cómo Pasar tus Mejores Fotos de Instagram al Marco Digital con Wi‑Fi sin Perder Calidad", [L_FAMILIARES, L_PANTALLA_43], "Aura Carver 10.1\" / Aura Mason", "Hand holding a smartphone converting a square family Instagram post for a 4:3 digital frame"),
        ("sincronizar-fotos-de-facebook-con-marcos-digitales-wifi", "sincronizar fotos facebook marcos digitales wifi", "Cómo importar álbumes familiares antiguos de Facebook hacia Aura, Nixplay o Frameo", "Cómo Pasar Álbumes Familiares de Facebook a un Marco Digital con Wi‑Fi", [L_FAMILIARES, L_ALMACEN], "Nixplay 10.1\" / Aura Carver", "Laptop exporting archived family albums into a modern Wi-Fi digital photo frame"),
        ("como-enviar-fotos-desde-dropbox-y-onedrive-al-marco", "enviar fotos dropbox onedrive marco digital", "Integración con carpetas compartidas de Dropbox y Microsoft OneDrive", "Cómo Enviar Fotos desde Carpetas Compartidas de Dropbox y OneDrive al Marco Digital", [L_ALMACEN, L_FAMILIARES], "Nixplay 10.1\" / Pix-Star 10\"", "Cloud storage icons concept on a tablet syncing folders to a tabletop digital photo frame"),
        ("como-enviar-live-photos-de-iphone-a-un-marco-digital", "enviar live photos iphone marco digital", "Qué ocurre con los 3 segundos de movimiento de Live Photos en Aura y Frameo y cómo elegir el fotograma", "Live Photos de iPhone en Marcos Digitales: Cómo Enviarlas como Foto o Mini Video", [L_PANTALLA_43, L_FAMILIARES], "Aura Mason 9\" 2K / Aura Carver", "iPhone screen selecting the key frame of a Live Photo to send to a Wi-Fi digital frame"),
        ("motion-photos-de-samsung-y-pixel-en-marcos-digitales", "motion photos samsung pixel marcos digitales", "Compatibilidad de Motion Photos de Android al compartirlas con marcos de padres y abuelos", "Motion Photos de Android (Samsung y Pixel) en Marcos Digitales: Guía de Envío", [L_FAMILIARES, L_FRAMEO_10], "Frameo 10.1\" 32GB / Aura Carver", "Android smartphone capturing a moving child portrait and sending it to a digital frame"),
        ("codigo-qr-en-bodas-para-enviar-fotos-en-vivo-al-marco", "codigo qr bodas enviar fotos vivo marco digital", "Cómo poner un código QR en las mesas de una boda para proyectar fotos de invitados en vivo", "Cómo Usar un Marco Digital en Bodas con Código QR para Fotos de Invitados en Vivo", [L_FAMILIARES, L_TAMANO_15], "Frameo 15.6\" / Uhale 15.6\"", "Wedding reception welcome table featuring a 15.6-inch digital frame and floral QR code sign"),
        ("como-usar-un-marco-digital-en-quinceaneras-y-graduaciones", "marco digital quinceaneras graduaciones fotos vivo", "Proyectar retrospectiva infantil junto con fotos en tiempo real durante fiestas familiares", "Ideas para Usar un Marco Digital en Quinceañeras y Graduaciones (Antes y en Vivo)", [L_ESCANEAR, L_TAMANO_15], "Frameo 15.6\" Full HD", "Celebration dessert table decorated with a 15.6-inch digital photo frame displaying childhood milestones"),
        ("proyectar-fotos-en-baby-showers-y-bautizos-con-marco-wifi", "proyectar fotos baby shower bautizo marco wifi", "Crear un álbum colaborativo entre abuelos y padrinos antes y durante el baby shower", "Cómo Usar un Marco Digital Wi‑Fi en Baby Showers, Bautizos y Primeras Comuniones", [L_FAMILIARES, L_PRECONFIG], "Aura Carver 10.1\" / Frameo 10.1\"", "Pastel baby shower table centerpiece with a white-bezel 10.1-inch digital photo frame"),
        ("automatizar-envio-de-fotos-con-atajos-de-siri-en-iphone", "automatizar envio fotos atajos siri iphone marco", "Crear un flujo rápido con Atajos de iOS o email automático para enviar favoritos cada semana", "Cómo Automatizar el Envío de Fotos Favoritas desde iPhone (Atajos y Email)", [L_SKYLIGHT, L_FAMILIARES], "Skylight Frame 10\" / Aura Carver", "iPhone displaying an automated shortcut icon sending favorite-marked photos to grandparents"),
        ("usar-ifttt-para-enviar-fotos-automaticamente-a-marcos-por-email", "ifttt enviar fotos automaticamente marcos email", "Conectar Google Fotos o iOS mediante IFTTT hacia la dirección de correo de Skylight o Pix-Star", "Cómo Automatizar con IFTTT el Envío de Fotos por Correo a Skylight o Pix‑Star", [L_SKYLIGHT, L_FAMILIARES], "Skylight Frame 10\" / Pix-Star 10\"", "Laptop showing a clean automation workflow connecting photo albums to a digital frame email"),
        ("como-compartir-fotos-de-mascotas-perros-y-gatos-con-tus-padres", "compartir fotos mascotas perros gatos marco padres", "Por qué enviar fotos diarias de mascotas alegra a padres y abuelos que extrañan la casa", "Enviar Fotos de Mascotas (Perros y Gatos) al Marco de tus Padres: Ideas y Encuadres", [L_FAMILIARES, L_PANTALLA_43], "Aura Carver 10.1\" / Frameo 10.1\"", "Digital photo frame on a cozy living room table displaying a playful golden retriever portrait"),
        ("crear-un-marco-digital-memorial-o-homenaje-familiar", "marco digital memorial homenaje familiar", "Cómo curar con respeto fotografías de un ser querido fallecido para acompañar el duelo", "Cómo Preparar un Marco Digital Memorial o de Homenaje Familiar con Fotos Significativas", [L_ESCANEAR, L_ABUELOS], "Aura Mason 9\" 2K / Aura Walden", "Quiet memorial shelf with a warm wooden digital frame and fresh white flowers in soft natural light"),
        ("como-enviar-fotos-desde-una-computadora-pc-o-mac-sin-celular", "enviar fotos computadora pc mac sin celular", "Opciones de portal web (Aura Web, Uhale Web) y correo electrónico para quienes prefieren PC", "Cómo Enviar Fotos al Marco Digital desde una Computadora PC o Mac sin Usar Celular", [L_SKYLIGHT, L_FAMILIARES], "Aura Carver / Skylight / Uhale", "Person sitting at a MacBook uploading curated family folders directly to a digital frame web portal"),
        ("administrar-multiples-marcos-padres-suegros-tios-desde-una-app", "administrar multiples marcos padres suegros una app", "Cómo alternar y enviar fotos selectivas a 2, 3 o 4 marcos familiares desde el mismo teléfono", "Cómo Gestionar Varios Marcos Digitales (Padres, Suegros y Tíos) desde Una Sola App", [L_FAMILIARES, L_PRECONFIG], "Aura Carver / Frameo 10.1\"", "Smartphone screen showing three distinct family frame profiles managed from one single app"),
        ("como-enviar-fotos-en-vivo-desde-camaras-reflex-o-mirrorless", "enviar fotos camaras reflex mirrorless marco digital", "Flujo Wi-Fi de cámara Canon/Sony al celular o PC para lucir fotos profesionales en el marco", "Cómo Pasar Fotos de tu Cámara Réflex o Mirrorless al Marco Digital de tus Padres", [L_PANTALLA_43, L_ALMACEN], "Aura Mason Luxe 9.7\" 2K / Pexar 11\" 2K", "Mirrorless camera beside a laptop and a 2K digital photo frame displaying crisp studio portraits"),
        ("privacidad-y-consentimiento-al-compartir-fotos-de-nietos-menores", "privacidad consentimiento fotos nietos menores marco", "Por qué un marco Wi-Fi privado es mucho más seguro que publicar fotos de niños en redes", "Privacidad Infantil: Por Qué un Marco Digital Privado Supera a las Redes Sociales", [L_ALMACEN, L_FAMILIARES], "Aura Carver / Frameo 10.1\"", "Parents smiling safely as they send private newborn photos directly to grandparents' frame"),
        ("como-elegir-quien-puede-reenviar-o-descargar-fotos-en-la-app", "permisos descargar borrar fotos invitados app marco", "Configurar roles de administrador vs invitado para que nadie borre fotos por accidente", "Roles de Administrador vs Invitado en Marcos Digitales: Evita Borrados Accidentales", [L_FAMILIARES, L_PRECONFIG], "Aura Carver / Nixplay 10.1\"", "Close-up of smartphone app family permissions screen next to a digital photo frame"),
        ("como-enviar-dibujos-digitales-y-collages-hechos-en-canva", "enviar collages dibujos canva marco digital", "Cómo diseñar tarjetas de feliz cumpleaños o felicitaciones en Canva con proporción 4:3 o 16:10", "Cómo Crear Collages y Tarjetas de Cumpleaños en Canva para Enviar al Marco Digital", [L_PANTALLA_43, L_FAMILIARES], "Aura Carver 10.1\" / Frameo 10.1\"", "Tablet displaying a colorful family birthday collage template sent to a living room digital frame"),
        ("como-enviar-fotos-de-san-valentin-y-aniversario-a-tu-pareja", "fotos san valentin aniversario pareja marco digital", "Ideas románticas para enviar fotos sorpresa al marco del escritorio de tu pareja", "Ideas para Sorprender a tu Pareja con Fotos en su Marco Digital en San Valentín", [L_PRECONFIG, L_FAMILIARES], "Aura Mason 9\" 2K", "Romantic workspace desk with a sleek 9-inch 2K digital photo frame displaying a couple's travel photo"),
        ("organizar-fotos-de-accion-de-gracias-thanksgiving-en-familia", "fotos accion de gracias thanksgiving marco familiar", "Recopilar fotos de gratitud de toda la familia en EE. UU. para proyectarlas en Thanksgiving", "Cómo Recopilar Fotos Familiares para Proyectarlas en Acción de Gracias (Thanksgiving)", [L_FAMILIARES, L_ABUELOS], "Aura Carver 10.1\" / Frameo 15.6\"", "Warm autumn dining sideboard featuring a digital photo frame surrounded by fall foliage"),
        ("como-enviar-fotos-sin-comprimir-desde-google-drive", "enviar fotos sin comprimir google drive marco", "Usar Google Drive para compartir fotos de alta resolución entre hermanos antes de subirlas", "Cómo Usar Google Drive para Reunir Fotos Sin Comprimir Antes de Subirlas al Marco", [L_ALMACEN, L_FAMILIARES], "Pexar 11\" 2K / Aura Mason Luxe", "Smartphone downloading full-resolution family reunion photos from a shared drive folder"),
        ("que-hacer-cuando-un-familiar-envia-fotos-borrosas-o-capturas", "familiar envia fotos borrosas capturas marco", "Cómo enseñar a tus parientes a enviar la foto original en lugar de capturas de pantalla", "Cómo Evitar que tus Familiares Envíen Capturas de Pantalla Borrosas al Marco Digital", [L_PANTALLA_43, L_FAMILIARES], "Aura Carver 10.1\" / Frameo 10.1\"", "Comparison on a smartphone showing a crisp original photo versus a cropped screenshot"),
        ("como-ocultar-fotos-temporales-sin-borrarlas-del-marco", "ocultar fotos temporales sin borrarlas marco", "Usar la función Ocultar/Pausar de Aura y Frameo para guardar álbumes de temporada", "Cómo Ocultar Fotos de Temporada (como Navidad) sin Borrarlas del Marco Digital", [L_ALMACEN, L_PRECONFIG], "Frameo 10.1\" 32GB / Aura Carver", "Finger tapping the hide-photo option on a touchscreen digital frame menu"),
        ("enviar-fotos-mediante-airdrop-al-celular-administrador", "enviar fotos airdrop celular administrador marco", "Flujo rápido en reuniones familiares de iPhone para reunir fotos en el teléfono anfitrión", "Cómo Reunir Fotos de Toda la Familia en Segundos con AirDrop para Subirlas al Marco", [L_FAMILIARES, L_PRECONFIG], "Aura Carver 10.1\" / Aura Mason", "Two iPhones side by side transferring family reunion photos via AirDrop to upload to a digital frame"),
        ("como-enviar-fotos-panoramicas-sin-que-se-vean-diminutas", "enviar fotos panoramicas marco digital", "Cómo recortar o dividir panorámicas anchas en secciones 4:3 para disfrutarlas en el marco", "Cómo Adaptar Fotos Panorámicas del Celular para que Se Vean Bien en un Marco Digital", [L_PANTALLA_43, L_FAMILIARES], "Aura Carver 10.1\" / Frameo 15.6\"", "Wide mountain landscape photo neatly framed on a 10.1-inch widescreen digital photo frame"),
        ("como-usar-codigos-de-invitacion-seguros-para-amigos-cercanos", "codigos invitacion seguros amigos marco", "Compartir momentos con padrinos o amigos íntimos manteniendo control de acceso", "Cómo Invitar a Padrinos y Amigos Íntimos al Marco Digital con Seguridad", [L_FAMILIARES, L_ALMACEN], "Frameo 10.1\" / Aura Carver", "Smartphone sharing a temporary 10-digit Frameo invite code via message"),
        ("como-enviar-fotos-de-recien-nacido-desde-el-hospital", "enviar fotos recien nacido hospital marco abuelos", "Sorprender a los abuelos en casa mientras el bebé nace en el hospital enviando la primera foto", "La Primera Foto del Nieto desde el Hospital Directo al Marco Digital de los Abuelos", [L_ABUELOS, L_FAMILIARES], "Aura Carver 10.1\" / Skylight 10\"", "Happy grandparents in their living room seeing the first photo of their newborn grandchild on a digital frame"),
        ("como-reaccionar-con-emojis-y-mensajes-desde-frameo", "reaccionar emojis mensajes frameo abuelos", "Activar respuestas con emojis en marcos táctiles Frameo para que los abuelos respondan fácil", "Cómo Usar las Reacciones con Emojis en Frameo para que tus Abuelos Responden tus Fotos", [L_FRAMEO_10, L_ABUELOS], "Frameo 10.1\" 32GB Touch", "Elderly hand tapping a heart emoji reaction on a Frameo 10.1-inch touchscreen frame"),
        ("como-enviar-listas-de-reproduccion-tematicas-con-nixplay", "listas reproduccion tematicas nixplay", "Organizar listas de reproducción por nieto o por vacaciones en el ecosistema Nixplay", "Cómo Crear Listas de Reproducción Temáticas Familiares en Marcos Digitales Nixplay", [L_FAMILIARES, L_ALMACEN], "Nixplay 10.1\" Smart Frame", "Smartphone displaying multiple curated family playlists synced to a Nixplay 10.1-inch frame"),
    ]
    for s, kw, intent, title, links, amz, vis in c5_info:
        articles.append(make_art(idx, "informational", c5, False, s, kw, intent, title, links, amz, vis))
        idx += 1

    # =========================================================================
    # CLUSTER 6: solucion-de-problemas-wifi-y-apps (EXISTENTE - 30 info nuevos)
    # =========================================================================
    c6 = "solucion-de-problemas-wifi-y-apps"
    c6_info = [
        ("como-restablecer-de-fabrica-un-marco-digital-antes-de-regalar", "restablecer fabrica marco digital antes regalar", "Borrar cuentas, Wi-Fi y fotos privadas paso a paso antes de vender, donar o regalar el marco", "Cómo Restablecer de Fábrica un Marco Digital Wi‑Fi Antes de Venderlo o Regalarlo", [L_WIFI_FIX, L_ALMACEN], "Frameo 10.1\" / Aura Carver", "Finger selecting Factory Reset on a digital photo frame settings menu before repacking"),
        ("como-transferir-propiedad-de-un-marco-digital-usado-o-heredado", "transferir propiedad marco digital usado heredado", "Desvincular al dueño anterior en Aura, Skylight y Nixplay para activarlo en una nueva familia", "Cómo Desvincular y Transferir un Marco Digital Usado o Heredado a Otra Cuenta", [L_WIFI_FIX, L_PRECONFIG], "Aura Carver / Skylight / Nixplay", "Used digital photo frame being paired to a new family smartphone account on a wooden table"),
        ("pantalla-rota-o-pixeles-muertos-en-marco-digital-reparar-o-cambiar", "pantalla rota pixeles muertos marco digital", "Evaluar costo de reemplazo de panel LCD frente a garantía o compra de un modelo nuevo", "Pantalla Rota o Píxeles Muertos en un Marco Digital: ¿Se Puede Reparar o Conviene Cambiarlo?", [L_WIFI_FIX, L_AURA_CARVER], "Frameo 10.1\" 32GB / Aura Carver", "Close-up inspection of a digital photo frame display checking pixel uniformity on a test bench"),
        ("como-evitar-sobrecalentamiento-y-ventilacion-en-marcos-24-7", "sobrecalentamiento ventilacion marcos digitales", "Mantener libres las rejillas traseras y evitar sol directo para prolongar la vida útil", "Cómo Evitar el Sobrecalentamiento de un Marco Digital Encendido Todo el Día", [L_WIFI_FIX, L_PANTALLA_43], "Frameo 15.6\" / Aura Walden", "Rear view of a digital photo frame showing clean ventilation slots on an airy bookshelf"),
        ("retencion-de-imagen-y-burn-in-en-marcos-digitales-ips", "retencion imagen burn in marcos digitales", "Por qué ocurre imagen fantasma si dejas una sola foto fija días enteros y cómo prevenirlo", "Retención de Imagen (Burn‑In) en Marcos Digitales: Cómo Evitar Manchas en Pantalla", [L_PANTALLA_43, L_WIFI_FIX], "Aura Carver / Frameo 10.1\"", "Digital photo frame cycling smoothly through varied family slides to protect the IPS panel"),
        ("error-certificado-ssl-o-reloj-desfasado-bloquea-wifi-marco", "error certificado ssl reloj desfasado marco", "Cómo corregir la fecha del sistema (ej. año 1970) cuando impide conectar con servidores seguros", "Error de Certificado SSL o Fecha Incorrecta en Marcos Digitales: Solución Rápida", [L_WIFI_FIX, L_PRECONFIG], "Frameo 10.1\" / Dragon Touch", "Smartphone and digital frame settings screen adjusting automatic network date and time"),
        ("compatibilidad-de-marcos-digitales-con-wifi-6-wpa3-y-starlink", "compatibilidad marcos digitales wifi 6 wpa3 starlink", "Ajustar modo mixto WPA2/WPA3 y separar banda 2.4 GHz en routers Wi-Fi 6 y Starlink", "Marcos Digitales con Wi‑Fi 6, Seguridad WPA3 y Starlink: Cómo Configurar el Router", [L_WIFI_FIX, L_PRECONFIG], "Aura Carver / Frameo 10.1\"", "Modern Starlink router and Wi-Fi 6 node beside a connected 10.1-inch digital photo frame"),
        ("por-que-fallan-las-fotos-heic-o-raw-al-enviarlas-al-marco", "fallan fotos heic raw enviar marco digital", "Activar conversión automática a JPEG en iPhone o convertir archivos RAW antes de subir", "Fotos HEIC de iPhone o RAW que No Cargan en el Marco Digital: Cómo Convertirlas", [L_ALMACEN, L_FAMILIARES], "Frameo 10.1\" / Dragon Touch", "iPhone camera format settings screen set to Most Compatible JPEG for digital frame compatibility"),
        ("como-recuperar-fotos-borradas-accidentalmente-de-un-marco", "recuperar fotos borradas marco digital", "Opciones de respaldo en nube de Aura, papelera temporal o recuperación en MicroSD", "¿Se Pueden Recuperar Fotos Borradas por Error de un Marco Digital Wi‑Fi?", [L_ALMACEN, L_WIFI_FIX], "Aura Carver / SanDisk MicroSD", "Laptop running photo backup recovery from a microSD card beside a digital photo frame"),
        ("solucion-cuando-la-memoria-flash-interna-esta-corrupta-o-llena", "memoria flash interna corrupta llena marco", "Limpiar caché de miniaturas y verificar sectores de tarjeta MicroSD sin perder el álbum", "Memoria Interna Llena o Corrupta en Marcos Frameo: Cómo Limpiar Caché y Reparar", [L_ALMACEN, L_WIFI_FIX], "Frameo 10.1\" 32GB + SanDisk MicroSD", "Frameo storage management screen showing internal 32GB cleanup and microSD transfer"),
        ("como-desvincular-o-bloquear-a-un-invitado-del-marco-digital", "desvincular bloquear invitado marco digital", "Revocar acceso a ex-invitados y regenerar códigos de seguridad familiar", "Cómo Desvincular o Bloquear a un Invitado en el Marco Digital de tus Padres", [L_FAMILIARES, L_WIFI_FIX], "Aura Carver / Frameo 10.1\"", "Smartphone app screen removing a connected guest user from a shared digital frame"),
        ("como-tramitar-garantia-o-devolucion-de-un-marco-en-amazon-usa", "tramitar garantia devolucion marco amazon usa", "Pasos para usar el soporte de pedidos de Amazon, etiquetas de retorno y reemplazo rápido", "Cómo Tramitar Garantía o Devolución de un Marco Digital en Amazon Estados Unidos", [L_WIFI_FIX, L_ABUELOS], "Aura / Frameo / Skylight Amazon", "Clean shipping box with printed return label beside a digital photo frame on a desk"),
        ("interferencias-bluetooth-o-microondas-en-marcos-wifi-2-4-ghz", "interferencias bluetooth microondas marco wifi", "Diagnosticar caídas intermitentes cerca de cocinas o teléfonos inalámbricos y cambiar de canal", "Interferencias de Microondas y Bluetooth en Marcos Wi‑Fi (2.4 GHz): Cómo Resolverlo", [L_WIFI_FIX, L_ESCANEAR], "Frameo 10.1\" / Aura Carver", "Kitchen counter digital frame relocated a few feet away from a microwave for steady Wi-Fi"),
        ("proteger-el-marco-ante-cortes-de-luz-frecuentes-con-regleta-ups", "cortes luz frecuentes regleta ups marco digital", "Prevenir daños en la memoria flash interna por apagones bruscos usando reguladores", "Cortes de Luz Frecuentes: Cómo Proteger el Marco Digital de tus Padres con Regleta o UPS", [L_WIFI_FIX, L_ALMACEN], "APC Surge Protector / Mini UPS", "Compact surge protector and battery backup strip powering a digital photo frame safely"),
        ("que-hacer-si-el-marco-tactil-no-responde-al-tocar-la-pantalla", "marco tactil no responde pantalla", "Limpieza de estática, calibración y uso de ratón USB OTG temporal en pantallas táctiles", "La Pantalla Táctil del Marco Digital No Responde: Causas y Trucos de Emergencia", [L_WIFI_FIX, L_FRAMEO_10], "Frameo 10.1\" / Dragon Touch", "Hand gently testing touch response on a 10.1-inch Frameo screen after wiping with microfiber"),
        ("solucion-si-los-videos-salen-sin-imagen-o-entrecortados", "videos sin imagen entrecortados marco digital", "Verificar códec H.264/MP4, bitrate y velocidad Wi-Fi para videos fluidos de los nietos", "Videos Entrecortados o en Negro en el Marco Digital: Códec MP4 y Velocidad Wi‑Fi", [L_FAMILIARES, L_WIFI_FIX], "Frameo 15.6\" / Aura Mason", "Smartphone compressing a 4K family video into smooth 1080p MP4 for a digital photo frame"),
        ("por-que-el-marco-muestra-solo-las-ultimas-fotos-y-no-las-antiguas", "marco muestra solo ultimas fotos no antiguas", "Desactivar modo «Solo recientes» o listas filtradas en Frameo, Aura y Nixplay", "Por Qué el Marco Digital Repite Siempre las Mismas 20 Fotos (y Cómo Mostrar Todas)", [L_ALMACEN, L_WIFI_FIX], "Frameo 10.1\" / Aura Carver", "Digital photo frame settings screen switching slideshow order from Recent to All Photos"),
        ("como-usar-un-mouse-inalambrico-en-marcos-con-puerto-usb", "usar mouse inalambrico marco puerto usb", "Truco poco conocido para controlar marcos Android/Frameo con puerto USB si falla el táctil", "Truco Avanzado: Cómo Controlar un Marco Frameo con Ratón USB si Se Daña el Táctil", [L_WIFI_FIX, L_FRAMEO_10], "Frameo 10.1\" / 15.6\" USB", "Compact wireless mouse receiver plugged into the back USB port of a 15.6-inch digital frame"),
        ("solucion-cuando-la-app-dice-dispositivo-ya-vinculado-a-otra-cuenta", "dispositivo ya vinculado otra cuenta marco", "Cómo liberar el número de serie en soporte de Aura, Skylight o Nixplay", "Error «Marco Ya Vinculado a Otra Cuenta»: Cómo Liberarlo Paso a Paso", [L_WIFI_FIX, L_PRECONFIG], "Aura Carver / Nixplay 10.1\"", "Smartphone showing frame serial number verification screen for account unlinking"),
        ("que-hacer-si-el-marco-se-reinicia-solo-en-bucle-bootloop", "marco digital reinicia solo bucle bootloop", "Descartar fallo del adaptador de corriente insuficiente antes de asumir daño de placa", "Mi Marco Digital Se Reinicia Solo Cada 5 Minutos: Causas de Voltaje y Solución", [L_WIFI_FIX, L_ALMACEN], "Frameo 10.1\" / Dragon Touch", "Technician-style desk check testing a digital photo frame with a verified 5V 2A power adapter"),
        ("como-ocultar-la-hora-o-temperatura-que-tapa-las-caras", "ocultar hora temperatura tapa caras marco", "Mover o desactivar widgets superpuestos en la esquina de la pantalla", "Cómo Quitar o Mover el Reloj y Clima si Tapan los Rostros en tu Marco Digital", [L_PANTALLA_43, L_WIFI_FIX], "Frameo 10.1\" / Dragon Touch", "Digital photo frame screen before and after hiding the corner weather widget over a portrait"),
        ("por-que-las-fotos-se-ven-demasiado-oscuras-o-quemadas-en-el-marco", "fotos muy oscuras quemadas marco digital", "Ajustar brillo manual, desactivar ahorro de energía agresivo y revisar perfil sRGB", "Fotos Muy Oscuras o Quemadas en el Marco Digital: Cómo Calibrar el Brillo Correcto", [L_PANTALLA_43, L_WIFI_FIX], "Aura Carver / Pexar 11\" 2K", "Brightness slider adjustment on a 10.1-inch IPS digital frame balancing skin highlights"),
        ("como-evitar-que-el-marco-pierda-el-wifi-tras-un-corte-electrico", "marco pierde wifi tras corte electrico", "Configurar IP estática/DHCP reservada en el router de tus padres para reconexión automática", "El Marco No Reconecta Solo al Wi‑Fi Tras un Apagón: Cómo Fijar la Reconexión", [L_WIFI_FIX, L_ABUELOS], "Frameo 10.1\" / Aura Carver", "Home router and digital frame reconnecting automatically after power restoration"),
        ("solucion-si-los-subtitulos-de-las-fotos-salen-cortados", "subtitulos fotos salen cortados marco", "Longitud máxima de caracteres recomendada en Frameo y Aura para lectura completa", "Subtítulos Cortados en el Marco Digital: Límite de Caracteres y Tamaño de Texto", [L_FAMILIARES, L_WIFI_FIX], "Frameo 10.1\" / 15.6\"", "Digital frame screen displaying a crisp, concise two-line Spanish family caption"),
        ("como-filtrar-redes-invitadas-y-aislamiento-ap-en-casas", "aislamiento ap red invitados marco wifi", "Por qué la opción AP Isolation del router impide que el celular encuentre el marco en casa", "Por Qué el Celular No Encuentra el Marco en el Mismo Wi‑Fi (AP Isolation y Red Invitados)", [L_WIFI_FIX, L_FAMILIARES], "Aura Carver / Frameo / Nixplay", "Smartphone and digital frame connected on the main home SSID rather than guest Wi-Fi"),
        ("que-hacer-si-el-marco-hace-ruido-o-zumbido-electrico-en-silencio", "marco digital zumbido electrico silencio", "Detectar si el zumbido proviene del transformador de pared o del altavoz y cómo eliminarlo", "Zumbido Eléctrico en el Marco Digital de Noche: Cómo Identificar si es el Cargador", [L_WIFI_FIX, L_PRECONFIG], "Frameo 10.1\" / Aura Mason", "Close-up of a wall power brick being swapped for a silent certified replacement adapter"),
        ("como-actualizar-la-app-frameo-y-aura-en-celulares-antiguos", "actualizar app frameo aura celulares antiguos", "Requisitos mínimos de iOS y Android para tíos y abuelos con teléfonos de hace varios años", "Compatibilidad de las Apps Aura y Frameo en iPhones y Androids Antiguos", [L_FAMILIARES, L_WIFI_FIX], "Frameo App / Aura App", "Older iPhone and budget Android phone running updated photo-sharing apps side by side"),
        ("como-reparar-un-soporte-trasero-roto-de-marco-digital", "reparar soporte trasero roto marco digital", "Alternativas universales con caballetes de acrílico o soportes VESA de escritorio", "Se Rompió la Pata Trasera del Marco Digital: Mejores Soportes de Repuesto en Amazon", [L_TAMANO_15, L_WIFI_FIX], "Clear Acrylic Easel Stand / VESA Stand", "10.1-inch digital photo frame resting sturdily on a transparent acrylic tabletop easel stand"),
        ("por-que-no-llegan-los-correos-con-fotos-a-skylight-o-pixstar", "no llegan correos fotos skylight pixstar", "Revisar tamaño de adjuntos (25 MB), carpeta spam de confirmación y remitentes autorizados", "No Llegan los Emails con Fotos a Skylight o Pix‑Star: Lista Blanca y Tamaño Máximo", [L_SKYLIGHT, L_WIFI_FIX], "Skylight Frame 10\" / Pix-Star", "Smartphone email screen showing approved sender whitelist confirmation for a digital frame"),
        ("cuando-vale-la-pena-actualizar-de-un-marco-antiguo-a-uno-wifi", "cuando actualizar marco antiguo usb a wifi", "Señales de que un marco antiguo de solo USB/SD de hace 8 años ya necesita renovarse", "¿Tienes un Marco Digital Antiguo de Solo USB? 5 Razones para Pasar a Uno Wi‑Fi", [L_ABUELOS, L_AURA_VS_FRAMEO], "Aura Carver 10.1\" / Frameo 10.1\" 32GB", "Old thick-bezel USB-only frame contrasted beside a modern slim Wi-Fi IPS digital frame"),
    ]
    for s, kw, intent, title, links, amz, vis in c6_info:
        articles.append(make_art(idx, "informational", c6, False, s, kw, intent, title, links, amz, vis))
        idx += 1

    return articles


def validate(articles: list[dict]) -> list[str]:
    errors = []
    km = json.loads((ROOT / "src/data/keyword_map.json").read_text())
    existing_slugs = {x["slug"] for x in km}
    existing_kws = {norm_text(x["primaryKeyword"]) for x in km}
    existing_titles = {norm_text(x["title"]) for x in km}
    existing_kw_toks = [(x["slug"], tokens(x["primaryKeyword"])) for x in km]
    existing_slug_toks = [(x["slug"], tokens(x["slug"])) for x in km]

    # Prompts existentes en gen_images.py
    gen_img_txt = (ROOT / "scripts/gen_images.py").read_text()

    if len(articles) != 200:
        errors.append(f"Total articles is {len(articles)}, expected 200")
    info_cnt = sum(1 for a in articles if a["type"] == "informational")
    trans_cnt = sum(1 for a in articles if a["type"] == "transactional")
    if info_cnt != 120 or trans_cnt != 80:
        errors.append(f"Type split mismatch: info={info_cnt}, trans={trans_cnt}")

    new_slugs = set()
    new_kws = set()
    new_titles = set()
    new_briefs = set()

    for a in articles:
        s = a["slug"]
        kw_n = norm_text(a["primaryKeyword"])
        t_n = norm_text(a["title"])
        b_n = norm_text(a["uniqueVisualBrief"])

        if s in existing_slugs:
            errors.append(f"Slug collides with existing: {s}")
        if kw_n in existing_kws:
            errors.append(f"KW collides with existing: {a['primaryKeyword']}")
        if t_n in existing_titles:
            errors.append(f"Title collides with existing: {a['title']}")

        if s in new_slugs:
            errors.append(f"Duplicate new slug: {s}")
        if kw_n in new_kws:
            errors.append(f"Duplicate new KW: {a['primaryKeyword']}")
        if t_n in new_titles:
            errors.append(f"Duplicate new Title: {a['title']}")
        if b_n in new_briefs or a["uniqueVisualBrief"] in gen_img_txt:
            errors.append(f"Duplicate visual brief: {a['uniqueVisualBrief']}")

        new_slugs.add(s)
        new_kws.add(kw_n)
        new_titles.add(t_n)
        new_briefs.add(b_n)

        for l_slug in a["linksToExistingSlugs"]:
            if l_slug not in existing_slugs:
                errors.append(f"Missing linkToExistingSlug '{l_slug}' in article {s}")

        # Jaccard vs existing
        a_kw_t = tokens(a["primaryKeyword"])
        a_sl_t = tokens(s)
        for ex_s, ex_kw_t in existing_kw_toks:
            j = jaccard(a_kw_t, ex_kw_t)
            if j >= 0.70:
                errors.append(f"High KW Jaccard ({j:.2f}) vs existing '{ex_s}': new '{s}' ({a['primaryKeyword']})")
        for ex_s, ex_sl_t in existing_slug_toks:
            j = jaccard(a_sl_t, ex_sl_t)
            if j >= 0.72:
                errors.append(f"High Slug Jaccard ({j:.2f}) vs existing '{ex_s}': new '{s}'")

    # Jaccard among new 200
    for i in range(len(articles)):
        t_kw_i = tokens(articles[i]["primaryKeyword"])
        t_sl_i = tokens(articles[i]["slug"])
        for j_idx in range(i + 1, len(articles)):
            j_kw = jaccard(t_kw_i, tokens(articles[j_idx]["primaryKeyword"]))
            if j_kw >= 0.72:
                errors.append(
                    f"High internal KW Jaccard ({j_kw:.2f}): '{articles[i]['slug']}' vs '{articles[j_idx]['slug']}'"
                )
            j_sl = jaccard(t_sl_i, tokens(articles[j_idx]["slug"]))
            if j_sl >= 0.72:
                errors.append(
                    f"High internal Slug Jaccard ({j_sl:.2f}): '{articles[i]['slug']}' vs '{articles[j_idx]['slug']}'"
                )

    return errors


def main():
    articles = build_articles()
    errors = validate(articles)
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} issues):")
        for e in errors[:40]:
            print("  -", e)
        sys.exit(1)

    plan = {
        "meta": {
            "domain": "eligetumarco.com",
            "language": "es",
            "totalExistingContentUrls": 1512,
            "totalNewArticles": 200,
            "informationalCount": 120,
            "transactionalCount": 80,
            "newClusters": [
                "marcos-para-cuidado-y-accesibilidad",
                "envios-internacionales-y-viajes",
            ],
            "affiliateTags": {"US": "eligetumarco-20", "ES": "eligetumarco-21"},
            "generatedAt": "2026-12-06",
            "cannibalizationStatus": "0% verified",
        },
        "executionSpecs": {
            "draftingModel": "Gemini 4 Hydrogen Medium",
            "batchSize": 25,
            "imageGenerator": "image-generator (Gemini 4 Hydrogen Medium) + sharp",
            "imageRules": {
                "quality": "medium",
                "style": "100% realistic photographs closely related to each article, zero text/watermarks",
                "format": "webp",
                "maxSizeKb": 100,
                "targetSizeKb": 68,
                "loading": "lazy",
                "descriptiveAlt": True,
                "antiSimilarityRegistry": "data/used-image-prompts.json",
            },
            "monetizationRules": "Mantener AmazonAffiliateBox contextual en 100% de páginas con eligetumarco-20 (US) y eligetumarco-21 (ES), Schema JSON-LD y sincronización a Supabase eligetumarco_articles.",
        },
        "articles": articles,
    }

    out_path = DATA_DIR / "expansion-200-plan.json"
    lines = [
        "{",
        f'  "meta": {json.dumps(plan["meta"], ensure_ascii=False)},',
        f'  "executionSpecs": {json.dumps(plan["executionSpecs"], ensure_ascii=False)},',
        '  "articles": [',
    ]
    for i, a in enumerate(articles):
        comma = "," if i < len(articles) - 1 else ""
        lines.append("    " + json.dumps(a, ensure_ascii=False) + comma)
    lines.append("  ]")
    lines.append("}")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(
        f"OK: data/expansion-200-plan.json generado con {len(articles)} artículos "
        "(120 informational, 80 transactional). 0% canibalización verificada."
    )


if __name__ == "__main__":
    main()
