---
name: git-work-tree
description: Work TWO independent spec tasks in parallel using git worktrees — one branch + worktree per task, implemented concurrently by subagents, then committed and pushed to their own branches. Use when the user asks to "work tasks in parallel", "use worktrees", or to parallelize tasks from a spec-driven plan (e.g. .kiro/specs/<feature>/tasks.md).
---

# Parallel task execution via git worktrees

Given a spec-driven plan or task list, pick **exactly two independent tasks**,
give each its own branch + worktree, implement both in parallel with
subagents, then commit and push each branch. Hard cap: **2 tasks at a time** —
never more; finish and clean up a pair before starting the next.

## Prerequisite: the tasks MUST be independent

Do not start until this holds — verify, don't assume:

1. **Plan-level:** in a `tasks.md`-style plan, both tasks are unchecked, in the
   same "wave", and neither lists the other (or the other's output) as a
   dependency.
2. **File-level:** derive the set of files each task will touch (from the
   spec's design/components table, or by inspecting the code). The two sets
   must not intersect. Shared-file edits — including both tasks editing
   `tasks.md`, a barrel `index.ts`, or `package.json` — mean NOT independent.
3. If independence is unclear, or the user named a dependent pair, say why and
   either propose a different pair or fall back to sequential work on one
   branch. Never "make it work" by planning a merge-conflict resolution.

## Steps

1. **Parse the plan.** From the arguments or the active spec
   (`.kiro/specs/<feature>/tasks.md`). List candidate tasks; select the two
   (user's choice wins; otherwise the first two independent unchecked tasks).
   State the chosen pair and the files each will touch before proceeding.

2. **Pick the base.** Default: the current branch (spec work usually stacks on
   the feature branch, e.g. `8-migrate-to-langchain`), refreshed with
   `git fetch origin`. The main worktree stays on the base branch — it is not
   used for implementation while the pair is in flight.

3. **Create one branch + worktree per task.** Branch names follow the repo
   convention (`<issue>-<slug>` / `feature/<slug>`), suffixed by task, e.g.
   `8-langchain-task-2-chat-models`. Worktrees go in **sibling** directories,
   never inside the repo:

   ```bash
   git worktree add ../<repo>-wt-<slug> -b <branch> <base>
   ```

4. **Prepare each worktree.** Whatever the repo needs to build/test — for this
   repo: `npm install` in each worktree (node_modules is not shared), and
   `.env` copied over if tests need it (it is gitignored, so worktrees start
   without it).

5. **Implement in parallel.** Launch two subagents in the same message (one
   Agent call per task), each with: its worktree's absolute path as the only
   place it may write, the task text + relevant spec excerpts, and the repo's
   verification commands (`npm run typecheck`, `npm test`). Instruct each
   agent to commit its own work in its worktree with a message referencing the
   task and requirement IDs.

6. **Verify and push.** For each worktree, after its agent reports done:
   check `git -C <worktree> status` is clean and its verification commands
   pass, then `git -C <worktree> push -u origin <branch>`.

7. **Clean up.** After both branches are pushed:

   ```bash
   git worktree remove ../<repo>-wt-<slug>   # per worktree
   git worktree prune
   ```

   Report: the two branches, what each contains, verification results, and
   suggested PR order. If the user wants PRs opened, hand off to
   `03-git-create-pr` per branch (base = the shared feature branch).

## Rules

- **Max 2 worktrees**, ever. A third task waits for the current pair to be
  pushed and cleaned up.
- **Do not update the shared plan file from inside the worktrees.** Checking
  off `tasks.md` boxes in both branches guarantees a conflict — update the
  plan on the base branch after the task branches merge.
- Each task's commits go only to its own branch; never cross-commit or
  cherry-pick between the pair mid-flight.
- If one agent fails, still finish, verify, and push the successful one; report
  the failure and leave its worktree in place for inspection (say where it is).
- A worktree with uncommitted leftover changes must never be removed with
  `--force` — surface it instead.
