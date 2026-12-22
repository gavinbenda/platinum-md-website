// Writes the newest release's links into site/index.html, for when the page
// can't reach GitHub itself. Run with: npm run links
import { readFile, writeFile } from 'node:fs/promises'
import { fetchDownloads, compareVersions, versionOf } from '../site/downloads.js'

const page = new URL('../site/index.html', import.meta.url)
const { links, alpha } = await fetchDownloads()
let html = await readFile(page, 'utf8')

for (const [key, url] of Object.entries(links)) {
  html = html.replace(new RegExp(`(data-file="${key}" href=")[^"]*`, 'g'), `$1${url}`)
  console.log(key.padEnd(10), url.split('/').pop())
}
const newest = Object.values(links).map(versionOf).sort(compareVersions).pop()
if (newest) { html = html.replace(/(<span data-version[^>]*>)[^<]*/g, `$1${newest}`) }
html = html.replace(/<span data-alpha-note( hidden)?>/, `<span data-alpha-note${alpha ? '' : ' hidden'}>`)
await writeFile(page, html)
