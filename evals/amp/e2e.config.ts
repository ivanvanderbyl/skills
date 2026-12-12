import type { E2EConfig } from 'e2e';
import { web } from '@e2e-dev/web';

export default {
  tests: '*.e2e.ts',
  targets: [{
    name: 'web',
    engine: web(),
    app: {
      url: 'http://127.0.0.1:0',
      command: {
        executable: 'node',
        args: ['serve.ts', '{port}', process.env.AMP_FIXTURES ?? 'seed'],
      },
    },
  }],
} satisfies E2EConfig;
