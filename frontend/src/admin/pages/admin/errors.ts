// Turns a failed admin page request into something to show the owner.
// apiFetch converts the API error envelope into an Error carrying the
// envelope's code and message (see lib/api.ts).

const PAGE_ERROR_KEYS: Record<string, string> = {
	ADMIN_PAGE_PATH_EXISTS: 'admin.actions.pages.update.path_exists',
	ADMIN_PAGE_ROOT_RESERVED: 'admin.actions.pages.update.root_reserved',
};

/** Translation key for a known page error code, or null. */
export function pageErrorKey(error: unknown): string | null {
	const code = error && typeof error === 'object' && 'code' in error ? (error as { code?: unknown }).code : undefined;
	return typeof code === 'string' ? PAGE_ERROR_KEYS[code] ?? null : null;
}

/** The API's own message, for errors without a translation key. */
export function pageErrorMessage(error: unknown): string {
	return error instanceof Error ? error.message.trim() : '';
}
