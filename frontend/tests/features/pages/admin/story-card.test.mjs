import test from 'node:test';
import assert from 'node:assert/strict';
import { copyFileSync, cpSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { withDrawsEditor } from '../../../support/draws-editor.mjs';

const fixture = new URL('./story-card.astro.txt', import.meta.url);
const base = new URL('../../../fixtures/fmcms50-base/', import.meta.url);
const parts = ['Picture', 'Words', 'Button', 'Look'];
const headingNames = card => card.getByRole('heading').allTextContents();
const text = (card, name) => card.locator(`[data-slot-value="${name}"] [data-slot-input]`);

const mediaFixtures = new URL('../../../fixtures/story-card-media/', import.meta.url);
function prepareMedia(root) {
  cpSync(mediaFixtures, join(root, '.empty/media'), {recursive:true});
}

function restoreBase(root) {
  prepareMedia(root);
  // The old card imports the retired layout-builder module. It never ran on
  // the Picture First card; keep those inert imports local to the base build.
  writeFileSync(join(root,'src/features/pages/sections/admin/editor/orion.ts'), 'export const orionChangeHtml=()=>"", handleOrionClick=()=>false;');
  for (const name of ['cards','fields','slot','slotLink','summary','init','checks']) {
    copyFileSync(new URL(`${name}.ts.txt`, base), join(root, `src/features/pages/sections/admin/editor/${name}.ts`));
  }
}

async function presentation(page, card) {
  assert.deepEqual(await headingNames(card), parts);
  assert.match(await card.innerText(), /2\. Story: photo and words/);
  assert.doesNotMatch(await card.innerText(), /Section ID|feature_split|slot_section|Ready-made layout|Custom layout|Eyebrow|Template/);
  for (const name of ['Move up','Move down','Delete','Choose','Change','Remove']) assert.ok(await card.getByRole('button',{name,exact:true}).isVisible(), name);
  assert.deepEqual(await card.locator('[data-slot-input]').evaluateAll(inputs => inputs.map(el => el.labels[0].firstChild.textContent)), ['Small label','Heading','Text']);
  assert.ok(await card.getByLabel('What it says', {exact:false}).isVisible());
  assert.ok(await card.getByRole('combobox', {name:'Where it goes', exact:true}).isVisible());
  for (const width of [1180, 390]) {
    await page.setViewportSize({width,height:844});
    const img = card.locator('[data-image-preview]');
    await img.scrollIntoViewIfNeeded();
    await page.waitForFunction(() => document.querySelector('[data-section-id="feature_split"] [data-image-preview]')?.naturalHeight > 0, null, {timeout:5000});
    const box = await img.evaluate(el => ({width:el.clientWidth, height:el.clientHeight, available:el.parentElement.clientHeight, fit:getComputedStyle(el).objectFit, rem:parseFloat(getComputedStyle(document.documentElement).fontSize)}));
    assert.ok(box.width >= 12 * box.rem && box.height > 0, JSON.stringify(box));
    assert.equal(box.fit,'contain'); assert.ok(box.height <= box.available + 1, 'image fits inside its frame');
    const tops = await card.locator('[data-section-number], h3').evaluateAll(es => es.map(e=>e.getBoundingClientRect().top));
    assert.ok(tops.every((v,i)=>!i || v>tops[i-1]));
  }
  await page.setViewportSize({width:1180,height:900});
}

async function exercise({page, submit, persisted, buildEditor, layouts}, candidate) {
  const snapshots = {}, payloads = [];
  const card = page.locator('[data-page-section][data-section-id="feature_split"]');
  const alt = card.locator('[data-section-image-field="alt"]');
  const address = card.locator('[data-slot-link-text]'), kind = card.locator('[data-slot-link-kind]');
  const destination = card.locator('[data-slot-link-page]');
  const media = name => ({id:31, file_key:name, file_path:`/media/${name}.webp`, title:name, alt_text:'A new portrait', width:80, height:240, media_type:'image', status:'published'});
  await page.route('http://fixture.test/api/admin/v1/media?*', r => r.fulfill({json:{items:[media('replacement')]}}));
  let upload;
  await page.route('http://fixture.test/api/admin/v1/media/upload', async r => {
    upload = await new Response(r.request().postDataBuffer(), {headers:{'content-type':r.request().headers()['content-type']}}).formData();
    return r.fulfill({json:{media:media('uploaded')}});
  });
  async function open(key) {
    await page.goto('http://fixture.test/'+key+'/');
    await page.waitForFunction(()=> document.querySelector('[data-page-sections-editor]')?.dataset.initialized === 'true',null,{timeout:5000});
    await page.locator('details').evaluateAll(es=>es.forEach(e=>e.open=true));
    await card.locator('[data-section-number]').click();
  }
  for (const key of ['classic-content','pf-content','pf-contact']) {
    await open(key);
    const items = page.locator('[data-page-section]');
    snapshots[key] = await items.evaluateAll(es => es.filter(e=>e.dataset.sectionId !== 'feature_split').map(e=>({id:e.dataset.sectionId, text:e.innerText, fields:[...e.querySelectorAll('input,textarea,select')].map(f=>[f.type,f.name,f.value,f.disabled])})));
    if (key==='classic-content') continue;
    const template = key.slice(3), save = async () => { const content = await submit(template, true); payloads.push(content); return content; };
    const original = await save();
    assert.equal(await text(card,'eyebrow').inputValue(),'Above');
    assert.equal(await text(card,'title').inputValue(),'Portrait');
    assert.equal(await card.locator('[data-image-path-input]').inputValue(),'/media/portrait.webp');
    assert.equal(await card.locator('[data-slot-link="label"]').inputValue(),'Read more');
    assert.equal(await kind.inputValue(),'page');
    assert.equal(await destination.inputValue(), template==='content' ? '#pictures' : '/documents/intro.pdf');
    assert.equal(await text(card,'story').inputValue(),'  One.\n\nTwo.  ');
    assert.equal(await alt.inputValue(),'A portrait');
    if (candidate) {
      await presentation(page, card);
      assert.equal(await page.evaluate(async () => (await fetch('/media/missing.webp')).status), 404);
    }

    await text(card,'eyebrow').fill('  Label edited  '); await text(card,'title').fill('  New heading  ');
    const prose = '  Before </textarea><b data-test-injection> & after.\n\nNext paragraph.  ';
    await text(card,'story').fill(prose); await alt.fill('  Written description  ');
    await kind.selectOption(''); await card.locator('[data-slot-link="label"]').fill('');
    assert.ok(!('action' in (await save()).sections[1].content.values));
    await kind.selectOption('page'); await card.locator('[data-slot-link="label"]').fill('  Go there  ');
    await destination.selectOption('/work'); await save();
    for (const [k,v,href] of [['web','site.test/work','https://site.test/work'],['email','person@site.test','mailto:person@site.test'],['phone','+1 (505) 555-1234','tel:+15055551234']]) {
      await kind.selectOption(k); await address.fill(v);
      assert.equal((await save()).sections[1].content.values.action.href,href);
    }
    const size = card.locator('[data-story-choice="picture_size"]'), side = card.locator('[data-story-choice="picture_side"]');
    for (const [s,p] of [['half','left'],['larger','right'],['','right'],['','']]) { await size.selectOption(s); await side.selectOption(p); await save(); }
    const button = (name, hook) => candidate ? card.getByRole('button',{name,exact:true}) : card.locator(`[${hook}]`);
    await button('Remove','data-image-clear').click(); assert.ok(await card.locator('[data-image-preview-empty]').isVisible());
    assert.ok(!('photo' in (await save()).sections[1].content.values));
    const choose = async () => { await button('Choose','data-image-choose').click(); await card.getByRole('button',{name:/replacement/}).click(); };
    await choose();
    assert.equal((await save()).sections[1].content.values.photo.alt,'Written description');
    await alt.fill(''); assert.match(await card.getByRole('alert').innerText(), /Add a description/);
    const wording = card.locator('[data-slot-link="label"]');
    const validWording = await wording.inputValue();
    await wording.fill('');
    assert.equal(await page.locator('form[action="/admin/action/pages/update"]').evaluate(form=>form.dispatchEvent(new Event('submit',{cancelable:true,bubbles:true}))),false,'validation blocks submit');
    if (candidate) {
      const problems = await page.locator('[data-slot-problem-list] button').allTextContents();
      assert.equal(problems.length, 2);
      assert.match(problems[0], /, Picture: Add a description of the photo/);
      assert.match(problems[1], /, Button: Add the words on the button or link/);
    }
    await wording.fill(validWording);
    await choose();
    assert.equal(await alt.inputValue(),'A new portrait');
    const [chooser] = await Promise.all([page.waitForEvent('filechooser',{timeout:5000}),button('Change','data-image-upload').click()]);
    await chooser.setFiles({name:'uploaded.webp',mimeType:'image/webp',buffer:readFileSync(new URL('uploaded.webp', mediaFixtures))});
    await page.waitForFunction(()=>document.querySelector('[data-section-id="feature_split"] [data-image-path-input]').value==='/media/uploaded.webp',null,{timeout:5000});
    assert.equal(upload.get('media_role'),template+'_image'); assert.equal(upload.get('collection'),template+'_section');
    const saved = await save(); assert.equal(saved.picture_split,original.picture_split); assert.equal(saved.show_page_header,false);
    const values = saved.sections[1].content.values;
    assert.equal(values.story,prose); assert.equal(values.eyebrow,'Label edited'); assert.equal(values.title,'New heading');
    await card.getByRole('button',{name:'Move up',exact:true}).click(); assert.equal(await card.locator('[data-section-number]').innerText(),'1'); await save();
    await card.getByRole('button',{name:'Move down',exact:true}).click(); assert.equal(await card.locator('[data-section-number]').innerText(),'2');
    await card.getByRole('button',{name:'Delete',exact:true}).click(); assert.ok(!(await save()).sections.some(s=>s.id==='feature_split'));
    await page.locator('[data-section-undo]').click(); assert.deepEqual(await save(),saved); assert.equal(await card.locator('[data-section-number]').innerText(),'2');
    persisted[key] = saved;
  }
  buildEditor();
  for (const template of ['content','contact']) {
    const key = 'pf-'+template; await open(key);
    assert.deepEqual(await submit(template,true), persisted[key]); assert.equal(await card.locator('[data-test-injection]').count(),0);
    if (!candidate) continue;
    for (const [omit, part] of [[['photo'],'Picture'],[['title','story','eyebrow'],'Words'],[['action'],'Button']]) {
      await page.evaluate(keys => window.omitStorySlots(keys), omit);
      assert.deepEqual(await headingNames(card), parts.filter(p => p !== part));
      for (const key of omit) assert.equal(await card.locator(`[data-slot-value="${key}"]`).count(),0);
    }
  }
  // The old action omitted compiler slots (the next page read supplies them).
  // Compare the complete content with that same metadata on both sides.
  for (const payload of payloads) for (const section of payload.sections) {
    if (section.type !== 'slot_section') continue;
    const slots = layouts.find(l=>l.key===section.layout).slots;
    if (candidate) assert.deepEqual(section.content.slots, slots);
    else section.content.slots = slots;
  }
  return {snapshots,payloads};
}

test('DES-CRD-1: styled story parts, media and same-edit saves against the pre-edit card', {timeout:240000}, async () => {
  let before;
  await withDrawsEditor(fixture, async app => { before = await exercise(app,false); }, {styled:true, prepare:restoreBase});
  await withDrawsEditor(fixture, async app => { assert.deepEqual(await exercise(app,true),before); }, {styled:true, prepare:prepareMedia});
});
