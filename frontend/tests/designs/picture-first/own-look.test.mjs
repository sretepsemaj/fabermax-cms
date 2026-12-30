import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {renderSitePage} from '../../../src/designs/picture-first/site.ts';
import {renderNotFound} from '../../../src/designs/picture-first/templates/not-found.ts';
import {lookFonts,lookFont} from '../../../src/designs/picture-first/fonts.ts';
import {lookFixture,lookPaths} from './look-fixture.mjs';
import {applyOwnLook} from '../../../src/designs/picture-first/parts/look/index.ts';
test('DES-LOOK-3 every preset and Classic header control meaning',()=>{
 const input=lookFixture();
 for(const preset of ['logo-site-center-links-below-center','stacked-centered','logo-site-inline-split','logo-left-links-below-site-left','theme_inline_split','brand_action','unknown']){
  const css=applyOwnLook('<head></head>',input.site,{layout_preset:preset});
  assert.ok(css.includes('flex-direction:'+(['logo-site-center-links-below-center','stacked-centered'].includes(preset)?'column':'row')));
 }
 for(const [field,values] of Object.entries({brand_font_size:{sm:'1rem',md:'1.25rem',lg:'1.5rem',xl:'1.75rem'},brand_font_weight:{normal:'400',medium:'500',semibold:'600',bold:'700'},brand_letter_spacing:{narrow:'-.01em',normal:'0em',wide:'.08em'},nav_letter_spacing:{narrow:'-.01em',normal:'0em',wide:'.08em'},link_spacing:{tight:'12px',normal:'20px',wide:'32px'},nav_text_transform:{none:'none',uppercase:'uppercase'}}))for(const [choice,value] of Object.entries(values)){
  const css=applyOwnLook('<head></head>',input.site,{[field]:choice});const property=field.endsWith('font_size')?'font-size':field.endsWith('font_weight')?'font-weight':field==='link_spacing'?'gap':field==='nav_text_transform'?'text-transform':'letter-spacing';assert.ok(css.includes(property+':'+value),field+' '+choice);
 }
});
const sharedStyles=html=>[...html.matchAll(/<style(?! data-site-look="own")[^>]*>([^]*?)<\/style>/g)].map(m=>m[1]);
const scripts=html=>[...html.matchAll(/<script[^>]*>([^]*?)<\/script>/g)].map(m=>m[1]);
test('DES-LOOK-1 both default look settings omit own styling from every page and missing response',async()=>{
 for(const look of [undefined,'picture_first'])for(const path of lookPaths){const input=lookFixture();input.site.identity.look=look;input.header={layout_preset:'picture-first',sticky:false};input.path=path;input.href=p=>'/folio'+p;const drawn=await renderSitePage(input);assert.equal(drawn.kind,'page');for(const html of [drawn.html,renderNotFound(input)])assert.doesNotMatch(html,/data-site-look="own"/);}
});
test('DES-LOOK-1..3 additive drawing, safe values, local fonts and original motion',async()=>{
 for(const path of lookPaths){const input={...lookFixture(),path};const own=await renderSitePage(input);assert.equal(own.kind,'page');const original=await renderSitePage({...input,site:{...input.site,identity:{...input.site.identity,look:undefined}}});assert.deepEqual(sharedStyles(own.html),sharedStyles(original.html));assert.deepEqual(scripts(own.html),scripts(original.html));assert.equal(own.html.match(/data-site-look="own"/g).length,1);assert.doesNotMatch(own.html,/fonts\.(googleapis|gstatic)\.com/);}
 const input={...lookFixture(),path:'/about',href:p=>'/folio'+p};input.site.theme.fonts.heading='bad</style><script>alert(1)</script>';input.site.theme.fonts.brand='https://bad.invalid/font.ttf';input.site.theme.colors.palette.text='red;}body{display:none}';const {html}=await renderSitePage(input);assert.doesNotMatch(html,/bad.invalid|alert\(1\)|red;}body/);assert.match(html,/--ink:#1f1e1c/);assert.match(html,/\/folio\/fonts\//);assert.doesNotMatch(html,/\/folio\/folio/);assert.match(renderNotFound(input),/data-site-look="own"/);
});
test('DES-LOOK-2 existing template-check stacks resolve only to catalogue CSS',()=>{
 for(const font of lookFonts)for(const alias of font.aliases??[]){
  assert.equal(lookFont(alias)?.key,font.key);
  const input=lookFixture();input.site.theme.fonts={primary:alias,heading:alias,brand:alias,nav:alias};
  const css=applyOwnLook('<head></head>',input.site);
  assert.ok(css.includes('font-family:'+font.stack));assert.ok(!css.includes(alias));
  assert.equal(lookFont(alias+'; color:red'),undefined);
  assert.equal(lookFont(alias+', Unlisted Font'),undefined);
 }
 for(const value of ['Georgia, "Unlisted Font", serif','DejaVu Sans','url(https://outside.invalid/font)'])assert.equal(lookFont(value),undefined);
});
test('DES-LOOK-2 catalogue packaged parity, original allowed formats and individual licences',()=>{
 const canonical=readFileSync(new URL('../../../src/designs/picture-first/fonts.json',import.meta.url));assert.deepEqual(canonical,readFileSync(new URL('../../../../backend/app/services/site_config/fonts.json',import.meta.url)));
 for(const font of lookFonts){assert.equal(lookFont(font.stack)?.key,font.key);assert.equal(lookFont(font.label)?.key,font.key);if(!font.faces)continue;const license=readFileSync(new URL('../../../public'+font.license,import.meta.url),'utf8');assert.equal([/SIL OPEN FONT LICENSE[,\s]+Version\s+1\.1/i,/Apache License[\s\S]{0,100}Version 2\.0/i,/UBUNTU FONT LICENCE\s+Version\s+1\.0/i].filter(pattern=>pattern.test(license)).length,1);if(font.key==='ubuntu')assert.match(license,/UBUNTU FONT LICENCE/);for(const face of font.faces){const bytes=readFileSync(new URL('../../../public'+face.path,import.meta.url));assert.ok(bytes.length>1000);assert.equal(face.path.split('/').at(-1),decodeURIComponent(new URL(face.source).pathname.split('/').at(-1)));assert.ok(face.format==='woff2'?bytes.subarray(0,4).toString()==='wOF2':face.format==='truetype'&&(bytes.readUInt32BE(0)===0x10000||bytes.subarray(0,4).toString()==='true'));}}
 assert.equal(lookFont('Arial; color:red'),undefined);
});
test('DES-LOOK-3 DES-SCR-1 the own look uses only the named screens, resolved like every Picture First stylesheet',async()=>{
 const {checkStylesheet}=await import('../../../src/designs/picture-first/screens/stylesheet-check.ts');
 const {ownLookCss}=await import('../../../src/designs/picture-first/parts/look/index.ts');
 for(const preset of ['logo-site-inline-split','logo-site-center-links-below-center']){
  const input=lookFixture();
  const raw=ownLookCss(input.site,{layout_preset:preset});
  assert.deepEqual(checkStylesheet(raw,'look.css'),[]);
  assert.match(raw,/@media \(--tablet\)/);assert.match(raw,/@media \(--sideways\)/);
  const drawn=applyOwnLook('<head></head>',input.site,{layout_preset:preset});
  assert.doesNotMatch(drawn,/--tablet|--sideways|--laptop|@custom-media|max-width:599px|min-width:768px/);
  assert.match(drawn,/min-width: 600px/);
 }
});
