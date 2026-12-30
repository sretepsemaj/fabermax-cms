import { apiFetch } from '../../../lib/api';
import type { BaseOptions } from '../../../lib/types';

export type ExportIssue = {
	code: string;
	severity: 'warning' | 'error';
	message: string;
	location?: string | null;
	details?: Record<string, unknown>;
};

export type MissingMediaFile = {
	url: string;
	source: string;
	resolved_path?: string | null;
};

export type ExportPreflightSummary = {
	published_page_count: number;
	published_media_count: number;
	missing_media_count: number;
	unsupported_template_count: number;
	route_issue_count: number;
	estimated_media_bytes: number;
};

export type ExportPreflightResult = {
	ready: boolean;
	summary: ExportPreflightSummary;
	warnings: ExportIssue[];
	errors: ExportIssue[];
	missing_media: MissingMediaFile[];
};

export type ExportRepoDeployKey = {
	configured: boolean;
	private_key_path: string;
	public_key_path: string;
	public_key?: string | null;
	fingerprint?: string | null;
};

export type ExportRepoConnection = {
	owner: string;
	repo: string;
	remote_url: string;
	branch: string;
	pages_source: string;
	deploy_key: ExportRepoDeployKey;
	ready_for_push: boolean;
};

export type ExportPublishResult = {
	status: 'blocked' | 'published' | 'unchanged' | 'failed';
	message: string;
	blockers: string[];
	run_id?: string | null;
	repo_path?: string | null;
	remote_url?: string | null;
	branch: string;
	commit?: string | null;
};

export type ExportBuildSettings = {
	public_site_url: string;
	base_path: string;
};

export function serializeExportBuildSettings(settings: ExportBuildSettings): string {
	return JSON.stringify({
		public_site_url: settings.public_site_url.trim(),
		base_path: settings.base_path.trim() || '/',
	});
}

export type ExportRun = {
	settings?: { public_site_url?: string | null; base_path?: string };
	id: string;
	created_at: string;
	status: string;
	stage: string;
	warnings: ExportIssue[];
	errors: ExportIssue[];
	output_path?: string | null;
};

export type ExportStatus = {
	phase: string;
	build_available: boolean;
	github_available: boolean;
	preflight: ExportPreflightResult;
	repo_connection: ExportRepoConnection;
	latest_run?: ExportRun | null;
};

export async function getAdminExportStatus(options: BaseOptions = {}): Promise<ExportStatus> {
	return await apiFetch<ExportStatus>('/admin/v1/export/status', {
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function runAdminExportPreflight(options: BaseOptions = {}): Promise<ExportPreflightResult> {
	return await apiFetch<ExportPreflightResult>('/admin/v1/export/preflight', {
		method: 'POST',
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
}

export async function createAdminExportDeployKey(options: BaseOptions = {}): Promise<ExportRepoConnection> {
	const data = await apiFetch<{ connection?: ExportRepoConnection }>('/admin/v1/export/deploy-key', {
		method: 'POST',
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	if (!data.connection) throw new Error('Export deploy key connection was not returned.');
	return data.connection;
}

export async function publishAdminExport(options: BaseOptions = {}): Promise<ExportPublishResult> {
	const data = await apiFetch<{ result?: ExportPublishResult }>('/admin/v1/export/publish', {
		method: 'POST',
		apiBaseUrl: options.apiBaseUrl,
		headers: options.headers,
	});
	if (!data.result) throw new Error('Export publish result was not returned.');
	return data.result;
}

export async function createAdminExportBuild(settings: ExportBuildSettings, options: BaseOptions = {}): Promise<ExportRun> {
	const data = await apiFetch<{ run?: ExportRun }>('/admin/v1/export/build', {
		method: 'POST',
		apiBaseUrl: options.apiBaseUrl,
		headers: {
			'Content-Type': 'application/json',
			...(options.headers || {}),
		},
		body: serializeExportBuildSettings(settings),
	});
	if (!data.run) throw new Error('Export run was not returned.');
	return data.run;
}
