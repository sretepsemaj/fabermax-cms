import { apiFetch } from '../../../../lib/api';
import type { BaseOptions } from '../../../../lib/types';

export type CustomDomain = {
	domain: string | null;
	github_pages_host: string | null;
	mail_records: string[] | null;
};

export type DnsRecordCheck = {
	name: string;
	type: 'A' | 'AAAA' | 'CNAME';
	expected: string[];
	found: string[];
	required: boolean;
	ok: boolean;
	message: string;
};

export type MailCheck = {
	status: 'unchanged' | 'changed' | 'none' | 'unknown';
	before: string[] | null;
	now: string[];
	message: string;
};

export type CustomDomainCheck = {
	domain: string;
	ready: boolean;
	records: DnsRecordCheck[];
	mail: MailCheck;
	message: string;
};

export async function getAdminCustomDomain(options: BaseOptions = {}): Promise<CustomDomain> {
	const data = await apiFetch<{ custom_domain?: CustomDomain }>('/admin/v1/custom-domain', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	if (!data.custom_domain) throw new Error('Custom domain was not returned.');
	return data.custom_domain;
}
