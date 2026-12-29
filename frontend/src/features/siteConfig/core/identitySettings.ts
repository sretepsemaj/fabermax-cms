/** Normalize the optional identity settings without borrowing SEO copy. */
export function normalizeIdentitySettings(identity: { page_design?: unknown; tagline?: unknown; look?: unknown }) {
	return {
		look: identity.look === 'own' ? 'own' as const : 'picture_first' as const,
		page_design: 'picture_first' as const,
		tagline: typeof identity.tagline === 'string' ? identity.tagline.trim() || null : null,
	};
}

export function parseIdentitySettings(form: FormData) {
	const { look, ...identity } = normalizeIdentitySettings({ tagline: form.get('tagline'), look: form.get('look') });
	return { ...identity, ...(form.has('look') ? { look } : {}) };
}
