import {
	createApplySuccessMessage,
	createConfirmedMessage,
	createEditMessage,
	createProposalMessage,
	createSeedMessage,
	createSiteTransitionMessage,
	createSummaryMessage,
} from '../../core/messages';
import {
	applyContactPageProposal,
	applySiteProfileProposal,
	applySiteProposal,
	proposeContactPage,
	proposeSite,
	proposeSiteProfile,
	summarizeContactPageContext,
	summarizeSiteContext,
	summarizeSiteProfileContext,
} from '../api';
import { getAdminPage } from '../../../pages/admin/api';
import { loadOrionState, saveOrionState } from '../../core/storage';
import type {
	OrionContactProposal,
	OrionContactSummary,
	OrionLabels,
	OrionMessage,
	OrionMessageAction,
	OrionPageContext,
	OrionSiteProfileProposal,
	OrionSiteProposal,
	OrionSiteSummary,
	OrionSummary,
	OrionWorkflowDomain,
	OrionWorkflowState,
	OrionWorkflowSummary,
} from '../../core/types';
import {
	createWorkflowForDomain,
	isConfirmationIntent,
	isSeoDescriptionQuestion,
	isSiteSettingsIntent,
	mergeSiteProfileSummary,
	mergeSiteSummary,
	workflowDomainForPath,
} from '../../core/workflow';

type AssistantElements = {
	root: HTMLElement;
	launcher: HTMLButtonElement | null;
	panel: HTMLElement | null;
	header: HTMLElement | null;
	form: HTMLFormElement | null;
	input: HTMLTextAreaElement | null;
	messagesEl: HTMLElement | null;
	collapseButton: HTMLElement | null;
	expandButton: HTMLElement | null;
	closeButton: HTMLElement | null;
	clearButton: HTMLElement | null;
};

function readJson<T>(value: string | undefined, fallback: T): T {
	if (!value) return fallback;
	try {
		return JSON.parse(value) as T;
	} catch {
		return fallback;
	}
}

function getElements(root: HTMLElement): AssistantElements {
	return {
		root,
		launcher: document.getElementById('orion-launcher') as HTMLButtonElement | null,
		panel: document.getElementById('orion-panel') as HTMLElement | null,
		header: document.getElementById('orion-panel-header') as HTMLElement | null,
		form: document.getElementById('orion-form') as HTMLFormElement | null,
		input: document.getElementById('orion-input') as HTMLTextAreaElement | null,
		messagesEl: document.getElementById('orion-messages'),
		collapseButton: document.getElementById('orion-collapse'),
		expandButton: document.getElementById('orion-expand'),
		closeButton: document.getElementById('orion-close'),
		clearButton: document.getElementById('orion-clear'),
	};
}

export function initOrionAssistant(root: HTMLElement): void {
	const fallbackContext: OrionPageContext = {
		key: 'site_profile',
		step: 'Step 01',
		title: 'Site Profile',
		goal: 'Understand what kind of site we are building.',
		prompt: 'Tell me what kind of site we are building.',
		allowedActions: [],
	};
	const fallbackLabels: OrionLabels = {
		shortReply: 'I have this note. For the next step, add a little more context: the site name, what kind of work this is, who it is for, and the feeling you want.',
		heldReply: 'Got it. I am holding that as context for {title}.\n\nNext Orion step: turn this message into structured fields, show you a plain-language summary, and ask before anything is saved.',
		summaryIntro: 'Here is what I understood:',
		summaryProfileKey: 'Suggested profile',
		summarySiteType: 'Site type',
		summaryBusinessType: 'Business type',
		summaryWork: 'Work',
		summaryAudience: 'Audience',
		summaryTone: 'Tone',
		summaryTemplates: 'Templates',
		summaryDefaultPages: 'Starter pages',
		summaryAssetRoles: 'Asset roles',
		summaryCollections: 'Collections',
		summaryDeferred: 'Later in Site Settings',
		summaryMissing: 'Still missing',
		summaryEmpty: 'Not sure yet',
		confirmSummary: 'Looks right',
		editSummary: 'Edit',
		confirmedReply: 'Great. I will treat this as confirmed context. The next step will be preparing a site profile proposal, and I will ask before saving anything.',
		editReply: 'No problem. Tell me what to change or add.',
		summaryError: 'Orion could not summarize that yet. Check the Orion API route and try again.',
		proposalIntro: 'Here is the site profile setup I would prepare:',
		proposalProfileKey: 'Profile key',
		proposalDescription: 'Description',
		proposalAssetRoles: 'Asset roles',
		proposalCollections: 'Collections',
		proposalTemplates: 'Templates',
		proposalPages: 'Starter pages',
		proposalNotes: 'Agent notes',
		proposalError: 'Orion could not prepare the site profile proposal yet. Check the Orion API route and try again.',
		applyProposal: 'Save site profile',
		applySuccess: 'Site profile saved. Next, we can continue with Site Settings.',
		applyError: 'Orion could not save the site profile yet. Check the Orion API route and try again.',
		siteSettingsStep: 'Step 02',
		siteSettingsTitle: 'Site Settings',
		siteSettingsGoal: 'Shape the site name, branding, colors, typography, and SEO basics.',
		siteSettingsPrompt: 'Tell me what you want the site identity to feel like. I can help with the name, logo, colors, fonts, and search description.',
		siteSettingsTransition: 'Great. Site Profile is saved. Now we can collect the Site Settings.',
		siteSummaryIntro: 'Here is what I understood for Site Settings:',
		siteSummaryName: 'Site name',
		siteSummaryDescription: 'Short description',
		siteSummaryLogo: 'Logo',
		siteSummaryStyle: 'Style words',
		siteSummaryColors: 'Colors',
		siteSummaryFont: 'Font',
		siteSummarySeoTitle: 'SEO title',
		siteSummarySeoDescription: 'SEO description',
		siteSeoDescriptionHelp: 'A search description is the short text Google or link previews may show under your site name. For this site, we can turn your words into a simple one-sentence description.',
		siteConfirmedReply: 'Great. I will prepare a Site Settings proposal and ask before saving anything.',
		siteProposalIntro: 'Here is the Site Settings setup I would prepare:',
		siteProposalName: 'Site name',
		siteProposalFont: 'Font',
		siteProposalTheme: 'Theme',
		siteProposalSeoTitle: 'SEO title',
		siteProposalSeoDescription: 'SEO description',
		siteProposalNotes: 'Agent notes',
		siteProposalError: 'Orion could not prepare the Site Settings proposal yet. Check the Orion API route and try again.',
		siteApplyProposal: 'Save site settings',
		siteApplySuccess: 'Site Settings saved. This two-step Orion setup is complete for now.',
		siteApplyError: 'Orion could not save Site Settings yet. Check the Orion API route and try again.',
		pagesStep: 'Step 03',
		pagesTitle: 'Pages',
		pagesGoal: 'Help plan and edit pages using the existing CMS page templates.',
		pagesPrompt: 'Tell me what this page or section should communicate. I can help turn that into page content using the existing templates.',
		contactCapabilitiesIntro: 'For contact pages, Orion can use intro, contact details, and form blocks. Tell me what should appear on this page.',
		contactSummaryIntro: 'Here is the contact page flow Orion prepared:',
		contactSummaryBlocks: 'Available blocks',
		contactSummaryLayouts: 'Layouts',
		contactSummaryModelStatus: 'Model status',
		contactConfirmedReply: 'Great. I will prepare a contact page proposal and ask before saving anything.',
		contactProposalIntro: 'Here is the contact page setup I would prepare:',
		contactProposalHeader: 'Page heading',
		contactProposalSections: 'Sections',
		contactProposalNotes: 'Agent notes',
		contactProposalError: 'Orion could not prepare the contact page proposal yet. Check the Orion API route and try again.',
		contactApplyProposal: 'Save contact page',
		contactApplySuccess: 'Contact page saved.',
		contactApplyError: 'Orion could not save the contact page yet. Check the Orion API route and try again.',
	};

	const context = readJson(root.dataset.pageContext, fallbackContext);
	const labels = readJson(root.dataset.labels, fallbackLabels);
	const pathname = root.dataset.pathname || window.location.pathname;
	const elements = getElements(root);
	let state = loadOrionState();

	function isSiteProfileSummary(summary: OrionWorkflowSummary | null): summary is OrionSummary {
		return Boolean(summary && 'suggested_profile_key' in summary);
	}

	function isSiteSummary(summary: OrionWorkflowSummary | null): summary is OrionSiteSummary {
		return Boolean(summary && 'site_name' in summary);
	}

	function isSiteProfileProposal(proposal: OrionWorkflowState['proposal']): proposal is OrionSiteProfileProposal {
		return Boolean(proposal && 'profile_key' in proposal);
	}

	function isSiteProposal(proposal: OrionWorkflowState['proposal']): proposal is OrionSiteProposal {
		return Boolean(proposal && 'default_seo_title' in proposal);
	}

	function isContactSummary(summary: OrionWorkflowSummary | null): summary is OrionContactSummary {
		return Boolean(summary && 'capabilities' in summary && (summary as OrionContactSummary).template === 'contact');
	}

	function isContactProposal(proposal: OrionWorkflowState['proposal']): proposal is OrionContactProposal {
		return Boolean(proposal && 'content' in proposal && (proposal as OrionContactProposal).template === 'contact');
	}

	function normalizeWorkflow(existing: OrionWorkflowState | undefined): OrionWorkflowState | null {
		if (!existing) return null;
		if (existing.domain === 'site_profile' || existing.domain === 'site' || existing.domain === 'contact_page') return existing;
		return {
			...existing,
			domain: 'site_profile',
			proposal: existing.proposal ?? null,
		};
	}

	function workflow(): OrionWorkflowState {
		const existing = state.workflowsByPath[pathname];
		const normalized = normalizeWorkflow(existing);
		const desiredDomain = workflowDomainForPath(pathname);
		if (desiredDomain === 'contact_page' && normalized?.domain !== 'contact_page') {
			const next = createWorkflowForDomain(desiredDomain);
			state.workflowsByPath[pathname] = next;
			return next;
		}
		if (normalized) {
			state.workflowsByPath[pathname] = normalized;
			return normalized;
		}
		const next = createWorkflowForDomain(desiredDomain);
		state.workflowsByPath[pathname] = next;
		return next;
	}

	function contextForDomain(domain: OrionWorkflowDomain): OrionPageContext {
		if (domain === 'site') {
			return {
				key: 'site',
				step: labels.siteSettingsStep,
				title: labels.siteSettingsTitle,
				goal: labels.siteSettingsGoal,
				prompt: labels.siteSettingsPrompt,
				allowedActions: [],
			};
		}
		if (domain === 'contact_page') {
			return {
				key: 'pages',
				step: labels.pagesStep,
				title: labels.pagesTitle,
				goal: labels.pagesGoal,
				prompt: labels.pagesPrompt,
				allowedActions: [],
			};
		}
		return context;
	}

	function updateVisibleContext(): void {
		const currentContext = contextForDomain(workflow().domain);
		const stepEl = root.querySelector<HTMLElement>('[data-orion-step]');
		const titleEl = root.querySelector<HTMLElement>('[data-orion-title]');
		const goalEl = root.querySelector<HTMLElement>('[data-orion-goal]');
		if (stepEl) stepEl.textContent = currentContext.step;
		if (titleEl) titleEl.textContent = currentContext.title;
		if (goalEl) goalEl.textContent = currentContext.goal;
	}

	function messages(): OrionMessage[] {
		const existing = state.messagesByPath[pathname];
		if (existing?.length) {
			if (existing.length === 1 && existing[0]?.role === 'assistant' && !existing[0]?.actions?.length) {
				const seeded = [createSeedMessage(context)];
				state.messagesByPath[pathname] = seeded;
				return seeded;
			}
			return existing;
		}
		const seeded = [createSeedMessage(context)];
		state.messagesByPath[pathname] = seeded;
		return seeded;
	}

	function renderMessages(): void {
		if (!elements.messagesEl) return;
		elements.messagesEl.innerHTML = '';
		for (const message of messages()) {
			const item = document.createElement('div');
			item.className = `orion-message orion-message--${message.role}`;
			item.textContent = message.text;
			elements.messagesEl.appendChild(item);

			if (message.actions?.length) {
				const actions = document.createElement('div');
				actions.className = 'orion-message-actions';
				for (const action of message.actions) {
					const button = document.createElement('button');
					button.className = 'orion-message-action';
					button.type = 'button';
					button.dataset.orionAction = action.id;
					button.textContent = action.label;
					actions.appendChild(button);
				}
				elements.messagesEl.appendChild(actions);
			}
		}
		elements.messagesEl.scrollTop = elements.messagesEl.scrollHeight;
	}

	function clampPosition(left: number, top: number): { left: number; top: number } {
		const panelWidth = elements.panel?.offsetWidth || 420;
		const panelHeight = elements.panel?.offsetHeight || 640;
		return {
			left: Math.min(Math.max(12, left), Math.max(12, window.innerWidth - panelWidth - 12)),
			top: Math.min(Math.max(12, top), Math.max(12, window.innerHeight - panelHeight - 12)),
		};
	}

	function applyState(): void {
		if (!elements.launcher || !elements.panel) return;
		if (!state.enabled) {
			state.open = false;
			elements.launcher.hidden = true;
			elements.panel.hidden = true;
			renderMessages();
			saveOrionState(state);
			return;
		}

		const showPanel = state.open;
		elements.launcher.hidden = showPanel;
		elements.panel.hidden = !showPanel;
		elements.launcher.setAttribute('aria-expanded', showPanel ? 'true' : 'false');
		elements.panel.classList.toggle('is-expanded', Boolean(state.expanded));

		if (showPanel && state.position && window.innerWidth > 640) {
			const next = clampPosition(state.position.left, state.position.top);
			elements.panel.style.left = `${next.left}px`;
			elements.panel.style.top = `${next.top}px`;
			elements.panel.style.right = 'auto';
			elements.panel.style.bottom = 'auto';
		}

		updateVisibleContext();
		renderMessages();
		saveOrionState(state);
	}

	function appendMessage(message: OrionMessage): void {
		const next = messages();
		next.push(message);
		state.messagesByPath[pathname] = next;
		saveOrionState(state);
		renderMessages();
	}

	async function handleAction(action: OrionMessageAction['id']): Promise<void> {
		const nextWorkflow = workflow();
		if (action === 'confirm_summary') {
			if (!nextWorkflow.summary) return;
			nextWorkflow.step = 'confirmed';
			state.workflowsByPath[pathname] = nextWorkflow;
			appendMessage(createConfirmedMessage(labels, nextWorkflow.domain));
			try {
				const proposal =
					nextWorkflow.domain === 'contact_page' && isContactSummary(nextWorkflow.summary)
						? await proposeContactPage(nextWorkflow.summary)
						: nextWorkflow.domain === 'site' && isSiteSummary(nextWorkflow.summary)
						? await proposeSite(nextWorkflow.summary)
						: isSiteProfileSummary(nextWorkflow.summary)
							? await proposeSiteProfile(nextWorkflow.summary)
							: null;
				if (!proposal) return;
				nextWorkflow.step = 'proposal_ready';
				nextWorkflow.proposal = proposal;
				state.workflowsByPath[pathname] = nextWorkflow;
				appendMessage(createProposalMessage(proposal, labels, nextWorkflow.domain));
			} catch (error) {
				console.error(`[orion] ${nextWorkflow.domain} proposal failed`, error);
				appendMessage({
					role: 'assistant',
					text: nextWorkflow.domain === 'contact_page'
						? labels.contactProposalError
						: nextWorkflow.domain === 'site'
							? labels.siteProposalError
							: labels.proposalError,
				});
			}
			return;
		}

		if (action === 'edit_summary') {
			nextWorkflow.step = 'collecting';
			state.workflowsByPath[pathname] = nextWorkflow;
			appendMessage(createEditMessage(labels));
			return;
		}

		if (action === 'apply_proposal') {
			if (!nextWorkflow.proposal) return;
			const appliedDomain = nextWorkflow.domain;
			try {
				if (appliedDomain === 'contact_page' && isContactProposal(nextWorkflow.proposal)) {
					const pageId = readPageIdFromPathname();
					if (!pageId) throw new Error('Contact page id is required before applying a contact proposal.');
					await applyContactPageProposal(pageId, nextWorkflow.proposal);
				} else if (appliedDomain === 'site' && isSiteProposal(nextWorkflow.proposal)) {
					await applySiteProposal(nextWorkflow.proposal);
				} else if (isSiteProfileProposal(nextWorkflow.proposal)) {
					await applySiteProfileProposal(nextWorkflow.proposal);
				} else {
					return;
				}
				nextWorkflow.step = 'applied';
				state.workflowsByPath[pathname] = nextWorkflow;
				appendMessage(createApplySuccessMessage(labels, appliedDomain));
				if (appliedDomain === 'site_profile') {
					state.workflowsByPath[pathname] = createWorkflowForDomain('site');
					appendMessage(createSiteTransitionMessage(labels));
					updateVisibleContext();
				}
			} catch (error) {
				console.error(`[orion] ${appliedDomain} apply failed`, error);
				appendMessage({
					role: 'assistant',
					text: appliedDomain === 'contact_page'
						? labels.contactApplyError
						: appliedDomain === 'site'
							? labels.siteApplyError
							: labels.applyError,
				});
			}
		}
	}

	function readPageIdFromPathname(): number | null {
		const match = pathname.match(/^\/admin\/pages\/(\d+)\/?$/);
		if (!match) return null;
		const pageId = Number(match[1]);
		return Number.isFinite(pageId) && pageId > 0 ? pageId : null;
	}

	async function loadContactPageContext(): Promise<{ pageId: number | null; currentContent: Record<string, unknown> | null }> {
		const pageId = readPageIdFromPathname();
		if (!pageId) return { pageId: null, currentContent: null };
		const page = await getAdminPage(pageId);
		if (page.template !== 'contact') {
			throw new Error('Orion contact flow can only run on contact template pages.');
		}
		return {
			pageId,
			currentContent: page.content || {},
		};
	}

	elements.launcher?.addEventListener('click', () => {
		state.open = true;
		applyState();
		elements.input?.focus();
	});

	elements.collapseButton?.addEventListener('click', () => {
		state.open = false;
		applyState();
	});

	elements.expandButton?.addEventListener('click', () => {
		state.expanded = !state.expanded;
		applyState();
	});

	elements.closeButton?.addEventListener('click', () => {
		state.open = false;
		applyState();
	});

	elements.clearButton?.addEventListener('click', () => {
		state.messagesByPath[pathname] = [createSeedMessage(context)];
		state.workflowsByPath[pathname] = createWorkflowForDomain(workflowDomainForPath(pathname));
		if (elements.input) elements.input.value = '';
		applyState();
	});

	elements.form?.addEventListener('submit', async (event) => {
		event.preventDefault();
		const text = elements.input?.value.trim() || '';
		if (!text) return;
		appendMessage({ role: 'user', text });

		const nextWorkflow = workflow();
		if (
			nextWorkflow.domain === 'site_profile' &&
			nextWorkflow.step === 'applied' &&
			isSiteSettingsIntent(text)
		) {
			state.workflowsByPath[pathname] = createWorkflowForDomain('site');
			appendMessage(createSiteTransitionMessage(labels));
			updateVisibleContext();
			if (elements.input) elements.input.value = '';
			return;
		}

		if (isConfirmationIntent(text)) {
			if (nextWorkflow.step === 'proposal_ready' && nextWorkflow.proposal) {
				await handleAction('apply_proposal');
				if (elements.input) elements.input.value = '';
				return;
			}

			if ((nextWorkflow.step === 'summary_ready' || nextWorkflow.step === 'collecting') && nextWorkflow.summary) {
				await handleAction('confirm_summary');
				if (elements.input) elements.input.value = '';
				return;
			}
		}

		try {
			const activeWorkflow = workflow();
			if (activeWorkflow.domain === 'site' && isSeoDescriptionQuestion(text)) {
				appendMessage({
					role: 'assistant',
					text: labels.siteSeoDescriptionHelp,
				});
			}
			const summary =
				activeWorkflow.domain === 'contact_page'
					? await summarizeContactPageContext(text, await loadContactPageContext())
					: activeWorkflow.domain === 'site'
					? await summarizeSiteContext(text)
					: await summarizeSiteProfileContext(text);
			const mergedSummary =
				activeWorkflow.domain === 'contact_page' && isContactSummary(summary)
					? summary
					: activeWorkflow.domain === 'site' && isSiteSummary(summary)
					? mergeSiteSummary(isSiteSummary(activeWorkflow.summary) ? activeWorkflow.summary : null, summary)
					: isSiteProfileSummary(summary)
						? mergeSiteProfileSummary(
								isSiteProfileSummary(activeWorkflow.summary) ? activeWorkflow.summary : null,
								summary,
							)
						: summary;
			state.workflowsByPath[pathname] = {
				domain: activeWorkflow.domain,
				step: 'summary_ready',
				summary: mergedSummary,
				proposal: null,
			};
			appendMessage(createSummaryMessage(mergedSummary, labels, activeWorkflow.domain));
		} catch (error) {
			const activeWorkflow = workflow();
			console.error(`[orion] ${activeWorkflow.domain} summary failed`, error);
			appendMessage({
				role: 'assistant',
				text: labels.summaryError,
			});
		}
		if (elements.input) elements.input.value = '';
	});

	elements.messagesEl?.addEventListener('click', (event) => {
		const target = event.target as HTMLElement;
		const button = target.closest<HTMLButtonElement>('[data-orion-action]');
		if (!button) return;
		const action = button.dataset.orionAction as OrionMessageAction['id'] | undefined;
		if (action === 'confirm_summary' || action === 'edit_summary' || action === 'apply_proposal') {
			void handleAction(action);
		}
	});

	let dragging = false;
	let dragOffset = { x: 0, y: 0 };

	elements.header?.addEventListener('pointerdown', (event) => {
		if (!elements.panel || window.innerWidth <= 640) return;
		const target = event.target as HTMLElement;
		if (target.closest('button')) return;
		const rect = elements.panel.getBoundingClientRect();
		dragging = true;
		dragOffset = {
			x: event.clientX - rect.left,
			y: event.clientY - rect.top,
		};
		elements.header?.setPointerCapture(event.pointerId);
	});

	elements.header?.addEventListener('pointermove', (event) => {
		if (!dragging || !elements.panel) return;
		const next = clampPosition(event.clientX - dragOffset.x, event.clientY - dragOffset.y);
		state.position = next;
		elements.panel.style.left = `${next.left}px`;
		elements.panel.style.top = `${next.top}px`;
		elements.panel.style.right = 'auto';
		elements.panel.style.bottom = 'auto';
	});

	elements.header?.addEventListener('pointerup', (event) => {
		if (!dragging) return;
		dragging = false;
		elements.header?.releasePointerCapture(event.pointerId);
		saveOrionState(state);
	});

	window.addEventListener('resize', () => {
		if (state.position && elements.panel && window.innerWidth > 640) {
			state.position = clampPosition(state.position.left, state.position.top);
		}
		applyState();
	});

	applyState();
}
