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
  menu:'show_in_nav nav_parent_id nav_order nav_label',
  header:'site_name logo_path logo_media_key logo_alt_text sticky header_height show_site_name_with_logo brand_font_size brand_font_weight brand_letter_spacing brand_gap brand_max_logo_height nav_font_size nav_font_weight nav_text_transform nav_letter_spacing link_spacing show_bottom_border',
  footer:'show_site_name show_logo brand_layout logo_max_height show_page_links show_custom_links link_layout show_tagline show_social_links show_copyright show_top_border custom_links social_links copyright',
  look:'look theme',
  'header footer':'layout_preset content_width text_direction border_thickness',
};
const owners = new Map(Object.entries(fields).flatMap(([parts,keys])=>keys.split(' ').map(key=>[key,parts.split(' ')])));
function misplaced(file,source) {
  const tree = ts.createSourceFile(file,source,ts.ScriptTarget.Latest,true);
  const part = relative(design,file).match(/^parts\/(header|footer|look|menu)\//)?.[1];
  const errors = [];
  function visit(n) {
    if (ts.isTypeNode(n) || ts.isInterfaceDeclaration(n) || ts.isImportDeclaration(n) || ts.isExportDeclaration(n)) return;
    const key = ts.isPropertyAccessExpression(n) ? n.name : ts.isElementAccessExpression(n) ? n.argumentExpression :
      ts.isBindingElement(n) && ts.isObjectBindingPattern(n.parent) ? n.propertyName ?? n.name : undefined;
    const value = key && (ts.isComputedPropertyName(key) ? key.expression.text : key.text);
    if (owners.has(value) && !owners.get(value).includes(part)) errors.push(value);
    ts.forEachChild(n,visit);
  }
  visit(tree);
  return errors;
}

test('DES-PRT-1: settings reads stay in their owning production part', () => {
  const files = [...walk(design), ...['features/pages/public','features/export'].flatMap(dir => walk(join(src,dir)).filter(path=>/\/pictureFirst[^/]*\.ts$/.test(path)))];
  for (const path of files.filter(path=>path.endsWith('.ts'))) assert.deepEqual(misplaced(path,readFileSync(path,'utf8')),[],relative(src,path));
  for (const [file,expr,key] of [['cms.ts','page?.nav_order','nav_order'],['parts/header/index.ts',"site['theme']",'theme'],['parts/look/index.ts','const { layout_preset: layout } = header','layout_preset'],['templates/not-found.ts',"const {['show_site_name']: show} = footer",'show_site_name']]) assert.deepEqual(misplaced(join(design,file),expr),[key]);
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
    for (const part of ['Header','Footer']) assert.ok(source.includes('${'+variant+part+'(site'),file+' composes '+part);
  }
});
