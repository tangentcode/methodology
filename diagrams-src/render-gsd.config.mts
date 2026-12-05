// Vitest config for render-gsd.mts. It runs inside a platform checkout (PLATFORM_DIR),
// with the same aliases and happy-dom setup as the platform's own tests.
import { resolve } from 'node:path'
const root = process.env.PLATFORM_DIR!
export default {
  root,
  server: { fs: { strict: false } },
  test: {
    include: [resolve(__dirname, 'render-gsd.mts')],
    globals: false,
    environment: 'happy-dom',
    setupFiles: [resolve(root, 'vitest.setup.mts')],
  },
  resolve: {
    extensions: ['.mts', '.mjs', '.js', '.ts', '.json'],
    alias: {
      vitest: resolve(root, 'node_modules/vitest'),
      '/gs': resolve(root, 'web/gs'),
      '/js': resolve(root, 'web/js'),
      '/ui': resolve(root, 'web/ui'),
      '/ap': resolve(root, 'web/ap'),
      '/jp': resolve(root, 'web/jp'),
      '/tc': resolve(root, 'web/tc'),
      '/tp': resolve(root, 'web/tp'),
      '/fs-impl': resolve(root, 'web/js/fs/WebDavFs.mts'),
    },
  },
}
