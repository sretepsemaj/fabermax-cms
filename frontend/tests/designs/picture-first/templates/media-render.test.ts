import {test} from 'node:test';
import assert from 'node:assert/strict';
import {renderMediaCategory} from '../../../../src/designs/picture-first/templates/media/index.ts';
import {site} from './fixture.ts';
import {pictureFirst} from '../../../../src/designs/picture-first/skin/index.ts';
import {galleryScrollScript} from '../../../../src/designs/picture-first/motion/scroll.ts';

test('DES-TPL-1: category success: escaped content/URLs, optional metadata, ordered selection and immutable inputs', async () => {
  const hostile=`<&"'>`;
  const escaped='&lt;&amp;&quot;&#39;&gt;';
  const image={id:'second',title:hostile,alt:hostile,width:20,height:30,category:'paint',piece:{medium:hostile}};
  // Include malformed non-category items to prove only consumed metadata is validated.
  const library: any={images:[image,{...image,id:'excluded',category:'other',width:0,piece:null},{id:'not-piece',category:'paint'},{...image,id:'first',title:'First',piece:{medium:'Ink',size:hostile,price:'$12'}}]};
  const content={title:hostile,category:'paint',intro:hostile};
  const before=structuredClone({site,library,content});
  const seen: string[]=[],asked: string[]=[];
  const html=await renderMediaCategory(site,library,content,i=>{seen.push(i.id);return '/image?x='+hostile;},i=>{asked.push(i.id);return '/contact?x='+hostile;},'/paint');
  assert.deepEqual(seen,['second','first']);assert.deepEqual(asked,[]);
  assert.deepEqual({site,library,content},before);
  assert.ok(html.includes(`<title>${escaped}</title>`));
  assert.ok(html.includes(`<h1>${escaped}</h1><p>${escaped}</p>`));
  assert.ok(html.includes(`src="/image?x=${escaped}"`));
  assert.doesNotMatch(html, /Ask about this piece|g-ask|href="\/contact\?x=/);
  assert.ok(html.includes(`alt="${escaped}" width="20" height="30"`));
  const scenes=html.split('<section data-gallery-layer class="g-stage">').slice(1);
  assert.equal(scenes.length,2);
  assert.equal((scenes[0].match(/class="g-meta"/g)||[]).length,1);
  assert.equal((scenes[1].match(/class="g-meta"/g)||[]).length,3);
  assert.ok(scenes[0].includes(`<h2>${escaped}</h2>`));
  assert.ok(scenes[1].includes('<h2>First</h2>'));assert.ok(scenes[1].includes('$12'));
  assert.doesNotMatch(html.split('<body')[1].split('<script>')[0],/undefined|null/);
  assert.ok(html.includes(pictureFirst.sharedHeader(site,'/paint')));
  assert.ok(html.includes(pictureFirst.sharedFooter(site)));
  assert.deepEqual([...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]),[galleryScrollScript()]);
  const empty=await renderMediaCategory(site,library,{title:'Empty',category:'none'},()=>{throw Error('unexpected image');},()=>{throw Error('unexpected ask');});
  assert.doesNotMatch(empty,/<section data-gallery-layer/);assert.ok(empty.includes('<h1>Empty</h1></section>'));
  const blankIntro=await renderMediaCategory(site,library,{title:'Empty',category:'none',intro:''},()=>'',()=>'');
  assert.ok(blankIntro.includes('<h1>Empty</h1><p></p>'));
});
