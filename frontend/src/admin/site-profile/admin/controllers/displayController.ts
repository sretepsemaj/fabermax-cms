import { ORION_STATE_CHANGED_EVENT, loadOrionState } from '../../../orion/core/storage';
import {
	SITE_PROFILE_TYPE_DEFINITIONS,
	getStagedSiteProfileDisplay,
	starterPagesForSiteProfileType,
} from '../../../orion/core/workflow/site-profile';
import type { DefaultPageDefinition, SiteProfile } from '../../core/types';
import { localizeSuggestion, profileTypeKey } from '../starterPageDisplay';

// @clause DES-ADM-4 — only a confirmed empty site has this section. None of the
// controller's events get a reference to the server-rendered actual page rows.
function suggestionRenderer(root: HTMLElement) {
	const section = root.querySelector<HTMLElement>('[data-site-profile-starter-pages-section]');
	const list = section?.querySelector('[data-site-profile-starter-pages-list]');
	const template = section?.querySelector('template');
	const empty = section?.querySelector<HTMLElement>('[data-empty]');
	if (!section?.dataset.translations || !list || !template || !empty) return;
	const strings = JSON.parse(section.dataset.translations);
	return (pages: DefaultPageDefinition[]) => {
		list.replaceChildren(...pages.map(page => {
			const row = template.content.cloneNode(true) as DocumentFragment;
			const { title, path, template: label } = localizeSuggestion(page, strings);
			row.querySelector('[data-title]')!.textContent = title;
			row.querySelector('[data-path]')!.textContent = path;
			row.querySelector('[data-template]')!.textContent = label;
			return row;
		}));
		empty.hidden = Boolean(pages.length);
	};
}

export function initDisplayController(root: HTMLElement): void {
	if (root.dataset.siteProfileDisplayInitialized === 'true') return;
	root.dataset.siteProfileDisplayInitialized = 'true';

	const savedProfileText = root.dataset.savedProfile;
	if (!savedProfileText) return;

	let savedProfile: SiteProfile;
	try {
		savedProfile = JSON.parse(savedProfileText) as SiteProfile;
	} catch {
		return;
	}

	const statusEl = root.querySelector<HTMLElement>('[data-site-profile-display-status]');
	const siteProfileTypeSelect = root.querySelector<HTMLSelectElement>('[data-site-profile-type-key-select]');
	const draftProposalInput = root.querySelector<HTMLInputElement>('[data-site-profile-draft-proposal]');
	const showSuggestions = suggestionRenderer(root);
	const renderSelected = () => showSuggestions?.(starterPagesForSiteProfileType(siteProfileTypeSelect?.value));

	const render = (): void => {
		const workflow = loadOrionState().workflowsByPath['/admin/site-profile'] ?? null;
		const staged = getStagedSiteProfileDisplay(workflow, savedProfile);

		if (!staged) {
			if (statusEl) {
				statusEl.textContent = root.dataset.savedStatus || '';
				statusEl.hidden = !root.dataset.savedStatus;
			}
			if (draftProposalInput) draftProposalInput.value = '';
			renderSelected();
			return;
		}

		if (statusEl) {
			statusEl.hidden = false;
			statusEl.textContent = staged.source.startsWith('preview_')
				? root.dataset.previewStatus || 'Preview from Orion. Review the suggested changes in the page before applying them.'
				: root.dataset.stagedStatus || 'Draft changes visible here';
		}

		const key = profileTypeKey(staged.display.profile);
		if (siteProfileTypeSelect && SITE_PROFILE_TYPE_DEFINITIONS.some(def => def.key === key)) {
			siteProfileTypeSelect.value = key;
		}
		showSuggestions?.(staged.display.starterPages);
		if (draftProposalInput) {
			draftProposalInput.value = workflow?.domain === 'site_profile' && workflow.draftProposal
				? JSON.stringify(workflow.draftProposal)
				: '';
		}
	};

	render();
	window.addEventListener(ORION_STATE_CHANGED_EVENT, render);
	window.addEventListener('storage', render);
	window.addEventListener('focus', render);
	siteProfileTypeSelect?.addEventListener('change', renderSelected);
}
