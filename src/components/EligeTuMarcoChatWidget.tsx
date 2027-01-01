"use client";

import {
  useState,
  useEffect,
  useRef,
  useCallback,
  type FormEvent,
} from "react";
import {
  CHAT_ENDPOINT_PUBLIC,
  OPEN_CHAT_EVENT,
  getVisitor,
  trackClick,
} from "@/lib/client-constants";
import {
  detectUserAmazonRegion,
  type AmazonStoreRegion,
} from "@/lib/amazon";

const STORAGE_SESSION_KEY = "etm_chat_session";
const STORAGE_MESSAGES_KEY = "etm_chat_messages";
const STORAGE_TEASER_KEY = "etm_chat_teaser";

export interface ChatArticleCard {
  slug: string;
  title: string;
  category: string;
  categoryName: string;
  url: string;
  image: string;
  readTime: string;
  excerpt: string;
}

export interface ChatAmazonProductCard {
  id: string;
  badge: string;
  title: string;
  subtitle: string;
  urlUS: string;
  urlES: string;
  asin?: string | null;
  image?: string | null;
  priceDisplay?: string | null;
  listPriceDisplay?: string | null;
  savingsPercentage?: number | null;
  inStock?: boolean;
  isOutOfStock?: boolean;
  fetchedAt?: string | null;
  live?: boolean;
  region?: AmazonStoreRegion;
}

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  recommendedArticles?: ChatArticleCard[];
  recommendedProducts?: ChatAmazonProductCard[];
  suggestedOptions?: string[];
  createdAt: string;
}

const INITIAL_QUICK_OPTIONS = [
  "👵 ¿Cuál es el marco digital más fácil para abuelos que viven lejos?",
  "⚖️ Aura Carver (nube ilimitada) vs Frameo 10.1\" (32 GB + MicroSD)",
  "📐 ¿Qué tamaño elegir: 9\" (4:3), 10.1\" o 15.6\" para pared?",
  "🎁 Cómo preconfigurar un marco digital antes de enviarlo de regalo",
  "✉️ Marcos que reciben fotos por correo electrónico (Skylight Frame)",
  "💵 Mejores marcos digitales con Wi‑Fi por menos de US$80 en Amazon",
];

const DEFAULT_WELCOME =
  "¡Hola! 🖼️📱 Soy tu Asesor de Marcos Digitales Wi‑Fi IA de EligeTuMarco.com (modelo mini rápido). Cuéntame para quién es el marco (padres o abuelos), qué tamaño de pantalla buscas y si prefieres nube ilimitada gratis o memoria interna de 32 GB, y te recomendaré el modelo ideal en Amazon Estados Unidos.";

export default function EligeTuMarcoChatWidget() {
  const [isOpen, setIsOpen] = useState(false);
  const [isEnabled, setIsEnabled] = useState(true);
  const [showTeaser, setShowTeaser] = useState(false);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [welcomeMessage, setWelcomeMessage] = useState(DEFAULT_WELCOME);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [region, setRegion] = useState<AmazonStoreRegion>("ES");

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const pendingPromptRef = useRef<string | null>(null);

  useEffect(() => {
    setRegion(detectUserAmazonRegion());
    try {
      const savedSession = localStorage.getItem(STORAGE_SESSION_KEY);
      if (savedSession) setSessionId(savedSession);

      const savedMessages = localStorage.getItem(STORAGE_MESSAGES_KEY);
      if (savedMessages) {
        const parsed = JSON.parse(savedMessages);
        if (Array.isArray(parsed) && parsed.length > 0) {
          setMessages(parsed);
        }
      }
    } catch {
      // ignore
    }

    let t1: ReturnType<typeof setTimeout> | undefined;
    let t2: ReturnType<typeof setTimeout> | undefined;
    try {
      if (!sessionStorage.getItem(STORAGE_TEASER_KEY)) {
        t1 = setTimeout(() => {
          setShowTeaser(true);
          sessionStorage.setItem(STORAGE_TEASER_KEY, "1");
          t2 = setTimeout(() => setShowTeaser(false), 9000);
        }, 10000);
      }
    } catch {
      // ignore
    }

    fetch(CHAT_ENDPOINT_PUBLIC, { method: "GET" })
      .then((r) => r.json())
      .then((data) => {
        if (typeof data?.is_enabled === "boolean") {
          setIsEnabled(data.is_enabled);
        }
        if (data?.welcome_message) {
          setWelcomeMessage(data.welcome_message);
        }
      })
      .catch(() => {});

    return () => {
      if (t1) clearTimeout(t1);
      if (t2) clearTimeout(t2);
    };
  }, []);

  useEffect(() => {
    if (isOpen) {
      setTimeout(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
      }, 80);
    }
  }, [messages, isOpen, isLoading]);

  const persistMessages = useCallback(
    (nextMessages: ChatMessage[], nextSessionId?: string | null) => {
      setMessages(nextMessages);
      try {
        localStorage.setItem(
          STORAGE_MESSAGES_KEY,
          JSON.stringify(nextMessages.slice(-24))
        );
        if (nextSessionId) {
          localStorage.setItem(STORAGE_SESSION_KEY, nextSessionId);
        }
      } catch {
        // ignore
      }
    },
    []
  );

  const sendMessage = useCallback(
    async (textToSend: string) => {
      const trimmed = textToSend.trim();
      if (!trimmed || isLoading) return;

      const userMsg: ChatMessage = {
        id: "u-" + Date.now(),
        role: "user",
        content: trimmed,
        createdAt: new Date().toISOString(),
      };

      const updatedWithUser = [...messages, userMsg];
      persistMessages(updatedWithUser, sessionId);
      setInput("");
      setIsLoading(true);

      try {
        const historyPayload = updatedWithUser.slice(-8).map((m) => ({
          role: m.role,
          content: m.content,
        }));

        const res = await fetch(CHAT_ENDPOINT_PUBLIC, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            mode: "chat",
            session_id: sessionId,
            visitor_id: getVisitor(),
            region,
            message: trimmed,
            history: historyPayload.slice(0, -1),
            page_url:
              typeof window !== "undefined"
                ? window.location.href
                : "https://eligetumarco.com/",
            user_agent:
              typeof navigator !== "undefined" ? navigator.userAgent : "",
          }),
        });

        const data = await res.json();
        const newSessId = data.session_id || sessionId;
        if (newSessId && newSessId !== sessionId) {
          setSessionId(newSessId);
        }

        const assistantMsg: ChatMessage = {
          id: "a-" + Date.now(),
          role: "assistant",
          content:
            data.reply ||
            "Te recomiendo explorar nuestra comparativa de [Mejores Marcos Digitales con Wi‑Fi para Padres y Abuelos en Amazon](https://eligetumarco.com/marcos-para-padres-y-abuelos/mejores-marcos-digitales-wifi-para-padres-y-abuelos-amazon/).",
          recommendedArticles: Array.isArray(data.recommended_articles)
            ? data.recommended_articles
            : [],
          recommendedProducts: Array.isArray(data.recommended_products)
            ? data.recommended_products
            : [],
          suggestedOptions: Array.isArray(data.suggested_options)
            ? data.suggested_options
            : [],
          createdAt: new Date().toISOString(),
        };

        persistMessages([...updatedWithUser, assistantMsg], newSessId);
      } catch {
        const fallbackMsg: ChatMessage = {
          id: "a-err-" + Date.now(),
          role: "assistant",
          content:
            "Hubo una breve demora en la conexión. Puedes ver nuestra selección principal en [Mejores Marcos Digitales con Wi‑Fi para Padres y Abuelos](https://eligetumarco.com/marcos-para-padres-y-abuelos/mejores-marcos-digitales-wifi-para-padres-y-abuelos-amazon/).",
          suggestedOptions: ["Intentar de nuevo"],
          createdAt: new Date().toISOString(),
        };
        persistMessages([...updatedWithUser, fallbackMsg], sessionId);
      } finally {
        setIsLoading(false);
      }
    },
    [isLoading, messages, persistMessages, region, sessionId]
  );

  useEffect(() => {
    const handleOpenEvent = (ev: Event) => {
      const customEv = ev as CustomEvent<{ prompt?: string }>;
      setIsOpen(true);
      setShowTeaser(false);
      if (customEv.detail?.prompt) {
        pendingPromptRef.current = customEv.detail.prompt;
      }
    };
    window.addEventListener(OPEN_CHAT_EVENT, handleOpenEvent);
    return () => window.removeEventListener(OPEN_CHAT_EVENT, handleOpenEvent);
  }, []);

  useEffect(() => {
    if (isOpen && pendingPromptRef.current && !isLoading) {
      const p = pendingPromptRef.current;
      pendingPromptRef.current = null;
      sendMessage(p);
    }
  }, [isOpen, isLoading, sendMessage]);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    sendMessage(input);
  };

  const handleResetChat = () => {
    setMessages([]);
    setSessionId(null);
    try {
      localStorage.removeItem(STORAGE_MESSAGES_KEY);
      localStorage.removeItem(STORAGE_SESSION_KEY);
    } catch {
      // ignore
    }
  };

  const toLocalOrFullHref = (url: string) => {
    if (url.startsWith("https://eligetumarco.com")) {
      return url.replace("https://eligetumarco.com", "") || "/";
    }
    return url;
  };

  const renderFormattedContent = (text: string) => {
    return text.split("\n").map((line, li) => {
      if (!line.trim()) return <div key={li} className="h-2" />;
      const parts = line.split(
        /(\[[^\]]+\]\(https?:\/\/[^\s)]+\)|\*\*[^*]+\*\*)/g
      );
      const bullet = /^\s*[-•]\s+/.test(line);
      return (
        <p
          key={li}
          className={`mb-1.5 leading-relaxed last:mb-0 ${bullet ? "pl-3" : ""}`}
        >
          {parts.map((part, i) => {
            const linkMatch = part.match(
              /^\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)$/
            );
            if (linkMatch) {
              const label = linkMatch[1];
              const rawUrl = linkMatch[2];
              const isAmazon = /amazon\.(es|com)/i.test(rawUrl);
              const href = isAmazon ? rawUrl : toLocalOrFullHref(rawUrl);
              return (
                <a
                  key={i}
                  href={href}
                  target={isAmazon ? "_blank" : undefined}
                  rel={
                    isAmazon
                      ? "nofollow sponsored noopener noreferrer"
                      : undefined
                  }
                  onClick={() =>
                    trackClick(
                      isAmazon ? "chat-amazon-link" : "chat-guide-link",
                      {
                        session_id: sessionId,
                        article_title: label,
                        category: isAmazon ? "amazon" : "guide",
                        target_url: rawUrl,
                      }
                    )
                  }
                  className={
                    isAmazon
                      ? "inline-flex items-center gap-1 rounded-md bg-amber-400/25 px-1.5 py-0.5 font-extrabold text-amber-950 underline decoration-amber-500 decoration-2 underline-offset-2 hover:bg-amber-400/40"
                      : "font-bold text-[#9A3412] underline decoration-[#F59E0B] decoration-2 underline-offset-2"
                  }
                >
                  {isAmazon ? `🖼️ ${label} ↗` : label}
                </a>
              );
            }
            const boldMatch = part.match(/^\*\*([^*]+)\*\*$/);
            if (boldMatch) return <strong key={i}>{boldMatch[1]}</strong>;
            return (
              <span key={i}>
                {bullet && i === 0 ? part.replace(/^\s*[-•]\s+/, "• ") : part}
              </span>
            );
          })}
        </p>
      );
    });
  };

  if (!isEnabled) return null;
  const lastMsg = messages[messages.length - 1];
  const storeName = region === "US" ? "Amazon.com" : "Amazon.es";

  return (
    <div className="fixed bottom-[88px] right-4 z-50 flex flex-col items-end md:bottom-6 md:right-6">
      {isOpen && (
        <div
          role="dialog"
          aria-label="Asesor de Marcos Digitales Wi-Fi IA EligeTuMarco.com"
          className="mb-3 flex h-[600px] max-h-[80vh] w-[calc(100vw-1.75rem)] flex-col overflow-hidden rounded-3xl border border-[#E7DFD3] bg-white shadow-2xl sm:w-[420px]"
        >
          {/* Cabecera */}
          <div
            className="flex shrink-0 items-center justify-between gap-2 px-4 py-3.5 text-white"
            style={{
              background:
                "linear-gradient(135deg, #17110d 0%, #065f46 48%, #c2410c 100%)",
            }}
          >
            <div className="flex min-w-0 items-center gap-3">
              <div
                className="relative grid h-10 w-10 shrink-0 place-items-center rounded-full border border-white/30 bg-white/15 text-xl"
                aria-hidden
              >
                🖼️
                <span className="absolute -bottom-0.5 -right-0.5 h-3 w-3 rounded-full border-2 border-[#17110d] bg-[#F59E0B]" />
              </div>
              <div className="min-w-0">
                <div className="flex items-center gap-2">
                  <p className="truncate font-display text-[15px] font-extrabold leading-tight">
                    Asesor IA · EligeTuMarco
                  </p>
                  <span className="inline-flex items-center whitespace-nowrap shrink-0 leading-none text-[10px] font-bold uppercase tracking-wider px-2 py-0.5 rounded-full bg-[#FEF08A] text-[#1E1206]">
                    Mini IA
                  </span>
                </div>
                <p className="text-[11px] text-white/80 truncate mt-0.5">
                  1,512 Guías + Recomendador {storeName}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-1">
              <div className="hidden sm:flex items-center rounded-full bg-white/10 p-0.5 text-[10px] font-bold mr-1">
                <button
                  type="button"
                  onClick={() => setRegion("US")}
                  className={`px-1.5 py-0.5 rounded-full cursor-pointer ${
                    region === "US"
                      ? "bg-amber-400 text-slate-950"
                      : "text-white/80"
                  }`}
                >
                  🇺🇸 US
                </button>
                <button
                  type="button"
                  onClick={() => setRegion("ES")}
                  className={`px-1.5 py-0.5 rounded-full cursor-pointer ${
                    region === "ES"
                      ? "bg-amber-400 text-slate-950"
                      : "text-white/80"
                  }`}
                >
                  🇪🇸 ES
                </button>
              </div>
              {messages.length > 0 && (
                <button
                  type="button"
                  onClick={handleResetChat}
                  className="rounded-full px-2 py-1 text-xs text-white/85 hover:bg-white/15 cursor-pointer"
                >
                  Reiniciar
                </button>
              )}
              <button
                type="button"
                onClick={() => setIsOpen(false)}
                className="grid h-8 w-8 place-items-center rounded-full hover:bg-white/15 cursor-pointer"
                aria-label="Cerrar chat"
              >
                ✕
              </button>
            </div>
          </div>

          {/* Cuerpo de mensajes */}
          <div
            className="flex-1 space-y-3 overflow-y-auto overscroll-contain bg-[#FAF7F2] p-4 text-[13.5px] text-[#151517]"
            data-lenis-prevent
          >
            <div className="max-w-[90%] rounded-2xl rounded-tl-sm border border-[#E7DFD3] bg-white px-3.5 py-2.5 shadow-sm">
              {renderFormattedContent(welcomeMessage)}
            </div>

            {messages.length === 0 && (
              <div className="flex flex-wrap gap-1.5 pt-1">
                {INITIAL_QUICK_OPTIONS.map((q) => (
                  <button
                    key={q}
                    type="button"
                    onClick={() => sendMessage(q)}
                    className="rounded-2xl border border-[#C2410C]/30 bg-white px-3 py-1.5 text-left text-xs font-semibold text-[#9A3412] hover:bg-[#FEF3C7]/60 transition cursor-pointer"
                  >
                    {q}
                  </button>
                ))}
              </div>
            )}

            {messages.map((m) => (
              <div key={m.id} className="space-y-2">
                <div
                  className={`flex ${
                    m.role === "user" ? "justify-end" : "justify-start"
                  }`}
                >
                  <div
                    className={`max-w-[90%] rounded-2xl px-3.5 py-2.5 shadow-sm ${
                      m.role === "user"
                        ? "rounded-tr-sm bg-[#C2410C] text-white"
                        : "rounded-tl-sm border border-[#E7DFD3] bg-white"
                    }`}
                  >
                    {m.role === "user"
                      ? m.content
                      : renderFormattedContent(m.content)}
                  </div>
                </div>

                {/* Tarjetas de Productos Amazon recomendados por la IA */}
                {m.role === "assistant" &&
                  m.recommendedProducts &&
                  m.recommendedProducts.length > 0 && (
                    <div className="space-y-2 pl-1">
                      {m.recommendedProducts.map((prod) => {
                        const prodUrl = region === "ES" ? prod.urlES : prod.urlUS;
                        const showEsLive =
                          region === "ES" &&
                          Boolean(prod.live) &&
                          Boolean(prod.priceDisplay);
                        const showListPrice =
                          showEsLive &&
                          Boolean(prod.listPriceDisplay) &&
                          prod.listPriceDisplay !== prod.priceDisplay;
                        const showDiscount =
                          showEsLive &&
                          typeof prod.savingsPercentage === "number" &&
                          prod.savingsPercentage > 0;
                        return (
                          <div
                            key={prod.id}
                            className="rounded-2xl border border-[#E7DFD3] bg-white p-3 shadow-sm"
                          >
                            <div className="flex items-start gap-2.5">
                              {prod.image && (
                                <div className="h-16 w-16 shrink-0 overflow-hidden rounded-xl border border-slate-200 bg-white p-1.5 flex items-center justify-center">
                                  <img
                                    src={prod.image}
                                    alt={prod.title}
                                    loading="lazy"
                                    onError={(e) => {
                                      const parent = e.currentTarget.parentElement;
                                      if (parent) parent.style.display = "none";
                                    }}
                                    className="h-full w-full object-contain"
                                  />
                                </div>
                              )}
                              <div className="min-w-0 flex-1">
                                {prod.badge && (
                                  <span className="inline-block rounded-full bg-amber-100 px-2 py-0.5 text-[10px] font-extrabold text-amber-950 leading-tight">
                                    {prod.badge}
                                  </span>
                                )}
                                <p className="mt-1 font-display text-xs font-extrabold text-slate-900 leading-snug">
                                  {prod.title}
                                </p>
                                {showEsLive && (
                                  <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
                                    <span className="font-display text-sm font-extrabold text-[#9A3412]">
                                      {prod.priceDisplay}
                                    </span>
                                    {showListPrice && (
                                      <span className="text-[10px] text-slate-400 line-through">
                                        {prod.listPriceDisplay}
                                      </span>
                                    )}
                                    {showDiscount && (
                                      <span className="rounded-full bg-emerald-600 px-1.5 py-0.5 text-[10px] font-extrabold text-white">
                                        -{prod.savingsPercentage}%
                                      </span>
                                    )}
                                    {prod.isOutOfStock ? (
                                      <span className="rounded-full bg-amber-100 px-1.5 py-0.5 text-[10px] font-bold text-amber-900">
                                        ⚠️ Sin stock
                                      </span>
                                    ) : (
                                      prod.inStock && (
                                        <span className="rounded-full bg-emerald-50 border border-emerald-200 px-1.5 py-0.5 text-[10px] font-bold text-emerald-800">
                                          ✓ En stock
                                        </span>
                                      )
                                    )}
                                  </div>
                                )}
                              </div>
                            </div>
                            <p className="mt-1.5 text-[11px] text-slate-600 line-clamp-2">
                              {prod.subtitle}
                            </p>
                            <a
                              href={prodUrl}
                              target="_blank"
                              rel="nofollow sponsored noopener noreferrer"
                              onClick={() =>
                                trackClick("chat-product-card", {
                                  session_id: sessionId,
                                  article_slug: prod.asin || prod.id,
                                  article_title: prod.title,
                                  category: "amazon",
                                  target_url: prodUrl,
                                })
                              }
                              className="mt-2 flex w-full items-center justify-center gap-1.5 rounded-xl bg-[#C2410C] px-3 py-2 text-xs font-extrabold text-white hover:bg-[#9A3412] transition"
                            >
                              <span>
                                🖼️{" "}
                                {showEsLive
                                  ? `Ver en ${storeName} (${prod.priceDisplay})`
                                  : `Ver precio hoy en ${storeName}`}
                              </span>
                              <span>↗</span>
                            </a>
                          </div>
                        );
                      })}
                    </div>
                  )}

                {/* Tarjetas de Artículos recomendados */}
                {m.role === "assistant" &&
                  m.recommendedArticles &&
                  m.recommendedArticles.length > 0 && (
                    <div className="space-y-1.5 pl-1">
                      <p className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                        📚 Guías recomendadas en EligeTuMarco.com:
                      </p>
                      {m.recommendedArticles.map((art) => (
                        <a
                          key={art.slug}
                          href={toLocalOrFullHref(art.url)}
                          onClick={() =>
                            trackClick("chat-article-card", {
                              session_id: sessionId,
                              article_slug: art.slug,
                              article_title: art.title,
                              category: art.category,
                              target_url: art.url,
                            })
                          }
                          className="flex items-center justify-between gap-2 rounded-xl border border-[#E7DFD3] bg-white px-3 py-2 text-xs hover:border-[#C2410C] hover:bg-amber-50/50 transition"
                        >
                          <div className="min-w-0">
                            <span className="text-[10px] font-bold text-[#9A3412]">
                              {art.categoryName}
                            </span>
                            <p className="font-bold text-slate-900 truncate">
                              {art.title}
                            </p>
                          </div>
                          <span className="shrink-0 font-bold text-[#C2410C]">
                            Leer →
                          </span>
                        </a>
                      ))}
                    </div>
                  )}
              </div>
            ))}

            {isLoading && (
              <div className="flex gap-1.5 px-2 py-1" aria-label="Escribiendo">
                {[0, 1, 2].map((i) => (
                  <span
                    key={i}
                    className="h-2 w-2 animate-bounce rounded-full bg-[#C2410C]"
                    style={{ animationDelay: `${i * 0.15}s` }}
                  />
                ))}
              </div>
            )}

            {!isLoading &&
              lastMsg?.role === "assistant" &&
              lastMsg.suggestedOptions &&
              lastMsg.suggestedOptions.length > 0 && (
                <div className="flex flex-wrap gap-1.5 pt-1">
                  {lastMsg.suggestedOptions.map((o) => (
                    <button
                      key={o}
                      type="button"
                      onClick={() => sendMessage(o)}
                      className="rounded-full border border-[#C2410C]/30 bg-white px-3 py-1.5 text-xs font-semibold text-[#9A3412] hover:bg-[#FEF3C7]/60 cursor-pointer"
                    >
                      {o}
                    </button>
                  ))}
                </div>
              )}
            <div ref={messagesEndRef} />
          </div>

          {/* Formulario */}
          <form
            onSubmit={handleSubmit}
            className="flex shrink-0 gap-2 border-t border-[#E7DFD3] bg-white p-3"
          >
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ej: Marco digital para abuelos que viven en otro país…"
              maxLength={500}
              className="min-w-0 flex-1 rounded-full border border-[#E7DFD3] px-4 py-2.5 text-sm outline-none focus:border-[#C2410C]"
              aria-label="Tu pregunta sobre marcos digitales con Wi-Fi"
            />
            <button
              type="submit"
              disabled={isLoading || !input.trim()}
              className="grid h-10 w-10 place-items-center rounded-full bg-[#C2410C] text-white disabled:opacity-40 cursor-pointer"
              aria-label="Enviar"
            >
              ➤
            </button>
          </form>
          <p className="shrink-0 bg-white px-4 pb-2 text-center text-[10px] text-[#61574C]">
            Asesor IA experto en marcos digitales Wi‑Fi por pantalla, memoria y
            configuración familiar.
          </p>
        </div>
      )}

      {!isOpen && showTeaser && (
        <button
          type="button"
          onClick={() => {
            setIsOpen(true);
            setShowTeaser(false);
          }}
          className="mb-3 max-w-[270px] rounded-2xl rounded-br-sm border border-[#E7DFD3] bg-white px-4 py-3 text-left text-xs shadow-xl cursor-pointer"
        >
          <span className="font-bold text-[#171311] block">
            🖼️ ¿Buscas un marco digital para padres o abuelos?
          </span>
          <span className="mt-0.5 block text-[#61574C]">
            Compara tamaño de pantalla, preconfiguración a distancia y nube
            ilimitada vs 32 GB.
          </span>
        </button>
      )}

      <button
        type="button"
        onClick={() => {
          setIsOpen((o) => !o);
          setShowTeaser(false);
        }}
        aria-label={isOpen ? "Cerrar asesor de marcos" : "Abrir asesor de marcos"}
        className="group relative flex h-14 items-center gap-2.5 rounded-full bg-gradient-to-r from-[#C2410C] via-[#9A3412] to-[#065F46] px-5 text-white shadow-[0_18px_40px_-12px_rgba(194,65,12,0.85)] transition hover:scale-105 cursor-pointer"
      >
        <span className="text-xl" aria-hidden>
          🖼️
        </span>
        <span className="font-display text-sm font-extrabold">
          {isOpen ? "Cerrar" : "Asesor Marcos IA"}
        </span>
        <span className="h-2.5 w-2.5 rounded-full bg-[#FEF08A] animate-pulse" />
      </button>
    </div>
  );
}
