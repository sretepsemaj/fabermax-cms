import { test } from 'node:test';
import assert from 'node:assert/strict';
import { galleryFrame, homeFrame } from '../../../../src/designs/picture-first/motion/handover.ts';
import { FLOW_CURVE, defineCurve } from '../../../../src/designs/picture-first/motion/curve.ts';

const near = (a:number,b:number) => assert.ok(Math.abs(a-b)<1e-10, `${a} != ${b}`);
test('DES-MOT-1: dense gallery complementary handovers, plateau and exclusive words', () => {
  assert.deepEqual(defineCurve(FLOW_CURVE), FLOW_CURVE);
  assert.ok(FLOW_CURVE.pic.shown[1]-FLOW_CURVE.pic.shown[0]>=.4);
  for(let n=1;n<=6;n++) {
    const full=Array(n).fill(0);
    for(let k=0;k<=n*1000;k++) {
      const travel=k/1000, frames=Array.from({length:n},(_,i)=>galleryFrame(travel,i,n));
      if(travel<=n-1) assert.ok(Math.max(...frames.map(f=>f.pic))>=.5-1e-12);
      assert.ok(frames.filter(f=>f.words>0).length<=1);
      frames.forEach((f,i)=>{if(f.words>0)near(f.pic,1);if(f.pic>=1-1e-12)full[i]++;});
    }
    full.forEach(count=>assert.ok(count>=400));
    for(let i=0;i<n-1;i++) for(let k=0;k<=1000;k++) {
      const t=i+.75+k/4000,a=galleryFrame(t,i,n),b=galleryFrame(t,i+1,n);
      near(a.pic+b.pic,1);assert.ok(Math.max(a.pic,b.pic)>=.5-1e-12);
    }
    for(let i=0;i<n;i++){near(galleryFrame(i,i,n).pic,1);near(galleryFrame(i+.75,i,n).pic,1);assert.deepEqual(galleryFrame(9,i,n,true),{pic:1,words:1});}
  }
});
test('DES-MOT-1: Home complete cycles, exact wraparound, single and reduced, deterministic jumps', () => {
  for(let count=1;count<=6;count++) for(let t=-8000;t<=count*8000;t+=10) {
    const f=homeFrame(t,count);near(f.pic+f.outgoing,1);assert.ok(Math.max(f.pic,f.outgoing)>=.5);
    if(f.words>0)assert.equal(f.pic,1);
    assert.deepEqual(f,homeFrame(t,count));
    if(count===1)assert.equal(f.pic,1);
    const still=homeFrame(t,count,true);assert.equal(still.index,0);assert.equal(still.pic,1);assert.equal(still.words,1);
  }
  for(const t of [0,8000,16000,48000,-8000,12000,12000,1]) {
    const f=homeFrame(t,6);assert.equal(f.index,((Math.floor(t/8000)%6)+6)%6);
    if(t%8000===0){assert.equal(f.pic,0);assert.equal(f.outgoing,1);}
  }
  assert.equal(homeFrame(48000,6).previous,5);
});
test('DES-MOT-1: frame input rejection including reduced motion', () => {
  for(const reduced of [false,true]) {
    for(const t of [NaN,Infinity,-Infinity]) {assert.throws(()=>homeFrame(t,2,reduced),RangeError);assert.throws(()=>galleryFrame(t,0,2,reduced),RangeError);}
    for(const n of [0,-1,1.5,NaN,Infinity]) {assert.throws(()=>homeFrame(0,n,reduced),RangeError);assert.throws(()=>galleryFrame(0,0,n,reduced),RangeError);}
    assert.throws(()=>homeFrame(0,7,reduced),RangeError);
    for(const i of [-1,2,NaN,.5])assert.throws(()=>galleryFrame(0,i,2,reduced),RangeError);
  }
});
