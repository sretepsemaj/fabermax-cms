/** Normalize the optional identity settings without borrowing SEO copy. */
export function normalizeIdentitySettings(identity: { page_design?: unknown; tagline?: unknown }) {
	return {
		page_design: identity.page_design === 'picture_first' ? 'picture_first' as const : 'classic' as const,
		tagline: typeof identity.tagline === 'string' ? identity.tagline.trim() || null : null,
	};
}

export function parseIdentitySettings(form: FormData) {
	return normalizeIdentitySettings({ page_design: form.get('page_design'), tagline: form.get('tagline') });
}
