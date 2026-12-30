export function asInputValue(el: Element | null): string {
	if (!el) return '';
	if ('value' in el) return String((el as HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement).value ?? '');
	return '';
}
