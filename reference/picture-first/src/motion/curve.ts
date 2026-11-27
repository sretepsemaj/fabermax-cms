/** @clause MOT-CUR-1 */
export type FadeWindow = readonly [number, number];

/** @clause MOT-CUR-1 */
export interface ChannelCurve {
  readonly fadeIn: FadeWindow;
  readonly shown: FadeWindow;
  readonly fadeOut: FadeWindow;
}

/** @clause MOT-CUR-1 */
export interface Curve {
  readonly pic: ChannelCurve;
  readonly words: ChannelCurve;
}

/** @clause MOT-CUR-1 */
export interface CurveSample {
  readonly pic: number;
  readonly words: number;
}

function objectWithKeys(input: unknown, keys: readonly string[]): Record<string, unknown> {
  if (typeof input !== "object" || input === null || Array.isArray(input)) {
    throw new RangeError("Expected a curve object");
  }
  const actual = Object.keys(input);
  if (actual.length !== keys.length || !keys.every(key => actual.includes(key))) {
    throw new RangeError("Unexpected curve keys");
  }
  return input as Record<string, unknown>;
}

function windowCopy(input: unknown): FadeWindow {
  if (!Array.isArray(input) || input.length !== 2) throw new RangeError("Expected a window");
  const [a, b] = input;
  for (const value of [a, b]) {
    if (typeof value !== "number" || !Number.isFinite(value) || value < 0 || value > 1) {
      throw new RangeError("Invalid window endpoint");
    }
  }
  return Object.freeze([a, b]) as FadeWindow;
}

function channelCopy(input: unknown): ChannelCurve {
  const channel = objectWithKeys(input, ["fadeIn", "shown", "fadeOut"]);
  const fadeIn = windowCopy(channel.fadeIn);
  const shown = windowCopy(channel.shown);
  const fadeOut = windowCopy(channel.fadeOut);
  if (!(fadeIn[0] < fadeIn[1] && fadeIn[1] === shown[0] &&
        shown[0] <= shown[1] && shown[1] === fadeOut[0] && fadeOut[0] < fadeOut[1])) {
    throw new RangeError("Windows must be ordered and contiguous");
  }
  return Object.freeze({ fadeIn, shown, fadeOut });
}

/**
 * Validate and detach a deeply immutable whole curve.
 * @clause MOT-CUR-1, MOT-CUR-2
 */
export function defineCurve(input: unknown): Curve {
  const root = objectWithKeys(input, ["pic", "words"]);
  const pic = channelCopy(root.pic);
  const words = channelCopy(root.words);
  if (words.fadeIn[0] < pic.fadeIn[1] || words.fadeOut[1] > pic.fadeOut[0]) {
    throw new RangeError("The picture must arrive first and leave last");
  }
  return Object.freeze({ pic, words });
}

/** @clause MOT-CUR-1 */
export const PICTURE_FIRST_CURVE: Curve = defineCurve({
  pic: { fadeIn: [0.04, 0.24], shown: [0.24, 0.82], fadeOut: [0.82, 0.95] },
  words: { fadeIn: [0.24, 0.40], shown: [0.40, 0.66], fadeOut: [0.66, 0.78] },
});

function sampleChannel(channel: ChannelCurve, p: number): number {
  const [a, b] = channel.fadeIn;
  const [c, d] = channel.fadeOut;
  if (p <= a || p >= d) return 0;
  if (p < b) return (p - a) / (b - a);
  if (p <= c) return 1;
  return (d - p) / (d - c);
}

/**
 * Sample both channels of an explicitly supplied, validated curve.
 * @clause MOT-CUR-1, MOT-CUR-2
 */
export function sampleCurve(curve: Curve, progress: number): CurveSample {
  if (typeof progress !== "number" || !Number.isFinite(progress)) {
    throw new RangeError("Progress must be finite");
  }
  const validated = defineCurve(curve);
  const p = Math.max(0, Math.min(1, progress));
  return { pic: sampleChannel(validated.pic, p), words: sampleChannel(validated.words, p) };
}
