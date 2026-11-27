import {test} from 'node:test';
import assert from 'node:assert/strict';
import {renderMediaCategory} from '../../src/templates/media/index.ts';
import {pictureFirst} from '../../src/skins/picture-first/index.ts';

test('category validates consumed metadata and callback boundaries before chrome', async () => {
  const image={id:'one',category:'paint',title:'One',alt:'One',width:20,height:30,piece:{medium:'Oil'}};
  const content={title:'Paint',category:'paint'};
  const render=(item,c=content,url=()=>'/image',ask=()=>'/contact')=>renderMediaCategory({}, {images:[item]},c,url,ask);
  for(const field of ['title','alt','id']) await assert.rejects(render({...image,[field]:' '}),new RegExp(field));
  for(const field of ['width','height']) for(const value of [0,-1,1.5,NaN,'10']) await assert.rejects(render({...image,[field]:value}),new RegExp(field));
  for(const field of ['medium','size','price']) for(const value of ['',null,4]) await assert.rejects(render({...image,piece:{medium:'Oil',[field]:value}}),new RegExp(field));
  for(const field of ['title','category']) await assert.rejects(render(image,{...content,[field]:''}),new RegExp(field));
  await assert.rejects(render(image,{...content,intro:42}),/intro/);
  await assert.rejects(render(image,content,()=>''),/imageUrl/);
  await assert.rejects(render(image,content,()=>'/image',()=>''),/askUrl/);
  await assert.rejects(render(image,content,()=>{throw Error('sentinel');}),/sentinel/);
  await assert.rejects(render(image,content,()=>'/image',()=>{throw Error('ask-sentinel');}),/ask-sentinel/);
  for(const value of [null,[],4]) await assert.rejects(render({...image,piece:value}),/one.*piece/);
  for(const value of [null,undefined,4,' ']) {
    await assert.rejects(render(image,content,()=>value),/one.*imageUrl/);
    await assert.rejects(render(image,content,()=>'/image',()=>value),/one.*askUrl/);
  }
});
