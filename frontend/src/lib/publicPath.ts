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

export function withBasePath(path: string | null | undefined): string {
	const value = String(path || '').trim();
	if (!value || isExternalOrSpecial(value)) return value;
	const [pathname, suffix] = splitSuffix(value);
	if (pathname === BASE_PATH || pathname.startsWith(`${BASE_PATH}/`)) return value;
	return `${BASE_PATH}/${pathname.replace(/^\/+/, '')}${suffix}`;
}

export function withoutBasePath(path: string | null | undefined): string {
	const value = String(path || '').trim() || '/';
	if (!BASE_PATH || isExternalOrSpecial(value)) return value;
	const [pathname, suffix] = splitSuffix(value);
	if (pathname === BASE_PATH) return `/${suffix}`;
	if (pathname.startsWith(`${BASE_PATH}/`)) return `${pathname.slice(BASE_PATH.length)}${suffix}`;
	return value;
}
