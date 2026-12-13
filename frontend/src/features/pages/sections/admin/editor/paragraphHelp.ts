/** Picture First paragraph controls share this hint, including cloned list items. */
export const PARAGRAPH_LINK_HELP = 'To add a link, write [words](address)';
export const paragraphField = (name: string): boolean => ['body', 'story', 'intro', 'text', 'answer', 'name', 'address', 'hours', 'location'].includes(name);
export const paragraphHelpHtml = (enabled: boolean): string => enabled ? `<span class="text-xs font-normal text-[var(--site-color-text-muted)]">${PARAGRAPH_LINK_HELP}</span>` : '';

export function helpTypedParagraphs(card: HTMLElement): void {
  card.querySelectorAll<HTMLInputElement | HTMLTextAreaElement>('[data-section-field]').forEach(input => {
    if (paragraphField(input.dataset.sectionField!)) input.insertAdjacentHTML('afterend', paragraphHelpHtml(true));
  });
}
