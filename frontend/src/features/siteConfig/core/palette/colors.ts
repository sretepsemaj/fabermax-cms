// Color arithmetic for the palette card: mixing, hue turns and contrast (WCAG 2). The
// backend does the same check before it stores a palette (services/site_config/palette/).
type RGB = [number, number, number];

function rgb(hex: string): RGB {
	return [1, 3, 5].map((start) => Number.parseInt(hex.slice(start, start + 2), 16)) as RGB;
}

function hex(parts: number[]): string {
	return `#${parts.map((part) => Math.round(Math.min(255, Math.max(0, part))).toString(16).padStart(2, '0')).join('')}`;
}

// `amount` of `color` into `other`, like CSS color-mix(in srgb, color amount, other).
export function mix(color: string, other: string, amount: number): string {
	const first = rgb(color);
	const second = rgb(other);
	return hex(first.map((part, index) => part * amount + second[index] * (1 - amount)));
}

export function luminance(color: string): number {
	const [red, green, blue] = rgb(color).map((value) => {
		const part = value / 255;
		return part <= 0.03928 ? part / 12.92 : ((part + 0.055) / 1.055) ** 2.4;
	});
	return 0.2126 * red + 0.7152 * green + 0.0722 * blue;
}

// From 1 (the same) to 21 (black on white).
export function contrast(first: string, second: string): number {
	const [lighter, darker] = [luminance(first), luminance(second)].sort((a, b) => b - a);
	return (lighter + 0.05) / (darker + 0.05);
}

function toHsl(color: string): [number, number, number] {
	const [red, green, blue] = rgb(color).map((part) => part / 255);
	const max = Math.max(red, green, blue);
	const min = Math.min(red, green, blue);
	const light = (max + min) / 2;
	if (max === min) return [0, 0, light];
	const delta = max - min;
	const saturation = light > 0.5 ? delta / (2 - max - min) : delta / (max + min);
	const hue = max === red ? (green - blue) / delta + (green < blue ? 6 : 0) : max === green ? (blue - red) / delta + 2 : (red - green) / delta + 4;
	return [hue * 60, saturation, light];
}

function fromHsl(hue: number, saturation: number, light: number): string {
	const chroma = (1 - Math.abs(2 * light - 1)) * saturation;
	const part = chroma * (1 - Math.abs(((hue / 60) % 2) - 1));
	const base = light - chroma / 2;
	const sector = Math.floor(((hue % 360) + 360) % 360 / 60);
	const [red, green, blue] = [
		[chroma, part, 0], [part, chroma, 0], [0, chroma, part],
		[0, part, chroma], [part, 0, chroma], [chroma, 0, part],
	][sector];
	return hex([red, green, blue].map((value) => (value + base) * 255));
}

// The same color turned round the color wheel by `degrees`.
export function turnHue(color: string, degrees: number): string {
	const [hue, saturation, light] = toHsl(color);
	return fromHsl(hue + degrees, saturation, light);
}
