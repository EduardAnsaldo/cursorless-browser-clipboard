"""Run Cursorless in browser-based VS Code by passing requests through the clipboard.

Needs the clipboard fork of the command server installed in the browser VS Code.
Put this file anywhere in your Talon user folder, next to `community` and
`cursorless-talon`, and edit the two match lines marked EDIT below.
"""

import json
import time
from uuid import uuid4

from talon import Context, Module, actions, clip, settings

REQUEST_PREFIX = "talon-command-server-request:"
RESPONSE_PREFIX = "talon-command-server-response:"

mod = Module()
ctx = Context()

# Treat the Domino tab as VS Code, which also turns on Cursorless.
mod.apps.vscode = r"""
tag: browser
browser.host: domino.example.com
"""  # EDIT: your Domino host name

# Same match again, so the clipboard is used only there and never in desktop VS Code.
ctx.matches = r"""
app: vscode
tag: browser
browser.host: domino.example.com
"""  # EDIT: your Domino host name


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
    deadline = time.perf_counter() + settings.get("user.rpc_command_timeout_seconds")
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
