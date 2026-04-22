import type { HeaderNavSettings } from '../core/types';
import {
	headerNavBorderThicknessToCssValue,
	headerNavBrandFontSizeToCssValue,
	headerNavBrandGapToCssValue,
	headerNavFontSizeToCssValue,
	headerNavFontWeightToCssValue,
	headerNavHeaderHeightToCssValue,
	headerNavLetterSpacingToCssValue,
	headerNavLinkSpacingToCssGap,
	headerNavLogoHeightToCssValue,
} from '../core/presets';

function asNonEmptyString(v: unknown): string | undefined {
	if (typeof v !== 'string') return undefined;
	const s = v.trim();
	return s.length ? s : undefined;
}

export type HeaderNavStyleSet = {
	headerStyle: Record<string, string | undefined | null>;
	containerStyle: Record<string, string | undefined | null>;
	brandStyle: Record<string, string | undefined | null>;
	logoStyle: Record<string, string | undefined | null>;
	navStyle: Record<string, string | undefined | null>;
	linkListStyle: Record<string, string | undefined | null>;
	linkStyle: Record<string, string | undefined | null>;
};

function resolveContainerMaxWidth(contentWidth: HeaderNavSettings['contentWidth'] | undefined): string {
	if (contentWidth === 'full') return '100%';
	if (contentWidth === 'wide') return '90rem';
	return '72rem';
}

function resolveContainerPadding(contentWidth: HeaderNavSettings['contentWidth'] | undefined): string {
	if (contentWidth === 'full') return '0 1.5rem';
	return '0 1rem';
}

export function deriveHeaderNavStyles(settings: HeaderNavSettings | null): HeaderNavStyleSet {
	const headerHeight = headerNavHeaderHeightToCssValue(settings?.headerHeight);

	const navFontFamily = asNonEmptyString(settings?.navFontFamily);
	const navFontSize = headerNavFontSizeToCssValue(settings?.navFontSize);
	const navFontWeight = headerNavFontWeightToCssValue(settings?.navFontWeight);
	const navLetterSpacing = headerNavLetterSpacingToCssValue(settings?.navLetterSpacing);

	const brandFontSize = headerNavBrandFontSizeToCssValue(settings?.brandFontSize);
	const brandFontWeight = headerNavFontWeightToCssValue(settings?.brandFontWeight);
	const brandLetterSpacing = headerNavLetterSpacingToCssValue(settings?.brandLetterSpacing);
	const brandGap = headerNavBrandGapToCssValue(settings?.brandGap);
	const logoHeight = headerNavLogoHeightToCssValue(settings?.brandMaxLogoHeight);

	const navFontColor = asNonEmptyString(settings?.navFontColor);
	const brandFontColor = asNonEmptyString(settings?.brandFontColor);
	const borderColor = asNonEmptyString(settings?.borderColor);
	const borderThickness = headerNavBorderThicknessToCssValue(settings?.borderThickness);

	const navTextTransform =
		settings?.navTextTransform === 'uppercase' ? 'uppercase' : undefined;

	const borderBottom =
		settings?.showBottomBorder && borderColor && borderThickness !== '0px'
			? `${borderThickness} solid ${borderColor}`
			: undefined;

	return {

		headerStyle: {
			'--header-nav-height': headerHeight,
			'--header-nav-brand-gap': brandGap,
			'background-color': asNonEmptyString(settings?.backgroundColor) ?? '#ffffff',
			'border-bottom': borderBottom,
			'min-height': 'var(--header-nav-height)',
			width: '100%',
			display: 'flex',
			'align-items': 'center',
		},

		containerStyle: {
			'max-width': resolveContainerMaxWidth(settings?.contentWidth),
			padding: resolveContainerPadding(settings?.contentWidth),
			width: '100%',
			height: '100%',
			margin: '0 auto',
			display: 'flex',
			'flex-direction': 'column',
			'justify-content': 'center',
		},

		brandStyle: {
			color: brandFontColor,
			'font-size': brandFontSize,
			'font-weight': brandFontWeight,
			'letter-spacing': brandLetterSpacing,
			'line-height': '1.1',
		},

		logoStyle: {
			'max-height': `calc(var(--header-nav-height) - 0.75rem)`,
			height: 'auto',
			width: 'auto',
		},

		navStyle: {
			'font-family': navFontFamily,
			'min-width': '0',
		},

		linkListStyle: {
			display: 'flex',
			gap: headerNavLinkSpacingToCssGap(settings?.linkSpacing),
			margin: '0',
			padding: '0',
			'list-style': 'none',
			'align-items': 'center',
		},

		linkStyle: {
			color: navFontColor,
			'font-family': navFontFamily,
			'font-size': navFontSize,
			'font-weight': navFontWeight,
			'letter-spacing': navLetterSpacing,
			'text-transform': navTextTransform,
			'text-decoration': 'none',
		},
	};
}