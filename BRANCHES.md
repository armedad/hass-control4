# Branch layout (Chew fork)

This fork uses two kinds of branches:

## `house` — dogfood aggregate

Deploy this branch to Home Assistant. It is a merge of every `pr/*` slice we run at home, plus house-only files that are not intended for upstream (`BRANCHES.md`, fork HACS README, version bump, `@armedad` codeowner).

```bash
git checkout house
```

Do **not** develop new features on `house`. Fix the matching `pr/*` branch, then merge that branch into `house`.

Current aggregate includes: garage covers, alarm panel, pool/spa, climate schedule presets, Domosapiens temperature, custom variables/macros, typed custom-variable platforms.

## `pr/*` — upstream-ready slices

Each `pr/<feature>` branch is based on `upstream/master` (lawtancool/hass-control4) with **one feature per branch**. Keep fork-only files off these branches.

| Branch | Feature | Upstream PR |
|--------|---------|-------------|
| `pr/garage-covers` | Garage door covers | [lawtancool#77](https://github.com/lawtancool/hass-control4/pull/77) |
| `pr/domosapiens-temp` | Live current temperature | [lawtancool#79](https://github.com/lawtancool/hass-control4/pull/79) |
| `pr/alarm_control_panel` | Alarm panel | [lawtancool#81](https://github.com/lawtancool/hass-control4/pull/81) |
| `pr/pool-spa` | Pool/spa climate + aux switches | [lawtancool#78](https://github.com/lawtancool/hass-control4/pull/78) |
| `pr/climate-schedule-presets` | Climate schedule presets + Hold | [lawtancool#80](https://github.com/lawtancool/hass-control4/pull/80) |
| `pr/variables-macros` | Composer custom variables + macros | [lawtancool#82](https://github.com/lawtancool/hass-control4/pull/82) |
| `pr/typed-variables` | Typed variable platforms (stacked on `pr/variables-macros`) | [lawtancool#83](https://github.com/lawtancool/hass-control4/pull/83) |

Suggested upstream merge order: garage → Domosapiens temp → alarm → pool/spa → climate presets → variables/macros → typed variables. Rebase whatever is left after each merge; you cannot control lawtancool’s order.

### New feature

```bash
git fetch upstream
git checkout -b pr/my-feature upstream/master
# ... commits ...
git push -u origin pr/my-feature
git checkout house && git merge pr/my-feature
git push origin house
```

### Review fix or bug found while dogfooding

1. Commit on the `pr/<feature>` that owns the code (not on `house`).
2. `git checkout house && git merge pr/<feature>`
3. Push both branches. Redeploy `house` to the Pi when ready.

### After lawtancool merges a PR

```bash
git fetch upstream
git checkout pr/other-feature
git rebase upstream/master
git push --force-with-lease origin pr/other-feature
git checkout house
git merge pr/other-feature
git push origin house
```

Repeat rebase for each remaining `pr/*` branch.

## `master` — leftover default

Older garage-only line. Prefer `house` for installs and `pr/*` for new work. The GitHub default branch for this fork should be `house`.

## Remotes

- `origin` — `armedad/hass-control4` (this fork)
- `upstream` — `lawtancool/hass-control4`
