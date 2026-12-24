# app-misc/kirocrew feature patches

`app-misc/kirocrew` has six USE flags, all off by default, that remove a
feature upstream always builds in: `browser`, `computer-use`, `remote`,
`channels`, `voice` and `apps`. Each one has a patch in `files/`, applied when the flag
is off, plus one base patch applied on every build. The patches only match one
upstream release, so they must be regenerated for each version bump.

## Files

- `lib.py`: edit helpers. Every edit must match exactly once, so a recipe
  fails loudly when upstream moves the code it edits. An edit that applies
  only to some releases is wrapped in `if exists(<path>):` (see the 0.17
  channel host in `channels.py`), so one set of recipes serves every
  supported release.
- `base.py`: the always-applied patch. It adds `website/src/gentooFeatures.ts`,
  whose hidden-tab lists `python_prepare_all` fills in from the USE flags.
- `browser.py`, `computer_use.py`, `remote.py`, `channels.py`, `voice.py`,
  `apps.py`: one recipe per flag. Each `.header` file is the description at the top of its
  patch.
- `gen-patches.sh`: runs every recipe against an unpacked release and writes
  the patches.
- `check-combos.sh`: applies all 64 flag combinations the way `eapply` does.
- `tests/`: behavior checks run against a patched tree (see below).
- `bump-release.sh`: does a whole version bump, every step below included,
  and stops at the first check that fails.

## Bumping
    scripts/kirocrew-features/bump-release.sh v0.17.1 kirocrew-0.17.0.ebuild           # dry run
    scripts/kirocrew-features/bump-release.sh v0.17.1 kirocrew-0.17.0.ebuild --apply   # then review, commit, push
The script downloads both releases and stops if `setup.cfg` dependencies or
`requires-python` changed, because RDEPEND then needs a person. It then
regenerates the patches, checks all 64 combinations, checks the removal
lists against the ebuild, runs the import and behavior tests, regenerates
`NPM_DEPS`, runs `ebuild manifest` and `prepare` with all flags off and all
on, and builds the dashboard with every flag off. A release candidate gets
`~arch` keywords and a release gets stable ones. Bumping from a release
candidate replaces its ebuild; bumping from a release keeps the old ebuild. `--apply` only writes and `git add`s the result, and
only when the overlay has no uncommitted changes. Scratch space, distfiles
and the test venv go in `$KC_SCRATCH` (default `~/ScratchWork/kirocrew-work`);
each run's log is `$KC_SCRATCH/release-<ver>/report.txt`.

By hand:

    w=~/ScratchWork/kirocrew-work            # any scratch directory outside the overlay
    tar xzf kirocrew-<ver>.gh.tar.gz -C $w
    KC_WORK=$w/gen scripts/kirocrew-features/gen-patches.sh \
        $w/KiroCrew-<ver> $w/patches kirocrew-<pv>
    scripts/kirocrew-features/check-combos.sh $w/gen/repo $w/patches kirocrew-<pv>
    cp $w/patches/*.patch app-misc/kirocrew/files/

`gen-patches.sh` also writes `kirocrew-<pv>-no-<flag>.deletes`. These list the
upstream paths a patch replaces or drops whole, so the patch doesn't have to
carry them. Copy each list into that flag's `_kirocrew_remove_feature` line in
the ebuild's `python_prepare_all`.

## Testing a patched tree

Apply the patches to a copy of the source, removing each flag's paths first,
the same way the ebuild does. Then run, with the runtime dependencies
importable (a scratch venv is enough):

    HOME=$w/home PYTHONPATH=<tree>/src python tests/t_browser.py   # and t_cu, t_remote, t_channels, t_voice, t_apps
    HOME=$w/home python tests/importall.py <tree>/src < <(sleep 3600)   # compare with an unpatched tree

`importall.py` needs a stdin that stays open: a few modules exit the process
when stdin closes, so `< /dev/null` ends the run silently.

`tests/importers.py <tree>/src <module>` lists which modules import a given
module and the names they use. That is how each cut point was chosen.

For the dashboard, link a `node_modules` from an `npm ci` of the same release,
fill both placeholders in `gentooFeatures.ts`, and run `npm run build` in
`website/`.
