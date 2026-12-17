// Headless screenshot of the running app via Chrome DevTools Protocol (no extra deps).
// Usage: node scripts/screenshot.mjs <url> <out.png> [waitMs=12000] [width=1400] [height=900] [js-to-eval-before-capture]
import { writeFileSync } from 'node:fs'
import { sleep, withChrome } from './chrome.mjs'

const [url, out, waitMs = '12000', width = '1400', height = '900', script] = process.argv.slice(2)
if (!url || !out) {
  console.error('usage: node scripts/screenshot.mjs <url> <out.png> [waitMs] [width] [height] [js]')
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
  const shot = await send('Page.captureScreenshot', { format: 'png' })
  writeFileSync(out, Buffer.from(shot.result.data, 'base64'))
  console.log(logs.join('\n'))
}, { software: true })
