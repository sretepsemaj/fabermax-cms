export function asInputValue(el: Element | null): string {
	if (!el) return '';
	if ('value' in el) return String((el as HTMLInputElement | HTMLTextAreaElement).value ?? '');
	return '';
}

export function fieldValue(el: Element): string | boolean {
	if (el instanceof HTMLInputElement && el.type === 'checkbox') return el.checked;
	return asInputValue(el);
}
