import { ORION_STATE_CHANGED_EVENT, loadOrionState } from '../../../orion/core/storage';
import { getStagedSiteProfileDisplay } from '../../../orion/core/workflow/siteProfile';
import type { SiteProfile } from '../../core/types';

type DisplayLabels = {
	savedStatus: string;
	stagedStatus: string;
	mediaRolesEmpty: string;
	starterPagesEmpty: string;
	artistPortfolioLabel: string;
};

function humanizeToken(value: string): string {
	return value
		.split(/[_-]+/g)
		.filter(Boolean)
		.map((part) => part.charAt(0).toUpperCase() + part.slice(1))
		.join(' ');
}

function labelForProfileOption(profile: SiteProfile, artistPortfolioLabel: string): string {
	if (profile.profile_key === 'artist_portfolio') return artistPortfolioLabel;
	return profile.label?.trim() || humanizeToken(profile.profile_key);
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

function buildMediaRoleChip(label: string): string {
	return `
		<span class="rounded-full border border-[var(--admin-color-field-border)] bg-[var(--admin-color-disabled-bg)] px-2 py-1 text-xs font-medium text-[var(--admin-color-field-text)]">
			${label}
		</span>
	`;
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
		stagedStatus: root.dataset.stagedStatus || 'Draft changes visible here',
		mediaRolesEmpty: root.dataset.mediaRolesEmpty || 'Orion will choose these during Site Profile setup.',
		starterPagesEmpty: root.dataset.starterPagesEmpty || 'No published navigation pages yet. Orion will suggest and create them during Site Profile setup.',
		artistPortfolioLabel: root.dataset.artistPortfolioLabel || 'General Website',
	};

	const statusEl = root.querySelector('[data-site-profile-display-status]') as HTMLElement | null;
	const typeSelect = root.querySelector('[data-site-profile-type-select]') as HTMLSelectElement | null;
	const starterPagesList = root.querySelector('[data-site-profile-starter-pages-list]') as HTMLElement | null;
	const mediaRolesEl = root.querySelector('[data-site-profile-media-roles]') as HTMLElement | null;
	const collectionsInput = root.querySelector('[data-site-profile-collections-input]') as HTMLInputElement | null;

	const render = (): void => {
		const workflow = loadOrionState().workflowsByPath['/admin/site-profile'] ?? null;
		const staged = getStagedSiteProfileDisplay(workflow, savedProfile);

		if (!staged) {
			if (statusEl) {
				statusEl.textContent = labels.savedStatus;
				statusEl.hidden = !labels.savedStatus;
			}
			return;
		}

		if (statusEl) {
			statusEl.hidden = false;
			statusEl.textContent = labels.stagedStatus;
		}

		const displayProfile = staged.display.profile;

		if (typeSelect) {
			typeSelect.innerHTML = '';

			const defaultOption = document.createElement('option');
			defaultOption.value = 'artist_portfolio';
			defaultOption.textContent = labels.artistPortfolioLabel;
			defaultOption.selected = displayProfile.profile_key === 'artist_portfolio';
			typeSelect.appendChild(defaultOption);

			if (displayProfile.profile_key !== 'artist_portfolio') {
				const option = document.createElement('option');
				option.value = displayProfile.profile_key;
				option.textContent = labelForProfileOption(displayProfile, labels.artistPortfolioLabel);
				option.selected = true;
				typeSelect.appendChild(option);
			}
		}

		if (starterPagesList) {
			const pages = staged.display.starterPages;
			starterPagesList.innerHTML = pages.length
				? pages.map((page) => buildStarterPageRow(page.title, page.path, page.template)).join('')
				: buildStarterPageEmpty(labels.starterPagesEmpty);
		}

		if (mediaRolesEl) {
			const roles = displayProfile.media_vocabulary.roles.map(humanizeToken);
			mediaRolesEl.innerHTML = roles.length
				? roles.map((label) => buildMediaRoleChip(label)).join('')
				: `<span class="text-[var(--admin-color-field-placeholder)]">${labels.mediaRolesEmpty}</span>`;
		}

		if (collectionsInput) {
			collectionsInput.value = displayProfile.media_vocabulary.collections.join(', ');
		}
	};

	render();
	window.addEventListener(ORION_STATE_CHANGED_EVENT, render);
	window.addEventListener('storage', render);
	window.addEventListener('focus', render);
}
