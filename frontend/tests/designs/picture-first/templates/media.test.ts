import {test} from 'node:test';
import assert from 'node:assert/strict';
import {renderMediaCategory} from '../../../../src/designs/picture-first/templates/media/index.ts';
import {site} from './fixture.ts';

test('DES-TPL-1: category validates consumed metadata and callback boundaries before chrome', async () => {
  const image={id:'one',category:'paint',title:'One',alt:'One',width:20,height:30,piece:{medium:'Oil'}};
  const content={title:'Paint',category:'paint'};
  // Invalid runtime values intentionally cross the typed boundary in these rejection tests.
  const render=(item: any,c: any=content,url: () => any=()=>'/image',ask: () => any=()=>'/contact')=>renderMediaCategory({} as any, {images:[item]} as any,c,url,ask);
  for(const field of ['title','alt','id']) await assert.rejects(render({...image,[field]:' '}),new RegExp(field));
  for(const field of ['width','height']) for(const value of [0,-1,1.5,NaN,'10']) await assert.rejects(render({...image,[field]:value}),new RegExp(field));
  for(const field of ['title','category']) await assert.rejects(render(image,{...content,[field]:''}),new RegExp(field));
  await assert.rejects(render(image,{...content,intro:42}),/intro/);
  await assert.rejects(render(image,content,()=>''),/imageUrl/);
  await assert.rejects(render(image,content,()=>{throw Error('sentinel');}),/sentinel/);
  for(const value of [null,[],4]) await assert.rejects(render({...image,piece:value}),/one.*piece/);
  for(const value of [null,undefined,4,' ']) {
    await assert.rejects(render(image,content,()=>value),/one.*imageUrl/);
  }
});

test('DES-PCE-2: category ignores the legacy ask callback, including invalid returns and exceptions', async () => {
  const image={id:'one',original:'/image',category:'paint',title:'One',alt:'One',width:20,height:30,piece:{medium:'Oil'}};
  const content={title:'Paint',category:'paint'};
  const library={site:'invented',images:[image],documents:[]};
  const plain=await renderMediaCategory(site,library,content,()=>'/image');
  assert.doesNotMatch(plain,/Ask about this piece|g-ask/);
  const callbacks: (() => any)[]=[
    ...[null,undefined,4,'',' ','/contact'].map(value=>()=>value),
    ()=>{throw Error('ask-sentinel');},
  ];
  for(const callback of callbacks) {
    let calls=0;
    const html=await renderMediaCategory(site,library,content,()=>'/image',()=>{calls++;return callback();});
    assert.equal(calls,0);
    assert.equal(html,plain);
  }
  assert.equal(await renderMediaCategory(site,library,content,()=>'/image',undefined),plain);
});
