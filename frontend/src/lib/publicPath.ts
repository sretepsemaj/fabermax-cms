const BASE_PATH = normalizeBasePath(import.meta.env.BASE_URL || '/');

function normalizeBasePath(value: string): string {
	const trimmed = String(value || '/').trim();
	if (!trimmed || trimmed === '/') return '';
	return `/${trimmed.replace(/^\/+|\/+$/g, '')}`;
}

function isExternalOrSpecial(value: string): boolean {
	return /^(?:[a-z][a-z0-9+.-]*:|#)/i.test(value);
}

export function withBasePath(path: string | null | undefined): string {
	const value = String(path || '').trim();
	if (!value || !BASE_PATH || isExternalOrSpecial(value)) return value;
	if (value === '/') return `${BASE_PATH}/`;
	if (value === BASE_PATH || value.startsWith(`${BASE_PATH}/`)) return value;
	if (value.startsWith('/')) return `${BASE_PATH}${value}`;
	return `${BASE_PATH}/${value.replace(/^\/+/, '')}`;
}

export function withoutBasePath(path: string | null | undefined): string {
	const value = String(path || '').trim() || '/';
	if (!BASE_PATH) return value;
	if (value === BASE_PATH) return '/';
	if (value.startsWith(`${BASE_PATH}/`)) return value.slice(BASE_PATH.length) || '/';
	return value;
}
