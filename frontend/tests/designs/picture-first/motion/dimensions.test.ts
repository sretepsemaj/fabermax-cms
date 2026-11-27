import { test } from 'node:test';
import assert from 'node:assert/strict';
import { runInNewContext } from 'node:vm';
import { clockScript } from '../../../../src/designs/picture-first/motion/clock.ts';

test('DES-SCR-1 DES-SCR-1: dimensions validate pairs and swap only hidden, legacy retained', () => {
  for (const dimensions of [{width:80,height:120},{},{width:80},{height:120},{width:0,height:120},{width:1.5,height:120}]) {
    let now=12000, callback:()=>void=()=>{}, change:()=>void=()=>{};
    const values:Record<string,any>={width:40,height:30};const opacity:Record<string,string>={};
    const valid=Object.keys(dimensions).length===0 || dimensions.width===80 && dimensions.height===120;
    const image=new Proxy(values,{set(target,key,value){assert.equal(opacity['--pic'],'0.000');assert.equal(opacity['--words'],'0.000');target[String(key)]=value;return true;}});
    const slides=[{src:'a',alt:'a',title:'a',category:'a',width:40,height:30},{src:'b',alt:'b',title:'b',category:'b',...dimensions}];
    const stage={dataset:{slides:JSON.stringify(slides)},style:{setProperty:(k:string,v:string)=>opacity[k]=v},querySelector:(s:string)=>s==='img'?image:{textContent:''},querySelectorAll:()=>[]};
    runInNewContext(clockScript(),{document:{readyState:'complete',querySelector:()=>stage},Date:{now:()=>now},matchMedia:()=>({matches:false,addEventListener:(_:string,fn:()=>void)=>change=fn}),requestAnimationFrame:(fn:()=>void)=>{callback=fn;return 1;},cancelAnimationFrame:()=>{}});
    assert.equal(values.src,valid?'b':undefined);
    if(valid){assert.equal(values.width,dimensions.width??40);assert.equal(values.height,dimensions.height??30);now=4000;callback();assert.equal(values.width,40);assert.equal(values.height,30);}
  }
  assert.ok(Buffer.byteLength(clockScript())<4000);
});
