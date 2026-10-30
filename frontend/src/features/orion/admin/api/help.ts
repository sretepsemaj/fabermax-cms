import { apiFetch } from '../../../../lib/api';

export type HelpAnswer = {
	answer: string;
	action_label: string | null;
	href: string | null;
	action: 'ask_orion' | 'open' | null;
	model_status: string;
};

/** Help's answer to a question asked on this admin screen. */
export async function askHelp(message: string, pathname: string): Promise<HelpAnswer> {
	return apiFetch<HelpAnswer>('/orion/v1/help/answer', {
		method: 'POST',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify({ message, pathname }),
	});
}
