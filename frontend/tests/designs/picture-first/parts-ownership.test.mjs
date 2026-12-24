import test from 'node:test';
import assert from 'node:assert/strict';
import { readdirSync, readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { join, relative } from 'node:path';
import ts from 'typescript';
import { pictureFirst } from '../../../src/designs/picture-first/skin/index.ts';
import * as header from '../../../src/designs/picture-first/parts/header/index.ts';
import * as footer from '../../../src/designs/picture-first/parts/footer/index.ts';
import * as look from '../../../src/designs/picture-first/parts/look/index.ts';
import * as legacyLook from '../../../src/designs/picture-first/look.ts';
import * as menu from '../../../src/designs/picture-first/parts/menu/index.ts';
import * as text from '../../../src/designs/picture-first/templates/content/text.ts';

const src = fileURLToPath(new URL('../../../src/',import.meta.url));
const design = join(src,'designs/picture-first');
const walk = dir => readdirSync(dir,{withFileTypes:true}).flatMap(entry => entry.isDirectory() ? walk(join(dir,entry.name)) : join(dir,entry.name));
const fields = {
  menu:'show_in_nav show_children_as_dropdown nav_parent_id nav_order nav_label',
  header:'site_name logo_path logo_media_key logo_alt_text sticky header_height show_site_name_with_logo brand_font_size brand_font_weight brand_letter_spacing brand_gap brand_max_logo_height nav_font_size nav_font_weight nav_text_transform nav_letter_spacing link_spacing show_bottom_border',
  footer:'show_site_name show_logo brand_layout logo_max_height show_page_links show_custom_links link_layout show_tagline show_social_links show_copyright show_top_border custom_links social_links copyright',
  look:'look theme',
  'header footer':'layout_preset content_width text_direction border_thickness',
};
const owners = new Map(Object.entries(fields).flatMap(([parts,keys])=>keys.split(' ').map(key=>[key,parts.split(' ')])));
const contractFile = {
  header: join(src, 'features/headerNav/core/types.ts'),
  footer: join(src, 'features/footer/core/types.ts'),
};

// The checker follows receiver aliases and mapped types (e.g. Partial<HeaderNavSettings>)
// to the declaration of the field. An unknown or mixed origin isn't proof of ownership.
function declaredBy(checker, receiver, key, part) {
  const type = checker.getNonNullableType(checker.getTypeAtLocation(receiver));
  const field = checker.getPropertyOfType(type, key);
  const declarations = field?.getDeclarations();
  return declarations?.length > 0 && declarations.every(d => d.getSourceFile().fileName === contractFile[part]);
}

function misplaced(tree, checker) {
  const part = relative(design,tree.fileName).match(/^parts\/(header|footer|look|menu)\//)?.[1];
  const errors = [];
  function visit(n) {
    if (ts.isTypeNode(n) || ts.isInterfaceDeclaration(n) || ts.isImportDeclaration(n) || ts.isExportDeclaration(n)) return;
    const key = ts.isPropertyAccessExpression(n) ? n.name : ts.isElementAccessExpression(n) ? n.argumentExpression :
      ts.isBindingElement(n) && ts.isObjectBindingPattern(n.parent) ? n.propertyName ?? n.name : undefined;
    const value = key && (ts.isComputedPropertyName(key) ? key.expression.text : key.text);
    const allowed = owners.get(value);
    if (allowed && (!allowed.includes(part) || (allowed.length > 1 &&
      !declaredBy(checker, ts.isBindingElement(n) ? n.parent : n.expression, value, part)))) errors.push(value);
    ts.forEachChild(n,visit);
  }
  visit(tree);
  return errors;
}

test('DES-PRT-1: settings reads stay in their owning production part', () => {
  const files = [...walk(design), ...['features/pages/public','features/export'].flatMap(dir => walk(join(src,dir)).filter(path=>/\/pictureFirst[^/]*\.ts$/.test(path)))];
  const production = files.filter(path => path.endsWith('.ts'));
  const examples = [
    ['', 'page?.nav_order', ['nav_order']],
    ['parts/header', "site['theme']", ['theme']],
    ['parts/look', 'const { layout_preset: layout } = header', ['layout_preset']],
    ['templates', "const {['show_site_name']: show} = footer", ['show_site_name']],
    ['parts/footer', 'header.layout_preset', ['layout_preset']],
    ['parts/header', "footer['layout_preset']", ['layout_preset']],
    ['parts/footer', 'const settings = header; const { content_width: width } = settings', ['content_width']],
    ['parts/header', "const { ['border_thickness']: border } = footer", ['border_thickness']],
    ['parts/header', 'header.layout_preset', []],
    ['parts/footer', "footer['layout_preset']", []],
    ['parts/footer', 'const settings = footer; const { text_direction: dir } = settings', []],
  ];
  // Put typed examples in virtual part files so the same checker and folder rule
  // exercise both production and the deliberately misplaced reads, without disk writes.
  const snippets = new Map();
  const expected = new Map(production.map(path => [path, []]));
  for (const [i, [dir, expr, errors]] of examples.entries()) {
    const path = join(design, dir, `ownership-example-${i}.ts`);
    snippets.set(path, `
      declare const header: Partial<import('${contractFile.header}').HeaderNavSettings>;
      declare const footer: import('${contractFile.footer}').FooterSettings;
      export {};\n${expr};`);
    expected.set(path, errors);
  }
  const options = { target: ts.ScriptTarget.ESNext, module: ts.ModuleKind.ESNext, moduleResolution: ts.ModuleResolutionKind.Bundler, strict: true, types: [] };
  const host = ts.createCompilerHost(options);
  const read = host.readFile;
  host.readFile = path => snippets.get(path) ?? read(path);
  const program = ts.createProgram([...expected.keys()], options, host);
  const checker = program.getTypeChecker();
  for (const [path, errors] of expected) {
    assert.deepEqual(misplaced(program.getSourceFile(path), checker), errors, snippets.get(path) ?? relative(src, path));
  }
});

test('DES-PRT-2: templates compose chrome and old entry points reference the part functions', () => {
  for (const [name,part] of [['homeHeader',header],['sharedHeader',header],['homeFooter',footer],['sharedFooter',footer]]) assert.equal(pictureFirst[name],part[name]);
  assert.equal(legacyLook.applyOwnLook,look.applyOwnLook);
  assert.equal(text.renderContentNavigation,menu.renderContentNavigation);
  for (const path of walk(design).filter(p=>p.endsWith('.ts') && !relative(design,p).startsWith('parts/'))) {
    const code=readFileSync(path,'utf8');
    assert.doesNotMatch(code,/<(?:header|footer)\b|<(?:nav|div|details)\b[^>]*class=["'][^"']*(?:s-nav|s-menu|h-foot|c-navigation)/,relative(design,path));
  }
  for (const file of ['home/index','home/own','home/doors','media/index','media/all','content/story','content/contact','not-found']) {
    const source = readFileSync(join(design,'templates',file+'.ts'),'utf8');
    const variant = file.startsWith('home/') ? 'home' : 'shared';
    assert.ok(source.includes('${'+variant+'Header(site'), file+' composes header');
    assert.ok(source.includes('${sharedFooter(site'), file+' composes shared footer');
  }
});
