// Headless screenshot of the running app via Chrome DevTools Protocol (no extra deps).
// Example: node scripts/screenshot.mjs http://localhost:5173/ phone.png 6000 390 844 --mobile --tap=195,360
import { writeFileSync } from 'node:fs'
import { sleep, withChrome } from './chrome.mjs'

const [url, out, waitMs = '12000', width = '1400', height = '900', ...args] = process.argv.slice(2)
const mobile = args.includes('--mobile')
const tap = args.find(arg => arg.startsWith('--tap='))
const script = args.find(arg => !arg.startsWith('--'))
if (!url || !out) {
  console.error('usage: node scripts/screenshot.mjs <url> <out.png> [waitMs] [width] [height] [js] [--mobile] [--tap=x,y]')
  process.exit(1)
}

await withChrome(width, height, async ({ send, logs }) => {
  await send('Page.navigate', { url })
  await sleep(+waitMs)
  if (script) {
    const res = await send('Runtime.evaluate', { expression: script, awaitPromise: true, returnByValue: true })
    console.log('eval:', JSON.stringify(res.result?.result?.value ?? res.result))
    await sleep(3000)
  }
  if (tap) {
    const [x, y] = tap.slice(6).split(',').map(Number)
    await send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] })
    await send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] })
    await sleep(500)
  }
  const shot = await send('Page.captureScreenshot', { format: 'png' })
  writeFileSync(out, Buffer.from(shot.result.data, 'base64'))
  console.log(logs.join('\n'))
}, { software: true, mobile })
