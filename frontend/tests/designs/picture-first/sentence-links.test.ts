import { test } from 'node:test';
import assert from 'node:assert/strict';
import { bodyHtml, inlineHtml } from '../../../src/designs/picture-first/templates/content/text.ts';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { chromium } from 'playwright';

const esc = (s: string) => s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]!));

test('DES-LNK-1: whole sentence links, escaping, strict addresses and unchanged literal bytes', () => {
  for (const address of ['/', '/about/', 'https://outside.example/a?b=1&c=2', 'http://outside.example', 'mailto:a@example.test', 'tel:+15055550123']) {
    assert.equal(bodyHtml(`Before [A & <B>](${address}), after.`), `Before <a href="${esc(address)}">A &amp; &lt;B&gt;</a>, after.`);
  }
  for (const value of ['[x](javascript:alert(1))', '[x](//evil.example)', '[x](relative)', '[x](/../secret)', '[x](/x?a=1)', '[x](https://a:b@outside.example)', '[x](https:///outside.example)', '[x](mailto:)', '[x](tel:no)', '[](/about)', '[nested [x]](/about)', '[partial](/about', '[unfinished](/target [unfinished words](/target) [two [labels]](/target)', '<b>raw</b> **bold** # heading']) assert.equal(bodyHtml(value), esc(value));
  assert.equal(bodyHtml('First\r\n \t\r\nSecond'), '<p>First</p>\r\n \t\r\n<p>Second</p>');
  assert.equal(bodyHtml('1999  A & B'), '<p class="c-year-row"><span class="c-year">1999</span><span class="c-year-rest">  A &amp; B</span></p>');
  assert.match(bodyHtml('1999 [Study](/study)'), /c-year-rest"> <a href="\/study">Study<\/a>/);
  assert.equal(inlineHtml('[( full bio )](/bio)'), '<a href="/bio">( full bio )</a>');
  assert.equal(bodyHtml('A [two\nwords](/bio).'), 'A <a href="/bio">two\nwords</a>.');
});

test('DES-LNK-1: paragraph paths at five screens and both motion preferences', async () => {
  const prose = (label: string) => `Before [${label}](/target) after.`;
  const fragments = ['[unfinished](/target', '[unfinished', 'words](/target)', '[two [labels]](/target)'];
  const slot = (id: string, layout: string, values: any) => ({id, type:'slot_section', layout:'slot_section.' + layout, content:{values}});
  const photo = {source:'path', path:'/media/portrait.png', alt:'Portrait'};
  const sections = [slot('text','text',{body:prose('ordinary') + '\n\n' + fragments.join(' ')}), slot('story','feature_split',{title:'Story', story:prose('story'), photo}), slot('scene','picture_scenes',{sections:[{body:prose('scene'),image:photo}]}), slot('cta','call_to_action',{title:'Invitation',text:prose('cta')}), slot('links','link_list',{title:'Links',intro:prose('links'),links:[]}), slot('faq','faq',{questions:[{question:'Question',answer:prose('answer')}]}), slot('contact','contact_visit',{intro:prose('intro'),name:prose('name'),address:prose('address'),hours:prose('hours')}), {id:'typed',type:'contact_intro',layout:'contact_intro.left',content:{body:prose('typed')}}];
  const site: any = {id:1,identity:{site_name:'Studio',page_design:'picture_first'},seo_defaults:{}};
  const media: any = [{id:1,media_type:'image',media_role:'content_image',status:'published',file_path:photo.path,width:8,height:8,title:'Portrait',alt_text:photo.alt,materials:[]}];
  const page = (id: number, path: string, template: string, content: any, parent: number | null = null): any => ({id,path,template,title:'Page',published:true,show_in_nav:false,nav_parent_id:parent,content});
  const pages = [page(1,'/about','content',{schema:'page.sections.v1',sections}), page(2,'/contact','contact',{schema:'page.sections.v1',sections}),page(3,'/work','media',{page_header:{intro:prose('collection')}}),page(4,'/work/empty','media',{page_header:{intro:prose('gallery')}},3)];
  const documents: string[] = [];
  for (const page of pages) {
    const calls: string[] = [];
    const result = await renderSitePage({site,pages,media,path:page.path,href:p=>{calls.push(p);return '/prefix'+p;}});
    assert.equal(result.kind,'page');
    if (result.kind !== 'page') throw Error('drawing failed');
    assert.ok(!calls.some(p=>p.startsWith('/prefix')));
    assert.match(result.html, /Before <a href="\/prefix\/target">/);
    if (['/about', '/contact'].includes(page.path)) for (const fragment of fragments) assert.ok(result.html.includes(esc(fragment)));
    documents.push(result.html);
  }
  const browser = await chromium.launch({headless:true,timeout:15000,args:['--no-sandbox']});
  try {
    for (const [width,height] of [[390,844],[844,390],[820,1180],[1180,820],[1440,900]]) for (const reducedMotion of ['reduce','no-preference'] as const) {
      const context = await browser.newContext({viewport:{width,height},reducedMotion});
      context.setDefaultTimeout(5000);
      await context.route('**/*', route=>route.fulfill({status:200,contentType:'image/png',body:Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aD1sAAAAASUVORK5CYII=','base64')}));
      const tab = await context.newPage();
      for (const html of documents) {
        await tab.setContent(html,{waitUntil:'domcontentloaded',timeout:10000});
        assert.ok(await tab.evaluate(()=>document.documentElement.scrollWidth <= innerWidth + 1));
        const anchors = tab.locator('a[href="/prefix/target"]');
        for (const anchor of await anchors.all()) { await anchor.scrollIntoViewIfNeeded(); assert.ok(await anchor.isVisible()); assert.match(await anchor.evaluate(e=>e.parentElement!.textContent!), /Before .* after\./); }
      }
      await context.close();
    }
  } finally { await browser.close(); }
});
