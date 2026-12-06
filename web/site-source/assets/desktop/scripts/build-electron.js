import { mkdir } from 'node:fs/promises'
import { build } from 'esbuild'

await mkdir('dist-electron', { recursive: true })

const common = {
  bundle: true,
  platform: 'node',
  format: 'cjs',
  target: 'node22',
  sourcemap: true,
  external: ['electron'],
}

await build({
  ...common,
  entryPoints: ['src/electron/main.ts'],
  outfile: 'dist-electron/main.cjs',
})

await build({
  ...common,
  entryPoints: ['src/electron/preload.ts'],
  outfile: 'dist-electron/preload.cjs',
})
