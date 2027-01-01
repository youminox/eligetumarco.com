"use client";

import { useEffect, useMemo, useState } from "react";
import {
  AmazonProductRecommendation,
  AmazonStoreRegion,
  AMAZON_TAG_ES,
  AMAZON_TAG_US,
  buildAmazonUrl,
  detectUserAmazonRegion,
} from "@/lib/amazon";
import {
  type AmazonBundleResponse,
  type AmazonCreatorsItem,
  type AmazonCreatorsVariation,
  ensureEsPartnerTag,
  fetchAmazonBundleES,
  fetchAmazonVariationsES,
  formatAmazonFetchedAt,
} from "@/lib/amazon-creators-client";
import { trackClick } from "@/lib/client-constants";

interface AmazonAffiliateBoxProps {
  variant: "verdict" | "vs" | "inline" | "showcase" | "sidebar";
  sectionTitle: string;
  sectionSubtitle: string;
  products: [
    AmazonProductRecommendation,
    AmazonProductRecommendation,
    AmazonProductRecommendation,
  ];
  vsCompetitor?: AmazonProductRecommendation;
  source?: string;
}

interface ResolvedLiveProduct {
  item: AmazonCreatorsItem | null;
  alternatives: AmazonCreatorsItem[];
  imageUrl: string | null;
  priceDisplay: string | null;
  listPriceDisplay: string | null;
  savingsPercentage: number | null;
  inStock: boolean;
  isOutOfStock: boolean;
  fetchedAt: string | null;
  url: string;
  live: boolean;
}

function CategoryIcon({
  type,
}: {
  type: AmazonProductRecommendation["categoryType"];
}) {
  if (type === "cloud-unlimited") {
    return (
      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-emerald-500/15 text-emerald-900 border border-emerald-300/60 text-2xl">
        ☁️
      </div>
    );
  }
  if (type === "local-32gb-microsd" || type === "accessory-storage") {
    return (
      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-amber-500/15 text-amber-900 border border-amber-300/60 text-2xl">
        💾
      </div>
    );
  }
  if (type === "email-easy") {
    return (
      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-sky-500/15 text-sky-900 border border-sky-300/60 text-2xl">
        ✉️
      </div>
    );
  }
  if (type === "large-screen" || type === "aspect-4-3") {
    return (
      <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-orange-500/15 text-orange-900 border border-orange-300/60 text-2xl">
        🖼️
      </div>
    );
  }
  return (
    <div className="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-[#17110d] text-[#f59e0b] border border-[#c2410c]/40 shadow-2xs text-2xl">
      📱
    </div>
  );
}

function ProductVisual({
  imageUrl,
  alt,
  categoryType,
  sizeClass = "h-28 w-28",
}: {
  imageUrl: string | null;
  alt: string;
  categoryType: AmazonProductRecommendation["categoryType"];
  sizeClass?: string;
}) {
  const [failedUrl, setFailedUrl] = useState<string | null>(null);

  if (!imageUrl || failedUrl === imageUrl) {
    return <CategoryIcon type={categoryType} />;
  }

  return (
    <div
      className={`${sizeClass} shrink-0 overflow-hidden rounded-xl border border-slate-200/90 bg-white p-2 shadow-2xs flex items-center justify-center`}
    >
      <img
        src={imageUrl}
        alt={alt}
        loading="lazy"
        onError={() => setFailedUrl(imageUrl)}
        className="h-full w-full object-contain"
      />
    </div>
  );
}

function LivePriceBlock({
  resolved,
  dark = false,
}: {
  resolved: ResolvedLiveProduct;
  dark?: boolean;
}) {
  if (!resolved.live) return null;

  const hasPrice = Boolean(resolved.priceDisplay);
  const showListPrice =
    Boolean(resolved.listPriceDisplay) &&
    resolved.listPriceDisplay !== resolved.priceDisplay;
  const showDiscount =
    typeof resolved.savingsPercentage === "number" &&
    resolved.savingsPercentage > 0;

  if (!hasPrice && !resolved.isOutOfStock) return null;

  return (
    <div className="mt-3 flex flex-wrap items-center gap-2">
      {hasPrice && (
        <span
          className={`font-display text-lg font-extrabold ${
            dark ? "text-amber-300" : "text-[#9a3412]"
          }`}
        >
          {resolved.priceDisplay}
        </span>
      )}
      {showListPrice && (
        <span
          className={`text-xs line-through ${
            dark ? "text-white/55" : "text-slate-400"
          }`}
        >
          {resolved.listPriceDisplay}
        </span>
      )}
      {showDiscount && (
        <span className="inline-flex items-center rounded-full bg-emerald-600 px-2 py-0.5 text-[11px] font-extrabold text-white">
          -{resolved.savingsPercentage}%
        </span>
      )}
      {resolved.isOutOfStock ? (
        <span className="inline-flex items-center rounded-full border border-amber-400/70 bg-amber-100 px-2.5 py-0.5 text-[11px] font-extrabold text-amber-950">
          ⚠️ Temporalmente sin stock
        </span>
      ) : (
        resolved.inStock && (
          <span
            className={`inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-extrabold ${
              dark
                ? "bg-emerald-500/20 text-emerald-300 border border-emerald-400/40"
                : "bg-emerald-50 text-emerald-800 border border-emerald-200"
            }`}
          >
            ✓ En stock
          </span>
        )
      )}
    </div>
  );
}

function OutOfStockAlternatives({
  alternatives,
  dark = false,
  onAlternativeClick,
}: {
  alternatives: AmazonCreatorsItem[];
  dark?: boolean;
  onAlternativeClick: (alt: AmazonCreatorsItem) => void;
}) {
  if (alternatives.length === 0) return null;

  return (
    <div
      className={`mt-3 rounded-xl border p-3 text-xs ${
        dark
          ? "border-amber-400/50 bg-amber-500/10 text-amber-100"
          : "border-amber-300 bg-amber-50/90 text-amber-950"
      }`}
    >
      <p className="font-extrabold">
        ⚠️ Temporalmente sin stock — Alternativas disponibles en Amazon.es:
      </p>
      <div className="mt-2 space-y-2">
        {alternatives.slice(0, 2).map((alt) => {
          const fallbackUrl = `https://www.amazon.es/dp/${alt.asin}?tag=${AMAZON_TAG_ES}`;
          const href = ensureEsPartnerTag(alt.detail_page_url, fallbackUrl);
          const thumb = alt.image_medium_url || alt.image_large_url;
          return (
            <a
              key={alt.asin}
              href={href}
              target="_blank"
              rel="nofollow sponsored noopener noreferrer"
              onClick={() => onAlternativeClick(alt)}
              className={`flex items-center gap-2.5 rounded-lg border p-2 transition ${
                dark
                  ? "border-white/15 bg-black/25 hover:border-amber-400"
                  : "border-amber-200 bg-white hover:border-[#c2410c]"
              }`}
            >
              {thumb && (
                <div className="h-10 w-10 shrink-0 rounded-md bg-white p-1 border border-slate-200 flex items-center justify-center">
                  <img
                    src={thumb}
                    alt={alt.title || "Alternativa en stock en Amazon.es"}
                    loading="lazy"
                    className="h-full w-full object-contain"
                  />
                </div>
              )}
              <div className="min-w-0 flex-1">
                <p className="truncate font-bold">
                  {alt.title || `Alternativa ${alt.asin}`}
                </p>
                <div className="mt-0.5 flex flex-wrap items-center gap-1.5 text-[11px]">
                  {alt.price_display && (
                    <span
                      className={`font-extrabold ${
                        dark ? "text-amber-300" : "text-[#9a3412]"
                      }`}
                    >
                      {alt.price_display}
                    </span>
                  )}
                  <span
                    className={`font-bold ${
                      dark ? "text-emerald-300" : "text-emerald-700"
                    }`}
                  >
                    ✓ En stock
                  </span>
                </div>
              </div>
              <span className="shrink-0 font-extrabold">Ver ↗</span>
            </a>
          );
        })}
      </div>
    </div>
  );
}

function VariationsSelector({
  variations,
  selectedAsin,
  onSelect,
  dark = false,
}: {
  variations: AmazonCreatorsVariation[];
  selectedAsin: string | null;
  onSelect: (v: AmazonCreatorsVariation) => void;
  dark?: boolean;
}) {
  if (variations.length <= 1) return null;

  return (
    <div className="mt-3">
      <p
        className={`text-[11px] font-bold mb-1.5 ${
          dark ? "text-white/80" : "text-slate-600"
        }`}
      >
        🎨 Tamaño / Acabado disponible en Amazon.es:
      </p>
      <div className="flex flex-wrap gap-1.5">
        {variations.slice(0, 6).map((v) => {
          const active = selectedAsin === v.asin;
          return (
            <button
              key={v.asin}
              type="button"
              onClick={() => onSelect(v)}
              className={`rounded-lg border px-2.5 py-1 text-[11px] font-bold transition cursor-pointer ${
                active
                  ? dark
                    ? "border-amber-400 bg-amber-400 text-slate-950"
                    : "border-[#c2410c] bg-[#c2410c] text-white"
                  : dark
                    ? "border-white/20 bg-white/10 text-white/85 hover:border-amber-300"
                    : "border-slate-200 bg-white text-slate-700 hover:border-[#c2410c]"
              } ${v.is_out_of_stock ? "opacity-60" : ""}`}
            >
              <span>{v.label}</span>
              {v.price_display && (
                <span className="ml-1 opacity-85">· {v.price_display}</span>
              )}
            </button>
          );
        })}
      </div>
    </div>
  );
}

function ComparisonTableView({
  items,
  region,
  shortStore,
  dark = false,
  resolveProduct,
  onAmazonClick,
}: {
  items: AmazonProductRecommendation[];
  region: AmazonStoreRegion;
  shortStore: string;
  dark?: boolean;
  resolveProduct: (prod: AmazonProductRecommendation) => ResolvedLiveProduct;
  onAmazonClick: (
    prod: AmazonProductRecommendation,
    pos: string,
    overrideUrl?: string
  ) => void;
}) {
  const anyLivePrice =
    region === "ES" && items.some((p) => resolveProduct(p).live && resolveProduct(p).priceDisplay);

  return (
    <div
      className={`mt-5 overflow-x-auto rounded-2xl border ${
        dark
          ? "border-white/15 bg-white/5"
          : "border-[var(--line)] bg-white"
      }`}
    >
      <table className="w-full min-w-[640px] border-collapse text-left text-xs">
        <thead>
          <tr
            className={`border-b font-display ${
              dark
                ? "border-white/15 bg-black/30 text-amber-300"
                : "border-[var(--line)] bg-fxsky text-fxink"
            }`}
          >
            <th className="p-3">Marco Digital</th>
            <th className="p-3">Pantalla</th>
            <th className="p-3">Configuración</th>
            <th className="p-3">Almacenamiento</th>
            <th className="p-3">Familiares</th>
            {anyLivePrice && <th className="p-3">Precio Amazon.es</th>}
            <th className="p-3 text-right">Acción</th>
          </tr>
        </thead>
        <tbody
          className={`divide-y ${
            dark ? "divide-white/10 text-white/90" : "divide-[var(--line)] text-fxink"
          }`}
        >
          {items.map((prod, idx) => {
            const resolved = resolveProduct(prod);
            return (
              <tr key={prod.id + idx}>
                <td className="p-3">
                  <div className="flex items-center gap-2.5">
                    {resolved.imageUrl ? (
                      <div className="h-12 w-12 shrink-0 rounded-lg border border-slate-200 bg-white p-1 flex items-center justify-center">
                        <img
                          src={resolved.imageUrl}
                          alt={prod.title}
                          loading="lazy"
                          className="h-full w-full object-contain"
                        />
                      </div>
                    ) : (
                      <span className="text-lg" aria-hidden>
                        🖼️
                      </span>
                    )}
                    <div className="min-w-0">
                      <p className="font-display font-extrabold leading-snug line-clamp-2">
                        {prod.title}
                      </p>
                      {region === "ES" && resolved.live && (
                        <span
                          className={`mt-0.5 inline-block text-[10px] font-bold ${
                            resolved.isOutOfStock
                              ? "text-amber-500"
                              : "text-emerald-500"
                          }`}
                        >
                          {resolved.isOutOfStock
                            ? "⚠️ Sin stock"
                            : resolved.inStock
                              ? "✓ En stock"
                              : ""}
                        </span>
                      )}
                    </div>
                  </div>
                </td>
                <td className="p-3">{prod.specs?.screenSize || "IPS HD"}</td>
                <td className="p-3">{prod.specs?.setupEase || "Fácil"}</td>
                <td className="p-3">{prod.specs?.storageAndCost || "Sin suscripción"}</td>
                <td className="p-3">{prod.specs?.familySharing || "App iOS/Android"}</td>
                {anyLivePrice && (
                  <td className="p-3 whitespace-nowrap">
                    {resolved.live && resolved.priceDisplay ? (
                      <div>
                        <span
                          className={`font-display text-sm font-extrabold ${
                            dark ? "text-amber-300" : "text-[#9a3412]"
                          }`}
                        >
                          {resolved.priceDisplay}
                        </span>
                        {resolved.listPriceDisplay &&
                          resolved.listPriceDisplay !== resolved.priceDisplay && (
                            <span
                              className={`block text-[10px] line-through ${
                                dark ? "text-white/50" : "text-slate-400"
                              }`}
                            >
                              {resolved.listPriceDisplay}
                            </span>
                          )}
                        {typeof resolved.savingsPercentage === "number" &&
                          resolved.savingsPercentage > 0 && (
                            <span className="mt-0.5 inline-block rounded-full bg-emerald-600 px-1.5 py-0.5 text-[10px] font-extrabold text-white">
                              -{resolved.savingsPercentage}%
                            </span>
                          )}
                      </div>
                    ) : (
                      <span className={dark ? "text-white/60" : "text-slate-500"}>
                        Ver en {shortStore}
                      </span>
                    )}
                  </td>
                )}
                <td className="p-3 text-right whitespace-nowrap">
                  <a
                    href={resolved.url}
                    target="_blank"
                    rel="nofollow sponsored noopener noreferrer"
                    onClick={() =>
                      onAmazonClick(prod, `table-${idx}`, resolved.url)
                    }
                    className={`inline-flex items-center gap-1 rounded-lg px-3 py-2 text-xs font-extrabold transition ${
                      dark
                        ? "bg-amber-400 text-slate-950 hover:bg-amber-300"
                        : "bg-[#c2410c] text-white hover:bg-[#9a3412]"
                    }`}
                  >
                    <span>Ver en {shortStore}</span>
                    <span aria-hidden>↗</span>
                  </a>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

export default function AmazonAffiliateBox({
  variant,
  sectionTitle,
  sectionSubtitle,
  products,
  vsCompetitor,
  source = "article",
}: AmazonAffiliateBoxProps) {
  const [region, setRegion] = useState<AmazonStoreRegion>("ES");
  const [viewMode, setViewMode] = useState<"cards" | "table">("cards");
  const [bundle, setBundle] = useState<AmazonBundleResponse | null>(null);
  const [variationsByProd, setVariationsByProd] = useState<
    Record<string, AmazonCreatorsVariation[]>
  >({});
  const [selectedVariationByProd, setSelectedVariationByProd] = useState<
    Record<string, AmazonCreatorsVariation>
  >({});

  useEffect(() => {
    setRegion(detectUserAmazonRegion());
  }, []);

  const allShownProducts = useMemo(() => {
    const list: AmazonProductRecommendation[] = [...products];
    if (vsCompetitor && !list.some((p) => p.id === vsCompetitor.id)) {
      list.push(vsCompetitor);
    }
    return list;
  }, [products, vsCompetitor]);

  const productsKey = useMemo(
    () =>
      allShownProducts
        .map((p) => `${p.id}:${p.asinES || ""}:${p.queryES}`)
        .join("|"),
    [allShownProducts]
  );

  // Fetch Amazon Creators API ES bundle ONLY when region === "ES"
  useEffect(() => {
    if (region !== "ES") return;
    let cancelled = false;

    const asins = allShownProducts
      .map((p) => p.asinES)
      .filter((a): a is string => Boolean(a));
    const searchQueries = allShownProducts
      .filter((p) => !p.asinES && p.queryES)
      .map((p) => p.queryES)
      .slice(0, 6);
    const primaryAsin = products[0]?.asinES;

    fetchAmazonBundleES({
      asins,
      search_queries: searchQueries,
      variation_asin: primaryAsin,
    }).then((res) => {
      if (cancelled) return;
      setBundle(res);

      // If primary already returned variations from bundle, store them
      if (primaryAsin && res.variations.length > 1) {
        setVariationsByProd((prev) => ({
          ...prev,
          [products[0].id]: res.variations,
        }));
        return;
      }

      // Otherwise, if primary resolved an ASIN via SearchItems, fetch GetVariations for it
      const primary = products[0];
      if (!primary) return;
      const searchHits = res.searches[primary.queryES] || [];
      const primaryLive =
        (primary.asinES && res.items[primary.asinES.toUpperCase()]) ||
        searchHits.find((x) => x.in_stock) ||
        searchHits[0];

      if (primaryLive?.asin && variant !== "sidebar") {
        fetchAmazonVariationsES(primaryLive.asin).then((vRes) => {
          if (cancelled || vRes.variations.length <= 1) return;
          setVariationsByProd((prev) => ({
            ...prev,
            [primary.id]: vRes.variations,
          }));
        });
      }
    });

    return () => {
      cancelled = true;
    };
  }, [region, productsKey, allShownProducts, products, variant]);

  const changeRegion = (next: AmazonStoreRegion) => {
    setRegion(next);
    try {
      window.localStorage.setItem("etm_amazon_region_v2", next);
    } catch {
      // ignore
    }
  };

  const primaryProduct = products[0];
  const storeName =
    region === "US" ? "Amazon.com (EE. UU.)" : "Amazon.es (España)";
  const shortStore = region === "US" ? "Amazon.com" : "Amazon.es";
  const activeTag = region === "US" ? AMAZON_TAG_US : AMAZON_TAG_ES;

  const resolveProduct = (
    prod: AmazonProductRecommendation
  ): ResolvedLiveProduct => {
    const fallbackUrl = buildAmazonUrl(prod, region);
    if (region !== "ES" || !bundle || !bundle.live) {
      return {
        item: null,
        alternatives: [],
        imageUrl: null,
        priceDisplay: null,
        listPriceDisplay: null,
        savingsPercentage: null,
        inStock: false,
        isOutOfStock: false,
        fetchedAt: null,
        url: fallbackUrl,
        live: false,
      };
    }

    const searchList = bundle.searches[prod.queryES] || [];
    const directItem = prod.asinES
      ? bundle.items[prod.asinES.toUpperCase()] || null
      : null;
    const pickedItem =
      directItem || searchList.find((x) => x.in_stock) || searchList[0] || null;

    if (!pickedItem) {
      return {
        item: null,
        alternatives: [],
        imageUrl: null,
        priceDisplay: null,
        listPriceDisplay: null,
        savingsPercentage: null,
        inStock: false,
        isOutOfStock: false,
        fetchedAt: null,
        url: fallbackUrl,
        live: false,
      };
    }

    const selectedVar = selectedVariationByProd[prod.id] || null;
    const alternatives = searchList.filter(
      (x) => x.in_stock && x.asin !== (selectedVar?.asin || pickedItem.asin)
    );

    const priceDisplay = selectedVar
      ? selectedVar.price_display
      : pickedItem.price_display;
    const listPriceDisplay = selectedVar
      ? selectedVar.list_price_display
      : pickedItem.list_price_display;
    const savingsPercentage = selectedVar
      ? selectedVar.savings_percentage
      : pickedItem.savings_percentage;
    const inStock = selectedVar ? selectedVar.in_stock : pickedItem.in_stock;
    const isOutOfStock = selectedVar
      ? selectedVar.is_out_of_stock
      : pickedItem.is_out_of_stock;
    const imageUrl =
      selectedVar?.image_url ||
      pickedItem.image_large_url ||
      pickedItem.image_medium_url ||
      null;
    const url = ensureEsPartnerTag(
      selectedVar?.detail_page_url || pickedItem.detail_page_url,
      fallbackUrl
    );

    return {
      item: pickedItem,
      alternatives,
      imageUrl,
      priceDisplay,
      listPriceDisplay,
      savingsPercentage,
      inStock,
      isOutOfStock,
      fetchedAt: pickedItem.fetched_at || null,
      url,
      live: true,
    };
  };

  const latestFetchedAt = useMemo(() => {
    if (region !== "ES" || !bundle || !bundle.live) return null;
    for (const p of allShownProducts) {
      const r = resolveProduct(p);
      if (r.live && r.fetchedAt) {
        return formatAmazonFetchedAt(r.fetchedAt);
      }
    }
    return null;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [region, bundle, productsKey, selectedVariationByProd]);

  const onAmazonClick = (
    prod: AmazonProductRecommendation,
    pos: string,
    overrideUrl?: string
  ) => {
    const url = overrideUrl || buildAmazonUrl(prod, region);
    trackClick(`${source}-${variant}-${pos}`, {
      article_slug: prod.id,
      article_title: prod.title,
      category: "amazon",
      target_url: url,
    });
  };

  const onAlternativeClick = (alt: AmazonCreatorsItem, pos: string) => {
    const fallbackUrl = `https://www.amazon.es/dp/${alt.asin}?tag=${AMAZON_TAG_ES}`;
    const url = ensureEsPartnerTag(alt.detail_page_url, fallbackUrl);
    trackClick(`${source}-${variant}-${pos}-alt`, {
      article_slug: alt.asin,
      article_title: alt.title || alt.asin,
      category: "amazon",
      target_url: url,
    });
  };

  const renderViewToggle = (dark = false) => (
    <div
      className={`inline-flex items-center gap-1 rounded-xl p-1 text-xs border ${
        dark
          ? "bg-white/10 border-white/15"
          : "bg-white border-[var(--line)]"
      }`}
    >
      <button
        type="button"
        onClick={() => setViewMode("cards")}
        className={`rounded-lg px-2.5 py-1 font-bold transition cursor-pointer ${
          viewMode === "cards"
            ? dark
              ? "bg-amber-400 text-slate-950"
              : "bg-[#c2410c] text-white"
            : dark
              ? "text-white/75 hover:text-white"
              : "text-slate-600 hover:text-slate-900"
        }`}
      >
        Tarjetas
      </button>
      <button
        type="button"
        onClick={() => setViewMode("table")}
        className={`rounded-lg px-2.5 py-1 font-bold transition cursor-pointer ${
          viewMode === "table"
            ? dark
              ? "bg-amber-400 text-slate-950"
              : "bg-[#c2410c] text-white"
            : dark
              ? "text-white/75 hover:text-white"
              : "text-slate-600 hover:text-slate-900"
        }`}
      >
        Tabla Comparativa
      </button>
    </div>
  );

  // 1. VERDICT VARIANT (Top box on transactional & review pages)
  if (variant === "verdict") {
    const resolvedPrimary = resolveProduct(primaryProduct);
    const primaryVars = variationsByProd[primaryProduct.id] || [];
    const selectedVar = selectedVariationByProd[primaryProduct.id] || null;

    return (
      <section
        aria-label="Recomendación destacada de marco digital Wi-Fi y precio en Amazon"
        className="my-8 rounded-3xl border-2 border-[#c2410c]/40 bg-gradient-to-br from-[#faf7f2] via-white to-[#fef3c7]/60 p-5 sm:p-7 shadow-[0_20px_50px_-28px_rgba(194,65,12,0.3)]"
      >
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="inline-flex items-center gap-1 rounded-full bg-white border border-[var(--line)] px-2.5 py-1 text-[11px] font-bold text-slate-600">
            <span>Tienda Amazon:</span>
            <button
              type="button"
              onClick={() => changeRegion("US")}
              className={`px-2 py-0.5 rounded-full transition cursor-pointer ${
                region === "US"
                  ? "bg-[#c2410c] text-white font-extrabold"
                  : "hover:text-slate-900"
              }`}
            >
              🇺🇸 Amazon.com
            </button>
            <button
              type="button"
              onClick={() => changeRegion("ES")}
              className={`px-2 py-0.5 rounded-full transition cursor-pointer ${
                region === "ES"
                  ? "bg-[#c2410c] text-white font-extrabold"
                  : "hover:text-slate-900"
              }`}
            >
              🇪🇸 Amazon.es
            </button>
          </div>
          {renderViewToggle(false)}
        </div>

        {viewMode === "table" ? (
          <ComparisonTableView
            items={products}
            region={region}
            shortStore={shortStore}
            dark={false}
            resolveProduct={resolveProduct}
            onAmazonClick={onAmazonClick}
          />
        ) : (
          <div className="mt-5 grid items-center gap-6 lg:grid-cols-[1.35fr_1fr]">
            <div>
              <div className="flex items-start gap-3.5">
                <ProductVisual
                  imageUrl={resolvedPrimary.imageUrl}
                  alt={primaryProduct.title}
                  categoryType={primaryProduct.categoryType}
                  sizeClass="h-24 w-24 sm:h-28 sm:w-28"
                />
                <div>
                  <h2 className="font-display text-xl sm:text-2xl font-extrabold text-fxink leading-tight">
                    {primaryProduct.title}
                  </h2>
                  <p className="mt-1.5 text-sm text-[var(--muted)] leading-relaxed">
                    {primaryProduct.subtitle}
                  </p>
                  {region === "ES" && (
                    <LivePriceBlock resolved={resolvedPrimary} dark={false} />
                  )}
                </div>
              </div>

              {region === "ES" && primaryVars.length > 1 && (
                <VariationsSelector
                  variations={primaryVars}
                  selectedAsin={
                    selectedVar?.asin || resolvedPrimary.item?.asin || null
                  }
                  onSelect={(v) =>
                    setSelectedVariationByProd((prev) => ({
                      ...prev,
                      [primaryProduct.id]: v,
                    }))
                  }
                  dark={false}
                />
              )}

              {region === "ES" && resolvedPrimary.isOutOfStock && (
                <OutOfStockAlternatives
                  alternatives={resolvedPrimary.alternatives}
                  dark={false}
                  onAlternativeClick={(alt) =>
                    onAlternativeClick(alt, "verdict")
                  }
                />
              )}

              <ul className="mt-4 space-y-2 text-sm text-fxink">
                {primaryProduct.features.map((feat, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <span className="mt-0.5 grid h-5 w-5 shrink-0 place-items-center rounded-full bg-[#f59e0b]/30 text-xs font-extrabold text-[#065f46]">
                      ✓
                    </span>
                    <span>{feat}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="rounded-2xl border border-[var(--line)] bg-white p-5 shadow-sm">
              {primaryProduct.specs && (
                <dl className="grid grid-cols-2 gap-2.5 text-xs mb-4">
                  <div className="rounded-xl bg-fxsky p-2.5 col-span-2">
                    <dt className="text-[var(--muted)] font-semibold">
                      📐 Tamaño de Pantalla y Proporción
                    </dt>
                    <dd className="font-display font-extrabold text-fxblue mt-0.5">
                      {primaryProduct.specs.screenSize}
                    </dd>
                  </div>
                  <div className="rounded-xl bg-fxsky p-2.5 col-span-2">
                    <dt className="text-[var(--muted)] font-semibold">
                      👵 Facilidad de Configuración (Padres y Abuelos)
                    </dt>
                    <dd className="font-display font-extrabold text-prune mt-0.5">
                      {primaryProduct.specs.setupEase}
                    </dd>
                  </div>
                  <div className="rounded-xl bg-fxsky p-2.5 col-span-2">
                    <dt className="text-[var(--muted)] font-semibold">
                      ☁️ Almacenamiento y Suscripción
                    </dt>
                    <dd className="font-display font-extrabold text-fxink mt-0.5">
                      {primaryProduct.specs.storageAndCost}
                    </dd>
                  </div>
                  <div className="rounded-xl bg-fxsky p-2.5 col-span-2">
                    <dt className="text-[var(--muted)] font-semibold">
                      👨‍👩‍👧‍👦 Envío desde Varios Familiares
                    </dt>
                    <dd className="font-display font-extrabold text-fxink mt-0.5">
                      {primaryProduct.specs.familySharing}
                    </dd>
                  </div>
                </dl>
              )}
              <a
                href={resolvedPrimary.url}
                target="_blank"
                rel="nofollow sponsored noopener noreferrer"
                onClick={() =>
                  onAmazonClick(primaryProduct, "verdict", resolvedPrimary.url)
                }
                className="btn btn-buy shine w-full text-sm !py-3.5"
              >
                <span>🖼️ {primaryProduct.ctaLabel}</span>
                <span aria-hidden>↗</span>
              </a>
              <p className="mt-2 text-center text-[11px] text-[var(--muted)]">
                Envío Prime y opción de regalo en {storeName} ({activeTag})
              </p>
            </div>
          </div>
        )}

        {region === "ES" && latestFetchedAt && (
          <p className="mt-4 text-center text-[10px] text-[var(--muted)]">
            Precio y disponibilidad en Amazon.es verificados el{" "}
            {latestFetchedAt}. Sujetos a cambios según Amazon.
          </p>
        )}
      </section>
    );
  }

  // 2. VS VARIANT (Side-by-side duel on comparison articles)
  if (variant === "vs") {
    const rival = vsCompetitor || products[1];
    const contenders = [primaryProduct, rival];
    return (
      <section
        aria-label="Comparativa de marcos digitales con Wi-Fi en Amazon"
        className="my-8 rounded-3xl border-2 border-[#f59e0b]/45 bg-gradient-to-br from-[#17110d] via-[#0d1614] to-[#231109] p-5 sm:p-7 text-white shadow-xl"
      >
        <div className="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-white/10">
          <div>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-[#f59e0b]/20 px-3 py-1 text-xs font-extrabold text-[#fef08a]">
              ⚖️ Comparativa: Pantalla · Configuración · Memoria · Familiares ·{" "}
              {storeName}
            </span>
            <h2 className="mt-1.5 font-display text-lg sm:text-xl font-extrabold">
              Duelo de Marcos Digitales Wi‑Fi en Amazon: ¿Cuál Elegir para Tus
              Padres o Abuelos?
            </h2>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {renderViewToggle(true)}
            <div className="inline-flex items-center gap-1 rounded-xl bg-white/10 p-1 border border-white/15 text-xs">
              <button
                type="button"
                onClick={() => changeRegion("US")}
                className={`rounded-lg px-2.5 py-1 font-bold transition cursor-pointer ${
                  region === "US"
                    ? "bg-amber-400 text-slate-950"
                    : "text-white/75 hover:text-white"
                }`}
              >
                🇺🇸 Amazon.com
              </button>
              <button
                type="button"
                onClick={() => changeRegion("ES")}
                className={`rounded-lg px-2.5 py-1 font-bold transition cursor-pointer ${
                  region === "ES"
                    ? "bg-amber-400 text-slate-950"
                    : "text-white/75 hover:text-white"
                }`}
              >
                🇪🇸 Amazon.es
              </button>
            </div>
          </div>
        </div>

        {viewMode === "table" ? (
          <ComparisonTableView
            items={contenders}
            region={region}
            shortStore={shortStore}
            dark={true}
            resolveProduct={resolveProduct}
            onAmazonClick={onAmazonClick}
          />
        ) : (
          <div className="mt-5 grid gap-4 sm:grid-cols-2">
            {contenders.map((prod, idx) => {
              const resolved = resolveProduct(prod);
              const prodVars = variationsByProd[prod.id] || [];
              const selectedVar = selectedVariationByProd[prod.id] || null;
              return (
                <div
                  key={prod.id}
                  className="flex flex-col justify-between rounded-2xl border border-white/15 bg-white/5 p-5 backdrop-blur"
                >
                  <div>
                    <div className="mb-3">
                      <ProductVisual
                        imageUrl={resolved.imageUrl}
                        alt={prod.title}
                        categoryType={prod.categoryType}
                        sizeClass="h-36 w-full"
                      />
                    </div>
                    <h3 className="mt-1 font-display text-lg font-extrabold text-white leading-snug">
                      {prod.title}
                    </h3>
                    <p className="mt-1.5 text-xs text-white/75 leading-relaxed">
                      {prod.subtitle}
                    </p>
                    {region === "ES" && (
                      <LivePriceBlock resolved={resolved} dark={true} />
                    )}
                    {region === "ES" && prodVars.length > 1 && (
                      <VariationsSelector
                        variations={prodVars}
                        selectedAsin={
                          selectedVar?.asin || resolved.item?.asin || null
                        }
                        onSelect={(v) =>
                          setSelectedVariationByProd((prev) => ({
                            ...prev,
                            [prod.id]: v,
                          }))
                        }
                        dark={true}
                      />
                    )}
                    {region === "ES" && resolved.isOutOfStock && (
                      <OutOfStockAlternatives
                        alternatives={resolved.alternatives}
                        dark={true}
                        onAlternativeClick={(alt) =>
                          onAlternativeClick(alt, `vs-${idx}`)
                        }
                      />
                    )}
                    {prod.specs && (
                      <div className="mt-3 grid grid-cols-1 gap-1.5 rounded-xl bg-black/25 p-2.5 text-[11px]">
                        <div>
                          <span className="text-white/60">Pantalla: </span>
                          <strong className="text-amber-300">
                            {prod.specs.screenSize}
                          </strong>
                        </div>
                        <div>
                          <span className="text-white/60">Configuración: </span>
                          <strong className="text-emerald-300">
                            {prod.specs.setupEase}
                          </strong>
                        </div>
                        <div>
                          <span className="text-white/60">Almacenamiento: </span>
                          <strong className="text-white">
                            {prod.specs.storageAndCost}
                          </strong>
                        </div>
                        <div>
                          <span className="text-white/60">Familiares: </span>
                          <strong className="text-white/90">
                            {prod.specs.familySharing}
                          </strong>
                        </div>
                      </div>
                    )}
                    <ul className="mt-3.5 space-y-1.5 text-xs text-white/85">
                      {prod.features.slice(0, 3).map((f, i) => (
                        <li key={i} className="flex items-start gap-2">
                          <span className="text-[#f59e0b] font-extrabold">✓</span>
                          <span>{f}</span>
                        </li>
                      ))}
                    </ul>
                  </div>
                  <a
                    href={resolved.url}
                    target="_blank"
                    rel="nofollow sponsored noopener noreferrer"
                    onClick={() =>
                      onAmazonClick(prod, `vs-${idx}`, resolved.url)
                    }
                    className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-amber-400 to-amber-500 px-4 py-3 text-xs sm:text-sm font-extrabold text-slate-950 transition hover:from-amber-300 hover:to-amber-400"
                  >
                    <span>
                      {prod.ctaLabel} en {shortStore}
                    </span>
                    <span aria-hidden>↗</span>
                  </a>
                </div>
              );
            })}
          </div>
        )}

        {region === "ES" && latestFetchedAt && (
          <p className="mt-4 text-center text-[10px] text-white/60">
            Precios y disponibilidad en Amazon.es actualizados el{" "}
            {latestFetchedAt}. Sujetos a cambios en Amazon.
          </p>
        )}
      </section>
    );
  }

  // 3. INLINE VARIANT (Mid-article high CTR card)
  if (variant === "inline") {
    const resolvedPrimary = resolveProduct(primaryProduct);
    return (
      <aside
        aria-label="Recomendación destacada de marco digital Wi-Fi en Amazon"
        className="my-9 rounded-2xl border-2 border-amber-400/80 bg-gradient-to-br from-[#fffdf9] via-[#faf7f2] to-[#fef3c7]/45 p-5 sm:p-6 shadow-md"
      >
        <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-500/20 px-3 py-1 text-xs font-extrabold text-amber-950 border border-amber-400/50">
            {primaryProduct.badge}
          </span>
          <div className="inline-flex items-center gap-1 rounded-full bg-white/90 border border-slate-200 px-2.5 py-0.5 text-[11px] font-bold text-slate-600">
            <span>Tienda:</span>
            <button
              type="button"
              onClick={() => changeRegion("US")}
              className={`px-1.5 py-0.5 rounded-full transition cursor-pointer ${
                region === "US"
                  ? "bg-amber-500 text-slate-950 font-extrabold"
                  : "hover:text-slate-900"
              }`}
              title={`Ver en Amazon Estados Unidos (${AMAZON_TAG_US})`}
            >
              🇺🇸 US
            </button>
            <span>/</span>
            <button
              type="button"
              onClick={() => changeRegion("ES")}
              className={`px-1.5 py-0.5 rounded-full transition cursor-pointer ${
                region === "ES"
                  ? "bg-amber-500 text-slate-950 font-extrabold"
                  : "hover:text-slate-900"
              }`}
              title={`Ver en Amazon España (${AMAZON_TAG_ES})`}
            >
              🇪🇸 ES
            </button>
          </div>
        </div>

        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div className="flex items-start gap-3">
            <ProductVisual
              imageUrl={resolvedPrimary.imageUrl}
              alt={primaryProduct.title}
              categoryType={primaryProduct.categoryType}
              sizeClass="h-20 w-20"
            />
            <div>
              <h3 className="font-display text-base sm:text-lg font-extrabold text-fxink leading-snug">
                {primaryProduct.title}
              </h3>
              <p className="mt-1 text-xs sm:text-sm text-[var(--muted)] leading-relaxed">
                {primaryProduct.subtitle}
              </p>
              {region === "ES" && (
                <LivePriceBlock resolved={resolvedPrimary} dark={false} />
              )}
            </div>
          </div>

          <div className="sm:shrink-0">
            <a
              href={resolvedPrimary.url}
              target="_blank"
              rel="nofollow sponsored noopener noreferrer"
              onClick={() =>
                onAmazonClick(primaryProduct, "inline", resolvedPrimary.url)
              }
              className="flex w-full sm:w-auto items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-[#c2410c] to-[#9a3412] px-5 py-3.5 text-sm font-extrabold text-white shadow-sm transition hover:from-[#9a3412] hover:to-[#c2410c] hover:shadow-md"
            >
              <span>{primaryProduct.ctaLabel}</span>
              <svg
                className="h-4 w-4"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
                strokeWidth={2.5}
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  d="M13.5 6H5.25A2.25 2.25 0 003 8.25v10.5A2.25 2.25 0 005.25 21h10.5A2.25 2.25 0 0018 18.75V10.5m-10.5 6L21 3m0 0h-5.25M21 3v5.25"
                />
              </svg>
            </a>
          </div>
        </div>

        {region === "ES" && resolvedPrimary.isOutOfStock && (
          <OutOfStockAlternatives
            alternatives={resolvedPrimary.alternatives}
            dark={false}
            onAlternativeClick={(alt) => onAlternativeClick(alt, "inline")}
          />
        )}

        {region === "ES" && resolvedPrimary.live && resolvedPrimary.fetchedAt && (
          <p className="mt-3 text-[10px] text-slate-500">
            Precio y stock en Amazon.es actualizados el{" "}
            {formatAmazonFetchedAt(resolvedPrimary.fetchedAt)}.
          </p>
        )}
      </aside>
    );
  }

  // 4. SIDEBAR VARIANT (Sticky right column on desktop)
  if (variant === "sidebar") {
    return (
      <div className="rounded-2xl border-2 border-amber-400/70 bg-gradient-to-b from-[#fffdf8] to-[#faf7f2] p-5 shadow-xs">
        <div className="flex items-center justify-between gap-2 mb-3">
          <span className="text-[11px] font-extrabold uppercase tracking-wider text-[#9a3412]">
            🖼️ Top Marcos Wi‑Fi en {shortStore}
          </span>
          <div className="inline-flex items-center gap-1 text-[10px] font-bold text-slate-600 bg-white/90 px-2 py-0.5 rounded-full border border-slate-200">
            <button
              type="button"
              onClick={() => changeRegion("US")}
              className={`cursor-pointer ${
                region === "US" ? "text-[#c2410c] font-extrabold underline" : ""
              }`}
            >
              🇺🇸 US
            </button>
            <span>·</span>
            <button
              type="button"
              onClick={() => changeRegion("ES")}
              className={`cursor-pointer ${
                region === "ES" ? "text-[#c2410c] font-extrabold underline" : ""
              }`}
            >
              🇪🇸 ES
            </button>
          </div>
        </div>

        <div className="space-y-3">
          {products.slice(0, 3).map((prod, idx) => {
            const resolved = resolveProduct(prod);
            return (
              <div
                key={prod.id + idx}
                className="rounded-xl border border-amber-200/80 bg-white p-3.5 shadow-2xs"
              >
                <p className="text-[11px] font-bold text-amber-800">{prod.badge}</p>
                <div className="mt-1.5 flex items-start gap-2.5">
                  {resolved.imageUrl && (
                    <div className="h-14 w-14 shrink-0 rounded-lg border border-slate-200 bg-white p-1 flex items-center justify-center">
                      <img
                        src={resolved.imageUrl}
                        alt={prod.title}
                        loading="lazy"
                        className="h-full w-full object-contain"
                      />
                    </div>
                  )}
                  <div className="min-w-0">
                    <p className="font-display text-xs font-extrabold text-fxink leading-snug">
                      {prod.title}
                    </p>
                    {region === "ES" && resolved.live && resolved.priceDisplay && (
                      <div className="mt-1 flex flex-wrap items-center gap-1.5">
                        <span className="font-display text-xs font-extrabold text-[#9a3412]">
                          {resolved.priceDisplay}
                        </span>
                        {typeof resolved.savingsPercentage === "number" &&
                          resolved.savingsPercentage > 0 && (
                            <span className="rounded-full bg-emerald-600 px-1.5 py-0.5 text-[10px] font-extrabold text-white">
                              -{resolved.savingsPercentage}%
                            </span>
                          )}
                        {resolved.isOutOfStock ? (
                          <span className="text-[10px] font-bold text-amber-700">
                            Sin stock
                          </span>
                        ) : (
                          resolved.inStock && (
                            <span className="text-[10px] font-bold text-emerald-700">
                              ✓ En stock
                            </span>
                          )
                        )}
                      </div>
                    )}
                  </div>
                </div>
                <a
                  href={resolved.url}
                  target="_blank"
                  rel="nofollow sponsored noopener noreferrer"
                  onClick={() =>
                    onAmazonClick(prod, `sidebar-${idx}`, resolved.url)
                  }
                  className="mt-2.5 flex w-full items-center justify-center gap-1.5 rounded-lg bg-[#c2410c] px-3 py-2 text-xs font-extrabold text-white transition hover:bg-[#9a3412]"
                >
                  <span>Consultar precio en {shortStore}</span>
                  <span>→</span>
                </a>
              </div>
            );
          })}
        </div>
        <p className="mt-3 text-[10px] text-slate-500 leading-tight text-center">
          Afiliado oficial Amazon ({activeTag}).
          {region === "ES" && latestFetchedAt
            ? ` Actualizado: ${latestFetchedAt}.`
            : ""}
        </p>
      </div>
    );
  }

  // 5. SHOWCASE VARIANT (Full 3-product comparison grid)
  return (
    <section
      aria-label="Selección de marcos digitales con Wi-Fi recomendados en Amazon"
      className="my-12 rounded-3xl border-2 border-amber-400/80 bg-gradient-to-br from-[#17110d] via-[#0d1614] to-[#231109] p-6 sm:p-8 text-white shadow-xl"
    >
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-white/10 pb-5">
        <div>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-amber-400/20 px-3 py-1 text-xs font-extrabold text-amber-300">
            🖼️ Selección Oficial EligeTuMarco.com · Disponible en {storeName}
          </span>
          <h2 className="mt-2.5 font-display text-xl sm:text-2xl font-extrabold text-white">
            {sectionTitle}
          </h2>
          <p className="mt-1 text-xs sm:text-sm text-white/75">
            {sectionSubtitle}
          </p>
        </div>

        <div className="shrink-0 self-start sm:self-center flex flex-wrap items-center gap-2">
          {renderViewToggle(true)}
          <div className="rounded-xl bg-white/10 p-1 border border-white/15 text-xs">
            <div className="flex items-center gap-1">
              <button
                type="button"
                onClick={() => changeRegion("US")}
                className={`rounded-lg px-2.5 py-1.5 font-bold transition cursor-pointer ${
                  region === "US"
                    ? "bg-amber-400 text-slate-950 shadow-2xs"
                    : "text-white/75 hover:text-white"
                }`}
              >
                🇺🇸 Amazon.com
              </button>
              <button
                type="button"
                onClick={() => changeRegion("ES")}
                className={`rounded-lg px-2.5 py-1.5 font-bold transition cursor-pointer ${
                  region === "ES"
                    ? "bg-amber-400 text-slate-950 shadow-2xs"
                    : "text-white/75 hover:text-white"
                }`}
              >
                🇪🇸 Amazon.es
              </button>
            </div>
          </div>
        </div>
      </div>

      {viewMode === "table" ? (
        <ComparisonTableView
          items={products}
          region={region}
          shortStore={shortStore}
          dark={true}
          resolveProduct={resolveProduct}
          onAmazonClick={onAmazonClick}
        />
      ) : (
        <div className="mt-6 grid gap-5 md:grid-cols-3">
          {products.map((product, index) => {
            const resolved = resolveProduct(product);
            const isFeatured = index === 0;
            const prodVars = variationsByProd[product.id] || [];
            const selectedVar = selectedVariationByProd[product.id] || null;

            return (
              <div
                key={product.id + index}
                className={`flex flex-col justify-between rounded-2xl p-5 transition ${
                  isFeatured
                    ? "border-2 border-amber-400 bg-gradient-to-b from-amber-500/15 via-white/[0.06] to-white/[0.04] shadow-lg"
                    : "border border-white/15 bg-white/[0.05] hover:border-amber-400/50"
                }`}
              >
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <span
                      className={`inline-block rounded-full px-2.5 py-1 text-[11px] font-extrabold ${
                        isFeatured
                          ? "bg-amber-400 text-slate-950"
                          : "bg-white/10 text-amber-300"
                      }`}
                    >
                      {product.badge}
                    </span>
                  </div>

                  <div className="mt-3.5">
                    <ProductVisual
                      imageUrl={resolved.imageUrl}
                      alt={product.title}
                      categoryType={product.categoryType}
                      sizeClass="h-44 w-full"
                    />
                  </div>

                  <h3 className="mt-3.5 font-display text-base sm:text-lg font-extrabold text-white leading-snug">
                    {product.title}
                  </h3>

                  {region === "ES" && (
                    <LivePriceBlock resolved={resolved} dark={true} />
                  )}

                  {region === "ES" && prodVars.length > 1 && (
                    <VariationsSelector
                      variations={prodVars}
                      selectedAsin={
                        selectedVar?.asin || resolved.item?.asin || null
                      }
                      onSelect={(v) =>
                        setSelectedVariationByProd((prev) => ({
                          ...prev,
                          [product.id]: v,
                        }))
                      }
                      dark={true}
                    />
                  )}

                  {region === "ES" && resolved.isOutOfStock && (
                    <OutOfStockAlternatives
                      alternatives={resolved.alternatives}
                      dark={true}
                      onAlternativeClick={(alt) =>
                        onAlternativeClick(alt, `showcase-${index}`)
                      }
                    />
                  )}

                  <p className="mt-2 text-xs text-white/75 leading-relaxed">
                    {product.subtitle}
                  </p>

                  {product.specs && (
                    <div className="mt-3 rounded-xl bg-black/30 p-2.5 text-[11px] border border-white/10 space-y-1">
                      <div>
                        <span className="text-amber-300 font-bold">
                          📐 Pantalla:{" "}
                        </span>
                        <span className="text-white/90">
                          {product.specs.screenSize}
                        </span>
                      </div>
                      <div className="pt-1 border-t border-white/10">
                        <span className="text-emerald-300 font-bold">
                          👵 Configuración:{" "}
                        </span>
                        <span className="text-white/90">
                          {product.specs.setupEase}
                        </span>
                      </div>
                      <div className="pt-1 border-t border-white/10">
                        <span className="text-amber-300 font-bold">
                          ☁️ Almacenamiento:{" "}
                        </span>
                        <span className="text-white/90">
                          {product.specs.storageAndCost}
                        </span>
                      </div>
                      <div className="pt-1 border-t border-white/10">
                        <span className="text-emerald-300 font-bold">
                          👨‍👩‍👧‍👦 Familiares:{" "}
                        </span>
                        <span className="text-white/85">
                          {product.specs.familySharing}
                        </span>
                      </div>
                    </div>
                  )}

                  <ul className="mt-4 space-y-2 border-t border-white/10 pt-3.5 text-xs text-white/85">
                    {product.features.map((feat, idx) => (
                      <li key={idx} className="flex items-start gap-2">
                        <span className="mt-0.5 text-amber-400 font-bold">
                          ✓
                        </span>
                        <span>{feat}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="mt-5">
                  <a
                    href={resolved.url}
                    target="_blank"
                    rel="nofollow sponsored noopener noreferrer"
                    onClick={() =>
                      onAmazonClick(product, `showcase-${index}`, resolved.url)
                    }
                    className={`flex w-full items-center justify-center gap-2 rounded-xl px-4 py-3 text-xs sm:text-sm font-extrabold transition ${
                      isFeatured
                        ? "bg-gradient-to-r from-amber-400 to-amber-500 text-slate-950 hover:from-amber-300 hover:to-amber-400 shadow-md"
                        : "bg-white/15 text-white hover:bg-amber-400 hover:text-slate-950"
                    }`}
                  >
                    <span>{product.ctaLabel}</span>
                    <svg
                      className="h-4 w-4"
                      fill="none"
                      viewBox="0 0 24 24"
                      stroke="currentColor"
                      strokeWidth={2.5}
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        d="M13.5 6H5.25A2.25 2.25 0 003 8.25v10.5A2.25 2.25 0 005.25 21h10.5A2.25 2.25 0 0018 18.75V10.5m-10.5 6L21 3m0 0h-5.25M21 3v5.25"
                      />
                    </svg>
                  </a>
                </div>
              </div>
            );
          })}
        </div>
      )}

      <p className="mt-5 text-center text-[11px] text-white/55">
        En calidad de Afiliado de Amazon ({activeTag}), EligeTuMarco.com obtiene
        ingresos por las compras adscritas que cumplen los requisitos aplicables
        sin ningún sobrecoste para ti.
        {region === "ES" && latestFetchedAt
          ? ` Precios y disponibilidad en Amazon.es verificados el ${latestFetchedAt} (sujetos a cambios).`
          : ""}
      </p>
    </section>
  );
}
