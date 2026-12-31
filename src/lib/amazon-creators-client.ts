import { AMAZON_TAG_ES } from "@/lib/amazon";

export const AMAZON_PRODUCTS_ENDPOINT =
  "https://ehwjvuhbimqakvzqbvvg.supabase.co/functions/v1/amazon-products";

const ASIN_RE = /^[A-Z0-9]{10}$/;
const CACHE_TTL_MS = 10 * 60 * 1000;

export interface AmazonCreatorsItem {
  asin: string;
  country: string;
  partner_tag: string;
  marketplace: string;
  title: string | null;
  detail_page_url: string | null;
  image_large_url: string | null;
  image_medium_url: string | null;
  price_amount: number | null;
  price_currency: string | null;
  price_display: string | null;
  savings_amount: number | null;
  savings_percentage: number | null;
  list_price_display: string | null;
  availability_type: string | null;
  availability_message: string | null;
  is_buy_box_winner: boolean | null;
  merchant_name: string | null;
  in_stock: boolean;
  is_out_of_stock: boolean;
  fetched_at: string;
  expires_at?: string;
}

export interface AmazonCreatorsVariation {
  asin: string;
  title: string | null;
  label: string;
  attributes: Record<string, string>;
  detail_page_url: string;
  image_url: string | null;
  price_amount: number | null;
  price_display: string | null;
  savings_percentage: number | null;
  list_price_display: string | null;
  in_stock: boolean;
  is_out_of_stock: boolean;
}

export interface AmazonBundleRequest {
  asins?: string[];
  search_queries?: string[];
  variation_asin?: string;
}

export interface AmazonBundleResponse {
  ok: boolean;
  live: boolean;
  country: "ES";
  partner_tag: string;
  reason?: string;
  items: Record<string, AmazonCreatorsItem>;
  searches: Record<string, AmazonCreatorsItem[]>;
  dimensions: string[];
  variations: AmazonCreatorsVariation[];
}

export interface AmazonVariationsResponse {
  ok: boolean;
  live: boolean;
  asin: string;
  dimensions: string[];
  variations: AmazonCreatorsVariation[];
}

interface CacheEntry<T> {
  value: T;
  expiresAt: number;
}

const bundleCache = new Map<string, CacheEntry<AmazonBundleResponse>>();
const bundleInflight = new Map<string, Promise<AmazonBundleResponse>>();

const itemCache = new Map<string, CacheEntry<AmazonCreatorsItem>>();
const searchCache = new Map<string, CacheEntry<AmazonCreatorsItem[]>>();
const variationsCache = new Map<string, CacheEntry<AmazonVariationsResponse>>();
const variationsInflight = new Map<string, Promise<AmazonVariationsResponse>>();

function emptyBundle(reason?: string): AmazonBundleResponse {
  return {
    ok: false,
    live: false,
    country: "ES",
    partner_tag: AMAZON_TAG_ES,
    reason,
    items: {},
    searches: {},
    dimensions: [],
    variations: [],
  };
}

function normalizeAsins(asins?: string[]): string[] {
  if (!Array.isArray(asins)) return [];
  return Array.from(
    new Set(
      asins
        .map((a) => String(a || "").trim().toUpperCase())
        .filter((a) => ASIN_RE.test(a))
    )
  ).slice(0, 10);
}

function normalizeQueries(queries?: string[]): string[] {
  if (!Array.isArray(queries)) return [];
  return Array.from(
    new Set(
      queries
        .map((q) => String(q || "").trim())
        .filter((q) => q.length > 0)
    )
  ).slice(0, 6);
}

function buildBundleCacheKey(
  asins: string[],
  searchQueries: string[],
  variationAsin: string
): string {
  return JSON.stringify({
    a: [...asins].sort(),
    q: [...searchQueries].sort(),
    v: variationAsin,
  });
}

function getFresh<T>(map: Map<string, CacheEntry<T>>, key: string): T | null {
  const entry = map.get(key);
  if (!entry) return null;
  if (entry.expiresAt <= Date.now()) {
    map.delete(key);
    return null;
  }
  return entry.value;
}

/**
 * Fetches an Amazon Creators API ES bundle (GetItems + SearchItems + GetVariations)
 * with in-memory TTL caching and concurrent request deduplication.
 */
export async function fetchAmazonBundleES(
  req: AmazonBundleRequest
): Promise<AmazonBundleResponse> {
  const asins = normalizeAsins(req.asins);
  const searchQueries = normalizeQueries(req.search_queries);
  const variationAsinRaw = String(req.variation_asin || "")
    .trim()
    .toUpperCase();
  const variationAsin = ASIN_RE.test(variationAsinRaw) ? variationAsinRaw : "";

  if (asins.length === 0 && searchQueries.length === 0 && !variationAsin) {
    return emptyBundle("empty_request");
  }

  const cacheKey = buildBundleCacheKey(asins, searchQueries, variationAsin);
  const cachedBundle = getFresh(bundleCache, cacheKey);
  if (cachedBundle) return cachedBundle;

  // Assemble from granular caches if every requested part is already warm
  const cachedItems: Record<string, AmazonCreatorsItem> = {};
  const missingAsins: string[] = [];
  for (const asin of asins) {
    const hit = getFresh(itemCache, asin);
    if (hit) cachedItems[asin] = hit;
    else missingAsins.push(asin);
  }

  const cachedSearches: Record<string, AmazonCreatorsItem[]> = {};
  const missingQueries: string[] = [];
  for (const q of searchQueries) {
    const hit = getFresh(searchCache, q);
    if (hit) cachedSearches[q] = hit;
    else missingQueries.push(q);
  }

  const cachedVar = variationAsin
    ? getFresh(variationsCache, variationAsin)
    : null;
  const needVar = Boolean(variationAsin && !cachedVar);

  if (missingAsins.length === 0 && missingQueries.length === 0 && !needVar) {
    const assembled: AmazonBundleResponse = {
      ok: true,
      live:
        Object.keys(cachedItems).length > 0 ||
        Object.values(cachedSearches).some((arr) => arr.length > 0) ||
        Boolean(cachedVar && cachedVar.variations.length > 0),
      country: "ES",
      partner_tag: AMAZON_TAG_ES,
      items: cachedItems,
      searches: cachedSearches,
      dimensions: cachedVar?.dimensions || [],
      variations: cachedVar?.variations || [],
    };
    bundleCache.set(cacheKey, {
      value: assembled,
      expiresAt: Date.now() + CACHE_TTL_MS,
    });
    return assembled;
  }

  const inflight = bundleInflight.get(cacheKey);
  if (inflight) return inflight;

  const promise = (async (): Promise<AmazonBundleResponse> => {
    try {
      const res = await fetch(AMAZON_PRODUCTS_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          action: "bundle",
          country: "ES",
          partner_tag: AMAZON_TAG_ES,
          asins: missingAsins,
          search_queries: missingQueries.slice(0, 6),
          variation_asin: needVar ? variationAsin : undefined,
        }),
      });

      if (!res.ok) {
        return emptyBundle(`http_${res.status}`);
      }

      const data = (await res.json().catch(() => null)) as Partial<AmazonBundleResponse> | null;
      if (!data || data.ok !== true) {
        return emptyBundle(data?.reason || "invalid_response");
      }

      const expiresAt = Date.now() + CACHE_TTL_MS;
      const mergedItems: Record<string, AmazonCreatorsItem> = {
        ...cachedItems,
        ...(data.items && typeof data.items === "object" ? data.items : {}),
      };
      for (const [asin, item] of Object.entries(mergedItems)) {
        if (item && item.asin) {
          itemCache.set(asin.toUpperCase(), { value: item, expiresAt });
        }
      }

      const mergedSearches: Record<string, AmazonCreatorsItem[]> = {
        ...cachedSearches,
        ...(data.searches && typeof data.searches === "object"
          ? data.searches
          : {}),
      };
      for (const [q, list] of Object.entries(mergedSearches)) {
        if (Array.isArray(list)) {
          searchCache.set(q, { value: list, expiresAt });
          for (const item of list) {
            if (item && item.asin) {
              itemCache.set(item.asin.toUpperCase(), {
                value: item,
                expiresAt,
              });
            }
          }
        }
      }

      const variations = needVar
        ? Array.isArray(data.variations)
          ? data.variations
          : []
        : cachedVar?.variations || [];
      const dimensions = needVar
        ? Array.isArray(data.dimensions)
          ? data.dimensions
          : []
        : cachedVar?.dimensions || [];

      if (variationAsin && needVar) {
        variationsCache.set(variationAsin, {
          value: {
            ok: true,
            live: variations.length > 0,
            asin: variationAsin,
            dimensions,
            variations,
          },
          expiresAt,
        });
      }

      const live =
        Boolean(data.live) ||
        Object.keys(mergedItems).length > 0 ||
        Object.values(mergedSearches).some((arr) => arr.length > 0) ||
        variations.length > 0;

      const finalResponse: AmazonBundleResponse = {
        ok: true,
        live,
        country: "ES",
        partner_tag: AMAZON_TAG_ES,
        reason: data.reason,
        items: mergedItems,
        searches: mergedSearches,
        dimensions,
        variations,
      };

      bundleCache.set(cacheKey, { value: finalResponse, expiresAt });
      return finalResponse;
    } catch {
      return emptyBundle("network_error");
    } finally {
      bundleInflight.delete(cacheKey);
    }
  })();

  bundleInflight.set(cacheKey, promise);
  return promise;
}

/**
 * Fetches GetVariations for a resolved ES ASIN (sizes 10.1"/15.6", wood/black/white frames)
 * with deduplication and in-memory cache.
 */
export async function fetchAmazonVariationsES(
  asinRaw: string
): Promise<AmazonVariationsResponse> {
  const asin = String(asinRaw || "").trim().toUpperCase();
  if (!ASIN_RE.test(asin)) {
    return { ok: false, live: false, asin, dimensions: [], variations: [] };
  }

  const cached = getFresh(variationsCache, asin);
  if (cached) return cached;

  const inflight = variationsInflight.get(asin);
  if (inflight) return inflight;

  const promise = (async (): Promise<AmazonVariationsResponse> => {
    try {
      const res = await fetch(AMAZON_PRODUCTS_ENDPOINT, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          action: "bundle",
          country: "ES",
          partner_tag: AMAZON_TAG_ES,
          variation_asin: asin,
        }),
      });
      if (!res.ok) {
        return { ok: false, live: false, asin, dimensions: [], variations: [] };
      }
      const data = (await res.json().catch(() => null)) as Partial<AmazonBundleResponse> | null;
      const variations = Array.isArray(data?.variations) ? data.variations : [];
      const dimensions = Array.isArray(data?.dimensions) ? data.dimensions : [];
      const result: AmazonVariationsResponse = {
        ok: Boolean(data?.ok),
        live: variations.length > 0,
        asin,
        dimensions,
        variations,
      };
      variationsCache.set(asin, {
        value: result,
        expiresAt: Date.now() + CACHE_TTL_MS,
      });
      return result;
    } catch {
      return { ok: false, live: false, asin, dimensions: [], variations: [] };
    } finally {
      variationsInflight.delete(asin);
    }
  })();

  variationsInflight.set(asin, promise);
  return promise;
}

export function formatAmazonFetchedAt(iso?: string | null): string | null {
  if (!iso) return null;
  try {
    const d = new Date(iso);
    if (Number.isNaN(d.getTime())) return null;
    return new Intl.DateTimeFormat("es-ES", {
      day: "2-digit",
      month: "2-digit",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    }).format(d);
  } catch {
    return null;
  }
}

export function ensureEsPartnerTag(url: string | null | undefined, fallback: string): string {
  if (!url) return fallback;
  try {
    const parsed = new URL(url);
    parsed.searchParams.set("tag", AMAZON_TAG_ES);
    return parsed.toString();
  } catch {
    return fallback;
  }
}
