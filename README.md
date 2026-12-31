# Cursorless in browser VS Code, over the clipboard

A Talon script and setup steps for
[a fork of command-server](https://github.com/EduardAnsaldo/command-server/tree/clipboard)
that works in browser-based VS Code. Talon puts each request on the clipboard and
presses the usual command server shortcut. The extension reads it, runs it, and
puts the reply on the clipboard. Your own clipboard is restored afterwards. It
opens no network connection of its own.

## Where it works

It needs a browser VS Code with a server behind it, because that server runs the
extensions.

| Where | Status |
| --- | --- |
| Domino workspaces | Works |
| code-server | Works |
| GitHub Codespaces, Coder, Posit Workbench and similar | Should work, not tested |
| vscode.dev and github.dev with no remote machine attached | Doesn't work |

The last row needs web builds of the extensions, and
[Cursorless doesn't have one yet](https://github.com/cursorless-dev/cursorless/issues/1023).

The page must be served over `https://` or from `localhost`. Browsers block
clipboard reading on other `http://` pages.

## Install

**In the browser VS Code**

1. Install Cursorless from the Extensions view.
2. Upload `command-server-clipboard.vsix`, then run
   **Extensions: Install from VSIX...** and reload the tab. It uses the same
   extension ID as the original, so don't install both there.
3. Allow clipboard access when the browser asks.

If extensions disappear when the server or workspace restarts, install them in
its image instead. In Domino, that's the environment's Dockerfile.

**On your laptop**

1. Copy `talon/vscode_browser_clipboard.py` into your Talon user folder:
   `~/.talon/user` on macOS and Linux, `%AppData%\Talon\user` on Windows. Keep
   only one copy there.
2. In that copy, set `VSCODE_WEB_HOST` to the host name in your browser's address
   bar, without `https://` or a path.
3. Leave desktop VS Code as it is. The script applies only to that host.

To cover several sites, use a pattern instead of a single name:

```python
VSCODE_WEB_HOST = r"/^(vscode\.example\.com|code\.example\.org)$/"
```

If you set `DOMINO_HOST` in an earlier version, it's the same setting under a new
name.

**If you use Rango**

Rango and Cursorless share spoken commands such as "post" and "copy", so the
script turns Rango's own commands off on that host. To get them back, also copy
these two files into your Talon user folder:

- `talon/rango_in_vscode_web.talon`
- `talon/rango_direct_clicking_in_vscode_web.talon`

The shared commands then start with "rango" on that host: "rango copy", "rango
post", "rango pre", "rango change", "rango hover", "rango paste to", "rango
follow", "rango crown", "rango center" and "rango bottom".

Tab commands follow the same rule on that host:

- "tab new", "tab close", "tab next" and so on control the files open in VS Code.
  They fail on pages without an editor.
- "rango tab new", "rango tab close", "rango tab next", "rango tab last", "rango
  tab reopen", "rango go tab two" and "rango window new" control the browser, on
  every page of the host.
- Rango's own "tab close" commands, such as "tab close other", also need "rango"
  first.

Everything else is said as usual, and other sites are unaffected. These are copies, so later changes
to Rango's commands won't show up in them.

If you don't use Rango, delete `"user.rango_disabled"` from the `ctx.tags` line.

On Windows and Linux, Talon reads the page address from the window title.
Rango's "Include URL in title" setting, on by default, puts it there.

## Tested

In real use, on 29 December 2026: Talon and Chrome on macOS, with VS Code in a
Domino workspace. That was with the first build of the extension, which handles
the browser the same way as the current one.

In an automated check, with code-server 4.151.0 (VS Code 1.151.0), Cursorless
built from its main branch on 29 December 2026, and Chromium on Linux:

- finding text by hat, then reading, bringing, deleting and copying it in an R
  file
- your own clipboard text restored after each command
- both shortcuts, Ctrl+Shift+F17 and Ctrl+Shift+Alt+P
- VS Code inside another page's frame, when that page allows clipboard access

That check used a stand-in for Talon's API, not Talon itself.

## Not tested

- the Rango files, beyond a syntax check
- the current build in desktop VS Code, where it should use files like the original
- Talon on Windows or Linux
- Safari, Firefox and other browsers, including whether Talon detects the
  host name in them

## Limits

- Current Cursorless needs VS Code 1.107 or later (check Help > About).
- Only text on the clipboard is restored. A copied image is lost.
- Clipboard history tools will record the requests.
- There is no pre-phrase signal, so in a chain of commands said in one breath,
  later ones use the hats as they are after the earlier edits.
- Every page on the matched host counts as VS Code for Talon, not only the
  editor. Commands such as "find next" and saving go to VS Code there, so they
  fail on pages without an editor. Add a `title:` line to both matches if that
  gets in the way.

## Layout

- `command-server-clipboard.vsix`: the built extension
- `talon/`: the Talon script, and Rango commands adapted from
  [rango-talon](https://github.com/david-tejada/rango-talon) (MIT, see
  `LICENSE-rango-talon`)

The extension's source is on the `clipboard` branch of
[EduardAnsaldo/command-server](https://github.com/EduardAnsaldo/command-server/tree/clipboard).
To rebuild it, check out that branch and run `npm ci`, then
`npx @vscode/vsce package`.
