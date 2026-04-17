export function headerNavHeaderHeightToCssValue(preset: unknown): string {
	if (preset === 'compact') return '56px';
	if (preset === 'tall') return '88px';
	return '72px';
}

export function headerNavLinkSpacingToCssGap(preset: unknown): string {
	if (preset === 'tight') return '12px';
	if (preset === 'wide') return '32px';
	return '20px';
}

export function headerNavFontSizeToCssValue(preset: unknown): string {
	if (preset === 'sm') return '0.875rem';
	if (preset === 'lg') return '1.125rem';
	if (preset === 'xlg') return '1.725rem';
	return '1rem';
}

export function headerNavFontWeightToCssValue(preset: unknown): string {
	if (preset === 'medium') return '500';
	if (preset === 'semibold') return '600';
	return '400';
}
