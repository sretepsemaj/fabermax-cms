export type ApiError = Error & {
	status?: number;
	detail?: unknown;
};

export type ApiFetchOptions = RequestInit & {
	apiBaseUrl?: string;
	parseAs?: "json" | "text" | "none";
};

export type BaseOptions = {
	apiBaseUrl?: string;
	headers?: HeadersInit;
};