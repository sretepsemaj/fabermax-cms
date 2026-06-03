import { apiFetch } from '../../../../../lib/api';
import type {
	OrionContactContext,
	OrionContactProposal,
	OrionContactSummary,
} from '../../../core/workflow/contactPage';
import type { CmsPage } from '../../../../pages/core/types';

type ContactContextData = {
	context: OrionContactContext;
};

type ContactSummaryData = {
	summary: OrionContactSummary;
};

type ContactProposalData = {
	proposal: OrionContactProposal;
};

export async function getContactPageContext(): Promise<OrionContactContext> {
	const data = await apiFetch<ContactContextData>('/orion/v1/pages/contact/context');
	return data.context;
}

export async function summarizeContactPageContext(
	message: string,
	options: { pageId: number | null; currentContent?: Record<string, unknown> | null },
): Promise<OrionContactSummary> {
	const data = await apiFetch<ContactSummaryData>('/orion/v1/pages/contact/summary', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({
			message,
			page_id: options.pageId,
			current_content: options.currentContent ?? null,
		}),
	});

	return data.summary;
}

export async function proposeContactPage(summary: OrionContactSummary): Promise<OrionContactProposal> {
	const data = await apiFetch<ContactProposalData>('/orion/v1/pages/contact/proposal', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ summary }),
	});

	return data.proposal;
}

export async function applyContactPageProposal(
	pageId: number,
	proposal: OrionContactProposal,
): Promise<CmsPage> {
	const data = await apiFetch<{ page?: CmsPage }>('/orion/v1/pages/contact/apply', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ page_id: pageId, proposal }),
	});

	return data.page as CmsPage;
}
