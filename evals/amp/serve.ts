import { createServer } from 'node:http';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { controls, projects } from './fixtures.ts';

const [, , port, source] = process.argv;
createServer((req, res) => {
  const route = req.url?.slice(1) as keyof typeof controls;
  if (!Object.hasOwn(controls, route)) {
    res.writeHead(404).end();
    return;
  }
  const html = source === 'seed' ? projects[route]['index.html']
    : source === 'control' ? controls[route]
    : readFileSync(join(source, 'index.html'));
  res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }).end(html);
}).listen(Number(port), '127.0.0.1');
