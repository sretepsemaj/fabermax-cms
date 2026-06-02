import type { OrionSiteSummary } from '../../../../core/workflow/siteConfig';
import { brandingCard } from './branding';
import { themeCard } from './theme';
import { typographyCard } from './typography';
import type { siteConfigCard } from './types';

const siteConfigCards: siteConfigCard[] = [
	brandingCard,
	typographyCard,
	themeCard,
];

export function getsiteConfigCard(cardKey?: string | null): siteConfigCard {
	return siteConfigCards.find((card) => card.cardKey === cardKey) || brandingCard;
}

export function getsiteConfigCardByKey(cardKey?: string | null): siteConfigCard | null {
	return siteConfigCards.find((card) => card.cardKey === cardKey) || null;
}

export function getsiteConfigCardForSummary(summary: OrionSiteSummary | null): siteConfigCard | null {
	return siteConfigCards.find((card) => card.isSummary(summary)) || null;
}
