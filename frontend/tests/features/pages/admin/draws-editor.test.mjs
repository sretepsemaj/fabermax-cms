import test from 'node:test';
import assert from 'node:assert/strict';
import { withDrawsEditor } from '../../../support/draws-editor.mjs';
import { bounded } from '../../../designs/picture-first/screens/screen-helper.ts';

// Real components, backend metadata and action route. No live network/database.
test('DES-MNU-1 DES-ALL-3: compiled editors offer drawn controls recursively and preserve Classic', {timeout:240000}, ()=>withDrawsEditor(new URL('./draws-editor.astro.txt',import.meta.url), async({page, layouts, state, persisted, buildEditor, submit})=>{
  const click=selector=>bounded(page.locator(selector).first().evaluate(e=>e.click()),selector);
  const options=()=>bounded(page.locator('[data-template-select]').evaluate(e=>[...e.options].map(o=>o.value)),'options');
  const choose=value=>bounded(page.locator('[data-template-select]').evaluate((e,v)=>{e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}));},value),'choice');
  const storyCard = page.locator('[data-section-editor-card][data-section-id="feature"]');
  const size = storyCard.getByRole('combobox', {name: 'Picture size', exact: true, includeHidden:true});
  const side = storyCard.getByRole('combobox', {name: 'Picture side', exact: true, includeHidden:true});
  const look = content => content.sections.find(s => s.id === 'feature').settings;
  const kept = {anchor:'portrait', variant:'photo_right'};
  for(const design of ['pf','classic'])for(const template of ['home','content','contact','media']){
   const pf=design==='pf';await page.goto(`http://fixture.test/${design}-${template}/`,{waitUntil:'load'});
   if(template!=='media')await page.waitForFunction(()=>document.querySelector('[data-page-sections-editor]')?.dataset.initialized==='true');
   await bounded(page.evaluate(()=>{document.querySelectorAll('details').forEach(e=>e.open=true);document.querySelectorAll('[data-section-editor-card]').forEach(e=>e.classList.remove('hidden'));}),'open');
   if(template!=='media'){
    assert.equal(await page.locator('[data-template-all]').count(),pf?0:1);
    const initial=await options();
    if(pf){
     const expected=template==='home'?['gallery_strip','call_to_action','doorways']:['feature_split','text','link_list','contact_visit','picture_scenes','faq','call_to_action'];
     assert.deepEqual(initial.filter(x=>x.startsWith('slot:')).sort(),expected.map(x=>'slot:slot_section.'+x).sort());
     assert.equal(await page.locator('optgroup[label="Older kinds of section"], [data-slot-source], [data-slot-css], [data-slot-variant], [data-look-select], [data-orion-builder]').count(),0);
     assert.equal(await page.locator('[data-section-image-link], [data-section-image-field="shape"]').count(),0);
     const badSwitches=await page.locator('[data-section-layout-select]').evaluateAll(es=>es.flatMap(e=>[...e.options].map(o=>o.value)));
     assert.ok(badSwitches.every(x=>!x.endsWith('.custom')&&!x.endsWith('.hero')));
    }else{
     const fits={home:['home'],content:['content','about'],contact:['contact']}[template];
     assert.deepEqual(initial.sort(),layouts.filter(l=>l.page_kinds.some(k=>fits.includes(k))).map(l=>'slot:'+l.key).sort());
     await page.locator('[data-template-all]').evaluate(e=>{e.checked=true;e.dispatchEvent(new Event('change',{bubbles:true}));});
     assert.ok((await options()).includes('slot:slot_section.custom'));
     assert.ok(await page.locator('optgroup[label="Older kinds of section"]').count());
    }
   }
   // DES-LNK-1: help belongs to each paragraph control, never Classic controls.
   const help = await page.evaluate(() => {
    const fields = ['body','story','intro','text','answer','name','address','hours','location'];
    return [...document.querySelectorAll('[data-slot-input], [data-section-field], [data-image-header-field="intro"]')].filter(e => fields.includes(e.dataset.sectionField || e.closest('[data-slot-value]')?.dataset.slotValue || e.dataset.imageHeaderField)).map(e => {
     for (let p=e.parentElement,n=0;p&&n<6;p=p.parentElement,n++) {
      if(p.querySelectorAll('textarea,input:not([type="hidden"])').length>1)break;
      if(p.textContent.includes('To add a link, write [words](address)'))return true;
     }
     return false;
    });
   });
   if(template!=='home'){assert.ok(help.length);assert.ok(help.every(present=>present===pf));}
   if(['content','contact'].includes(template)) {
    // Picture First supports both legacy types. Classic's server-rendered
    // template-specific controls intentionally remain as before.
    assert.equal(await page.locator('[data-section-id="legacy-intro"] textarea[data-section-field="body"]').count(),pf||template==='contact'?1:0);
    assert.equal(await page.locator('[data-section-id="legacy-rich"] textarea[data-section-field="body"]').count(),pf||template==='content'?1:0);
   }
   let content=await submit(template);
   assert.ok(!('picture_split' in content));
   const story = template === 'content' || template === 'contact';
   assert.equal(await page.locator('select[name="picture_split"]').count(), 0);
   for (const name of ['Picture size', 'Picture side']) assert.equal(await page.getByRole('combobox',{name,exact:true,includeHidden:true}).count(),pf && story ? 1 : 0);
   const dropdown=page.getByRole('checkbox',{name:'Show the pages under it as a dropdown',exact:true});
   if(template==='content'){
    assert.ok(await dropdown.isChecked());
    for(const value of [false,true]){await dropdown.setChecked(value);await submit(template);assert.equal(state.saved.show_children_as_dropdown,value);}
   }else{assert.equal(await dropdown.count(),0);assert.ok(!('show_children_as_dropdown' in state.saved));}
   if(template==='home'){
    const toggle=page.getByRole('checkbox',{name:'Show in navigation',exact:true});
    for(const on of [true,false]){await toggle.setChecked(on);await submit(template);assert.equal(state.saved.show_in_nav,on);assert.equal(state.saved.path,'/');}
    const values=content.sections[0].content.values;
    assert.equal(values.photos[0].photo.alt,'Saved alt');assert.equal(values.photos[0].title,'Drawn title');
    if(pf){assert.deepEqual(Object.keys(values),['photos']);assert.deepEqual(Object.keys(values.photos[0]).sort(),['label','photo','title']);assert.deepEqual(Object.keys(content.sections[1].content.values),['action']);assert.equal(await page.getByText("Picture First doesn't show this section; remove it or replace it.",{exact:true}).count(),1);assert.deepEqual(await page.locator('[data-section-id="cta"] [data-slot-link-kind]').evaluate(e=>[...e.options].map(o=>o.value)),['','page']);}
    else assert.equal(values.photos[0].caption,'Ignored caption');
    await click('[data-page-section][data-section-id="legacy"] [data-section-delete]');assert.ok(!(await submit(template)).sections.some(s=>s.id==='legacy'));
    await click('[data-section-undo]');assert.equal((await submit(template)).sections.find(s=>s.id==='legacy').content.values.story,'Opaque legacy words');
    if(pf){
     await choose('slot:slot_section.gallery_strip');assert.equal(await page.locator('[data-add-page-section]').isDisabled(),true);
     await choose('slot:slot_section.call_to_action');assert.equal(await page.locator('[data-add-page-section]').isDisabled(),true);
     await click('[data-section-id="photos"] [data-slot-list-action="add"]');const item=page.locator('[data-section-id="photos"] [data-slot-item]').last();assert.deepEqual(await item.locator(':scope > [data-slot-value]').evaluateAll(es=>es.map(e=>e.dataset.slotValue).sort()),['label','photo','title']);await item.locator('[data-slot-list-action="up"]').evaluate(e=>e.click());await item.locator('[data-slot-list-action="remove"]').evaluate(e=>e.click());await submit(template);
     for(const id of ['photos','cta','legacy'])await click(`[data-page-section][data-section-id="${id}"] [data-section-delete]`);
     await choose('slot:slot_section.gallery_strip');assert.equal(await page.locator('[data-add-page-section]').isDisabled(),false);await click('[data-add-page-section]');
     await click('[data-section-editor-card][data-active="true"] [data-slot-list-action="add"]');
     assert.deepEqual(await page.locator('[data-section-editor-card][data-active="true"] [data-slot-item] > [data-slot-value]').evaluateAll(es=>es.map(e=>e.dataset.slotValue).sort()),['label','photo','title']);
     assert.equal((await submit(template)).sections.length,1);
    }
   }else if(template==='media'){
    assert.equal(content.page_header.heading,'Drawn gallery');assert.equal(content.page_header.intro,'Drawn intro');assert.equal(content.show_page_header,false);
    if(pf){assert.deepEqual(Object.keys(content).sort(),['page_header','show_page_header']);assert.ok(!('eyebrow'in content.page_header));assert.equal(await page.locator('[data-image-header-field="eyebrow"], [data-add-image-link], [data-image-template-field^="display."]').count(),0);}else assert.equal(content.display.layout_variant,'flow');
   }else{
    assert.equal(content.show_page_header,false);
    if(pf){assert.ok(!('eyebrow'in content.sections[0].content.values));assert.deepEqual(Object.keys(content.sections[1].content.values),['questions']);assert.ok(!content.sections[2].content.values.photo.link);assert.equal(content.sections[2].content.values.eyebrow,'Drawn eyebrow');}
    await page.locator('[data-section-id="text"] [data-slot-value="body"] textarea').evaluate(e=>{e.value='Edited allowed body';e.dispatchEvent(new Event('input',{bubbles:true}));});assert.equal((await submit(template)).sections[0].content.values.body,'Edited allowed body');
    await choose('slot:slot_section.faq');await click('[data-add-page-section]');if(pf){
     assert.deepEqual(await page.locator('[data-section-editor-card][data-active="true"] [data-slot-fields] > [data-slot-value]').evaluateAll(es=>es.map(e=>e.dataset.slotValue)),['questions']);
     await page.locator('[data-section-editor-card][data-active="true"] [data-section-layout-select]').evaluate(e=>{e.value='slot_section.text';e.dispatchEvent(new Event('change',{bubbles:true}));});
     assert.deepEqual(await page.locator('[data-section-editor-card][data-active="true"] [data-slot-fields] > [data-slot-value]').evaluateAll(es=>es.map(e=>e.dataset.slotValue).sort()),['body','title']);
     assert.ok(await page.locator('[data-section-editor-card][data-active="true"] [data-slot-value="body"]').textContent().then(text=>text.includes('To add a link, write [words](address)')));
     await choose(template==='content'?'type:content_hero':'type:contact_intro');await click('[data-add-page-section]');
     if(template==='content'){
      const active='[data-section-editor-card][data-active="true"]';
      for(const [selector,value] of [['[data-section-field="headline"]','Typed heading'],['[data-section-field="body"]','Typed body'],['[data-section-image-field="path"]','/media/typed.webp'],['[data-section-image-field="alt"]','Typed alt'],['[data-section-field="eyebrow"]','Typed label'],['[data-section-action="primary_action"] [data-section-action-field="label"]','Typed action'],['[data-section-action="primary_action"] [data-section-action-field="href"]','/work']])await page.locator(active+' '+selector).evaluate((e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));},value);
      const typed=(await submit(template)).sections.find(s=>s.type==='content_hero');assert.equal(typed.content.primary_action.label,'Typed action');assert.equal(typed.content.image.alt,'Typed alt');assert.equal(typed.content.eyebrow,'Typed label');assert.ok(!typed.content.image.link);
     }else assert.equal(await page.locator('[data-section-editor-card][data-active="true"] [data-section-field="eyebrow"]').count(),0);
    }
   }
   if (story) {
    assert.ok(!('picture_split' in await submit(template)), 'unrelated edits keep the key absent');
    assert.equal(await storyCard.locator('[data-slot-variant]').count(), pf ? 0 : 1);
    assert.deepEqual(look(await submit(template)), kept);
    if (pf) {
     await click('[data-page-section][data-section-id="feature"]');
     assert.deepEqual(await size.locator('option').allTextContents(), ['Same as site','Half and half','Picture larger']);
     assert.deepEqual(await side.locator('option').allTextContents(), ['Same as site','Left','Right']);
     assert.equal(await size.inputValue(),''); assert.equal(await side.inputValue(),'');
     for (const picture_size of ['half','larger']) for (const picture_side of ['left','right']) {
      await size.selectOption(picture_size); await side.selectOption(picture_side);
      assert.deepEqual(look(await submit(template)), {...kept, picture_size, picture_side});
     }
     await side.selectOption({label:'Same as site'});
     assert.deepEqual(look(await submit(template)), {...kept, picture_size:'larger'});
     await side.selectOption('right');
    }
    await click('[data-section-move="down"]');
    await click('[data-section-delete]');
    await click('[data-section-undo]');
    await choose('slot:slot_section.text');
    await click('[data-add-page-section]');
    const saved = await submit(template);
    assert.ok(!('picture_split' in saved));
    if (pf) assert.deepEqual(look(saved), {...kept, picture_size:'larger', picture_side:'right'});
    // Simulate an existing page; the old page-wide split is now read-only.
    persisted[design+'-'+template] = {content: {...saved, picture_split: template === 'contact' ? 'half' : 'picture_larger'}};
   }
  }
  // Recompile from the actual action's saved value, not the old DOM state.
  const openParent=async()=>{await page.goto('http://fixture.test/pf-content/');await page.locator('details').evaluateAll(es=>es.forEach(e=>e.open=true));};
  const switchInput=page.getByRole('checkbox',{name:'Show the pages under it as a dropdown',exact:true});
  await openParent();
  for(const enabled of [false,true]){
   await switchInput.setChecked(enabled);await submit('content');
   persisted['pf-content'].show_children_as_dropdown=state.saved.show_children_as_dropdown;
   buildEditor();await openParent();assert.equal(await switchInput.isChecked(),enabled);
  }
  for (const reset of [false, true]) {
   for (const design of ['classic', 'pf']) for (const template of ['contact', 'content']) {
    const key = design+'-'+template;
    await page.goto('http://fixture.test/'+key+'/');
    await page.locator('details').evaluateAll(es=>es.forEach(e=>e.open=true));
    assert.equal((await submit(template)).picture_split, template === 'contact' ? 'half' : 'picture_larger');
    if (design === 'pf') {
     await click('[data-page-section][data-section-id="feature"]');
     assert.equal(await size.inputValue(), reset ? '' : 'larger');
     assert.equal(await side.inputValue(), reset ? '' : 'right');
     if (!reset) {
      await size.selectOption({label:'Same as site'});
      assert.deepEqual(look(await submit(template)), {...kept, picture_side:'right'});
      await side.selectOption({label:'Same as site'});
      persisted[key].content = await submit(template);
     }
     assert.deepEqual(look(await submit(template)), kept);
    }
   }
   if (!reset) buildEditor();
  }
}));
