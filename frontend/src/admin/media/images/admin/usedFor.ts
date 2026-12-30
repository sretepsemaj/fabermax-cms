// "Used for": the plain name of an image's media role, where on the site it is meant to go.
// A gallery piece (media_image) gets a gallery page, a category and piece details.
export const GALLERY_ROLE = 'media_image';

const USED_FOR: Record<string, string> = {
	media_image: 'Gallery piece',
	home_image: 'Home page',
	content_image: 'A page',
	contact_image: 'Contact page',
};

export function usedForLabel(role: string): string {
	return USED_FOR[role] ?? role.replace(/[-_]+/g, ' ').replace(/\b\w/g, (char) => char.toUpperCase());
}

/** The roles to offer, gallery piece first; the site profile may name its own. */
export function usedForOptions(profileRoles: string[], current = ''): string[] {
	const roles = profileRoles.length ? profileRoles : Object.keys(USED_FOR);
	return [...new Set([GALLERY_ROLE, ...roles, current].map((role) => role.trim()).filter(Boolean))];
}
