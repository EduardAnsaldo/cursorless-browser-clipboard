import type { Io, Request, Response, SignalReader } from "talon-rpc";
import * as vscode from "vscode";

/** Marks clipboard text as ours, so ordinary copied text is never executed. */
export const REQUEST_PREFIX = "talon-command-server-request:";
export const RESPONSE_PREFIX = "talon-command-server-response:";

/** How long a "don't wait" command gets before the clipboard is reused. */
const NO_WAIT_GRACE_MS = 100;

interface RequestEnvelope {
  request: Request;
  /** What the user had on the clipboard before the request was written. */
  clipboard: string;
}

/**
 * Exchanges requests and responses through the clipboard instead of files, for
 * browser-based VS Code where the extension host and Talon run on different
 * machines.
 *
 * The user's clipboard is put back before the command runs, and read again
 * afterwards, so commands that copy or paste behave as usual. The client
 * restores the clipboard from the response envelope.
 */
export class ClipboardIo implements Io {
  private busy = false;
  private waits = false;

  async initialize(): Promise<void> {}

  /** Only requests travel over the clipboard, so signals are never seen. */
  getInboundSignal(): SignalReader {
    return { getVersion: () => Promise.resolve(null) };
  }

  async prepareResponse(): Promise<void> {
    if (this.busy) {
      throw new Error("Another request is already running");
    }
    this.busy = true;
  }

  async closeResponse(): Promise<void> {
    this.busy = false;
  }

  async readRequest(): Promise<Request> {
    const text = await vscode.env.clipboard.readText();
    if (!text.startsWith(REQUEST_PREFIX)) {
      throw new Error(
        "No Talon request on the clipboard. Has the browser been allowed to read it?",
      );
    }
    const { request, clipboard } = JSON.parse(
      text.slice(REQUEST_PREFIX.length),
    ) as RequestEnvelope;
    await vscode.env.clipboard.writeText(clipboard);
    this.waits = request.waitForFinish || request.returnCommandOutput;
    return request;
  }

  async writeResponse(response: Response): Promise<void> {
    if (!this.waits) {
      await new Promise((resolve) => setTimeout(resolve, NO_WAIT_GRACE_MS));
    }
    const clipboard = await vscode.env.clipboard.readText();
    await vscode.env.clipboard.writeText(
      RESPONSE_PREFIX + JSON.stringify({ response, clipboard }),
    );
  }
}
