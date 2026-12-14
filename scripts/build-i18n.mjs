import fs from "fs"
import path from "path"
import http from "http"
import { spawnSync } from "child_process"
import serveHandler from "serve-handler"

const ROOT_DIR = process.cwd()
const PUBLIC_DIR = path.join(ROOT_DIR, "public")
const I18N_CONFIG_PATH = path.join(ROOT_DIR, "quartz.i18n.ts")

/**
 * Parse DEFAULT_LANG and enabled language codes from quartz.i18n.ts
 * so this script runs with plain Node.js without needing a TS loader.
 */
function readI18nConfig() {
  const src = fs.readFileSync(I18N_CONFIG_PATH, "utf-8")

  const defaultMatch = src.match(/export const DEFAULT_LANG\s*=\s*["']([^"']+)["']/)
  const defaultLang = defaultMatch ? defaultMatch[1] : "ko"

  const languages = []
  const blockRegex = /\{[^{}]*code:\s*["']([^"']+)["'][^{}]*label:\s*["']([^"']+)["'][^{}]*enabled:\s*(true|false)[^{}]*\}/gs
  let match
  while ((match = blockRegex.exec(src)) !== null) {
    languages.push({
      code: match[1],
      label: match[2],
      enabled: match[3] === "true",
    })
  }

  const enabledLanguages = languages.filter((l) => l.enabled)
  if (enabledLanguages.length === 0) {
    throw new Error("No enabled languages found in quartz.i18n.ts")
  }

  return { defaultLang, enabledLanguages }
}

function buildLanguage(code) {
  const contentDir = path.join("content", code)
  const outputDir = path.join("public", code)

  if (!fs.existsSync(path.join(ROOT_DIR, contentDir))) {
    throw new Error(`Content directory not found for language '${code}': ${contentDir}`)
  }

  console.log(`\n=== Building [${code}] (${contentDir} -> ${outputDir}) ===\n`)
  const result = spawnSync(
    process.execPath,
    [path.join("quartz", "bootstrap-cli.mjs"), "build", "-d", contentDir, "-o", outputDir],
    {
      cwd: ROOT_DIR,
      stdio: "inherit",
      env: {
        ...process.env,
        QUARTZ_LANG: code,
      },
    },
  )

  if (result.status !== 0) {
    process.exit(result.status ?? 1)
  }
}

function writeRootRedirect(defaultLang, enabledLanguages) {
  const linksHtml = enabledLanguages
    .map((l) => `<a href="/${l.code}/">${l.label} (${l.code.toUpperCase()})</a>`)
    .join(" · ")

  const html = `<!DOCTYPE html>
<html lang="${defaultLang}">
<head>
  <meta charset="utf-8" />
  <meta http-equiv="refresh" content="0; url=/${defaultLang}/" />
  <link rel="canonical" href="/${defaultLang}/" />
  <link rel="icon" type="image/svg+xml" href="/${defaultLang}/static/icon.svg" />
  <link rel="icon" href="/favicon.ico" />
  <title>ORE Wiki</title>
  <script>window.location.replace("/${defaultLang}/");</script>
</head>
<body>
  <p>Redirecting to <a href="/${defaultLang}/">ORE Wiki</a>...</p>
  <p>${linksHtml}</p>
</body>
</html>
`
  fs.writeFileSync(path.join(PUBLIC_DIR, "index.html"), html, "utf-8")

  const defaultFaviconPath = path.join(PUBLIC_DIR, defaultLang, "favicon.ico")
  if (fs.existsSync(defaultFaviconPath)) {
    fs.copyFileSync(defaultFaviconPath, path.join(PUBLIC_DIR, "favicon.ico"))
  }

  const redirects = [
    `/  /${defaultLang}/  302`,
    ...enabledLanguages.map((l) => `/${l.code}/*  /${l.code}/404.html  404`),
    `/*  /${defaultLang}/404.html  404`,
  ].join("\n")
  fs.writeFileSync(path.join(PUBLIC_DIR, "_redirects"), redirects + "\n", "utf-8")
}

function servePublic(port) {
  const server = http.createServer((req, res) => {
    return serveHandler(req, res, {
      public: PUBLIC_DIR,
      cleanUrls: true,
    })
  })
  server.listen(port, () => {
    console.log(`\nServing multi-language ORE Wiki at http://localhost:${port}/`)
  })
}

const args = process.argv.slice(2)
const shouldServe = args.includes("--serve")
const langFlagIdx = args.indexOf("--lang")
const singleLang = langFlagIdx !== -1 ? args[langFlagIdx + 1] : null
const portFlagIdx = args.indexOf("--port")
const port = portFlagIdx !== -1 ? Number(args[portFlagIdx + 1]) : 8080

const { defaultLang, enabledLanguages } = readI18nConfig()

if (singleLang) {
  buildLanguage(singleLang)
} else {
  fs.rmSync(PUBLIC_DIR, { recursive: true, force: true })
  fs.mkdirSync(PUBLIC_DIR, { recursive: true })

  for (const lang of enabledLanguages) {
    buildLanguage(lang.code)
  }

  writeRootRedirect(defaultLang, enabledLanguages)
  console.log(`\nMulti-language build complete: ${enabledLanguages.map((l) => `/${l.code}/`).join(", ")}`)
}

if (shouldServe) {
  servePublic(port)
}
