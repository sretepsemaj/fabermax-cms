// Shared field definitions for the server-rendered and dynamically added editors.
// Site-specific wording belongs in CMS content, never in these defaults.
export const HOME_STATEMENT_FIELDS = [
	{ key: 'quote', label: 'Quotation', rows: 3 },
	{ key: 'attribution', label: 'Attribution (including any punctuation)', rows: 2 },
	{ key: 'paragraph_one', label: 'First paragraph', rows: 5 },
	{ key: 'paragraph_two', label: 'Second paragraph', rows: 5 },
] as const;
