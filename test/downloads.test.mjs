import test from 'node:test'
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { INSTALLERS, compareVersions, latestDownloads, stageOf, versionOf } from '../site/downloads.js'

const release = (tag, options = {}) => ({
  tag_name: tag,
  prerelease: tag.includes('-'),
  draft: false,
  assets: Object.entries(INSTALLERS)
    .filter(([key]) => !(options.missing || []).includes(key))
    .flatMap(([, ending]) => ['.sig', ''].map(extra => ({ name: tag + ending + extra, browser_download_url: '/releases/download/' + tag + '/' + tag + ending + extra }))),
  ...options
})

test('versions sort properly, alpha.10 after alpha.2', () => {
  const sorted = ['v2.0.0', 'v2.0.0-alpha.10', 'v2.0.0-beta.1', 'v2.0.0-alpha.2', 'v2.0.1', 'v1.2.1'].sort(compareVersions)
  assert.deepEqual(sorted, ['v1.2.1', 'v2.0.0-alpha.2', 'v2.0.0-alpha.10', 'v2.0.0-beta.1', 'v2.0.0', 'v2.0.1'])
})

test('picks the newest v2 alpha over stable v1, and skips drafts', () => {
  const { links, stage } = latestDownloads([
    release('v1.2.1'), release('v2.0.0-alpha.9'), release('v2.0.0-alpha.10'), release('v2.0.0-alpha.11', { draft: true })
  ])
  assert.equal(links['mac-arm'].split('/').pop(), 'v2.0.0-alpha.10-mac-apple-silicon.dmg')
  assert.equal(links.appimage.split('/').pop(), 'v2.0.0-alpha.10-linux.AppImage')
  assert.equal(Object.keys(links).length, 5)
  assert.equal(stage, 'an alpha')
})

test('sticks to stable once there is a stable v2', () => {
  const { links, stage } = latestDownloads([release('v2.1.0-alpha.1'), release('v2.0.0')])
  assert.equal(links.windows.split('/').pop(), 'v2.0.0-windows-setup.exe')
  assert.equal(stage, '')
})

test('uses the previous release for an installer the newest one is missing', () => {
  const { links } = latestDownloads([release('v2.0.0-alpha.5', { missing: ['windows'] }), release('v2.0.0-alpha.4')])
  assert.equal(links.windows.split('/').pop(), 'v2.0.0-alpha.4-windows-setup.exe')
  assert.equal(links.deb.split('/').pop(), 'v2.0.0-alpha.5-linux.deb')
})

test('ignores odd tags and an empty list', () => {
  assert.deepEqual(latestDownloads([release('nightly')]).links, {})
  assert.deepEqual(latestDownloads([]).links, {})
})

test('the note follows alpha, beta and stable, even if GitHub has a beta as a full release', () => {
  assert.equal(latestDownloads([release('v2.0.0-beta.1', { prerelease: false }), release('v2.0.0-alpha.4')]).stage, 'a beta')
  assert.equal(stageOf('2.0.0-rc.1'), 'a release candidate')
  assert.equal(stageOf('2.0.0'), '')
})

test('reads the version out of a download link', () => {
  assert.equal(versionOf('https://github.com/gavinbenda/platinum-md/releases/download/v2.0.0-alpha.4/Platinum-MD.dmg'), '2.0.0-alpha.4')
})

test('every download link in the page has a known installer and a matching fallback', async () => {
  const html = await readFile(new URL('../site/index.html', import.meta.url), 'utf8')
  const found = [...html.matchAll(/data-file="([^"]+)" href="([^"]+)"/g)]
  assert.equal(found.length, html.split('data-file=').length - 1)
  assert.deepEqual(new Set(found.map(m => m[1])), new Set(Object.keys(INSTALLERS)))
  for (const [, key, href] of found) { assert.ok(href.endsWith(INSTALLERS[key]), key + ' ' + href) }
})
