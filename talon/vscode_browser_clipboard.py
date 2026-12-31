"""Run Cursorless in browser-based VS Code by passing requests through the clipboard.

Needs the clipboard fork of the command server installed in the browser VS Code.
Put this file anywhere in your Talon user folder (`~/.talon/user` on macOS) and
set VSCODE_WEB_HOST below.
"""

import json
import time
from uuid import uuid4

from talon import Context, Module, actions, app, clip

# EDIT: the host name of your browser VS Code, without https:// or a path.
# For several sites, use a pattern: r"/^(vscode\.example\.com|code\.example\.org)$/"
VSCODE_WEB_HOST = "vscode.example.com"

TIMEOUT_SECONDS = 3.0

REQUEST_PREFIX = "talon-command-server-request:"
RESPONSE_PREFIX = "talon-command-server-response:"

mod = Module()
ctx = Context()

mod.tag("vscode_web", desc="Active in browser-based VS Code")

# Treat that tab as VS Code, which also turns on Cursorless.
mod.apps.vscode = f"""
tag: browser
browser.host: {VSCODE_WEB_HOST}
"""

# Same match again, so the clipboard is used only there and never in desktop VS Code.
ctx.matches = f"""
app: vscode
tag: browser
browser.host: {VSCODE_WEB_HOST}
"""

# Rango shares spoken commands with Cursorless, such as "post" and "pre", so its
# own commands are turned off here. The rango_*.talon files next to this script
# bring them back with the shared ones renamed.
# Delete "user.rango_disabled" if you don't have Rango installed.
ctx.tags = ["user.vscode_web", "user.rango_disabled"]

IS_MAC = app.platform == "mac"
MOD_KEY = "cmd" if IS_MAC else "ctrl"
# Chrome and Firefox on Linux pick a tab by number with alt.
JUMP_KEY = "alt" if app.platform == "linux" else MOD_KEY

BROWSER_KEYS = {
    "tab open": f"{MOD_KEY}-t",
    "tab close": f"{MOD_KEY}-w",
    "tab next": "ctrl-tab",
    "tab previous": "ctrl-shift-tab",
    "tab reopen": f"{MOD_KEY}-shift-t",
    "tab final": f"{JUMP_KEY}-9",
    "window open": f"{MOD_KEY}-n",
    "window close": f"{MOD_KEY}-shift-w",
}


@mod.action_class
class Actions:
    def vscode_web_browser(command: str):
        """Controls the browser's own tabs and windows, not VS Code's"""
        actions.key(BROWSER_KEYS[command])

    def vscode_web_browser_tab_jump(number: int):
        """Switches to one of the browser's first eight tabs"""
        if 1 <= number <= 8:
            actions.key(f"{JUMP_KEY}-{number}")


@ctx.action_class("user")
class UserActions:
    def emit_pre_phrase_signal():
        # The signal is a local file that the browser can't see.
        return False

    def rpc_client_run_command(
        dir_name,
        trigger_command_execution,
        command_id,
        args,
        wait_for_finish=False,
        return_command_output=False,
    ):
        uuid = str(uuid4())
        clipboard = clip.text() or ""
        request = {
            "uuid": uuid,
            "commandId": command_id,
            "args": args,
            "waitForFinish": wait_for_finish,
            "returnCommandOutput": return_command_output,
        }

        try:
            clip.set_text(
                REQUEST_PREFIX
                + json.dumps({"request": request, "clipboard": clipboard})
            )
            trigger_command_execution()
            envelope = wait_for_response(uuid)
            # Includes anything the command itself copied.
            clipboard = envelope["clipboard"]
        finally:
            clip.set_text(clipboard)

        response = envelope["response"]
        for warning in response["warnings"]:
            print(f"WARNING: {warning}")
        if response["error"] is not None:
            raise Exception(response["error"])

        actions.sleep("25ms")
        return response.get("returnValue")


def wait_for_response(uuid):
    deadline = time.perf_counter() + TIMEOUT_SECONDS
    while time.perf_counter() < deadline:
        text = clip.text() or ""
        if text.startswith(RESPONSE_PREFIX):
            envelope = json.loads(text[len(RESPONSE_PREFIX) :])
            if envelope["response"]["uuid"] == uuid:
                return envelope
        actions.sleep("10ms")
    raise Exception(
        "No reply from browser VS Code. Is the editor focused, and may the site read the clipboard?"
    )
