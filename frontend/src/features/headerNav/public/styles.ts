import type { HeaderNavSettings } from '../core/types';
import {
	headerNavFontSizeToCssValue,
	headerNavFontWeightToCssValue,
	headerNavHeaderHeightToCssValue,
	headerNavLinkSpacingToCssGap,
} from '../core/presets';

function asNonEmptyString(v: unknown): string | undefined {
	if (typeof v !== 'string') return undefined;
	const s = v.trim();
	return s.length ? s : undefined;
}

export type HeaderNavStyleSet = {
	headerStyle: Record<string, string | undefined | null>;
	brandStyle: Record<string, string | undefined | null>;
	linkListStyle: Record<string, string | undefined | null>;
	linkStyle: Record<string, string | undefined | null>;
	ctaStyle: Record<string, string | undefined | null>;
};

export function deriveHeaderNavStyles(settings: HeaderNavSettings | null): HeaderNavStyleSet {
	const textColor = asNonEmptyString(settings?.textColor);
	const fontFamily = asNonEmptyString(settings?.navFontFamily);
	const fontSize = headerNavFontSizeToCssValue(settings?.navFontSize);
	const brandFontSize = headerNavFontSizeToCssValue(settings?.brandFontSize ?? settings?.navFontSize);
	const fontWeight = headerNavFontWeightToCssValue(settings?.navFontWeight);

	const sharedTextStyle = {
		color: textColor,
		'font-family': fontFamily,
		'font-size': fontSize,
		'font-weight': fontWeight,
	};

	return {
		headerStyle: {
			'background-color': asNonEmptyString(settings?.backgroundColor),
			color: textColor,
			'border-bottom': asNonEmptyString(settings?.borderColor) ? `1px solid ${settings?.borderColor}` : undefined,
			height: headerNavHeaderHeightToCssValue(settings?.headerHeight),
		},
		brandStyle: {
			...sharedTextStyle,
			'font-size': brandFontSize,
		},
		linkListStyle: {
			gap: headerNavLinkSpacingToCssGap(settings?.linkSpacing),
		},
		linkStyle: {
			...sharedTextStyle,
		},
		ctaStyle: {
			...sharedTextStyle,
			'background-color': asNonEmptyString(settings?.ctaBackgroundColor) ?? '#111827',
			color: asNonEmptyString(settings?.ctaTextColor) ?? '#ffffff',
		},
	};
}
