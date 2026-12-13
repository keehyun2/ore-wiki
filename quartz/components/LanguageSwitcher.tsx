import fs from "fs"
import path from "path"
import { QuartzComponent, QuartzComponentConstructor, QuartzComponentProps } from "./types"
import { classNames } from "../util/lang"
import { ENABLED_LANGUAGES, getActiveLanguage } from "../../quartz.i18n"
import styles from "./styles/languageSwitcher.scss"

function hasTargetPage(langCode: string, slug: string): boolean {
  if (!slug || slug === "index") return true
  if (slug.startsWith("tags/")) return false

  const contentRoot = path.join(process.cwd(), "content", langCode)
  const cleanSlug = slug.replace(/\/index$/, "")

  // Direct markdown file (e.g. concepts/curve-building -> concepts/curve-building.md)
  if (fs.existsSync(path.join(contentRoot, `${cleanSlug}.md`))) return true
  // Folder index or folder page (e.g. concepts/index -> concepts/ directory)
  if (fs.existsSync(path.join(contentRoot, cleanSlug))) return true

  return false
}

function buildTargetHref(langCode: string, slug: string | undefined): string {
  if (!slug || slug === "index" || !hasTargetPage(langCode, slug)) {
    return `/${langCode}/`
  }
  if (slug.endsWith("/index")) {
    return `/${langCode}/${slug.slice(0, -"/index".length)}/`
  }
  return `/${langCode}/${slug}`
}

const LanguageSwitcher: QuartzComponent = ({ fileData, displayClass }: QuartzComponentProps) => {
  if (ENABLED_LANGUAGES.length <= 1) {
    return null
  }

  const activeLang = getActiveLanguage()
  const slug = fileData.slug

  return (
    <nav class={classNames(displayClass, "language-switcher")} aria-label="Language">
      {ENABLED_LANGUAGES.map((lang) => {
        const isActive = lang.code === activeLang.code
        const href = buildTargetHref(lang.code, slug)
        return (
          <a
            href={href}
            class={classNames("lang-link", isActive ? "active" : undefined)}
            aria-current={isActive ? "page" : undefined}
            title={lang.label}
            data-router-ignore="true"
          >
            {lang.shortLabel}
          </a>
        )
      })}
    </nav>
  )
}

LanguageSwitcher.css = styles

export default (() => LanguageSwitcher) satisfies QuartzComponentConstructor
