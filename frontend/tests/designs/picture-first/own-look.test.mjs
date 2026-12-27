import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync, mkdtempSync, readdirSync, mkdirSync, writeFileSync, rmSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {join} from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
import {after} from 'node:test';
import {renderSitePage} from '../../../src/designs/picture-first/site.ts';
import {renderNotFound} from '../../../src/designs/picture-first/templates/not-found.ts';
// Verbatim pre-edit sources carry .txt to keep Astro from typechecking relocated imports.
const frozen = mkdtempSync(join(tmpdir(), 'look-base-'));
function restore(source, target) { mkdirSync(target,{recursive:true});for(const entry of readdirSync(source,{withFileTypes:true})){const from=join(source,entry.name),to=join(target,entry.name.replace(/\.ts\.txt$/,'.ts'));if(entry.isDirectory())restore(from,to);else writeFileSync(to,readFileSync(from));} }
restore(fileURLToPath(new URL('../../fixtures/look-base/designs',import.meta.url)),frozen);
const {renderSitePage:base}=await import(pathToFileURL(join(frozen,'picture-first/site.ts')));
const {renderNotFound:base404}=await import(pathToFileURL(join(frozen,'picture-first/templates/not-found.ts')));
after(()=>rmSync(frozen,{recursive:true,force:true}));
import {lookFonts,lookFont} from '../../../src/designs/picture-first/fonts.ts';
import {legacyDefaultHome} from './legacy-home.ts';
import {lookFixture,lookPaths} from './look-fixture.mjs';
import {applyOwnLook} from '../../../src/designs/picture-first/look.ts';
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
const style=html=>[...html.matchAll(/<style[^>]*>([^]*?)<\/style>/g)].map(m=>m[1]);
const scripts=html=>[...html.matchAll(/<script[^>]*>([^]*?)<\/script>/g)].map(m=>m[1]);
test('DES-LOOK-1 default complete documents equal preserved pre-edit sources under the same Node loader',async()=>{
 for(const look of [undefined,'picture_first'])for(const path of lookPaths){const input=lookFixture();input.site.identity.look=look;input.header={layout_preset:'picture-first',sticky:false};input.path=path;input.href=p=>'/folio'+p;const drawn=await renderSitePage(input);assert.deepEqual(path==='/' ? {...drawn,html:legacyDefaultHome(drawn.html)} : drawn,await base(input));assert.equal(renderNotFound(input),base404(input));}
});
test('DES-LOOK-1..3 additive drawing, safe values, local fonts and original motion',async()=>{
 for(const path of lookPaths){const input={...lookFixture(),path};const own=await renderSitePage(input);assert.equal(own.kind,'page');const original=await base({...input,site:{...input.site,identity:{...input.site.identity,look:undefined}}});assert.equal(style(own.html).length,style(original.html).length+2);assert.deepEqual(style(path==='/' ? legacyDefaultHome(own.html) : own.html).slice(0,-2),style(original.html));assert.deepEqual(scripts(own.html),scripts(original.html));assert.equal(own.html.match(/data-site-look="own"/g).length,1);assert.doesNotMatch(own.html,/fonts\.(googleapis|gstatic)\.com/);}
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
 const {ownLookCss}=await import('../../../src/designs/picture-first/look.ts');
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
