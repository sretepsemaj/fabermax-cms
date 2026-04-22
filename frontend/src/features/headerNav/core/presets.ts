// HEADER HEIGHT

export function headerNavHeaderHeightToCssValue(preset: unknown): string {
	if (preset === 'compact') return '56px';
	if (preset === 'tall') return '88px';
	if (preset === 'xtall') return '104px';
	return '72px'; // standard
}

// LINK SPACING (nav gap)

export function headerNavLinkSpacingToCssGap(preset: unknown): string {
	if (preset === 'tight') return '12px';
	if (preset === 'wide') return '32px';
	return '20px'; // normal
}

// FONT SIZE (shared nav usage)

export function headerNavFontSizeToCssValue(preset: unknown): string {
	if (preset === 'sm') return '0.875rem';
	if (preset === 'lg') return '1.125rem';
	return '1rem'; // md
}

// BRAND FONT SIZE (separate scale)

export function headerNavBrandFontSizeToCssValue(preset: unknown): string {
	if (preset === 'sm') return '1rem';
	if (preset === 'lg') return '1.5rem';
	if (preset === 'xl') return '1.75rem';
	return '1.25rem'; // md
}

// FONT WEIGHT

export function headerNavFontWeightToCssValue(preset: unknown): string {
	if (preset === 'medium') return '500';
	if (preset === 'semibold') return '600';
	if (preset === 'bold') return '700';
	return '400'; // normal
}

// LETTER SPACING

export function headerNavLetterSpacingToCssValue(preset: unknown): string {
	if (preset === 'narrow') return '-0.01em';
	if (preset === 'wide') return '0.08em';
	return '0em'; // normal
}

// BRAND GAP (logo + text spacing)

export function headerNavBrandGapToCssValue(preset: unknown): string {
	if (preset === 'tight') return '6px';
	if (preset === 'wide') return '16px';
	return '10px'; // normal
}

// LOGO HEIGHT

export function headerNavLogoHeightToCssValue(preset: unknown): string {
	if (preset === 'sm') return '28px';
	if (preset === 'lg') return '48px';
	return '36px'; // md
}

// BORDER THICKNESS

export function headerNavBorderThicknessToCssValue(preset: unknown): string {
	if (preset === 'none') return '0px';
	if (preset === 'medium') return '2px';
	if (preset === 'thick') return '3px';
	return '1px'; // thin
}