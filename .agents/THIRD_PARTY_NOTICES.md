# Third-party agent skill notices

## Wals.pro Power Automate Agent Skills

- Source: https://github.com/Wals-pro/claude-power-automate
- Pinned upstream commit: `a9676c2f00d1645d55a21013105ccb2745860f20`
- Copyright (c) 2026 Wals.pro
- Licence: MIT; https://github.com/Wals-pro/claude-power-automate/blob/a9676c2f00d1645d55a21013105ccb2745860f20/LICENSE
- Copied components: eight `skills/*/SKILL.md` files and their Markdown `references/` files, preserved without editing in `.agents/skills/`.
- No third-party executable CLI, Python package, authentication helper, automatic install hook or secret was copied or run.

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

## Microsoft Power Platform, Power CAT and Dataverse skills

- Microsoft Power Platform Skills `8021d27d517d81963da22e728125a26c9ecfbbe1`
- Microsoft Power CAT Skills `3408c7b0ab2414946adcdaf0ba87eb9ca320fcd2`
- Microsoft Dataverse Skills `27e6f6a3fef23075ede87d8e5f028cde29e0130e`

All three are Microsoft-published MIT-licensed sources. Their plugin source code is **not copied** to this repository; repository agent settings declare the official marketplaces and plugins for supported agents. Actual agent host downloads/installation and effective plugin commit/version must be verified separately.

## Shared Microsoft ALM skill pins

The root manifest `.agents/microsoft-alm-skills.json` identifies eight optional
upstream Git submodules, their immutable commits, licence paths and selected
entrypoints. The earlier Microsoft marketplace audit snapshots above remain
historical; the root manifest is the candidate source authority for this shared
route. The Tabular Editor CLI licence reference covers its skill only, not the
separately licensed executable. No new upstream code was copied or executed,
and no host activation is claimed. Retain previous Wals.pro attribution and
Process source provenance until their own migration qualifies.
