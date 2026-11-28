import { test } from 'node:test';
import assert from 'node:assert/strict';
import { runInNewContext } from 'node:vm';
import { clockScript } from '../../../../src/designs/picture-first/motion/clock.ts';

test('DES-MOT-1 DES-SCR-1: dimensions validate pairs and loaded images replace only hidden layers', () => {
  for(const dimensions of [{width:80,height:120},{},{width:80},{height:120},{width:0,height:120},{width:1.5,height:120}]) {
    let now=12000,callback:()=>void=()=>{};
    const valid=Object.keys(dimensions).length===0||dimensions.width===80&&dimensions.height===120;
    class Image {
      src='a';alt='a';width?:number;height?:number;complete=true;naturalWidth=1;
      parentElement:any=null;
      replaceWith(next:Image) {
        const parent=this.parentElement;
        assert.equal(parent.alpha,'0.0000','replacements are hidden before insertion');
        next.parentElement=parent;parent.child=next;this.parentElement=null;
      }
    }
    const layers=[0,1].map(()=>{const layer={alpha:'1',child:new Image(),style:{setProperty:(_k:string,v:string)=>{layer.alpha=v;}}};layer.child.parentElement=layer;layer.child.width=40;layer.child.height=30;return layer;});
    const slides=[{src:'a',alt:'a',title:'a',category:'a',width:40,height:30},{src:'b',alt:'b',title:'b',category:'b',...dimensions}];
    const stage={dataset:{slides:JSON.stringify(slides)},style:{setProperty:()=>{}},classList:{toggle:()=>{}},querySelector:()=>({textContent:''}),querySelectorAll:(s:string)=>s==='.h-picture img'?layers.map(l=>l.child):[]};
    runInNewContext(clockScript(),{Image,document:{readyState:'complete',querySelector:()=>stage},Date:{now:()=>now},matchMedia:()=>({matches:false,addEventListener:()=>{}}),requestAnimationFrame:(fn:()=>void)=>{callback=fn;return 1;},cancelAnimationFrame:()=>{}},{timeout:1000});
    if(valid) {
      const image=layers.find(l=>l.alpha==='1.0000')!.child;
      assert.equal(image.src,'b');assert.equal(image.width,dimensions.width);assert.equal(image.height,dimensions.height);
      now=4000;callback();const first=layers.find(l=>l.alpha==='1.0000')!.child;assert.equal(first.src,'a');assert.equal(first.width,40);assert.equal(first.height,30);
    }else assert.ok(layers.every(l=>l.child.src==='a'));
  }
  assert.ok(Buffer.byteLength(clockScript())<4000);
});
