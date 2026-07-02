---
user-invocable: true
name: gtm-playwright
description: "Inspect and edit Google Tag Manager (GTM) workspaces, tags, triggers, and variables via Playwright MCP, safely and efficiently. Use this skill whenever the user asks to verify, audit, modify, or publish anything in GTM — e.g. 'check the workspace', 'fix the tag', 'is this trigger right', 'what does the pixel reference', 'publish the workspace'. Trigger on phrases like 'GTM', 'tag manager', 'tagmanager.google.com', 'sGTM', 'Stape', 'workspace 1xx', 'custom HTML tag', '[Meta] ...', 'CE - ...', '[dlv] ...', or pasted tagmanager.google.com URLs."
---

# GTM via Playwright MCP

How to inspect and edit Google Tag Manager via the Playwright MCP browser, safely. Built from real working knowledge — including the non-obvious bits the GTM UI doesn't make easy.

## Prerequisites

- The Playwright MCP browser session must already be authenticated to GTM. Google's OAuth flow cannot be automated; if not logged in, ask the user to open the GTM URL in the Playwright tab and sign in manually first.
- Confirm authentication by navigating to a GTM URL — if it redirects to `accounts.google.com/v3/signin/...`, you're not in.

## GTM URL anatomy

GTM uses hash-based routing. Everything you need is reachable by direct URL — **prefer URL navigation over UI clicks**, which are flaky.

| Resource | URL pattern |
|---|---|
| Workspace overview | `#/container/accounts/<ACC>/containers/<CONTAINER>/workspaces/<WS_ID>` |
| Tags list | `.../workspaces/<WS_ID>/tags` |
| Single tag | `.../workspaces/<WS_ID>/tags/<TAG_ID>` |
| Triggers list | `.../workspaces/<WS_ID>/triggers` |
| Single trigger | `.../workspaces/<WS_ID>/triggers/<TRIGGER_ID>` |
| Variables list | `.../workspaces/<WS_ID>/variables` |
| Single variable | `.../workspaces/<WS_ID>/variables/<VAR_ID>` |
| Workspaces list (current) | `.../containers/<CONTAINER>/workspaces/` |

Example: `https://tagmanager.google.com/?authuser=1#/container/accounts/6000543028/containers/117774663/workspaces/105/tags/202`

Tag/trigger/variable IDs are stable per container. You can grab them from the `href` attribute on links in any listing, or directly from a URL the user pastes.

## Reading state safely (no mutation)

Use `mcp__playwright__browser_evaluate` to extract content rather than UI scraping. GTM uses Angular and a custom rendering layer — DOM queries work, but accessibility-snapshot output is noisy.

### List tags / triggers / variables in a workspace

```js
() => {
  const links = Array.from(document.querySelectorAll('a'));
  const items = links
    .filter(a => /tags\/\d+|triggers\/\d+|variables\/\d+/.test(a.getAttribute('href') || ''))
    .map(a => ({ name: (a.textContent || '').trim(), href: a.getAttribute('href') }));
  // dedupe by name+href
  return [...new Map(items.map(t => [`${t.name}|${t.href}`, t])).values()];
}
```

### Read a Custom HTML tag's code

After navigating to `.../tags/<ID>` and `await page.getByText("Custom HTML").first().waitFor({ state: 'visible' })`:

```js
() => {
  // GTM uses CodeMirror v5. The DOM element with class `.CodeMirror` exposes the
  // editor instance as `.CodeMirror`.
  const cm = document.querySelector('.CodeMirror')?.CodeMirror;
  return cm ? cm.getValue() : null;
}
```

### Read a Data Layer Variable's config

After navigating to `.../variables/<ID>` and waiting for `Data Layer Variable Name`:

```js
() => {
  const text = document.body.innerText;
  const idx = text.indexOf('Data Layer Variable Name');
  return idx >= 0 ? text.slice(idx, idx + 300) : null;
}
```

The line immediately after `Data Layer Variable Name` is the dataLayer key it reads.

### Read a Custom Event trigger's config

After navigating to `.../triggers/<ID>`:

```js
() => {
  const text = document.body.innerText;
  const lines = text.split('\n').map(l => l.trim()).filter(Boolean);
  const idx = lines.findIndex(l => l === 'Event name');
  const fires = lines.findIndex(l => l === 'This trigger fires on');
  return lines.slice(Math.max(0, Math.min(idx, fires) - 2), Math.max(idx, fires) + 10);
}
```

Look for the `Event name` line (the value immediately after is the matched event name) and the conditions under `This trigger fires on` (e.g., `[dlv] section contains b2b web`).

### Check the workspace's pending changes

Navigate to the workspace root (`.../workspaces/<WS_ID>`) and extract the change list:

```js
() => {
  const text = document.body.innerText;
  const lines = text.split('\n').map(l => l.trim()).filter(Boolean);
  const idx = lines.findIndex(l => /^Workspace Changes/.test(l));
  return idx >= 0 ? lines.slice(idx, idx + 40) : null;
}
```

The section under `Workspace Changes` lists every modified/added/deleted item with the user who changed it and when.

## Editing Custom HTML tags (the tricky part)

**The non-obvious thing**: GTM's Save button watches Angular's dirty state, not CodeMirror's. Programmatic `cm.setValue(...)` updates the editor but does **not** flip the form to dirty → Save stays disabled. You must simulate an actual keystroke.

### The pattern that works

After navigating to the tag and waiting for the editor to render:

```js
// Step 1 — replace the editor content
const newCode = `<script>... your new HTML ...</script>`;
const cm = document.querySelector('.CodeMirror')?.CodeMirror;
cm.setValue(newCode);
cm.refresh();
cm.focus();
cm.setCursor({ line: 0, ch: 0 });
```

Then via Playwright's `mcp__playwright__browser_press_key`:

```
press Space
press Backspace
```

This sends real keystrokes that Angular registers as user input → Save button enables. Verify with:

```js
() => {
  const btn = Array.from(document.querySelectorAll('button')).find(b => /^\s*Save\s*$/.test(b.textContent));
  return { disabled: btn?.disabled };
}
```

Then click Save:

```js
() => {
  const btn = Array.from(document.querySelectorAll('button')).find(b => /^\s*Save\s*$/.test(b.textContent || '') && !b.disabled);
  btn?.click();
  return { clicked: !!btn };
}
```

Successful save navigates back to the tags listing (`.../tags`) — that's your confirmation.

### Verify the change after save

Navigate back to the tag detail URL and re-read the CodeMirror value. Don't assume the save worked.

## Workspace publish workflow

**Never auto-publish without explicit user confirmation.** Publishing is the action that affects production tracking — destructive in the "hard to roll back without thinking" sense even if technically reversible by re-publishing the prior version.

The workflow when the user authorizes a publish:

1. Re-read the workspace's `Workspace Changes` list, confirm only the expected items are there.
2. Click the `Submit` button (top-right of the workspace overview).
3. Fill in the version name + description in the dialog.
4. Click `Publish`.

If unsure, **dump the pending changes and ask the user to confirm before publishing**.

## Common pitfalls

- **`Workspace 1` URL doesn't work for the default workspace**. Numeric IDs are container-specific and don't follow predictable patterns — `Workspace 104` ≠ "the 104th workspace". Get the ID from the user or from the workspaces listing.
- **The workspaces listing requires you to actually click into a workspace** before the `Tags`/`Triggers`/`Variables` sidebar links appear. Direct URLs work though — prefer those.
- **`{{User Email}}` and `{{Hashed User Email}}` are different variables**. GTM variable references are case- and word-exact. A typo in custom HTML resolves to empty string at runtime with no error. Always cross-check that the variable names in custom HTML actually exist in the Variables list before publishing.
- **Custom HTML editor uses `{{Variable Name}}` syntax**. Double braces, exact name match, including spaces and casing.
- **CodeMirror line numbers / cursors are 0-indexed**, not 1-indexed.
- **GTM has a workspace limit** (3 for free tier, more on paid). If the workspaces list shows "1 workspace left", be cautious about creating new ones — abandon-and-create is sometimes the only option.
- **Versions ≠ live**. Saving a version (Submit → Publish dialog → "Save as a new version" without publishing) preserves changes but doesn't deploy. Only `Publish` moves the live pointer. Ben left work as a saved-but-unpublished version at one point — you may encounter the same.
- **The Versions tab won't render anything without a selected workspace**. If you see "No workspace selected. Please choose or create a workspace.", navigate into a workspace first (e.g., the Default).
- **Stape custom domains** (e.g., `huehue.fresha.com`) host the GTM script. The container ID inside the URL (`bxlskaodmjr` in Fresha's case) is the Stape container short code, NOT the GTM container ID (`GTM-WZVW87Z`). Both coexist.

## Reading the live (published) state vs the workspace

Workspace = your draft. Live container = what's actually serving on websites. Workspace UI shows you the modified state of items — to see the published-live state, you'd need to inspect the corresponding Version. The URL pattern for a version's contents isn't easily reachable via the UI; if you need it, ask the user to navigate to `Versions` tab manually and click the live version.

Easier: read `Live Version` info from the workspace overview, then on the workspace detail page each modified item shows "Modified in this workspace" with a "View changes" link. Click that link via JS — it doesn't always work first try, may need to be clicked from the workspace overview rather than the item detail.

## Anti-patterns (don't do these)

- ❌ Don't click your way through the UI for read-only inspection. Prefer URL navigation + `browser_evaluate`.
- ❌ Don't use `mcp__playwright__browser_snapshot` for code content — it captures the accessibility tree, not editor contents. Use `browser_evaluate` against `.CodeMirror`.
- ❌ Don't trust `cm.setValue()` alone to make a tag savable. Always follow with a real keystroke (Space + Backspace pattern).
- ❌ Don't publish without re-listing the workspace's pending changes and getting user confirmation. Even "trivial" edits can break attribution silently if a variable reference doesn't match.
- ❌ Don't open lots of tabs — Playwright keeps state but multiple GTM tabs share cookies and can clobber each other's unsaved changes.

## Verification checklist before declaring "fixed"

Whenever you edit a tag, verify by:

1. Navigating to the tag detail URL fresh
2. Re-reading the CodeMirror value
3. Confirming the changes you intended are present
4. Checking the workspace overview shows the modification under `Workspace Changes` with the right user + timestamp

Whenever you edit a trigger or variable:

1. Navigate to the entity detail URL fresh
2. Extract the relevant config (event name, filter, dataLayer key)
3. Confirm it matches expectations
4. Verify it's in the workspace change list

If any check fails, the save didn't take — re-do it.
