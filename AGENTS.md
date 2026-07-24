# Project conventions

## Remotes

| Remote | URL | Email |
|--------|-----|-------|
| `origin` | `https://github.com/thiennd2712/crash_course_ai_sdd` | `thiennd2712@gmail.com` |
| `gitlab` | `git@gitlab.tma.com.vn:nduythien1/crash-course-ai-driven-development.git` | `nduythien@tma.com.vn` |

## Auto email switching

Git hooks in `.git/hooks/` automatically set `user.email` based on the upstream remote of the current branch:

- `post-checkout` — runs when switching branches
- `prepare-commit-msg` — runs before committing (safety net)

Logic: if upstream remote is `gitlab` → use `nduythien@tma.com.vn`, otherwise → use `thiennd2712@gmail.com`.

## Aliases

- `git push-all` — pushes master to both `origin` (GitHub) and `gitlab` (GitLab)

## Branch strategy

- `master` tracks `origin/master` (GitHub)
- New feature branches should be created off `master` and pushed to `origin` (GitHub) by default
- For GitLab-only work, set upstream to `gitlab/<branch>`
