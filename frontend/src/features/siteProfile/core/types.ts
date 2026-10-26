export type MediaVocabulary = {
	roles: string[];
	collections: string[];
};

export type SiteLocalization = {
	admin_locale: string;
	fallback_locale: string;
	enabled_locales: string[];
};

export type DefaultPageDefinition = {
	title: string;
	path: string;
	template: string;
};

export type SetupQuestion = {
	key: string;
	question: string;
	examples: string[];
};

export type SiteProfileStatus = 'active' | 'draft';

export type SiteProfile = {
	id: number;
	profile_key: string;
	profile_version: string;
	label: string;
	description: string;
	// The API only returns SiteProfileStatus values; typed as string so Orion's
	// display view can keep merging its proposal status (schema audit C17).
	status: string;
	media_vocabulary: MediaVocabulary;
	localization: SiteLocalization;
	template_defaults: Record<string, unknown>;
	setup_questions: SetupQuestion[];
	agent_notes: string;
	metadata: Record<string, unknown>;
	created_at: string | null;
	updated_at: string | null;
};

/** Body for PUT /admin/v1/site-profile (full replace): everything except read-only fields. */
export type SiteProfileReplacePayload = Omit<SiteProfile, 'id' | 'created_at' | 'updated_at' | 'status'> & {
	status: SiteProfileStatus;
};
