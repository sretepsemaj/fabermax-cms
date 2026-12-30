// A link field in a slot section's form: its words, and where it goes, picked
// rather than typed: one of the site's pages, a website, an email address or a
// phone number. The address is built from the choice (https://, mailto:, tel:),
// so nothing the page could not save can be entered.
import { escapeHtml } from './fields';

export type SitePage = { path: string; title: string };
type LinkKind = '' | 'page' | 'web' | 'email' | 'phone';

const field = 'rounded border px-3 py-2 font-normal';
const KINDS: [LinkKind, string][] = [
	['', 'Choose where it goes'],
	['page', 'A page of this site'],
	['web', 'A website'],
	['email', 'An email address'],
	['phone', 'A phone number'],
];
const PLACEHOLDERS: Record<string, string> = { web: 'www.example.com', email: 'name@example.com', phone: '(555) 123-4567' };

/** The kind of a stored address, and what its text box shows. */
function parse(href: string): { kind: LinkKind; text: string } {
	if (!href) return { kind: '', text: '' };
	if (href.startsWith('/') || href.startsWith('#')) return { kind: 'page', text: href };
	if (href.startsWith('mailto:')) return { kind: 'email', text: href.slice(7) };
	if (href.startsWith('tel:')) return { kind: 'phone', text: href.slice(4) };
	return { kind: 'web', text: href };
}

export function linkFieldHtml(title: string, link: Record<string, any>, pages: SitePage[], example: string, siteOnly: boolean | 'door' = false, story = false): string {
	const { kind, text } = parse(String(link.href ?? ''));
	const known = pages.some((page) => page.path === text);
	// An address no page has (a document, a part of a page) stays a choice, so it is kept.
	const extra = kind === 'page' && text && !known ? `<option value="${escapeHtml(text)}" selected>Other: ${escapeHtml(text)}</option>` : '';
	const pageOptions = pages
		.map((page) => `<option value="${escapeHtml(page.path)}" ${kind === 'page' && page.path === text ? 'selected' : ''}>${escapeHtml(page.title)} (${escapeHtml(page.path)})</option>`)
		.join('');
	const kinds = KINDS.filter(([value]) => !siteOnly || value === '' || value === 'page' || (siteOnly === 'door' && value === 'web')).map(([value, label]) => `<option value="${value}" ${value === kind ? 'selected' : ''}>${label}</option>`).join('');
	const exampleLine = example ? `<span class="text-xs font-normal text-[var(--site-color-text-muted)]">Example: ${escapeHtml(example)}</span>` : '';
	return `${title}<div class="grid gap-2 sm:grid-cols-2">
		<label class="grid gap-1 text-sm">${story ? 'What it says' : 'Words on the button or link'}<input class="${field}" data-slot-link="label" value="${escapeHtml(link.label)}" />${exampleLine}</label>
		<label class="grid gap-1 text-sm">${story ? 'Where it goes' : 'Goes to'}<select class="${field}" data-slot-link-kind>${kinds}</select></label>
	</div>
	<select class="${field} ${kind === 'page' ? '' : 'hidden'}" data-slot-link-page aria-label="Which page"><option value="">Choose a page</option>${pageOptions}${extra}</select>
	<input class="${field} ${kind && kind !== 'page' ? '' : 'hidden'}" data-slot-link-text aria-label="Address" value="${kind && kind !== 'page' ? escapeHtml(text) : ''}" placeholder="${escapeHtml(PLACEHOLDERS[kind] ?? '')}" />`;
}

/** Shows the page list or the address box for the kind just chosen. */
export function handleLinkKindChange(target: HTMLElement): boolean {
	const select = target.closest<HTMLSelectElement>('[data-slot-link-kind]');
	const wrapper = select?.closest<HTMLElement>('[data-slot-kind="link"]');
	if (!select || !wrapper) return false;
	const kind = select.value as LinkKind;
	const page = wrapper.querySelector<HTMLSelectElement>(':scope > [data-slot-link-page]');
	const text = wrapper.querySelector<HTMLInputElement>(':scope > [data-slot-link-text]');
	page?.classList.toggle('hidden', kind !== 'page');
	if (text) {
		text.classList.toggle('hidden', !kind || kind === 'page');
		text.placeholder = PLACEHOLDERS[kind] ?? '';
	}
	return true;
}

/** The address the choice makes: a page's path, https://…, mailto:…, tel:…; '' when not chosen yet. */
export function linkHref(wrapper: Element): string {
	const kind = (wrapper.querySelector<HTMLSelectElement>(':scope [data-slot-link-kind]')?.value ?? '') as LinkKind;
	const text = wrapper.querySelector<HTMLInputElement>(':scope > [data-slot-link-text]')?.value.trim() ?? '';
	if (kind === 'page') return wrapper.querySelector<HTMLSelectElement>(':scope > [data-slot-link-page]')?.value ?? '';
	if (!text) return '';
	if (kind === 'email') return `mailto:${text.replace(/^mailto:/i, '')}`;
	if (kind === 'phone') return `tel:${text.replace(/^tel:/i, '').replace(/[^\d+]/g, '')}`;
	if (kind === 'web') return /^https?:\/\//i.test(text) ? text : `https://${text}`;
	return '';
}

/** What is wrong with the link as filled in, in plain words; '' when it is fine or empty. */
export function linkProblem(wrapper: Element): string {
	const label = wrapper.querySelector<HTMLInputElement>('[data-slot-link="label"]')?.value.trim() ?? '';
	const kind = wrapper.querySelector<HTMLSelectElement>('[data-slot-link-kind]')?.value ?? '';
	const text = wrapper.querySelector<HTMLInputElement>(':scope > [data-slot-link-text]')?.value.trim() ?? '';
	const href = linkHref(wrapper);
	if (!label && !href) return '';
	if (!label) return 'Add the words on the button or link.';
	if (!kind) return 'Choose where it goes.';
	if (kind === 'page' && !href) return 'Choose a page.';
	if (kind === 'email' && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(text)) return 'That does not look like an email address.';
	if (kind === 'phone' && href.replace(/\D/g, '').length < 7) return 'That does not look like a phone number.';
	if (kind === 'web' && !/^(https?:\/\/)?[^\s/]+\.[^\s]+$/i.test(text)) return 'That does not look like a website address.';
	return '';
}
