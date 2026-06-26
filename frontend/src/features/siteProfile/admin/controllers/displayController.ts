import { ORION_STATE_CHANGED_EVENT, loadOrionState } from '../../../orion/core/storage';
import {
	SITE_PROFILE_STARTER_CATEGORY_DEFINITIONS,
	getStagedSiteProfileDisplay,
	starterPagesForCategory,
} from '../../../orion/core/workflow/siteProfile';
import type { SiteProfile } from '../../core/types';

type DisplayLabels = {
	savedStatus: string;
	previewStatus: string;
	stagedStatus: string;
	starterPagesEmpty: string;
	generalWebsiteLabel: string;
};

function humanizeToken(value: string): string {
	return value
		.split(/[_-]+/g)
		.filter(Boolean)
		.map((part) => part.charAt(0).toUpperCase() + part.slice(1))
		.join(' ');
}

function labelForProfileOption(profile: SiteProfile, generalWebsiteLabel: string): string {
	if (profile.profile_key === 'general_website' || profile.profile_key === 'artist_portfolio') return generalWebsiteLabel;
	return profile.label?.trim() || humanizeToken(profile.profile_key);
}

function stringMetadataValue(profile: SiteProfile, key: string): string {
	const value = profile.metadata?.[key];
	return typeof value === 'string' ? value : '';
}

function buildStarterPageRow(title: string, path: string, template: string): string {
	return `
		<div class="grid gap-1 rounded-[var(--site-radius-input)] border border-[var(--admin-color-field-border)] bg-[var(--admin-color-field-bg)] px-3 py-2 text-sm text-[var(--admin-color-field-text)] md:grid-cols-[1fr_auto] md:items-center">
			<div>
				<div class="font-medium">${title}</div>
				<div class="text-xs text-[var(--admin-color-field-placeholder)]">${path}</div>
			</div>
			<div class="text-xs font-medium uppercase text-[var(--admin-color-field-placeholder)]">${template}</div>
		</div>
	`;
}

function buildStarterPageEmpty(emptyText: string): string {
	return `
		<div class="rounded-[var(--site-radius-input)] border border-[var(--admin-color-field-border)] bg-[var(--admin-color-field-bg)] px-3 py-2 text-sm text-[var(--admin-color-field-placeholder)]">
			${emptyText}
		</div>
	`;
}

function renderStarterPagesList(
	container: HTMLElement | null,
	pages: Array<{ title: string; path: string; template: string }>,
	emptyText: string,
): void {
	if (!container) return;
	container.innerHTML = pages.length
		? pages.map((page) => buildStarterPageRow(page.title, page.path, page.template)).join('')
		: buildStarterPageEmpty(emptyText);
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

	const labels: DisplayLabels = {
		savedStatus: root.dataset.savedStatus || '',
		previewStatus: root.dataset.previewStatus || 'Preview from Orion. Review the suggested changes in the page before applying them.',
		stagedStatus: root.dataset.stagedStatus || 'Draft changes visible here',
		starterPagesEmpty: root.dataset.starterPagesEmpty || 'No launch navigation pages yet. Orion will suggest and create the first top-nav pages during Site Profile setup.',
		generalWebsiteLabel: root.dataset.generalWebsiteLabel || 'General Website',
	};

	const statusEl = root.querySelector('[data-site-profile-display-status]') as HTMLElement | null;
	const typeSelect = root.querySelector('[data-site-profile-type-select]') as HTMLSelectElement | null;
	const categorySelect = root.querySelector('[data-site-profile-starter-category-select]') as HTMLSelectElement | null;
	const starterPagesList = root.querySelector('[data-site-profile-starter-pages-list]') as HTMLElement | null;
	const draftProposalInput = root.querySelector('[data-site-profile-draft-proposal]') as HTMLInputElement | null;

	const renderPagesForSelectedCategory = (): void => {
		if (!categorySelect) return;
		const categoryPages = starterPagesForCategory(categorySelect.value);
		const savedCategoryPages = starterPagesForCategory(stringMetadataValue(savedProfile, 'starter_category_key'));
		renderStarterPagesList(
			starterPagesList,
			categoryPages.length ? categoryPages : savedCategoryPages,
			labels.starterPagesEmpty,
		);
	};

	const render = (): void => {
		const workflow = loadOrionState().workflowsByPath['/admin/site-profile'] ?? null;
		const staged = getStagedSiteProfileDisplay(workflow, savedProfile);

		if (!staged) {
			if (statusEl) {
				statusEl.textContent = labels.savedStatus;
				statusEl.hidden = !labels.savedStatus;
			}
			if (draftProposalInput) {
				draftProposalInput.value = '';
			}
			return;
		}

		if (statusEl) {
			statusEl.hidden = false;
			statusEl.textContent = staged.source.startsWith('preview_')
				? labels.previewStatus
				: labels.stagedStatus;
		}

		const displayProfile = staged.display.profile;

		if (typeSelect) {
			typeSelect.innerHTML = '';

			const defaultOption = document.createElement('option');
			defaultOption.value = 'general_website';
			defaultOption.textContent = labels.generalWebsiteLabel;
			defaultOption.selected = displayProfile.profile_key === 'general_website' || displayProfile.profile_key === 'artist_portfolio';
			typeSelect.appendChild(defaultOption);

			if (!['general_website', 'artist_portfolio'].includes(displayProfile.profile_key)) {
				const option = document.createElement('option');
				option.value = displayProfile.profile_key;
				option.textContent = labelForProfileOption(displayProfile, labels.generalWebsiteLabel);
				option.selected = true;
				typeSelect.appendChild(option);
			}
		}

		if (categorySelect) {
			const starterCategoryKey = stringMetadataValue(displayProfile, 'starter_category_key');
			if (starterCategoryKey && SITE_PROFILE_STARTER_CATEGORY_DEFINITIONS.some((definition) => definition.key === starterCategoryKey)) {
				categorySelect.value = starterCategoryKey;
			}
		}

		if (starterPagesList) {
			renderStarterPagesList(starterPagesList, staged.display.starterPages, labels.starterPagesEmpty);
		}

		if (draftProposalInput) {
			const proposal = workflow?.domain === 'site_profile' && workflow.draftProposal
				? JSON.stringify(workflow.draftProposal)
				: '';
			draftProposalInput.value = proposal;
		}
	};

	render();
	window.addEventListener(ORION_STATE_CHANGED_EVENT, render);
	window.addEventListener('storage', render);
	window.addEventListener('focus', render);
	categorySelect?.addEventListener('change', renderPagesForSelectedCategory);
}
