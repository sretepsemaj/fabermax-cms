type Translate = (key: string, fallback: string) => string;

export type OrionAdminHomeLabels = {
	startStep01: string;
	openStep: string;
	adminHomeFallbackAnswer: string;
};

const labelDefinitions: Record<keyof OrionAdminHomeLabels, readonly [string, string]> = {
	startStep01: ['admin.orion.admin_home.start_step_01', 'Start Step 01'],
	openStep: ['admin.orion.admin_home.open_step', 'Open step'],
	adminHomeFallbackAnswer: [
		'admin.orion.admin_home.fallback_answer',
		'I can help explain the setup steps, or we can start with Step 01: Site Profile.',
	],
};

export function buildAdminHomeAssistantLabels(t: Translate): OrionAdminHomeLabels {
	return Object.fromEntries(
		Object.entries(labelDefinitions).map(([name, [key, fallback]]) => [name, t(key, fallback)]),
	) as OrionAdminHomeLabels;
}

export const fallbackAdminHomeLabels = buildAdminHomeAssistantLabels((_key, fallback) => fallback);
