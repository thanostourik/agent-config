import { spawnSync } from "node:child_process"
import { resolve } from "node:path"

const HOOKS = __HOOKS__

function matching(event, tool) {
  return (HOOKS[event] ?? []).filter((hook) => new RegExp(`^(?:${hook.matcher})$`).test(tool))
}

function run(hook, hookEventName, tool, args, directory) {
  const payload = {
    hook_event_name: hookEventName,
    tool_name: tool,
    tool_input: args,
    cwd: args.workdir ? resolve(directory, args.workdir) : directory,
  }
  return spawnSync("/bin/sh", ["-c", hook.command], {
    input: JSON.stringify(payload),
    encoding: "utf8",
    timeout: (hook.timeout ?? 60) * 1000,
  })
}

export const AgentConfigHooks = async ({ directory }) => ({
  "tool.execute.before": async (input, output) => {
    for (const hook of matching("tool.execute.before", input.tool)) {
      const result = run(hook, "PreToolUse", input.tool, output.args ?? {}, directory)
      // Only exit code 2 blocks, as in Claude Code: a hook that crashes or times out lets the tool run.
      if (result.status === 2) throw new Error(result.stderr.trim() || `Blocked by ${hook.command}`)
    }
  },
  "tool.execute.after": async (input) => {
    for (const hook of matching("tool.execute.after", input.tool)) {
      run(hook, "PostToolUse", input.tool, input.args ?? {}, directory)
    }
  },
})
