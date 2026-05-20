import type { OrionSummary, OrionWorkflowState } from './types';

export function defaultWorkflowState(): OrionWorkflowState {
	return {
		step: 'collecting',
		summary: null,
	};
}

function includesAny(text: string, words: string[]): boolean {
	return words.some((word) => text.includes(word));
}

function detectSiteType(text: string): string {
	if (includesAny(text, ['artist', 'art', 'portfolio', 'jewelry', 'jewellery', 'maker'])) {
		return 'Artist portfolio';
	}
	if (includesAny(text, ['photography', 'photographer', 'photos', 'portraits'])) {
		return 'Photography portfolio';
	}
	if (includesAny(text, ['business', 'company', 'service', 'services'])) {
		return 'Business website';
	}
	return '';
}

function detectWork(text: string): string {
	if (includesAny(text, ['jewelry', 'jewellery'])) return 'Jewelry';
	if (includesAny(text, ['painting', 'paintings'])) return 'Paintings';
	if (includesAny(text, ['sculpture', 'sculptures'])) return 'Sculpture';
	if (includesAny(text, ['photography', 'photos', 'portraits'])) return 'Photography';
	if (includesAny(text, ['service', 'services'])) return 'Services';
	return '';
}

function detectAudience(text: string): string {
	if (includesAny(text, ['customer', 'customers', 'client', 'clients', 'buyer', 'buyers'])) {
		return 'Potential customers';
	}
	if (includesAny(text, ['collector', 'collectors'])) return 'Collectors';
	if (includesAny(text, ['family', 'families', 'parents'])) return 'Families';
	return '';
}

function detectTone(text: string): string {
	const tones = [
		'warm',
		'simple',
		'professional',
		'elegant',
		'playful',
		'luxury',
		'minimal',
		'friendly',
		'bold',
		'calm',
	].filter((tone) => text.includes(tone));

	return tones.join(', ');
}

export function buildLocalSummary(input: string): OrionSummary {
	const text = input.toLowerCase();
	const summary: OrionSummary = {
		site_type: detectSiteType(text),
		work: detectWork(text),
		audience: detectAudience(text),
		tone: detectTone(text),
		missing_fields: [],
	};

	if (!summary.site_type) summary.missing_fields.push('site type');
	if (!summary.work) summary.missing_fields.push('work');
	if (!summary.audience) summary.missing_fields.push('audience');
	if (!summary.tone) summary.missing_fields.push('tone');

	return summary;
}
