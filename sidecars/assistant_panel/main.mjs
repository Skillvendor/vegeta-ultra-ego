import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { dirname, join, resolve as resolvePath } from 'node:path';
import readline from 'node:readline';
import { fileURLToPath } from 'node:url';
import { SidecarApp, Response } from 'sidecar_sdk';

const __dirname = dirname(fileURLToPath(import.meta.url));
const pluginRoot = resolvePath(__dirname, '..', '..');
const dataDir = process.env.ANTIGRAVITY_EXECUTABLE_DATA_DIR || join(homedir(), '.gemini', 'config', 'vegeta-ultra-ego-data');
const serverScript = join(pluginRoot, 'bin', 'assistant_server.py');

let child = null;
let rl = null;
let nextId = 1;
const pending = new Map();

function rejectAll(err) {
  for (const [, entry] of pending) {
    clearTimeout(entry.timer);
    entry.reject(err);
  }
  pending.clear();
}

function ensureChild() {
  if (child && !child.killed && child.exitCode === null) return child;
  const proc = spawn(
    'python3',
    [serverScript, `--plugin_root=${pluginRoot}`, `--data_dir=${dataDir}`, '--no-timer'],
    { stdio: ['pipe', 'pipe', 'pipe'] },
  );
  child = proc;
  rl = readline.createInterface({ input: proc.stdout });
  rl.on('line', (line) => {
    let msg;
    try {
      msg = JSON.parse(line);
    } catch {
      return;
    }
    const entry = pending.get(msg.id);
    if (!entry) return;
    pending.delete(msg.id);
    clearTimeout(entry.timer);
    if (msg.error) {
      entry.reject(new Error(msg.error.message || 'RPC error'));
    } else {
      entry.resolve(msg.result);
    }
  });
  proc.stderr.on('data', (chunk) => {
    process.stderr.write(chunk);
  });
  proc.on('exit', () => {
    if (child === proc) {
      child = null;
      rl = null;
      rejectAll(new Error('assistant_server exited'));
    }
  });
  proc.on('error', (err) => {
    if (child === proc) {
      child = null;
      rl = null;
      rejectAll(err);
    }
  });
  return proc;
}

function rpcTool(name, args) {
  return new Promise((resolve, reject) => {
    let proc;
    try {
      proc = ensureChild();
    } catch (err) {
      reject(err);
      return;
    }
    const id = nextId++;
    const timer = setTimeout(() => {
      pending.delete(id);
      reject(new Error(`Timeout calling ${name}`));
    }, 18000);
    pending.set(id, { resolve, reject, timer });
    const req = {
      jsonrpc: '2.0',
      id,
      method: 'tools/call',
      params: { name, arguments: args || {} },
    };
    try {
      proc.stdin.write(`${JSON.stringify(req)}\n`);
    } catch (err) {
      pending.delete(id);
      clearTimeout(timer);
      reject(err);
    }
  });
}

async function handleTool(name, args) {
  try {
    const res = await rpcTool(name, args);
    return res && res.structuredContent ? res.structuredContent : {};
  } catch (err) {
    return new Response(JSON.stringify({ error: err.message || String(err) }), {
      status: 500,
      contentType: 'application/json',
    });
  }
}

const app = new SidecarApp();

app.page('/', () => readFileSync(join(__dirname, 'index.html'), 'utf-8'));

app.api('/api/sprites', async () => handleTool('get_gimi_stage_sprites', {}), 'GET');

app.api('/api/state', async (data) => {
  const convId = (data && data.conversationId) || (app.config && app.config.conversationId) || '';
  return handleTool('get_assistant_state', { conversationId: convId });
}, 'GET');

app.api('/api/stats', async (data) => {
  const convId = (data && data.conversationId) || (app.config && app.config.conversationId) || '';
  return handleTool('get_assistant_stats', { conversationId: convId });
}, 'GET');

app.api('/api/pet', async (data) => {
  const convId = (data && data.conversationId) || (app.config && app.config.conversationId) || '';
  return handleTool('pet_gimi', { conversationId: convId });
}, 'POST');

app.api('/api/quotas/refresh', async (data) => {
  const convId = (data && data.conversationId) || (app.config && app.config.conversationId) || '';
  return handleTool('refresh_quotas', { conversationId: convId });
}, 'POST');

app.api('/api/shuffle', async () => handleTool('shuffle_assistant', {}), 'POST');

app.api('/api/scene', async (data) => handleTool('set_assistant_scene', data || {}), 'POST');

app.api('/api/config', async (data) => {
  const convId = (data && data.conversationId) || (app.config && app.config.conversationId) || '';
  const payload = Object.assign({}, data || {}, { conversationId: convId });
  return handleTool('set_assistant_config', payload);
}, 'POST');

app.run();
