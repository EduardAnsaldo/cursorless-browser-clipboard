# Cursorless in browser VS Code, over the clipboard

A fork of `pokey.command-server` (MIT) plus a Talon script. Talon puts each
request on the clipboard and presses the usual command server shortcut. The
extension reads it, runs it, and puts the reply on the clipboard. Your own
clipboard is restored afterwards. It opens no network connection of its own.

## Install

**In the browser VS Code**

1. Install Cursorless from the Extensions view.
2. Upload `command-server-clipboard.vsix`, then run
   **Extensions: Install from VSIX...** and reload the tab. It uses the same
   extension ID as the original, so don't install both there.
3. Allow clipboard access when the browser asks.

If extensions disappear when the workspace restarts, install them in the
environment's Dockerfile instead.

**On your laptop**

1. Copy `talon/vscode_browser_clipboard.py` into your Talon user folder:
   `~/.talon/user` on macOS and Linux, `%AppData%\Talon\user` on Windows. Keep
   only one copy there.
2. In that copy, set `DOMINO_HOST` to your Domino host name, without `https://`
   or a path.
3. Leave desktop VS Code as it is. The script applies only to that host.

The script turns Rango off on the Domino host, because the two share spoken
commands such as "post" and "pre". If you don't use Rango, delete the
`ctx.tags` line.

On Windows and Linux, Talon reads the page address from the window title.
Rango's "Include URL in title" setting, on by default, puts it there.

## Tested

In real use, on 29 December 2026: Talon and Chrome on macOS, with VS Code in a
Domino workspace.

In an automated check, with code-server 4.151.0 (VS Code 1.151.0), Cursorless built from its main
branch on 29 December 2026, and Chromium on Linux:

- finding text by hat, then reading, bringing, deleting and copying it in an R
  file
- your own clipboard text restored after each command
- both shortcuts, Ctrl+Shift+F17 and Ctrl+Shift+Alt+P
- VS Code inside another page's frame, when that page allows clipboard access

That check used a stand-in for Talon's API, not Talon itself.

## Not tested

- Talon on Windows or Linux
- Safari, Firefox and other browsers, including whether Talon detects the
  Domino host name in them

## Limits

- Current Cursorless needs VS Code 1.107 or later (check Help > About).
- Only text on the clipboard is restored. A copied image is lost.
- Clipboard history tools will record the requests.
- There is no pre-phrase signal, so in a chain of commands said in one breath,
  later ones use the hats as they are after the earlier edits.
- With the Domino host matched, every Domino page counts as VS Code for Talon.
  Add a `title:` line to both matches if that gets in the way.

## Layout

- `command-server-clipboard.vsix`: the built extension
- `extension/`: its source, based on
  [command-server](https://github.com/cursorless-dev/command-server) 0.14.1
- `talon/`: the Talon script

To rebuild, run `npm ci`, `npm run build` and `npx @vscode/vsce package` in
`extension/`.
