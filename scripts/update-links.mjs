// Writes the newest release's links into site/index.html, for when the page
// can't reach GitHub itself. Run with: npm run links
import { readFile, writeFile } from 'node:fs/promises'
import { fetchDownloads } from '../site/downloads.js'

const page = new URL('../site/index.html', import.meta.url)
const { links, newest, stage } = await fetchDownloads()
let html = await readFile(page, 'utf8')

for (const [key, url] of Object.entries(links)) {
  html = html.replace(new RegExp(`(data-file="${key}" href=")[^"]*`, 'g'), `$1${url}`)
  console.log(key.padEnd(10), url.split('/').pop())
}
if (newest) { html = html.replace(/(<span data-version[^>]*>)[^<]*/g, (_, tag) => tag + newest) }
if (newest) {
  html = html.replace(/<span data-stage-note( hidden)?>/, `<span data-stage-note${stage ? '' : ' hidden'}>`)
  html = html.replace(/(<span data-stage>)[^<]*/, (_, tag) => tag + stage)
}
await writeFile(page, html)
