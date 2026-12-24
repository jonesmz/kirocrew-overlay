"""Base patch: applied on every build, no effect on its own.

Adds website/src/gentooFeatures.ts with two lists the ebuild fills in from USE
flags, and makes the Settings tab rail, the Security panel's section rail and the
settings search skip what is on them.
"""
from lib import W, edit, write

write(W + "gentooFeatures.ts", """\
/**
 * Gentoo: what this build leaves out of Settings.
 *
 * The ebuild fills both lists in src_prepare, one entry per feature a USE flag
 * removes. Empty lists are upstream's Settings. A hidden tab or section is also
 * left out of the settings search, and a link to it opens the first tab instead.
 */

import { SETTINGS_REGISTRY } from './components/commandPalette/settingsRegistry.gen'
import type { SettingEntry } from './components/commandPalette/settingsTypes'

/** Settings tab keys (`/settings/<key>`). */
export const GENTOO_HIDDEN_SETTINGS_TABS: ReadonlySet<string> = new Set<string>([
  /* @GENTOO_HIDDEN_SETTINGS_TABS@ */
])

/** `<tab>/<section>` pairs of a tab's own section rail (`/settings/<tab>/<section>`). */
export const GENTOO_HIDDEN_SETTINGS_SECTIONS: ReadonlySet<string> = new Set<string>([
  /* @GENTOO_HIDDEN_SETTINGS_SECTIONS@ */
])

/** Whether a settings-search entry points at something this build removed. */
export function gentooHidesSetting(entry: SettingEntry): boolean {
  if (GENTOO_HIDDEN_SETTINGS_TABS.has(entry.tab)) return true
  const section = entry.params?.section
  return section !== undefined && GENTOO_HIDDEN_SETTINGS_SECTIONS.has(`${entry.tab}/${section}`)
}

/** The settings search's registry, without what this build removed. */
export const GENTOO_SETTINGS_REGISTRY: SettingEntry[] = SETTINGS_REGISTRY.filter(e => !gentooHidesSetting(e))
""")

# The tab rail. SidePanelLayout renders only a tab that is in this list, so a
# hidden tab's panel cannot be reached by URL either.
edit(
    W + "pages/SettingsPage.tsx",
    "import { isOverviewDrillView } from './overviewDrillViews'\n",
    "import { isOverviewDrillView } from './overviewDrillViews'\n"
    "import { GENTOO_HIDDEN_SETTINGS_TABS } from '../gentooFeatures'\n",
)
edit(
    W + "pages/SettingsPage.tsx",
    "    && (t.key !== 'people' || sharedCrewPreview),\n  )\n",
    "    && (t.key !== 'people' || sharedCrewPreview)\n"
    "    && !GENTOO_HIDDEN_SETTINGS_TABS.has(t.key),\n  )\n",
)

# The Security panel's section rail. SettingsSubNav renders only a listed section.
edit(
    W + "pages/settings/SecurityPanel.tsx",
    "import { ConfigPendingCards } from './SecurityPanelConfigPending'\n",
    "import { ConfigPendingCards } from './SecurityPanelConfigPending'\n"
    "import { GENTOO_HIDDEN_SETTINGS_SECTIONS } from '../../gentooFeatures'\n",
)
edit(
    W + "pages/settings/SecurityPanel.tsx",
    "  const items = SECURITY_SECTIONS.map(section => {\n",
    "  const items = SECURITY_SECTIONS.filter(\n"
    "    section => !GENTOO_HIDDEN_SETTINGS_SECTIONS.has(`security/${section.key}`),\n"
    "  ).map(section => {\n",
)

# The settings search: the in-page field and the command palette read a filtered
# copy. The generated registry itself stays untouched: the build's UI index check
# parses it as JSON.
edit(
    W + "pages/settings/SettingsSearch.tsx",
    "import { SETTINGS_REGISTRY } from '../../components/commandPalette/settingsRegistry.gen'\n",
    "import { GENTOO_SETTINGS_REGISTRY as SETTINGS_REGISTRY } from '../../gentooFeatures'\n",
)
edit(
    W + "components/commandPalette/providers/settingsProvider.ts",
    "import { SETTINGS_REGISTRY } from '../settingsRegistry.gen'\n",
    "import { GENTOO_SETTINGS_REGISTRY as SETTINGS_REGISTRY } from '../../../gentooFeatures'\n",
)
