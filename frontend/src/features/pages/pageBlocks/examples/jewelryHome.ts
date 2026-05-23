import type { PageBlockPlan } from '../core/types';

export const jewelryHomeExample: PageBlockPlan = {
	schema: 'page.blocks.v1',
	title: 'Joyce Robins Gallery',
	sections: [
		{
			type: 'hero',
			variant: 'center',
			content: {
				headline: 'Joyce Robins Gallery',
				body: 'Handmade tagua jewelry designed with color, warmth, and everyday beauty.',
			},
			actions: [
				{ label: 'View Gallery', href: '/gallery', style: 'primary' },
				{ label: 'Contact Joyce', href: '/contact', style: 'secondary' },
			],
		},
		{
			type: 'text',
			variant: 'simple',
			content: {
				heading: 'Jewelry With A Sense Of Place',
				body: 'Each piece is shaped around natural materials, vivid color, and the feeling of handmade work from Santa Fe.',
			},
		},
	],
};
