export type ApiError = Error & {
	status?: number;
	detail?: unknown;
};

type ApiFetchOptions = RequestInit & {
	apiBaseUrl?: string;
	parseAs?: "json" | "text" | "none";
};

export function normalizeApiBase(apiBase: string): string {
	const trimmed = String(apiBase || '').trim();
	if (!trimmed) return '';
	if (trimmed.startsWith('/')) return trimmed;

	const base = trimmed.endsWith('/') ? trimmed : `${trimmed}/`;
	if (base.endsWith('/api/') || base.endsWith('/api')) return base;
	try {
		return new URL('api/', base).toString();
	} catch {
		return '';
	}
}

export function resolveApiBaseUrl(explicit: string | undefined): string {
	if (explicit) return explicit;

	if (import.meta.env.SSR) {
		const fromRuntime =
			(typeof process !== 'undefined' && process.env && (process.env.API_BASE_URL || process.env.API_PROXY_TARGET))
				? (process.env.API_BASE_URL || process.env.API_PROXY_TARGET)
				: undefined;

		if (typeof fromRuntime === 'string' && fromRuntime.trim()) {
			const normalized = normalizeApiBase(fromRuntime);
			if (normalized) return normalized;
		}
	}

	const fromPublic = import.meta.env.PUBLIC_API_BASE_URL;
	if (!fromPublic) return "/api";
	return fromPublic;
}

function joinUrl(base: string, path: string): string {
	const b = base.endsWith("/") ? base : `${base}/`;
	const p = path.startsWith("/") ? path.slice(1) : path;
	return `${b}${p}`;
}

async function parseErrorDetail(res: Response): Promise<unknown> {
	const contentType = res.headers.get("content-type") || "";

	try {
		if (contentType.includes("application/json")) return await res.json();
		return await res.text();
	} catch {
		return undefined;
	}
}

export async function apiFetch<T = unknown>(
	path: string,
	options: ApiFetchOptions = {},
): Promise<T> {
	const apiBaseUrl = resolveApiBaseUrl(options.apiBaseUrl);
	const url = joinUrl(apiBaseUrl, path);

	const res = await fetch(url, {
		...options,
		credentials: options.credentials ?? "include",
		body: options.body ?? undefined,
	});

	if (!res.ok) {
		const err: ApiError = new Error(`Request failed (${res.status})`);
		err.status = res.status;
		err.detail = await parseErrorDetail(res);
		throw err;
	}

	const parseAs = options.parseAs ?? "json";
	if (parseAs === "none") return undefined as T;
	if (parseAs === "text") return (await res.text()) as T;
	return (await res.json()) as T;
}