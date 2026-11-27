import { assert, join, readFile, writeFile, mkdir, rm, entry, fixture, rejection, siteId } from './support.mjs';
import { cp } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import { gzipSync } from 'node:zlib';
await entry(); // Every check must fail at the base, not accidentally test only fixtures.
const f=await fixture();
try {
  const source=await readFile(new URL('../../src/templates/home/index.ts', import.meta.url),'utf8');
  assert.ok(source.includes('</body>'),'fault injection seam in unchanged Home renderer');
  let serial=0;
  async function run(payload, patterns) {
    const sandbox=join(f.dir,'source-'+serial++); await mkdir(sandbox);
    await cp(new URL('../../src', import.meta.url),join(sandbox,'src'),{recursive:true});
    await writeFile(join(sandbox,'package.json'),'{"type":"module"}');
    const escaped=payload.replaceAll('\\','\\\\').replaceAll('`','\\`').replaceAll('${','\\${');
    await writeFile(join(sandbox,'src/templates/home/index.ts'),source.replace('</body>',escaped+'</body>'));
    const build=await entry(sandbox);
    const call=()=>build(f.root,siteId,f.media,join(sandbox,'out'));
    if(patterns) await rejection(call,patterns); else await call();
  }
  // A valid injected image and compressible CSS establish that checks aren't raw-size
  // limits or blanket rejection of extra local markup.
  await run('<img src="/media/'+f.images[0].original+'" width="32" height="24"><a href="#local">Local</a><style>/*'+'a'.repeat(70000)+'*/</style>',null);
  const page=/(?:a-home\.json|index\.html|page|\/(?:\s|:|$))/i;
  await run('<img src="/media/x.png" height="24">',[page,/GEN-OUT-1|width|dimension|size/i]);
  await run('<img src="/media/x.png" width="32">',[page,/GEN-OUT-1|height|dimension|size/i]);
  await run('<video width="32"></video>',[page,/GEN-OUT-1|height|dimension|size/i]);
  let noise=''; for(let i=0;i<1400;i++) noise+=createHash('sha256').update('budget-'+i).digest('hex');
  const js1='/*'+noise.slice(0,5500)+'*/', js2='/*'+noise.slice(5500,11000)+'*/';
  assert.ok(gzipSync(js1).length<4096 && gzipSync(js2).length<4096 && gzipSync(js1+js2).length>4096,'bad JS sample is over aggregate gzip budget only');
  await run('<script>'+js1+'</script><script>'+js2+'</script>',[page,/GEN-OUT-3|budget|gzip|compressed/i]);
  const css1='/*'+noise.slice(0,19000)+'*/', css2='/*'+noise.slice(19000,38000)+'*/';
  assert.ok(gzipSync(css1).length<16384 && gzipSync(css2).length<16384 && gzipSync(css1+css2).length>16384,'bad CSS sample is over aggregate gzip budget only');
  await run('<style>'+css1+'</style><style>'+css2+'</style>',[page,/GEN-OUT-3|budget|gzip|compressed/i]);
  // R2-002: quoted greater-than signs must not truncate supported attributes.
  await run('<div title="a > b" style="/*'+noise+'*/"></div>',[page,/GEN-OUT-3/]);
  for(const payload of [
    '<a title="a > b" href="https://elsewhere.invalid/">Outside</a>',
    "<a title='a > b' href='https://elsewhere.invalid/'>Outside</a>",
    '<div title="a > b" style="background:url(https://elsewhere.invalid/x)"></div>',
    '<img width="32" height="24" src="https://elsewhere.invalid/image.png">',
    '<a href="//elsewhere.invalid/page">Outside</a>',
    '<link rel="stylesheet" href="https://elsewhere.invalid/style.css">',
    '<style>.extra{background-image:url("https://elsewhere.invalid/image.png")}</style>',
    '<div style="background-image:url(//elsewhere.invalid/image.png)"></div>'
  ]) await run(payload,[page,/GEN-OUT-4|external|off.site|another site|outside|local|same.site/i]);
  console.log('GEN-OUT-1 GEN-OUT-3 GEN-OUT-4: build rejects defective renderer output');
} finally {await rm(f.dir,{recursive:true,force:true});}
