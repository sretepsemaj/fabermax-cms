import { mergeSiteSummary } from '../../../core/workflow';
import type {
	OrionLabels,
	OrionMessage,
	OrionMessageAction,
	OrionWorkflowState,
	OrionWorkflowSummary,
} from '../../../core/types';
import type { OrionSiteProposal, OrionSiteSummary } from '../../../core/workflow/siteConfig';
import type { OrionSitePatchProposal } from '../../../core/workflow/siteConfig';
import {
	createSiteConfigApplySuccessMessage,
	createSiteConfigConfirmedMessage,
	createSiteConfigProposalMessage,
	createSiteConfigSummaryMessage,
} from '../../../core/workflow/siteConfig';
import {
	applySiteProposal,
	applySitePatch,
	decideSiteRoute,
	proposeSite,
	proposeSitePatch,
	summarizeSiteContext,
} from '../../api';
import type { OrionStepController } from './types';
import { isSitePatchProposal, isSiteProposal, isSiteSummary } from '../workflowGuards';
import {
	getSiteConfigCard,
	getSiteConfigCardByKey,
	getSiteConfigCardForSummary,
} from '../../../core/workflow/siteConfig';
import { patchAdminSiteConfig } from '../../../../siteConfig/admin/api';

type SiteConfigActionContext = {
	action: OrionMessageAction['id'];
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
};

type SiteConfigSubmitContext = {
	text: string;
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
};

type SiteConfigProposal = OrionSiteProposal | OrionSitePatchProposal;

const SWITCH_ACTION_CARD_KEYS: Partial<Record<OrionMessageAction['id'], string>> = {
	switch_to_branding: 'branding',
	switch_to_typography: 'typography',
	switch_to_theme: 'theme',
	switch_to_components: 'components',
	switch_to_seo: 'seo',
};

type SiteConfigStepController = OrionStepController<OrionSiteSummary, SiteConfigProposal> & {
	createEditMessage: (labels: OrionLabels) => OrionMessage;
	handleAction: (context: SiteConfigActionContext) => Promise<boolean>;
	handleSubmit: (context: SiteConfigSubmitContext) => Promise<boolean>;
};

let cardSaveRefreshScheduled = false;

function scheduleSiteConfigRefresh(): void {
	if (cardSaveRefreshScheduled || typeof window === 'undefined') return;
	cardSaveRefreshScheduled = true;

	window.setTimeout(() => {
		window.location.reload();
	}, 900);
}

const SAVED_SETTING_GUIDES: Record<string, { label: string; valueHint: string }> = {
	site_name: {
		label: 'Site name',
		valueHint: 'Use the new public site or business name you want visitors to see.',
	},
	short_description: {
		label: 'Short description',
		valueHint: 'Use a short plain-language sentence describing the site.',
	},
	logo_preference: {
		label: 'Logo',
		valueHint: 'Use the logo field if you have a file, or leave it empty if you do not have a logo yet.',
	},
	style_words: {
		label: 'Style words',
		valueHint: 'Use words like clean, professional, warm, playful, elegant, or sharp.',
	},
	color_preferences: {
		label: 'Theme colors',
		valueHint: 'Update the theme color fields, then save Site Identity & Theme.',
	},
	font_preference: {
		label: 'Font',
		valueHint: 'Use a broad font like sans-serif or a named font like Montserrat.',
	},
	corner_style: {
		label: 'Corner style',
		valueHint: 'Use Soft for less rounded corners, or Square for sharp corners.',
	},
	seo_title: {
		label: 'SEO title',
		valueHint: 'Use a clear search title with the site name and main business type.',
	},
	seo_description: {
		label: 'Search description',
		valueHint: 'Use one clear sentence describing what the business offers.',
	},
};

const SITE_SETTING_LABELS: Record<string, string> = Object.fromEntries(
	Object.entries(SAVED_SETTING_GUIDES).map(([field, guide]) => [field, guide.label]),
);

function savedSettingsGuideMessage(topic: string | null, labels: OrionLabels): string {
	const guide = topic ? SAVED_SETTING_GUIDES[topic] : null;
	if (!guide) {
		return `Site Identity & Theme is already saved. If you want to change this now, update the matching field in Site Identity & Theme and press ${labels.siteApplyProposal}.`;
	}

	return [
		'Site Identity & Theme is already saved. This sounds like an identity or theme change.',
		'',
		`Field: ${guide.label}`,
		`Suggested value: ${guide.valueHint}`,
		'',
		`Update that field in Site Identity & Theme, then press ${labels.siteApplyProposal}.`,
	].join('\n');
}

function switchActionForDecision(decision: { offer_navigation?: boolean; target_card_key?: string | null }): OrionMessageAction | null {
	if (!decision.offer_navigation) return null;
	const targetCard = getSiteConfigCardByKey(decision.target_card_key);
	if (!targetCard) return null;

	const actionId = `switch_to_${targetCard.cardKey}` as OrionMessageAction['id'];
	if (!SWITCH_ACTION_CARD_KEYS[actionId]) return null;

	return {
		id: actionId,
		label: `Switch to ${targetCard.title}`,
	};
}

function appendDecisionAnswer(
	decision: { answer?: string | null; offer_navigation?: boolean; target_card_key?: string | null },
	appendMessage: (message: OrionMessage) => void,
	fallbackText: string,
): void {
	const switchAction = switchActionForDecision(decision);
	appendMessage({
		role: 'assistant',
		text: decision.answer || fallbackText,
		actions: switchAction ? [switchAction] : undefined,
	});
}

function humanSiteSettingField(field: string): string {
	return SITE_SETTING_LABELS[field] || field
		.replace(/[_-]+/g, ' ')
		.replace(/\s+/g, ' ')
		.trim()
		.replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function missingFieldsMessage(summary: OrionSiteSummary, labels: OrionLabels): string {
	const missing = summary.missing_fields.map(humanSiteSettingField).filter(Boolean);
	if (!missing.length) return '';

	if (missing.length === 1) {
		return `${labels.summaryMissing}: ${missing[0]}.\n\nTell me that detail, or ask me to suggest it.`;
	}

	if (missing.length === 2) {
		return `${labels.summaryMissing}: ${missing.join(' and ')}.\n\nTell me those details, or ask me to suggest them.`;
	}

	return `${labels.summaryMissing}: ${missing.join(', ')}.\n\nTell me those details, or ask me to suggest the parts that can be safely generated.`;
}

function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

function stringValue(value: unknown): string {
	return typeof value === 'string' ? value : '';
}

function stringList(value: unknown): string[] {
	return Array.isArray(value) ? value.filter((item): item is string => typeof item === 'string') : [];
}

function summaryFromPatchProposal(
	existing: OrionSiteSummary | null,
	patch: OrionSitePatchProposal,
): OrionSiteSummary | null {
	const summary = patch.metadata.orion_summary;
	if (!isRecord(summary)) return existing;

	return {
		site_name: stringValue(summary.site_name) || existing?.site_name || '',
		short_description: stringValue(summary.short_description) || existing?.short_description || '',
		logo_preference: stringValue(summary.logo_preference) || existing?.logo_preference || '',
		style_words: stringList(summary.style_words),
		color_preferences: stringList(summary.color_preferences),
		font_preference: stringValue(summary.font_preference) || existing?.font_preference || '',
		corner_style: stringValue(summary.corner_style) || existing?.corner_style || 'soft',
		seo_title: stringValue(summary.seo_title) || existing?.seo_title || '',
		seo_description: stringValue(summary.seo_description) || existing?.seo_description || '',
		missing_fields: existing?.missing_fields || [],
	};
}

async function confirmSiteConfigDraft({
	workflow,
	labels,
	setWorkflow,
	appendMessage,
}: {
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
}): Promise<void> {
	if (!isSiteSummary(workflow.summary)) return;

	const activeCard = getSiteConfigCardForSummary(workflow.summary);
	if (activeCard) {
		try {
			await patchAdminSiteConfig(activeCard.patchFromSummary(workflow.summary));
			setWorkflow({
				...workflow,
				step: 'collecting',
				activeCardKey: activeCard.nextCardKey,
				summary: null,
				proposal: null,
			});
			appendMessage({
				role: 'assistant',
				text: activeCard.successMessage,
			});
			scheduleSiteConfigRefresh();
		} catch (error) {
			console.error('[orion] site config card apply failed', error);
			appendMessage(siteConfigStep.createApplyErrorMessage(labels));
		}
		return;
	}

	const missingMessage = missingFieldsMessage(workflow.summary, labels);
	if (missingMessage) {
		appendMessage({
			role: 'assistant',
			text: missingMessage,
		});
		return;
	}

	const confirmedWorkflow: OrionWorkflowState = {
		...workflow,
		step: 'confirmed',
	};
	setWorkflow(confirmedWorkflow);
	appendMessage(siteConfigStep.createConfirmedMessage(labels));

	try {
		const proposal = await siteConfigStep.propose(workflow.summary);
		setWorkflow({
			...confirmedWorkflow,
			step: 'proposal_ready',
			proposal,
		});
		appendMessage(siteConfigStep.createProposalMessage(proposal, labels));
	} catch (error) {
		console.error('[orion] site proposal failed', error);
		appendMessage(siteConfigStep.createProposalErrorMessage(labels));
	}
}

async function applyReadySiteConfigProposal({
	workflow,
	labels,
	setWorkflow,
	appendMessage,
}: {
	workflow: OrionWorkflowState;
	labels: OrionLabels;
	setWorkflow: (workflow: OrionWorkflowState) => void;
	appendMessage: (message: OrionMessage) => void;
}): Promise<boolean> {
	if (!isSiteProposal(workflow.proposal) && !isSitePatchProposal(workflow.proposal)) return false;

	try {
		await siteConfigStep.apply(workflow.proposal);
		const appliedSummary = isSitePatchProposal(workflow.proposal)
			? summaryFromPatchProposal(isSiteSummary(workflow.summary) ? workflow.summary : null, workflow.proposal)
			: workflow.summary;
		setWorkflow({
			...workflow,
			step: 'applied',
			summary: appliedSummary,
			proposal: null,
		});
		appendMessage(siteConfigStep.createApplySuccessMessage(labels));
	} catch (error) {
		console.error('[orion] site apply failed', error);
		appendMessage(siteConfigStep.createApplyErrorMessage(labels));
	}

	return true;
}

export const siteConfigStep: SiteConfigStepController = {
	domain: 'site_config' as const,

	async summarize(message: string, currentSummary?: OrionSiteSummary | null): Promise<OrionSiteSummary> {
		const activeCard = getSiteConfigCard(currentSummary?.model_input?.card_key as string | null | undefined);
		return await summarizeSiteContext(message, currentSummary, {
			cardKey: activeCard.cardKey,
			currentCardDraft: activeCard.draftFromSummary(currentSummary ?? null),
		});
	},

	merge(existing: OrionWorkflowSummary | null, next: OrionSiteSummary): OrionSiteSummary {
		return mergeSiteSummary(isSiteSummary(existing) ? existing : null, next);
	},

	createSummaryMessage(summary: OrionSiteSummary, labels: OrionLabels): OrionMessage {
		return createSiteConfigSummaryMessage(summary, labels);
	},

	createConfirmedMessage(labels: OrionLabels): OrionMessage {
		return createSiteConfigConfirmedMessage(labels);
	},

	createEditMessage(labels: OrionLabels): OrionMessage {
		return {
			role: 'assistant',
			text: labels.editReply,
		};
	},

	async propose(summary: OrionSiteSummary): Promise<OrionSiteProposal> {
		return await proposeSite(summary);
	},

	createProposalMessage(proposal: SiteConfigProposal, labels: OrionLabels): OrionMessage {
		return createSiteConfigProposalMessage(proposal, labels);
	},

	async apply(proposal: SiteConfigProposal): Promise<void> {
		if (isSitePatchProposal(proposal)) {
			await applySitePatch(proposal);
			return;
		}
		await applySiteProposal(proposal);
	},

	createApplySuccessMessage(labels: OrionLabels): OrionMessage {
		return createSiteConfigApplySuccessMessage(labels);
	},

	createProposalErrorMessage(labels: OrionLabels): OrionMessage {
		return {
			role: 'assistant',
			text: labels.siteProposalError,
		};
	},

	createApplyErrorMessage(labels: OrionLabels): OrionMessage {
		return {
			role: 'assistant',
			text: labels.siteApplyError,
		};
	},

	async handleAction({
		action,
		workflow,
		labels,
		setWorkflow,
		appendMessage,
	}: SiteConfigActionContext): Promise<boolean> {
		if (workflow.domain !== 'site_config') return false;

		const switchCardKey = SWITCH_ACTION_CARD_KEYS[action];
		if (switchCardKey) {
			const targetCard = getSiteConfigCardByKey(switchCardKey);
			if (!targetCard) return true;

			setWorkflow({
				...workflow,
				step: 'collecting',
				activeCardKey: targetCard.cardKey,
				summary: null,
				proposal: null,
			});
			appendMessage({
				role: 'assistant',
				text: targetCard.entryMessage,
			});
			return true;
		}

		if (action === 'confirm_summary') {
			if (!isSiteSummary(workflow.summary)) return true;
			await confirmSiteConfigDraft({ workflow, labels, setWorkflow, appendMessage });
			return true;
		}

		if (action === 'edit_summary') {
			setWorkflow({
				...workflow,
				step: 'collecting',
			});
			appendMessage(siteConfigStep.createEditMessage(labels));
			return true;
		}

		if (action === 'apply_proposal') {
			await applyReadySiteConfigProposal({ workflow, labels, setWorkflow, appendMessage });
			return true;
		}

		return false;
	},

	async handleSubmit({
		text,
		workflow,
		labels,
		setWorkflow,
		appendMessage,
	}: SiteConfigSubmitContext): Promise<boolean> {
		if (workflow.domain !== 'site_config') return false;

		try {
			const currentSummary = isSiteSummary(workflow.summary) ? workflow.summary : null;
			const activeCard = getSiteConfigCard(workflow.activeCardKey);
			const currentCardDraft = activeCard.draftFromSummary(currentSummary);
			const decision = await decideSiteRoute(text, currentSummary, {
				cardKey: activeCard.cardKey,
				currentCardDraft,
				savedCardValues: workflow.step === 'applied'
					? activeCard.draftFromSummary(currentSummary)
					: null,
			});

			if (workflow.step === 'applied') {
				if (
					decision.answer &&
					(decision.mode === 'answer_question' || decision.mode === 'off_topic' || decision.mode === 'out_of_scope')
				) {
					appendDecisionAnswer(decision, appendMessage, labels.editReply);
					return true;
				}

				const patch = await proposeSitePatch(text, currentSummary);
				if (!patch.changes.length) {
					appendMessage({
						role: 'assistant',
						text: savedSettingsGuideMessage(decision.topic, labels),
					});
					return true;
				}
				setWorkflow({
					...workflow,
					step: 'proposal_ready',
					proposal: patch,
				});
				appendMessage(siteConfigStep.createProposalMessage(patch, labels));
				return true;
			}

			if (
				(decision.mode === 'answer_question' || decision.mode === 'off_topic' || decision.mode === 'out_of_scope') &&
				decision.answer
			) {
				appendDecisionAnswer(decision, appendMessage, labels.editReply);
				return true;
			}

			if ((decision.mode === 'confirm_summary' || decision.mode === 'save_card') && currentSummary) {
				if (workflow.step === 'proposal_ready') {
					const applied = await applyReadySiteConfigProposal({ workflow, labels, setWorkflow, appendMessage });
					if (applied) return true;
					appendMessage({
						role: 'assistant',
						text: `Ready to save. Use the ${labels.siteApplyProposal} button when you want to apply these settings.`,
					});
					return true;
				}
				await confirmSiteConfigDraft({ workflow, labels, setWorkflow, appendMessage });
				return true;
			}

			if (!decision.should_change_draft) {
				appendDecisionAnswer(decision, appendMessage, labels.editReply);
				return true;
			}

			const summary = await summarizeSiteContext(text, currentSummary, {
				cardKey: activeCard.cardKey,
				currentCardDraft,
			});
			const mergedSummary = siteConfigStep.merge(workflow.summary, summary);
			setWorkflow({
				domain: workflow.domain,
				activeCardKey: activeCard.cardKey,
				step: 'summary_ready',
				summary: mergedSummary,
				proposal: null,
			});
			appendMessage(siteConfigStep.createSummaryMessage(mergedSummary, labels));
		} catch (error) {
			console.error('[orion] site summary failed', error);
			appendMessage({
				role: 'assistant',
				text: labels.summaryError,
			});
		}

		return true;
	},
};
