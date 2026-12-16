const BASE_PATH = normalizeBasePath(import.meta.env.BASE_URL || '/');

function normalizeBasePath(value: string): string {
	const trimmed = String(value || '/').trim();
	if (!trimmed || trimmed === '/') return '';
	return `/${trimmed.replace(/^\/+|\/+$/g, '')}`;
}

function isExternalOrSpecial(value: string): boolean {
	return /^(?:[a-z][a-z0-9+.-]*:|\/\/|#|\?)/i.test(value);
}

function splitSuffix(value: string): [string, string] {
	const boundary = value.search(/[?#]/);
	return boundary < 0 ? [value, ''] : [value.slice(0, boundary), value.slice(boundary)];
}

// Raw CMS paths are site-relative, even when their first segment matches the base.
export function fromSitePath(path: string | null | undefined): string {
	const value = String(path || '').trim();
	if (!value || isExternalOrSpecial(value)) return value;
	return `${BASE_PATH}/${value.replace(/^\/+/, '')}`;
}

// Idempotent handling for paths that may already be deployment-prefixed.
// Use fromSitePath instead when the input is known to be a raw CMS path.
export function withBasePath(path: string | null | undefined): string {
	const value = String(path || '').trim();
	if (!value || isExternalOrSpecial(value)) return value;
	const [pathname] = splitSuffix(value);
	if (pathname === BASE_PATH || pathname.startsWith(`${BASE_PATH}/`)) return value;
	return fromSitePath(value);
}

export function withoutBasePath(path: string | null | undefined): string {
	const value = String(path || '').trim() || '/';
	if (!BASE_PATH || isExternalOrSpecial(value)) return value;
	const [pathname, suffix] = splitSuffix(value);
	if (pathname === BASE_PATH) return `/${suffix}`;
	if (pathname.startsWith(`${BASE_PATH}/`)) return `${pathname.slice(BASE_PATH.length)}${suffix}`;
	return value;
}
