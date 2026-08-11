import { PageLayout, SharedLayout } from "./quartz/cfg"
import * as Component from "./quartz/components"
import type { FileTrieNode } from "./quartz/util/fileTrie"

// Explorer(왼쪽 목차)의 폴더 표시명을 한글로 변환.
// 실제 디렉토리명은 그대로 두므로 wikilink([[concepts/...]]) 경로에 영향 없음.
// 주의: 이 함수는 브라우저에서 toString() 직렬화 후 new Function으로 재구성되므로
//       외부 스코프(클로저)를 참조하면 안 되고, 폴더명 맵이 본문 안에 있어야 함.
const explorerFolderMapFn = (node: FileTrieNode) => {
  const folderNames: Record<string, string> = {
    concepts: "핵심 개념",
    explorations: "실무 노트",
    summaries: "문서 요약",
    sources: "원본 자료",
  }
  const name = folderNames[node.slugSegment]
  if (node.isFolder && name) {
    node.displayName = name
  }
}

// components shared across all pages
export const sharedPageComponents: SharedLayout = {
  head: Component.Head(),
  header: [],
  afterBody: [],
  footer: Component.Footer({
    links: {
      GitHub: "https://github.com/jackyzha0/quartz",
      "Discord Community": "https://discord.gg/cRFFHYye7t",
    },
  }),
}

// components for pages that display a single page (e.g. a single note)
export const defaultContentPageLayout: PageLayout = {
  beforeBody: [
    Component.ConditionalRender({
      component: Component.Breadcrumbs(),
      condition: (page) => page.fileData.slug !== "index",
    }),
    Component.ArticleTitle(),
    Component.ContentMeta(),
    Component.TagList(),
  ],
  left: [
    Component.PageTitle(),
    Component.MobileOnly(Component.Spacer()),
    Component.Flex({
      components: [
        {
          Component: Component.Search(),
          grow: true,
        },
        { Component: Component.Darkmode() },
        { Component: Component.ReaderMode() },
      ],
    }),
    Component.Explorer({ mapFn: explorerFolderMapFn }),
  ],
  right: [
    Component.Graph(),
    Component.DesktopOnly(Component.TableOfContents()),
    Component.Backlinks(),
  ],
}

// components for pages that display lists of pages  (e.g. tags or folders)
export const defaultListPageLayout: PageLayout = {
  beforeBody: [Component.Breadcrumbs(), Component.ArticleTitle(), Component.ContentMeta()],
  left: [
    Component.PageTitle(),
    Component.MobileOnly(Component.Spacer()),
    Component.Flex({
      components: [
        {
          Component: Component.Search(),
          grow: true,
        },
        { Component: Component.Darkmode() },
      ],
    }),
    Component.Explorer({ mapFn: explorerFolderMapFn }),
  ],
  right: [],
}
