import type { OrionSiteSummary } from '../../../../core/workflow/siteSettings';
import { brandingCard } from './branding';
import { typographyCard } from './typography';
import type { SiteSettingsCard } from './types';

const siteSettingsCards: SiteSettingsCard[] = [
	brandingCard,
	typographyCard,
];

export function getSiteSettingsCard(cardKey?: string | null): SiteSettingsCard {
	return siteSettingsCards.find((card) => card.cardKey === cardKey) || brandingCard;
}

export function getSiteSettingsCardForSummary(summary: OrionSiteSummary | null): SiteSettingsCard | null {
	return siteSettingsCards.find((card) => card.isSummary(summary)) || null;
}
