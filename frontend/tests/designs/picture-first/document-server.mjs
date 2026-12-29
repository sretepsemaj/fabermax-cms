import { fileURLToPath } from 'node:url';
import { createServer } from 'vite';

export function documentServer(cacheDir) {
  const root = fileURLToPath(new URL('../../../', import.meta.url));
  return createServer({root, base:'/folio/', envFile:false, configFile:false, cacheDir,
    server:{middlewareMode:true, watch:null, hmr:false, ws:false}});
}
