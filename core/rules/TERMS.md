# Terms

Purpose: the owner and every agent mean the same thing by each word, so a discussion of the interface needs no re-explanation.

Status: established by default consent unless the owner objects (2026-10-30). The living, illustrated version is section 01 of `templates/html/ui-handbook.html`; this file is the plain-text copy for agents.

## Structure

| Term | English | Meaning | Example |
| --- | --- | --- | --- |
| 工作台 | Workspace | The whole interface of one application, on which components sit. | Section 05 of the handbook. |
| 组件 | Component | One functional unit with its own panel and state; it can be opened and hidden. | Chat, timeline, context panel. |
| 控件 | Control | The smallest operable part inside a component. | Send button, segmented switch. |
| 徽标 | Badge | A small mark on the corner of another object that reports how many new things it holds, or only whether it holds any. | The 3 on the bell's top-right corner. |
| 标签 | Tag | A short label that states a property of the object it sits in; pickable and removable labels are tags too. | "Published", "4K". |
| 编辑表单 | Edit form | A group of values read as label · value rows whose Edit button turns every editable value into its field; Save stores the group at once and Cancel discards. Replaces 原地编辑 (In-place edit), decision 0025. | In a role profile's 基本信息 (Basics), pressing 编辑, changing 骨相 −2 to 1 and pressing 保存. |
| 渐变标签 | Gradient tag | A tag filled from its theme's swatch gradient. A dark gradient tag has a fill dark enough for white text; a light gradient tag has a pale fill with a dark text of the same hue. In a theme without a gradient swatch both render as a plain tag. | The gradient tag row in Controls. |
| 加载指示 | Loading indicator | A small moving mark that says something is being waited for, not for how long. A known amount uses the progress bar, a known layout uses the skeleton. | The ring in the Generating button. |
| 骨架与静默重刷 | Skeleton & stale refresh | Layout-holding shimmer placeholder (`.skel`, `.media-box`, `.stage-wait`) for initial loads, and keeping prior content on screen (`aria-busy` / `.ld-line`) during re-reads to prevent bounce. | A table staying at full height while a filter refreshes. |
| 在线灯 | Online dot | A 7px status dot (`.dotc.on`) in `--online` emerald green showing an active live connection, paired with `tabular-nums` in a fixed-width `.status-pill`. | The green dot beside an online RPC or SSE status pill. |
| 退场栈 | Dismissal stack | One shared Escape-key stack (`UX.dismiss` with `UX.LAYER`) that closes only the topmost active layer (menu, modal, panel, drawer) per keypress. | Pressing Esc closes an open menu without closing the modal beneath it. |
| 轻量动画 | Lite motion | Measured or user-chosen performance mode (`[data-motion=lite]` via `Motion`) that swaps blurred glass for opaque `--raise` and pauses endless decorative motion. | Toggling the binary Motion switch off on a slow display. |
| 助手头像 | Assistant avatar | The assistant's face; its motion tells whether it is idle, listening, thinking or working. | The orb in the AI section. |
| 触发核 | Core | The minimal part a component keeps at rest; touching it expands the component. | The chat at rest is one line of grey text. |

## Component states

| Term | English | Meaning | Chat component |
| --- | --- | --- | --- |
| 静息 | Rest | Nothing touches it; it recedes. | Opacity .72, no shadow, no send button. |
| 悬停 | Hover | The pointer stays .15s; a preview only, content does not expand. | Lifts and gains a shadow; no history. |
| 聚焦 | Focus | The user clicks in; response is immediate and the component is fully open. | Width 80%, history and send appear. |
| 变暗 | Dim | An interactive component is active; opacity .3, still clickable. | Hovering the timeline dims chat and text. |
| 纯展示 | Display only | The component has nothing to trigger: no control and no change in response to the pointer. Hover only adds a shadow, others do not dim, and it has no focus. | An explanation card, a KPI card. |
| 退场 | Retire | Conflict removes it entirely; it cannot be clicked. | Chat focus collapses the timeline to height 0. |

## How components give way

The relation between the two components decides which one applies.

| Term | English | Applies when | Story Forge case |
| --- | --- | --- | --- |
| 挤占 | Push | Both are read together. | Context panel grows from 0 to 360px; reading column yields; the pair re-centres under a 1040px cap. A picked audio lane grows from 30 to 46px and the others shrink to 26px. |
| 覆盖 | Overlay | The view is temporary. | Chat history covers the text; the text gains 230px of scroll room so it can scroll clear. |
| 退场 | Retire | Both claim the same place. | Timeline during chat focus; timeline in Explore mode. |

| Term | English | Meaning |
| --- | --- | --- |
| 聚焦范围 | Focus scope | Every region that still counts as inside a component; only a click outside ends focus. The chat's scope includes input, send and history. |
| 隐藏周围 | Dim others | The switch that decides whether the components around the focused one fade. Off: they stay at full opacity and only the focused component rises. |
| 持有聚焦 | Held focus | A click has expanded content or taken space. Others stay dim after the pointer leaves, until a click outside or Esc. Example: the chat with its history open. |
| 注意力锁 | Attention lock | Between components that claim the whole surface, the next is admitted 500ms after the previous one leaves. Example: the workspace timeline and chat. |
| 意图延迟 | Intent delay | The wait before responding to entry, so a passing pointer triggers nothing: .15s for hover, 0 for a deliberate click. |

## Visual

| Term | English | Meaning |
| --- | --- | --- |
| 配色方案 | Scheme | A full set of colour variables, one entry in `core/tokens/themes.json`. Six themes in three light/dark pairs: 纯白 Pure / 荧光 Neon, 彩光 Prism / 极光 Aurora, 纸本 Paper / 余烬 Ember. |
| 信号 | Signal | A small solid colour meaning "this is the current one". |
| 链接与线色 | Link and line colour (`signal-ink`) | The accent's shade used for focus outlines, active input lines and drop targets, so that a line in the accent reads at 4.5:1 on app and card. |
| 体积 | Volume | A large soft-lit card, drawn in CSS; at most one per screen. |
| 图案 | Pattern | Grey dot structure in which only data points carry colour. |
| 底面 / 卡片 / 浮层 | Ground / Card / Float | Page background; a grouped tint with no border or shadow at rest; a surface out of the flow with a shadow. |
| 凹槽 / 凸起 | Recess / Raised | A base cut below its panel, and the selected button standing in it. |
