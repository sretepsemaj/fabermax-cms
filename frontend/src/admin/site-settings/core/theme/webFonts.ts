// Preserve existing web-font support without fetching unused families on every
// page. The built-in system/Georgia stacks need no third-party font requests.
const WEB_FONTS = [
	['Montserrat', 'https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap'],
	['Roboto', 'https://fonts.googleapis.com/css2?family=Roboto:ital,wght@0,100..900;1,100..900&display=swap'],
	['Namdhinggo', 'https://fonts.googleapis.com/css2?family=Namdhinggo:wght@400;500;600;700;800&display=swap'],
	['Rubik Storm', 'https://fonts.googleapis.com/css2?family=Rubik+Storm&display=swap'],
	// The Gallery & Jeweler look: a fine serif for headings, a clean geometric sans for words and menus.
	['Cormorant Garamond', 'https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&display=swap'],
	['Jost', 'https://fonts.googleapis.com/css2?family=Jost:wght@400;500;600&display=swap'],
] as const;

export function selectedWebFontStylesheets(fonts: { primary: string; brand: string; nav: string; heading?: string }): string[] {
	const families = Object.values(fonts).flatMap((stack) => stack.split(',').map((name) => name.trim().replace(/^['"]|['"]$/g, '').toLowerCase()));
	return WEB_FONTS.filter(([family]) => families.includes(family.toLowerCase())).map(([, href]) => href);
}
