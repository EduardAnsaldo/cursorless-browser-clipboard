import { TalonRpcServer } from "talon-rpc";
import * as vscode from "vscode";
import { ClipboardIo } from "./ClipboardIo";
import { CommandRunner } from "./commandRunner";
import type { FocusedElementType, ReturnApi } from "./types";

export async function activate(
  context: vscode.ExtensionContext,
): Promise<ReturnApi> {
  const commandRunner = new CommandRunner();
  const io = new ClipboardIo();
  // oxlint-disable-next-line typescript/unbound-method
  const rpc = new TalonRpcServer(io, commandRunner.runCommand);

  let focusedElementType: FocusedElementType | undefined;

  context.subscriptions.push(
    vscode.commands.registerCommand(
      "command-server.runCommand",
      async (focusedElementType_: FocusedElementType) => {
        focusedElementType = focusedElementType_;
        await rpc.executeRequest();
        focusedElementType = undefined;
      },
    ),

    vscode.commands.registerCommand(
      "command-server.getFocusedElementType",
      () => focusedElementType,
    ),
  );

  return {
    getFocusedElementType: () => Promise.resolve(focusedElementType),

    signals: {
      prePhrase: io.getInboundSignal(),
    },
  };
}
