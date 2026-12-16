import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, mkdtempSync, rmSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { tmpdir } from 'node:os';
import { createServer } from 'vite';

const root = resolve(import.meta.dirname, '../../..');
const spec = readFileSync(join(root, 'src/designs/designs.md'), 'utf8');
const table = spec.split('\n### DES-SET-3\n')[1].split('\n### ')[0];
function documented(screen) {
  const fields = new Set();
  for (const line of table.split('\n')) {
    const [, area, column] = line.split('|').map(s => s.trim());
    if (!area?.startsWith(screen)) continue;
    let prefix = area === 'Page content' ? 'content.' : '';
    for (const [, key] of column.matchAll(/`([^`]+)`/g)) {
      if (area.startsWith('Site,') && key.includes('.')) prefix = key.slice(0, key.lastIndexOf('.') + 1);
      fields.add(key.includes('.') ? key : prefix + key);
    }
    if (column.includes('every section kind')) fields.add('content.sections');
  }
  return fields;
}
function leaves(value, path = '') {
  if (Array.isArray(value)) return value.length ? value.flatMap(v => leaves(v, path)) : [path];
  if (value && typeof value === 'object' && Object.keys(value).length) return Object.entries(value).flatMap(([k,v]) => leaves(v, path ? `${path}.${k}` : k));
  return [path];
}
function check(screen, payload, groups = {}, metadata = []) {
  const rows = documented(screen);
  for (const field of leaves(payload)) {
    if (metadata.includes(field)) continue;
    const group = Object.keys(groups).find(p => field.startsWith(p + '.') && groups[p].includes(field.slice(p.length + 1)));
    const key = group ?? field;
    assert.ok(rows.has(key) || rows.has(key.replace(/\.[^.]+$/, '.*')), `${screen}: no DES-SET-3 row for saved ${field}`);
  }
}
function form(values) {
  const data = new FormData();
  for (const [key, value] of Object.entries(values)) data.set(key, String(value));
  return data;
}

test('DES-SET-4: every field at the real save boundaries has a stage row', {timeout:30000}, async () => {
  const cacheDir = mkdtempSync(join(tmpdir(), 'stage-table-'));
  const vite = await createServer({ root, cacheDir, configFile:false, envFile:false, server:{ middlewareMode:true, watch:null, ws:false, hmr:false } });
  const load = path => vite.ssrLoadModule(`/src/${path}.ts`);
  const fetch = globalThis.fetch;
  try {
    for (const [area,unlisted] of [['Site,',{theme:{scale:{unknown_leaf:[]}}}],['Footer',{content:{unknown_leaf:{}}}],['Header',{unknown_leaf:null}],['Page',{content:{unknown_leaf:false}}]]) {
      assert.throws(()=>check(area,unlisted),/unknown_leaf/);
    }
    const {parseSiteConfigForm} = await load('features/siteConfig/admin/forms/siteConfigForm');
    const {SITE_THEME_LAYOUT_KEYS, SITE_THEME_COLOR_KEYS, SITE_THEME_RADIUS_KEYS} = await load('features/siteConfig/admin/forms/themeFields');
    const {PALETTE_KEYS} = await load('features/siteConfig/core/palette/index');
    const site = form({site_name:'Studio', tagline:'Work', look:'own', page_design:'picture_first', logo_media_key:'mark', logo_alt_text:'Studio', default_seo_title:'Home', default_seo_description:'Pictures', theme_preset_key:'custom', palette_source:'ready', palette_ready_key:'studio'});
    for (const role of ['brand','nav','primary','heading']) site.set(role+'_font','ubuntu');
    for (const [name,value] of Object.entries({text_size:'standard',contrast:'balanced',spacing:'comfortable',motion:'subtle',pictures:'whole'})) site.set('scale_'+name,value);
    for (const [keys,prefix,value] of [[PALETTE_KEYS,'palette','#223344'],[SITE_THEME_COLOR_KEYS,'theme_colors','#334455'],[SITE_THEME_LAYOUT_KEYS,'theme_layout','1rem'],[SITE_THEME_RADIUS_KEYS,'theme_radius','1rem']]) {
      for (const key of keys) site.set(prefix+'_'+key,value);
    }
    const colors = { 'theme.colors.palette':PALETTE_KEYS };
    for (const key of SITE_THEME_COLOR_KEYS) {
      const [component,...rest] = key.split('_');
      (colors['theme.colors.'+component] ??= []).push(rest.join('_'));
    }
    // Theme preset identifier and palette provenance are editor metadata, not drawing controls.
    check('Site,',parseSiteConfigForm(site),colors,['theme.preset_key','theme.colors.palette.source','theme.colors.palette.ready_key']);
    const {DEFAULT_HEADER_NAV_SETTINGS} = await load('features/headerNav/core/defaults');
    const {parseHeaderNavSettingsForm} = await load('features/headerNav/admin/forms/headerNavForm');
    check('Header',parseHeaderNavSettingsForm(form(DEFAULT_HEADER_NAV_SETTINGS)));
    const {getDefaultFooterSettings} = await load('features/footer/public/api');
    const {parseFooterSettingsForm} = await load('features/footer/admin/forms/footerForm');
    const custom = {id:'c',label:'About',href:'/about',target:'self'}, social = {id:'s',label:'Gallery',platform:'social',href:'https://example.org'};
    check('Footer',parseFooterSettingsForm(form({...getDefaultFooterSettings(), custom_links_json:JSON.stringify([custom]),social_links_json:JSON.stringify([social]),tagline:'Work',copyright_mode:'custom',copyright_text:'Owned'})), {
      'content.custom_links':Object.keys(custom), 'content.social_links':Object.keys(social), 'content.copyright':['mode','text'],
    });
    const {POST} = await load('pages/admin/action/pages/update');
    for (const [template, content] of [['content',{show_page_header:false,sections:[{id:'s',type:'slot_section',layout:'slot_section.text',content:{values:{body:'Words'}}}]}],['media',{opens_as:'grid',show_page_header:true,page_header:{heading:'Gallery',intro:'New work'}}]]) {
      let saved;
      globalThis.fetch = async (input, init) => {
        const request = new Request(input, init);
        const page = { id:1, path:'/work', title:'Work', template, content };
        if (request.method === 'PATCH') saved = await request.json();
        return Response.json({ok:true,data:{page}});
      };
      const url = new URL('https://offline.test/admin/save');
      const body = form({id:1,title:'Work',path:'/work',published:true,nav_parent_id:2,nav_label:'Galleries',nav_order:3,show_in_nav:true,show_children_as_dropdown:true,seo_title:'New work',seo_description:'Art',seo_checked:true,content_json:JSON.stringify(content)});
      await POST({url,request:new Request(url,{method:'POST',body}),redirect:(path,status)=>new Response(null,{status,headers:{location:path}})});
      assert.ok(saved, 'Page action must reach its PATCH boundary');
      // schema is the section transport version; seo_checked records editorial review.
      check('Page', saved, {'content.sections':['id','type','layout','content.values.body'],'content.page_header':['heading','intro']}, ['content.schema','seo_checked']);
    }
  } finally { globalThis.fetch = fetch; await vite.close(); rmSync(cacheDir,{recursive:true,force:true}); }
});
