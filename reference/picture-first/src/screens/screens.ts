/**
 * Tested viewports, distinct from the layout names selected by screenFor.
 * @clause SCR-TEST-1
 */
export const TESTED_SIZES = Object.freeze([
  Object.freeze({ name: "phone", width: 390, height: 844 }),
  Object.freeze({ name: "phone turned", width: 844, height: 390 }),
  Object.freeze({ name: "tablet", width: 820, height: 1180 }),
  Object.freeze({ name: "tablet turned", width: 1180, height: 820 }),
  Object.freeze({ name: "laptop", width: 1440, height: 900 }),
]);

export type ScreenName = "phone" | "tablet" | "sideways" | "laptop";

/** A named layout and its shared styles. */
export interface Screen {
  readonly name: ScreenName;
  readonly query: string | null;
  readonly sideMarginPx: number;
}

/**
 * The single, ordered source of screen definitions.
 * @clause SCR-DEF-1
 */
export const SCREENS: readonly Screen[] = Object.freeze([
  Object.freeze({ name: "phone", query: null, sideMarginPx: 16 } as const),
  Object.freeze({ name: "tablet", query: "(min-width: 600px) and (max-aspect-ratio: 5/4)", sideMarginPx: 40 } as const),
  Object.freeze({ name: "sideways", query: "(min-aspect-ratio: 5/4) and (min-width: 640px)", sideMarginPx: 40 } as const),
  Object.freeze({ name: "laptop", query: "(min-aspect-ratio: 5/4) and (min-width: 1100px)", sideMarginPx: 64 } as const),
]);

// Interpret the media features used by our definitions, not a second set of breakpoints.
function matches(query: string, width: number, height: number): boolean {
  return query.split(" and ").every((feature) => {
    const minimumWidth = /^\(min-width: (\d+)px\)$/.exec(feature);
    if (minimumWidth) return width >= Number(minimumWidth[1]);
    const ratio = /^\((min|max)-aspect-ratio: (\d+)\/(\d+)\)$/.exec(feature);
    if (!ratio) throw new Error(`Unsupported screen feature: ${feature}`);
    const horizontal = width * Number(ratio[3]);
    const vertical = height * Number(ratio[2]);
    return ratio[1] === "min" ? horizontal >= vertical : horizontal <= vertical;
  });
}

/**
 * Choose the last matching screen, just like the CSS cascade.
 * @clause SCR-DEF-1
 */
export function screenFor(width: number, height: number): ScreenName {
  if (!Number.isFinite(width) || width <= 0 || !Number.isFinite(height) || height <= 0) {
    throw new RangeError("Screen dimensions must be finite numbers above zero");
  }
  let result: ScreenName = "phone";
  for (const screen of SCREENS) {
    if (screen.query === null || matches(screen.query, width, height)) result = screen.name;
  }
  return result;
}

/**
 * Emit shared custom media and cascading side margins.
 * @clause SCR-DEF-1
 */
export function screensCss(): string {
  const media = SCREENS.filter((screen) => screen.query !== null);
  const definitions = media.map((screen) => `@custom-media --${screen.name} ${screen.query};`);
  const styles = SCREENS.map((screen) => {
    const rule = `:root { --side: ${screen.sideMarginPx}px; }`;
    return screen.query === null ? rule : `@media ${screen.query} { ${rule} }`;
  });
  return [...definitions, "", ...styles, ""].join("\n");
}
