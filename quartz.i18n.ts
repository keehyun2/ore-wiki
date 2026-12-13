import { ValidLocale } from "./quartz/i18n"

export interface LanguageConfig {
  /** URL prefix and content subfolder name (e.g., "ko", "en", "vi") */
  code: string
  /** Quartz built-in UI locale */
  locale: ValidLocale
  /** Native language name */
  label: string
  /** Compact code shown in the language switcher */
  shortLabel: string
  /** Site title for this language */
  pageTitle: string
  /** Whether to include this language in builds and the switcher UI */
  enabled: boolean
}

export const DEFAULT_LANG = "ko"
export const SITE_BASE_URL = "ore-wiki.netlify.app"

export const LANGUAGES: LanguageConfig[] = [
  {
    code: "ko",
    locale: "ko-KR",
    label: "한국어",
    shortLabel: "KO",
    pageTitle: "ORE Wiki",
    enabled: true,
  },
  {
    code: "en",
    locale: "en-US",
    label: "English",
    shortLabel: "EN",
    pageTitle: "ORE Wiki",
    enabled: true,
  },
  {
    code: "vi",
    locale: "vi-VN",
    label: "Tiếng Việt",
    shortLabel: "VI",
    pageTitle: "ORE Wiki",
    enabled: false,
  },
]

export const ENABLED_LANGUAGES = LANGUAGES.filter((lang) => lang.enabled)

export function getActiveLanguage(): LanguageConfig {
  const code = process.env.QUARTZ_LANG || DEFAULT_LANG
  return LANGUAGES.find((lang) => lang.code === code) ?? LANGUAGES[0]
}
