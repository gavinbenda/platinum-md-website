// Points every download link at the newest release on GitHub.
// The links in index.html already work, so if this fails nothing breaks.

const RELEASES = 'https://api.github.com/repos/gavinbenda/platinum-md/releases?per_page=50'

// Keys match data-file="..." in index.html, values are how each installer's name ends
export const INSTALLERS = {
  'mac-arm': '-mac-apple-silicon.dmg',
  'mac-intel': '-mac-intel.dmg',
  windows: '-windows-setup.exe',
  appimage: '-linux.AppImage',
  deb: '-linux.deb'
}

function parse (tag) {
  const match = /^v?(\d+)\.(\d+)\.(\d+)(?:-(.+))?$/.exec(tag)
  return match && {
    numbers: match.slice(1, 4).map(Number),
    pre: match[4] ? match[4].split('.') : []
  }
}

// Semantic version order: 2.0.0-alpha.2, 2.0.0-alpha.10, 2.0.0-beta.1, 2.0.0
export function compareVersions (a, b) {
  const x = parse(a)
  const y = parse(b)
  for (let i = 0; i < 3; i++) {
    if (x.numbers[i] !== y.numbers[i]) { return x.numbers[i] - y.numbers[i] }
  }
  if (!x.pre.length || !y.pre.length) { return y.pre.length - x.pre.length }
  for (let i = 0; i < Math.max(x.pre.length, y.pre.length); i++) {
    const p = x.pre[i]
    const q = y.pre[i]
    if (p === q) { continue }
    if (p === undefined) { return -1 }
    if (q === undefined) { return 1 }
    const pNumber = /^\d+$/.test(p)
    const qNumber = /^\d+$/.test(q)
    if (pNumber && qNumber) { return p - q }
    if (pNumber !== qNumber) { return pNumber ? -1 : 1 }
    return p < q ? -1 : 1
  }
  return 0
}

// 2.0.0-alpha.4 from .../releases/download/v2.0.0-alpha.4/whatever.dmg
export function versionOf (url) {
  return /\/download\/v?([^/]+)\//.exec(url)[1]
}

// 'an alpha', 'a beta' and so on, for the note in the download section. Empty once it's stable.
export function stageOf (version) {
  const pre = parse(version).pre
  if (!pre.length) { return '' }
  return { alpha: 'an alpha', beta: 'a beta', rc: 'a release candidate' }[pre[0].toLowerCase()] || 'a test version'
}

// Newest v2 or later release for each installer. Once there's a stable one,
// alphas and betas are ignored. Going installer by installer means a release
// that's missing a file (or still uploading) doesn't break that download.
export function latestDownloads (releases) {
  const usable = releases
    .filter(r => !r.draft && parse(r.tag_name) && parse(r.tag_name).numbers[0] >= 2)
    .sort((a, b) => compareVersions(b.tag_name, a.tag_name))
  const isStable = r => !r.prerelease && !parse(r.tag_name).pre.length
  const stable = usable.filter(isStable)
  const pool = stable.length ? stable : usable

  const links = {}
  for (const [key, ending] of Object.entries(INSTALLERS)) {
    for (const release of pool) {
      const asset = release.assets.find(a => a.name.endsWith(ending))
      if (asset) {
        links[key] = asset.browser_download_url
        break
      }
    }
  }
  const newest = Object.values(links).map(versionOf).sort(compareVersions).pop()
  return { links, newest, stage: newest ? stageOf(newest) : '' }
}

export async function fetchDownloads () {
  const response = await fetch(RELEASES, { headers: { Accept: 'application/vnd.github+json' } })
  if (!response.ok) { throw new Error('GitHub returned ' + response.status) }
  return latestDownloads(await response.json())
}

if (typeof document !== 'undefined') {
  fetchDownloads().then(({ links, newest, stage }) => {
    for (const link of document.querySelectorAll('[data-file]')) {
      if (links[link.dataset.file]) { link.href = links[link.dataset.file] }
    }
    // Under the main button, show the version that button downloads. Elsewhere, the newest one.
    const button = [...document.querySelectorAll('.main[data-file]')].find(b => b.offsetParent)
    for (const span of document.querySelectorAll('[data-version]')) {
      const version = span.dataset.version === 'button' && button ? versionOf(button.href) : newest
      if (version) { span.textContent = version }
    }
    if (newest) {
      document.querySelector('[data-stage-note]').hidden = !stage
      document.querySelector('[data-stage]').textContent = stage
    }
  }).catch((error) => {
    console.warn('Could not check for a newer release, using the built-in links.', error)
  })
}
