/**
 * False-only presentation: default documents keep every original byte.
 * @clause DES-TTL-1
 */
export const hiddenTitleStyles = `
.s-title .s-hidden{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);clip-path:inset(50%);white-space:nowrap;border:0}
.s-title.s-title-empty{padding:0;margin:0;gap:0;height:0;min-height:0;border:0}
`;
