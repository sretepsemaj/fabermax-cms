import type { HomeTextAlignment } from './schema/types';

export type HomeLayoutOption = {
	value: HomeTextAlignment;
	label: string;
	description: string;
};

export const HOME_TEXT_ALIGNMENT_OPTIONS: HomeLayoutOption[] = [
	{
		value: 'left',
		label: 'Left',
		description: 'Hero copy starts from the left edge.',
	},
	{
		value: 'center',
		label: 'Centered',
		description: 'Hero copy is centered for a simple landing feel.',
	},
	{
		value: 'right',
		label: 'Right',
		description: 'Hero copy anchors to the right side.',
	},
];

export function resolveHomeTextAlignment(value: unknown): HomeTextAlignment {
	const normalized = String(value || '').trim().toLowerCase();
	return HOME_TEXT_ALIGNMENT_OPTIONS.some((option) => option.value === normalized)
		? normalized as HomeTextAlignment
		: 'center';
}

export const HOME_HERO_LAYOUT_OPTIONS = HOME_TEXT_ALIGNMENT_OPTIONS;
export const resolveHomeHeroLayout = resolveHomeTextAlignment;
