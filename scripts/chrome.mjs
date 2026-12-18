import { spawn } from 'node:child_process'
import { mkdtempSync, rmSync, existsSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join } from 'node:path'

export const sleep = ms => new Promise(r => setTimeout(r, ms))

export async function withChrome(width, height, run, { software = false, mobile = false, timeout } = {}) {
  const candidates = [
    process.env.CHROME_PATH,
    'C:/Program Files/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
  ].filter(Boolean)
  const chrome = candidates.find(p => existsSync(p))
  if (!chrome) throw new Error('Chrome not found; set CHROME_PATH')

  const port = 9300 + Math.floor(Math.random() * 500)
  const profile = mkdtempSync(join(tmpdir(), 'chronoglobe-chrome-'))
  const proc = spawn(chrome, [
    '--headless=new', ...(software ? ['--use-angle=swiftshader'] : []), '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist',
    `--remote-debugging-port=${port}`, `--user-data-dir=${profile}`, `--window-size=${width},${height}`, 'about:blank',
  ], { stdio: 'ignore', windowsHide: true })

  let ws, timer
  try {
    let targets
    for (let i = 0; i < 50 && !targets; i++) {
      await sleep(200)
      targets = await fetch(`http://127.0.0.1:${port}/json`).then(r => r.json()).catch(() => undefined)
    }
    const page = targets?.find(t => t.type === 'page')
    if (!page) throw new Error('Could not connect to headless Chrome')
    ws = new WebSocket(page.webSocketDebuggerUrl)
    await new Promise(r => ws.addEventListener('open', r, { once: true }))
    let nextId = 1
    const pending = new Map()
    const logs = []
    ws.addEventListener('message', ({ data }) => {
      const msg = JSON.parse(data)
      if (msg.id && pending.has(msg.id)) { pending.get(msg.id)(msg); pending.delete(msg.id) }
      if (msg.method === 'Runtime.consoleAPICalled') logs.push(`[${msg.params.type}] ` + msg.params.args.map(a => a.value ?? a.description).join(' '))
      if (msg.method === 'Runtime.exceptionThrown') logs.push('[exception] ' + msg.params.exceptionDetails.exception?.description)
    })
    const send = (method, params = {}) => new Promise(r => { const id = nextId++; pending.set(id, r); ws.send(JSON.stringify({ id, method, params })) })

    await send('Runtime.enable')
    await send('Emulation.setDeviceMetricsOverride', { width: +width, height: +height, deviceScaleFactor: mobile ? 3 : 1, mobile })
    if (mobile) await send('Emulation.setTouchEmulationEnabled', { enabled: true })
    const work = run({ send, logs })
    if (!timeout) return await work
    await Promise.race([work, new Promise((_, reject) => {
      timer = setTimeout(() => reject(new Error('Chrome test timed out')), timeout)
    })])
  } finally {
    clearTimeout(timer)
    ws?.close()
    if (proc.exitCode === null && !proc.signalCode) {
      proc.kill()
      await new Promise(resolve => proc.once('exit', resolve))
    }
    rmSync(profile, { recursive: true, force: true, maxRetries: 5 })
  }
}
