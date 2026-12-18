// Run against a Vite dev server. Each input is dispatched independently of MapLibre's render events.
import { sleep, withChrome } from './chrome.mjs'

const MAX_P95_MS = 50
const MAX_TASK_MS = 100
const url = new URL(process.argv[2] ?? 'http://localhost:5173/')

async function drag() {
  const map = window.__map
  const app = window.__chronoglobe
  const slider = document.querySelector('#timeline input[type=range]')
  const idle = map.once('idle')
  map.triggerRepaint()
  await idle
  const tasks = []
  const observer = new PerformanceObserver(list => tasks.push(...list.getEntries()))
  observer.observe({ type: 'longtask' })
  const starts = new Map()
  const latencies = []
  // The legend alone can advance while a changed polygon filter is still tiling.
  const sources = map.getStyle().layers.filter(layer => layer.type === 'fill' && layer.id.startsWith('countries'))
    .map(layer => layer.source)
  if (!sources.length) throw new Error('No country layers loaded')
  let lastYear
  let lastRendered = app.current.year
  const sub = map.on('render', () => {
    const year = app.current?.year
    if (year === lastRendered || !starts.has(year) || !sources.every(id => map.isSourceLoaded(id))) return
    latencies.push(performance.now() - starts.get(year))
    starts.delete(year)
    lastRendered = year
  })
  const start = performance.now()
  // Life expectancy currently ends in 2023. Respect the slider's actual limit.
  const min = +slider.min
  const max = Math.min(2024, +slider.max)
  for (let i = 0; i < 120; i++) {
    let now
    do {
      now = await new Promise(requestAnimationFrame)
    } while (now < start + i * 1000 / 60)
    slider.valueAsNumber = Math.round(min + i * (max - min) / 119)
    lastYear = slider.valueAsNumber
    starts.set(lastYear, performance.now())
    slider.dispatchEvent(new Event('input', { bubbles: true }))
  }
  const end = performance.now()
  while (lastRendered !== lastYear && performance.now() - end < 3000) await new Promise(requestAnimationFrame)
  sub.unsubscribe()
  await new Promise(resolve => setTimeout(resolve, 50))
  tasks.push(...observer.takeRecords())
  observer.disconnect()
  return { latencies, tasks: tasks.map(entry => entry.duration).filter(ms => ms > 50), firstYear: min, lastYear, elapsed: end - start }
}

function percentile(samples, p) {
  return samples.slice().sort((a, b) => a - b)[Math.ceil(samples.length * p) - 1] ?? NaN
}

await withChrome(1280, 720, async ({ send, logs }) => {
  for (const [metric, view] of [['life-expectancy', 'globe'], ['war', 'flat'], ['sovereignty', 'globe']]) {
    url.hash = new URLSearchParams({ metric, view, year: 1950 })
    await send('Page.navigate', { url: url.href })
    const evaluate = async expression => {
      const { result, error } = await send('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true, timeout: 18000 })
      if (result?.exceptionDetails || error) throw new Error(result?.exceptionDetails?.exception?.description ?? error?.message)
      return result.result.value
    }
    for (let i = 0; ; i++) {
      await sleep(100)
      if (await evaluate(`window.__chronoglobe?.current?.metric.meta.id === '${metric}'`)) break
      if (i === 100) throw new Error('App unavailable. Start pnpm dev. ' + logs.join('\n'))
    }
    const { latencies, tasks, firstYear, lastYear, elapsed } = await evaluate(`(${drag})()`)
    const p95 = percentile(latencies, 0.95)
    const maxTask = Math.max(0, ...tasks)
    console.log(`${metric} ${view} ${firstYear}–${lastYear} in ${elapsed.toFixed()} ms: ${latencies.length}/120 rendered, ` +
      `p50 ${percentile(latencies, 0.5).toFixed(1)} ms, p95 ${p95.toFixed(1)} ms, max ${percentile(latencies, 1).toFixed(1)} ms, ` +
      `${tasks.length} long tasks (max ${maxTask} ms)`)
    if (latencies.length !== 120 || p95 > MAX_P95_MS || maxTask > MAX_TASK_MS) process.exitCode = 1
    await send('Page.navigate', { url: 'about:blank' })
  }
}, { timeout: 45000 })
