# Rainbomizer Android — Project Memory & Operational Map

> Living project record. Update this file after every meaningful investigation, code edit, build, test, release, or interruption. Treat verified repository state and test evidence as authoritative; never promote a hypothesis to a completed feature.

**Last updated:** 2026-12-27 — role-safe NPCs, mixed road traffic, native boat randomization and same-class mission vehicle visuals implemented; source audit #144 passed; compile/device validation pending
**Repository:** `LazoMsc/resa-android-evolved`  
**Working branch:** `rainbomizer-next-phase`  
**Development PR:** #1 — https://github.com/LazoMsc/resa-android-evolved/pull/1  
**Current status:** Earlier source audit/build `51862048662` / `51862048675` succeeded on commit `41fd6f190aa1b29b0f8984a439fb2555aade5641`, but subsequent stabilization commits are source-only and not compiled. Latest audit attempts #122–#124 failed at integration assertions; the exact failing check was an INI example value inconsistent with the hard-disabled mission vehicle config. Corrected in commit `4289a6337a3c5b2fa28f44d0c7118dd19d226eea`; audit workflow path filters now include `rainbomizer.ini.example` (commit `e064e0e6a265060bdd64e57579ae1f168403f3dd`). Source audit #129 (`52147980676`) passed on commit `e064e0e6a265060bdd64e57579ae1f168403f3dd`; no Android build was started. No APK requested.

---

## 1. Project purpose and acceptance standard

Adapt the original Rainbomizer experience to the Android GTA San Andreas project while preserving the original mod's chaotic, broad, unpredictable character. The goal is not a collection of superficial toggles: each feature must be connected to the actual game systems, work at the correct lifecycle moments, and be validated in-game.

**User's operating constraints and preferences**
- User works from an Android phone; instructions and publishing/testing steps must be mobile-friendly.
- Continue autonomously through research and implementation until a real blocker or user action is required.
- Avoid lengthy per-step diagnostics unless an actual error or decision needs the user's input.
- Do not claim a feature works, a build compiled, or an APK was released without evidence.
- Preserve user game data; builds do not include GTA game assets/data.
- User wants this file updated after every meaningful action so future work resumes from the actual state.

## 2. Repository and source architecture

- Upstream base: `Almamu/sa_modern`
- Pinned upstream source commit: `c529eb8dd5359a9b8cc37e512fc392ffc7ebf9f2`
- Android build orchestrator: `tools/ci_build_sa.py`
- Source overlay installer: `scripts/install_rainbomizer_overlay.py`
- Overlay root: `overlays/sa_modern/`
- CI workflows:
  - `.github/workflows/build-rainbomizer-android.yml`
  - `.github/workflows/audit-rainbomizer-patches.yml`
- Previous overlay contained 9 source files, including Game, TimeCycle, HUD colours, vehicle model info, pedestrian, traffic and coronas code.
- Android build is arm64-v8a; previous verified build used Android API 26 minimum and NDK 28.2.13676358.

## 3. User gameplay feedback — requirements that must not be lost

The first experimental build felt insufficiently chaotic. User specifically reported:
- World/game looked less colourful than the previous build.
- Visual bugs seemed fixed, but mission cutscenes were unchanged.
- NPC dialogue and behaviour were unchanged.
- Traffic did not show enough vehicle variety.
- Wants exotic vehicle colours, including colours not normally seen.
- Ground items/pickups were unchanged.
- Mission vehicles were unchanged.
- NPC drops and weapons were not randomized.
- Map icons were unchanged.
- CJ's appearance/skin did not change.
- Randomization should also happen around loading screens, entering/exiting interiors/businesses and other transitions, not only at process startup.

These are explicit acceptance requirements, not completed features.

## 4. Current feature map

Legend: **Implemented in source (unverified)** = code exists but has not passed the required build/game test. **Not implemented** = no verified implementation. **Verified** = build and test evidence exists.

| System | Current state | Next validation / work |
|---|---|---|
| Vehicle RGB palette | Implemented in source (unverified): attempts to randomize all 128 RGB entries with vivid HSV colours | Compile; verify palette table initialization and in-game colours |
| Sky/cloud/sun colours | Implemented in source (unverified): coherent saturated HSV palette; ambient/fog/water/exposure intentionally left alone | Compile; check field names/types and visual result across weather/time |
| Ambient pedestrian models | Implemented in source (unverified): expands beyond civilian male/female to ambient ped types; excludes player and mission characters | Compile; test cops/gangs/roles, model compatibility and AI |
| Cross-region traffic | Implemented in source (unverified): weighted selection across cars (25%), bikes (10%), boats (15%), aircraft (15%), trains/wagons (10%), trailers/aircraft stairs (10%) and exotic/industrial vehicles (15%). Weights are configurable in rainbomizer.ini; only loaded models are selected, while one model is asynchronously requested from a rotating category. Applied before gang/dealer/normal selection; mission-forced vehicles remain authoritative. | Compile; test observed category rates, rare model streaming, train/trailer/aircraft handling, role behaviour, memory pressure and stability |
| Traffic vehicle behaviour | Requirement: spawned vehicles should behave like original traffic until player interaction, then become normal interactive vehicles | Not yet proven; test explicitly |
| NPC weapons/loadouts | Implemented but unverified: role-weighted weapon selection through normal ambient NPC weapon assignments; player/mission actors excluded | Compile and test cops, gangs, civilians, weapon animations and AI selection |
| NPC drops | Implemented but unverified: 65% chance to drop active firearm once on first death-state transition for ambient NPCs | Compile and test pickup spawn, ammo, lifetime, mission exclusion and duplicate prevention |
| World pickups/items | Implemented in source (unverified): compatible-category weapon/goodie model substitution; special/mission pickups excluded |
| Mission/script vehicles | Initial implementation compiled in prior build; latest source update now randomizes only within the original native vehicle class (car→car, plane→plane, heli→heli, boat→boat, bike→bike, BMX→BMX, quad→quad, monster truck→monster truck), skips train/trailer/unsupported classes, streams models asynchronously and falls back to the original if no compatible model is loaded; controlled by `MissionVehicles` | Audit/build latest commits, then device-test varied mission types and special-purpose vehicles; class compatibility does not yet guarantee model-specific mission logic (e.g. ambulance/tow functions) |
| CJ model/skin/clothing | Implemented in source (unverified): player SetModelIndex chooses a currently loaded ordinary NPC ped model when RandomCJModel is enabled; may affect clothing compatibility and may fall back to original when no candidate is loaded |
| NPC behaviour/task randomization | Implemented in source (unverified): `CPed::SetModelIndex` assigns one of four ambient-NPC temperaments (timid, cautious, aggressive, reckless), varying flee/cover tendencies, shooting accuracy/rate and turn responsiveness. Excludes player and mission-created peds; preserves native ped type, acquaintance table and decision maker. |
| Pedestrian animations / walk styles | Planned (not implemented): randomize ambient NPC animation/walk groups (`m_animGroup` / `CAnimManager` groups) using safe compatible human ped animation groups; exclude player/mission peds initially | Inspect exact `sa_modern` ped anim-group APIs before editing |
| Cutscene actors | Implemented in source (unverified): each cutscene actor whose model name starts with `cs` is randomized among the `cs*` actors already listed in that same scene; `csplay` is excluded, and scene props without the `cs` prefix are untouched. This avoids missing asset requests, but repeated actors may become duplicates and bone/animation compatibility requires in-game testing | Confirm exact `CUTS.IMG` actor list and add `RandomCutsceneActors` config flag |
| Special gameplay characters (`special01`–`10`) | Planned (not implemented): swap valid special character names in `script3.cpp` (`COMMAND_LOAD_SPECIAL_CHARACTER` / `CStreaming::RequestSpecialChar`) within the same safe list | Gate behind `RandomSpecialPeds` config flag when ready |
| Mission/cutscene randomization | Not implemented |
| NPC dialogue and audio | Not implemented |
| Map/radar blips and icons | Not implemented |
| Inventory/weapon icons | Not implemented |
| Fire colours | Not implemented: `fireColors` config exists, but Fire.cpp particle system has no confirmed public colour setter; needs FX particle/blueprint investigation |\n| Explosion colours | Not implemented: `explosionColors` config exists, but explosion FX/render path needs dedicated inspection |\n| Corona colours | Implemented in source (unverified): stable ID-derived RGB randomization in `CCoronas::RegisterCorona`, controlled by `coronaColors` |\n| Vehicle/world lights | Not implemented: `ProcessLightsForEntity` still uses original 2D-effect RGB; needs per-light stable palette without changing blink/brightness behavior |
| Transition/fade/interior callbacks | Not implemented; required lifecycle work |
| Configuration lifecycle | Current config is read at process startup; restart required for config changes. Event-driven randomization still needs proper callbacks. |

## 5. Latest development branch changes (2026-12-25)

Branch: `rainbomizer-next-phase`  
Latest known PR head: `ad09c3d4c02401750f2940553f1e13d13703345f` (includes NPC weapon/drop changes and map update)  
Draft PR: #1.

Changes recorded on the branch:
1. `overlays/sa_modern/src/Game/Core/Game.cpp`
   - Adds `RainbomizerRandomizeVehicleColourTable()`.
   - Intended to randomize all `NUM_VEHICLE_COLOURS` entries after stock vehicle-colour initialization and during game-object reinitialization.
   - Uses vivid HSV values and writes RGB while preserving other colour fields.
2. `overlays/sa_modern/src/Game/Core/TimeCycle.cpp`
   - Adds HSV helper functions and coherent palettes for sky top/bottom, clouds, sun core and corona.
   - Keeps ambient/fog/water/exposure values unchanged to reduce risk of washed-out or dark visuals.
   - Palette seeded from game time/hour/weather.
3. `overlays/sa_modern/src/Game/Peds/Ped.cpp`
   - Expands ambient ped model randomization across ordinary ped types through `PEDTYPE_PROSTITUTE`.
   - Excludes player and mission characters; keeps logical ped type.
4. `overlays/sa_modern/src/Game/Control/carctrl.cpp`
   - Considers eligible vehicle models across IDs 400–611, not only already-loaded models.
   - Requests one unloaded candidate asynchronously with `CStreaming::RequestModel(requested, 0)`; chooses from loaded candidates.
5. CI workflows were adjusted to run on relevant pull-request paths and include the feature branch.
6. Audit workflow gained source-presence checks for the four areas above.

**Important technical risks to inspect before trusting these changes**
- Does `ReInitGameObjectVariables()` run before or after the stock colour table is loaded? Avoid randomizing before initialization or having the table overwritten afterward.
- Confirm `NUM_VEHICLE_COLOURS`, `RwRGBA`, `CVehicleModelInfo::GetVehicleColour`, and random-number APIs match this source revision.
- Confirm every referenced `CColourSet` field exists with compatible types.
- Confirm `CharCreatedBy`, `MISSION_CHAR`, and ped enum bounds are valid and model replacement does not break group AI or special roles.
- Confirm streaming APIs/includes are correct; repeated requests, memory pressure, and vehicles requested but not yet loaded need review.
- Verify all changes against the pinned upstream source, not assumptions from another GTA SA fork.

## 6. Build and release evidence

### Last known verified build (baseline only)
- GitHub Actions run: `51619258525`
- Commit: `de0ec6daefcac8ca4bf3c82f6e1a47c2d6bba1a1`
- Artifact: `rainbomizer-sa-android-arm64`
- Previously extracted APK: `/mnt/data/reSA-sa-arm64-debug.apk`
- Size: 15,525,651 bytes
- SHA-256: `a7fa4b128a106808c9dc5a0464b7660e306ff7b211178085f72b4bc6a29772db`
- arm64-v8a; min API 26; target API 36; debug-signed.
- This is an earlier experimental baseline, not the latest feature branch and not a complete Rainbomizer port.

### Current feature-branch CI status
- Current PR-head pull_request runs were detected: Android ARM64 build run `51818749387` (run #40) and source audit run `51818749406` (run #66).
- Source audit `51818749406`: completed successfully.
- Android ARM64 build `51818749387`: still `in_progress` at the latest check; job `build-arm64`, step `Build engine and package APK` is running. SDK/NDK setup and earlier steps completed successfully.
- Verified APK artifact: `rainbomizer-sa-android-arm64`, artifact ID `17862821539`, 6,358,665 bytes, created 2026-12-25, expires 2027-01-08. ZIP contains `reSA-sa-arm64-debug.apk` (15,525,651 bytes), `build-report.json`, and `SHA256SUMS.txt`.
- APK SHA-256 verified locally against the included checksum: `f70a891ea48475cee60b728974d8c923af63fa8c8a34284ed13074f37a38b1f3`.
- Build report confirms ABI `arm64-v8a`, min API 26, target API 36, NDK `28.2.13676358`, debug-signed package, and no bundled game data. This confirms compilation/package generation only; runtime gameplay and device compatibility still require testing.
- Local clone/build attempt failed because the execution environment could not resolve github.com.
- Therefore: **no new APK is confirmed for the latest branch changes**.

## 7. Immediate blocker / next action

1. User should install the verified APK on the Android device and test startup, traffic/streaming, NPC weapons/drops, colours and stability. Preserve existing game data and import legally owned GTA SA data separately.
2. Record test observations and fix any runtime regressions before expanding gameplay hooks. Do not merge before review.
3. If workflows do not run on future commits, use repository **Actions** on mobile:
   - Open `LazoMsc/resa-android-evolved`.
   - Tap **Actions**.
   - Select **Build Rainbomizer Android ARM64**.
   - Tap **Run workflow**, choose branch `rainbomizer-next-phase`, and run.
   - Also run the source-audit workflow if it did not run automatically.
3. Share the run result or failed log. Retrieve logs, identify first actual compiler/audit error, patch, update this file, and repeat.
4. Do not merge PR #1 until audit and Android build pass. Do not label a build playable until device testing confirms it.

## 8. Work queue — suggested implementation order

### Phase A — validate and stabilize existing changes
- [ ] Trigger/check source audit and Android build on `rainbomizer-next-phase`.
- [ ] Fix compile errors and update this file with exact commit/run evidence.
- [ ] Test vivid vehicle colours and timecycle on device.
- [ ] Test cross-region traffic variety and streaming stability.
- [ ] Test ambient ped roles/models and ensure no mission/special ped corruption.
- [ ] Confirm vehicle traffic interaction/AI requirements.

### Phase B — core world randomization
- [ ] NPC weapons/loadouts.
- [ ] NPC death drops and weapon pickups.
- [ ] Randomized world pickups/items.
- [ ] Broader traffic and vehicle colour behaviour.
- [ ] Fire, explosion, lights, corona and other colour systems.
- [ ] NPC behaviour/task variation, with safety filters for mission-critical actors.
- [ ] Pedestrian animation/walk-style randomization (safe human ped animation groups; exclude player/mission peds initially).

### Phase C — mission and player systems
- [ ] Mission/script vehicle randomization (compiled & packaged in build `51862048675`, pending device test).
- [ ] CJ model/skin/clothing randomization.
- [ ] Cutscene actors (safe `cs*` ↔ `cs*` swap in `CutsceneMgr_overlay.cpp`, skipping `csplay` and props).
- [ ] Special gameplay characters (`COMMAND_LOAD_SPECIAL_CHARACTER` / `CStreaming::RequestSpecialChar` in `script3.cpp`).
- [ ] Mission and cutscene randomization.
- [ ] Dialogue/audio randomization where technically and legally feasible.
- [ ] Map/radar blips and inventory/weapon icon randomization.

### Phase D — lifecycle and polish
- [ ] Identify actual fade, loading, interior/business enter/exit and world-transition hooks.
- [ ] Trigger only the relevant randomization at safe transition points; avoid changing mission-critical state mid-action.
- [ ] Test save/load, new game, mission transitions, interiors, death/restart and long play sessions.
- [ ] Performance, streaming, crash and compatibility checks.
- [ ] Release notes and verified APK artifact.

## 9. Operating protocol — mandatory before and after every action

Before each action:
1. Read this file and inspect the current repository/branch/PR state.
2. Confirm the current branch head and whether unreviewed changes exist.
3. Identify dependencies, affected systems, lifecycle timing and possible regressions.
4. Define what evidence will count as success (source audit, compiler, runtime/device test).
5. Prefer small, reviewable changes; do not overwrite user changes or merge unvalidated work.

After each meaningful action:
1. Update this file in the same branch/PR with the action, files/systems changed, commit SHA, and result.
2. Separate **verified**, **implemented but unverified**, **failed**, and **blocked** states.
3. Record exact CI run IDs, artifact names/hashes and device test observations when available.
4. Update the immediate next action and unresolved risks.
5. Never erase previous important findings; append a dated log entry and update the current-state sections.

## 10. Activity log

### 2026-12-25 — Initial persistent project map
- Created this project memory document on `rainbomizer-next-phase`.
- Captured user acceptance feedback, architecture, branch changes, risks, build evidence, CI blocker, work queue and mandatory update protocol.
- Repository visibility was checked and found to be **public**. The connected GitHub tools available in this session expose repository reading and file/PR writes but no repository-visibility administration action; visibility has not been changed. User action in GitHub repository settings is required unless an authorized admin workflow becomes available.
- Status remains: feature-branch code is uncompiled/unverified; no new APK.


### 2026-12-25 — CI started and source review performed
- Re-read this map and confirmed PR #1 remains open and draft; the PR head is now `7c158ec9439a6bfbc49412d8bc0cb83566e069b2`, which includes the map file.
- GitHub Actions started automatically for the PR head: build run `51818749387` (#40) and audit run `51818749406` (#66).
- Audit run `51818749406` completed with conclusion `success`.
- Build run `51818749387` was still running at the last poll. The job completed checkout, Java/Python setup, host build tools, Android SDK/NDK and pinned package installation; native build/package step remained in progress.
- Reviewed the branch source for Game.cpp, TimeCycle.cpp, Ped.cpp and carctrl.cpp. No source edits made during this review. Risks remain as documented (especially model/role effects and streaming behaviour); build and in-game tests are still required.
- Next action: wait for build conclusion; if failure, inspect logs and fix the first real compiler/build error; if success, inspect artifact and metadata before requesting device testing.


### 2026-12-25 — Rechecked latest PR and CI after user gameplay feedback
- Re-read this map before continuing.
- Confirmed PR #1 is still open and draft; latest PR head is `28fd9bfede81fc24cfaf9076686551b1d1db0926` (10 commits, 7 changed files). Repository remains public; visibility has not been changed.
- Corrected the earlier CI interpretation: build run `51818749387` (#40) was **cancelled**, not completed successfully or failed. Its native build step was cancelled; it produced no validated APK.
- Current-head workflow discovery shows source audit run `51819008343` (#67) completed with **success**, and a fresh Android ARM64 build run `51819008320` (#41) is **in_progress**.
- Latest build job `160201427656`: setup, checkout, Java/Python, host tools, Android SDK/NDK and pinned packages all succeeded; `Build engine and package APK` is still running; artifact upload is pending.
- No new APK exists as verified evidence yet. Do not present the cancelled run as the latest build result.
- User reiterated that the next build must represent a significant gameplay advance, not another mostly visual-only iteration. Prioritize player-visible world/gameplay systems after current build validation: NPC loadouts and drops, world pickup randomization, traffic variety/behaviour stability, and mission/player systems where safe. Do not claim these are implemented until source changes, compile and tests prove them.
- Next action: monitor run `51819008320`; in parallel, inspect the pinned source architecture for safe integration points for NPC weapon/loadout and pickup randomization before editing. Update this map with concrete source paths and evidence.


### 2026-12-25 — NPC weapon randomization and death drops added
- User requested a substantial next iteration; re-read project map and inspected the pinned upstream `sa_modern` source at `c529eb8dd5359a9b8cc37e512fc392ffc7ebf9f2`.
- Confirmed the previous Android ARM64 build run `51819008320` (#41) was cancelled during `Build engine and package APK`; no APK was produced.
- Added to `overlays/sa_modern/src/Game/Peds/Ped.cpp`:
  - Ambient NPC weapon selection now randomizes normal firearm assignments using role-weighted pools for cops, gangs/criminals/dealers, and other ambient ped types.
  - Player and `MISSION_CHAR` peds are excluded; the hook only changes valid firearm assignments and avoids re-randomizing an already-owned weapon when ammo is granted.
  - On the first transition into a death state, an ambient NPC has a 65% chance to drop its currently equipped firearm as a normal temporary weapon pickup. Player and mission peds are excluded. The old-state guard prevents duplicate drops when the ped transitions from `PED_DIE` to `PED_DEAD`.
  - Uses the engine's existing `CPickups::GenerateNewOne_WeaponType` path, not a custom pickup implementation.
- Added config toggles `randomPedWeapons` and `randomPedDrops` (enabled by default) in `overlays/sa_modern/src/Game/Control/rainbomizer_android_config.hpp`, parsed from the `[general]` section as `randompedweapons` and `randompeddrops`.
- Updated `.github/workflows/audit-rainbomizer-patches.yml` to assert the new hooks and config flags are present.
- Source audit run `51820091934` (#72) completed with **success** after the new weapon/drop implementation and config were committed.
- Final source tweak commit: `13ead1005522469d046e31940d87332ee89c2082`. PR #1 remains open and draft; current head is this commit.
- **Implemented but not yet compiled or runtime-tested:** NPC weapon randomization and death drops. Audit success verifies integration markers and overlay application only; it does not prove C++ compilation or in-game behavior.
- A fresh Android build run was not found for commit `13ead1005522469d046e31940d87332ee89c2082`. The GitHub connector available here exposes workflow reads and reruns but no workflow-dispatch action; do not claim a fresh APK exists. If no automatic PR run appears, user may need to start the workflow manually from Actions on GitHub.
- Next: obtain a fresh ARM64 compile result; fix compile errors before adding more gameplay hooks. Then implement world pickup randomization and expand weapon drops to appropriate inventory rules only after stability is proven. Preserve the requirement to verify aircraft/traffic behaviour on device.
### 2026-12-25 — First Android compile failure diagnosed and corrected
- Checked Android ARM64 run `51820235524` (#50) for PR head `711b9f3d8703e7797e6372f314db28f5b6d1632f`: **failed** during native compilation. Source audit run `51820235515` (#77) completed successfully.
- Downloaded and inspected diagnostics artifact `rainbomizer-sa-android-arm64` (artifact ID `17862241425`). Failure: six compile errors in `TimeCycle.cpp`; `RainbomizerSetSkyColour` accepted `int&` outputs, but sky/cloud/sun colour fields are `uint16`.
- Corrected helper output parameters and assignments to `uint16` in `overlays/sa_modern/src/Game/Core/TimeCycle.cpp`.
- Fix commit: `a06ac91f80e845ede8d6de66132878671410965e`.
- This targeted compile fix is not yet validated. The next push-triggered Android build must confirm whether further errors remain. No APK is confirmed from run #50; its artifact contains diagnostics only.
- Next action: inspect push-triggered Android build and audit runs for commit `a06ac91f80e845ede8d6de66132878671410965e`; if build fails, inspect the next compiler error and continue fixing.


### 2026-12-25 — CI efficiency improvements implemented
- Added `pull_request` triggers targeting `main` (with relevant path filters) to both Android ARM64 build and source-audit workflows. Existing push and manual-dispatch triggers remain.
- Added `ccache` to the Linux build runner and enabled C/C++ compiler launchers in `tools/ci_build_sa.py`.
- Added a GitHub Actions cache for the compiler cache, keyed by runner, NDK generation, ref and commit, with branch/ref restore fallbacks. Cache is capped at 1 GiB.
- Split artifact handling: successful builds upload the APK, build report and SHA-256 file as `rainbomizer-sa-android-arm64`; failed builds print the last compiler log lines and upload `rainbomizer-sa-build-diagnostics` separately.
- Files changed: `.github/workflows/build-rainbomizer-android.yml`, `.github/workflows/audit-rainbomizer-patches.yml`, `tools/ci_build_sa.py`.
- Commits: `32635ee083da64f562471bd6afe6b945e2261329`, `27ccb100cd07e4dc6ebbaedfb1825092a07fc165`, `42afbacc3aeea62be61ac776c2ddee95bc05c613`.
- Status: changes pushed to `rainbomizer-next-phase`; CI execution is required to validate YAML, cache behavior, compiler-launcher integration and artifact conditions. No new APK is claimed at this stage.
- Next: inspect the newest build and audit runs; fix any workflow or build errors before considering this automation complete.


### 2026-12-25 — CI workflow validation started
- Source-audit workflow run `51821303098` (#81) completed successfully on the updated workflow configuration. Patch application, overlay installation and integration-point checks all passed.
- Android ARM64 build run `51821308132` (#55) started from commit `42afbacc3aeea62be61ac776c2ddee95bc05c613`. Checkout and Java/Python setup passed; host build-tool installation was still running at the last poll. Compiler cache restore, Android SDK/NDK setup, native build and artifact upload had not yet run.
- No APK or compiler-cache hit is confirmed yet. The workflow implementation is pushed; build/cache/artifact behavior remains pending the run's completion.


### 2026-12-25 — Latest ARM64 build succeeded and APK verified
- Android ARM64 build run `51821308132` (#55) completed successfully on branch head `42afbacc3aeea62be61ac776c2ddee95bc05c613`.
- Every required build step passed, including `Build engine and package APK` and `Upload APK artifact`. The compiler-diagnostics-on-failure and failure-artifact steps were skipped as expected.
- Artifact `rainbomizer-sa-android-arm64` (ID `17862821539`) downloaded successfully. Archive size: 6,358,665 bytes; expires 2027-01-08.
- Inspected archive contents: `reSA-sa-arm64-debug.apk` (15,525,651 bytes), `build-report.json`, `SHA256SUMS.txt`.
- Verified APK SHA-256 against the packaged checksum: `f70a891ea48475cee60b728974d8c923af63fa8c8a34284ed13074f37a38b1f3`. File identification confirms it is an Android APK with `AndroidManifest.xml`.
- Build report: ABI `arm64-v8a`, min API 26, target API 36, NDK `28.2.13676358`, build-tools `36.0.0`, debug-signed. No GTA game data is included; the user must import legally owned game data separately.
- Source audit run `51821303098` (#81) passed on preceding commit `27ccb100cd07e4dc6ebbaedfb1825092a07fc165`; the final commit `42afbacc` contains CI/build tooling changes after that audit. Android compile/package succeeded on the final commit.
- Status: APK generated and verified; **not yet device/runtime validated**. Next action is user installation and gameplay testing, especially traffic behaviour/streaming, NPC weapons/drops, visual palette and stability.

### 2026-12-25 — Android Asset Inspector v0.1.0 added
- User approved creating a local Android/Termux tool to inspect their own GTA San Andreas installation and produce metadata-only reports for Rainbomizer development.
- Added `tools/rainbomizer_asset_inspector.py`:
  - Recursively inventories file counts, sizes and extensions.
  - Reads IMG VER2 directory records only (entry names, offsets, stored sizes and bounds checks); never extracts archive payloads.
  - Best-effort parses IDE text sections for numeric IDs and model names.
  - Reports common GTA SA data-file presence, largest files and per-archive model/texture/animation/collision counts.
  - Writes JSON and CSV reports locally; no network, upload, hashes or absolute game path in report.
- Added `docs/ASSET_INSPECTOR.md` with Termux setup, invocation, output locations, Android/data access caveat, limitations and privacy guidance.
- Added `tests/test_asset_inspector.py` for IMG VER2 directory parsing, IDE ID parsing and path privacy.
- Updated `.github/workflows/audit-rainbomizer-patches.yml` to run Python syntax validation and inspector unit tests, and to trigger when inspector/docs/tests change.
- Commits: tool `bfb03c85867370571919374c71dd41885d3b7f0d`; docs `d299b7ec305c7ee8356ea8f63c36d010c6133aa0`; tests `3005cd49f68def0a24465b3e3d46d8225b5ce89b`; CI `9ce38df94917c66b20c90d67fc87c0145ab09845`.
- Status: implementation committed to `rainbomizer-next-phase`; **CI validation is pending**. No APK is needed for this standalone Python tool. Device-side scan has not been run because the user has not yet supplied an accessible game-data directory.
- Important limitation: version 0.1.0 indexes archive metadata and text IDE records; it does not decode DFF/TXD geometry/pixels, IFP animation content, audio or SCM bytecode, and cannot certify skeleton/model compatibility. Android may block Termux access to `Android/data`; if so, we must provide a SAF-capable front end or another authorized access route rather than asking the user to bypass protections.
- Next: verify the audit workflow run, then guide the user to run the tool on the actual game-data folder and share only the generated reports after review.

### 2026-12-25 — Asset Inspector CI validation passed
- Audit workflow run `51825657582` (#82) on commit `9ce38df94917c66b20c90d67fc87c0145ab09845` completed successfully.
- The new Python syntax check and all three Asset Inspector unit tests passed; the existing upstream patch application, overlay installation and source integration checks also passed.
- This validates the script's basic parser/report logic in CI, not access to the user's Android game directory or complete compatibility with every Android distribution of GTA SA.
- Current feature branch includes the inspector and documentation; next action is user-side Termux execution against the actual local game data. If Android blocks access to the package's Android/data folder, implement a SAF-capable Android front end rather than asking for original game files to be uploaded.

### 2026-12-25 — Mission and script vehicle randomization implemented (source)
- User selected **mission/script vehicles** as the priority unimplemented system, with **full safe chaos** (randomize everything safe without crashing, including mission spawns) and authorized committing/pushing directly to `rainbomizer-next-phase` (PR #1).
- Inspected pinned upstream `Almamu/sa_modern` (`c529eb8dd5359a9b8cc37e512fc392ffc7ebf9f2`) and confirmed `COMMAND_CREATE_CAR` delegates to `CCarCtrl::CreateCarForScript` (`src/Game/Control/carctrl.cpp`) and fixed parked/script generators delegate to `CCarGenerator::DoInternalProcessing` (`src/Game/Vehicles/cargen.cpp`).
- Changes made:
  - `overlays/sa_modern/src/Game/Control/carctrl.cpp`: added `RainbomizerChooseScriptVehicleModel(Int32 originalModel)` and hooked `CCarCtrl::CreateCarForScript`. Respects `RainbomizerAndroid::GetConfig().missionVehicles`. Randomizes across all safe vehicle models (400–611): skips trains and trailers, keeps boats matched with boats, and allows cross-category chaos for cars/bikes/BMX/quads/monster trucks/helis/planes. Asynchronously requests up to 2 unloaded candidates per script spawn (`CStreaming::RequestModel(..., 0)`) and only returns models confirmed loaded (`CStreaming::HasModelLoaded`), falling back to `originalModel` if none is loaded.
  - `overlays/sa_modern/src/Game/Vehicles/cargen.cpp`: added from pinned upstream `sa_modern` with `RainbomizerChooseGeneratorVehicleModel(int32 originalModel, uint32 generatorSeed)` hooked into the fixed-model branch of `CCarGenerator::DoInternalProcessing()`. Uses a session-random seed mixed with generator coordinates and original model ID for stability within a session and variety across restarts. Runs `CheckForBlockage` against the actual chosen model, asynchronously requests the preferred model, falls back to an already-loaded eligible model (or `originalModel`), and guards the `MODEL_HOTDOG` vendor check (`MODEL_BMOCHIL`).
  - `scripts/install_rainbomizer_overlay.py`: added `src/Game/Vehicles/cargen.cpp` to `EXPECTED` (now 10 overlay files); verified locally against pinned upstream checkout.
  - `.github/workflows/audit-rainbomizer-patches.yml`: added grep assertions for `RainbomizerChooseScriptVehicleModel`, `RainbomizerChooseGeneratorVehicleModel`, and `GetConfig().missionVehicles`.
  - `rainbomizer.ini.example`: updated wired-switches comment to include `RandomPedWeapons`, `RandomPedDrops`, and `MissionVehicles`.
- Status: **implemented in source (unverified on CI/device)**. Next action: push to `rainbomizer-next-phase`, monitor source audit and Android ARM64 build workflows, fix any compiler/audit error if one occurs, and then validate on device (mission vehicles, boats, parked safehouse cars, streaming and collision safety).

### 2026-12-25 — Mission/script vehicle CI audit and Android ARM64 build passed
- Created project `resa-android-evolved`, attached `LazoMsc/resa-android-evolved`, and pushed commit `41fd6f190aa1b29b0f8984a439fb2555aade5641` to `rainbomizer-next-phase` (PR #1).
- **Source audit run `51862048662`**: **success** (17s) — Asset Inspector checks/tests, Android-port patches (0001–0004), 10-file overlay install, and all integration assertions passed (including `RainbomizerChooseScriptVehicleModel`, `RainbomizerChooseGeneratorVehicleModel`, and `GetConfig().missionVehicles`).
- **Android ARM64 build run `51862048675`**: **success** (4m19s) — native build, 16 KB ELF alignment, and APK packaging succeeded with zero errors.
- Artifact `rainbomizer-sa-android-arm64` (ID `17878172823`, 6,362,863 bytes, expires `2027-01-08T23:12:46Z`) downloaded and verified:
  - APK: `reSA-sa-arm64-debug.apk` (15,525,651 bytes)
  - SHA-256 (verified against `SHA256SUMS.txt`): `0f7c975584c9f44145a4caa847e3176cecf4bc12b379ecd5633ac7cab7792720`
  - ABI `arm64-v8a`, min API 26, target API 36, NDK `28.2.13676358`, build-tools `36.0.0`, debug-signed, `contains_game_data: false`.
  - ELF load alignments: `libmain.so` and `libSDL2.so` = `[16384, 16384, 16384]`.
- Also investigated cutscene actor swapping feasibility (no code edited yet):
  - `src/Game/Animation/CutsceneMgr_overlay.cpp` loads `cs*` cutscene models from `CUTS.IMG` (`ms_cLoadObjectName` / `ms_iModelIndex`); swapping `cs*` ↔ `cs*` (skipping `csplay` and props) is viable, while swapping with ambient street peds is risky due to facial/hand bone differences and attachments.
  - `src/Game/Control/script3.cpp` (`COMMAND_LOAD_SPECIAL_CHARACTER`) loads gameplay special characters via `CStreaming::RequestSpecialChar`; swapping within valid special character names is very safe.
- Status: **compiled & packaged (pending device/runtime test)**. Next: user installation/testing on Android device (mission vehicles, parked cars, boats, traffic, weapons/drops), or continue with next requested feature (e.g., world pickups or cutscene/special character randomization).

### 2026-12-25 — Planned safe cutscene actors, special characters, and ped animations
- User approved the safe approach and asked to add these items to the planned implementation list without starting code edits yet:
  1. **Cutscene actors (safe `cs*` ↔ `cs*`)** in `CutsceneMgr_overlay.cpp` (skipping `csplay` and props, controlled by a future `RandomCutsceneActors` flag).
  2. **Special gameplay characters (`special01`–`10`)** in `script3.cpp` (`COMMAND_LOAD_SPECIAL_CHARACTER` / `CStreaming::RequestSpecialChar`), controlled by `RandomSpecialPeds`.
  3. **Pedestrian animation / walk-style randomization** (compatible human ped animation groups via `m_animGroup` / `CAnimManager`; exclude player and mission peds initially).
- No C++ source files modified. Added to feature map and Phase B / Phase C work queue.





### 2026-12-26 — Hardened partial pickup and NPC-drop systems
- Re-read this project map and inspected the live overlay before editing.
- overlays/sa_modern/src/Game/Control/pickups.cpp: corrected pickup randomization so weapon pickups only select weapon models and health/armour/bribe/adrenaline pickups only select from that compatible goodie group. This preserves pickup gameplay semantics and monetary/ammo expectations. Unloaded candidates are requested asynchronously; selection remains restricted to already-loaded valid models. Mission-only/special pickup types remain excluded.
- overlays/sa_modern/src/Game/Peds/Ped.cpp: removed the extra manually spawned active-firearm pickup on death. That hook could duplicate the weapon because the engine already has CPed::CreateDeadPedWeaponPickups() for the ped's inventory. The random drop toggle now controls the engine's native bDoesntDropWeaponsWhenDead flag on the first eligible ambient-NPC death transition, preserving native handling for all inventory slots, including melee, and native ammo limits. Player and mission actors remain excluded.
- Updated the source-audit workflow to assert the native death-drop flag instead of the removed manual pickup call.
- Commits: pickup category fix 42d563be6c84076872513bbbd926058f2fedc408; native NPC death-drop fix 4243ad8a6c41ab9cb50feef87b25040c8d5f91; audit update 523ec3c258ddce7782b89e8c56bb9a027f2f6672.
- Status: implemented in source, not yet audited or compiled. This reduces duplicate-drop risk but still requires CI and in-game verification. World pickup randomization was already present; this pass corrected its category compatibility rather than adding a second system.
- Next: run source audit and ARM64 build on the current branch head; inspect failures and fix them before calling these changes validated.


### 2026-12-26 — Weighted chaotic traffic categories implemented
- User reported that aircraft and boats were still rare despite broad vehicle randomization, and requested weighted percentages plus unusual drivable vehicles (train carriages, aircraft stairs and similar).
- Re-read this map, confirmed branch head c290bd49790259cbc1e5cd0ed9ac116dbbf91138, and inspected ChooseModel, GetNewVehicleDependingOnCarModel, the traffic configuration and the Android source-audit workflow.
- Updated overlays/sa_modern/src/Game/Control/rainbomizer_android_config.hpp:
  - Added category enable/disable and percentage settings for exotic vehicles.
  - Added validated 0–100 integer parsing for category weights.
- Updated overlays/sa_modern/src/Game/Control/carctrl.cpp:
  - Added weighted selection independent of how many models exist in each category.
  - Default distribution: cars 25%, bikes 10%, boats 15%, aircraft 15%, trains 10%, trailers 10%, exotics 15%.
  - Applies to ambient traffic before gang/dealer/normal selection, assigning normal traffic rating; script-forced models remain authoritative.
  - Includes known unusual/industrial vehicle IDs in a dedicated exotic pool (e.g. dumper, trashmaster, bus, tank, industrial machinery, forklift, tractor, combine, sweeper and hotdog van).
  - Includes native train and trailer vehicle model classes, which covers train carriages and airport stairs when the game identifies them as trailer vehicles.
  - Requests one model asynchronously from a rotating active category per traffic generation; only chooses models already loaded. Categories with no loaded models are temporarily excluded and remaining weights are renormalized.
- Updated rainbomizer.ini.example with seven default weights and category toggles; updated source audit to check the new selector and configuration.
- Commits: config af8acc1471457decc3d423550b9c486916267094; traffic selector d98d9858b2cef6ad2d86adb81ae9adabca8a9ded; example a10410eae5ab83ff624e00eb14c43ce3edbb41c2; audit 9aa914d84f3ea8ec72ca5c9b8e24de19a7f3aacb; parser terminator correction c461dd84109bd9ff89be21eeade1c19a4f321814.
- Status: implemented in source; not yet compiled or tested in-game. Category frequencies are weighted among categories with loaded candidates, so actual short-session frequencies can still differ while streaming warms up. The previously reported stationary/inert aircraft issue is not fixed by this frequency change and remains a separate vehicle-AI/interaction task.
- Next: run source audit and ARM64 build on the final branch head; inspect any failures. After a successful build, device testing must check category proportions over a sustained session, aircraft/boat interaction, trains, trailers/stairs, and crash stability.

### 2026-12-26 — Mission vehicle compatibility pass (priority over cutscene actors)
- User explicitly prioritized random mission vehicles over random cutscene actor models.
- Reviewed the existing script-vehicle and fixed-generator randomizers. The previous selector could replace an aircraft with a car or a car with an aircraft, even though the game constructs a different native vehicle subclass and mission scripts often expect the original class.
- Updated `overlays/sa_modern/src/Game/Control/carctrl.cpp`:
  - Added a safe-class filter and restricts script vehicle candidates to the exact original `CVehicleModelInfo::GetVehicleClass()`.
  - Keeps car, monster truck, quad, helicopter, plane, boat, bike and BMX replacements within their own native class.
  - Leaves trains, trailers and unsupported/fake vehicle classes unchanged because their creation requires dedicated track/towing/AI logic.
  - Retains asynchronous model requests and original-model fallback.
- Updated `overlays/sa_modern/src/Game/Vehicles/cargen.cpp` with the same class-preserving rule so fixed generator spawns do not create a plane/truck in a parked-car placement flow.
- Updated source audit assertions and `rainbomizer.ini.example` documentation.
- Commits: `a9bd184a12ff17c65b10ae7e10d63c68ad7e0673` (script vehicles), `90618ccd35c6c189ace2992e3950ea1101c571fa` (generators), `ede0e81fa9f7fbe17645e74511238ed4c87edc93` (audit), `cf34e0178d1a25bf93785dfe8b96fb9bb7a91a51` (example config).
- Status: source changes committed; latest audit/build pending. This is a compatibility-first step, not yet a guarantee for model-specific mission mechanics such as ambulance, tow-truck, firetruck or scripted vendor behavior. Those need explicit role-aware pools and in-game testing. Cutscene actor randomization remains deferred.



### 2026-12-27 — Experimental render-only mission vehicle replacement
- User approved testing the visual-only alternative to cross-class mission vehicle replacement.
- Design: keep the spawned vehicle's native model index, concrete subclass, handling, collision and mission identity; replace only its RenderWare clump with a clone from another loaded vehicle model.
- Added a visual override header and an overlay of the pinned upstream Vehicle.cpp to track the selected visual model and use its materials for setup, dirt and environment-map rendering. The code explicitly pins the visual model/TXD after CreateInstance returns (its internal temporary reference is already balanced) and releases that pin after the cloned clump is destroyed.
- Updated CCarCtrl::CreateCarForScript to apply the visual replacement to both boat and non-boat script-created mission vehicles. When MissionVehicleVisuals is enabled, same-class model-ID substitution is bypassed for this path.
- Added MissionVehicleVisuals configuration, enabled for this experiment. Candidate selection currently uses loaded vehicle clumps in model range 400–611; if none are loaded, the original appearance is retained. Other mission spawn mechanisms and generator-created parked vehicles are not yet covered.
- The entity is marked bStreamingDontDelete to avoid streaming silently recreating the native render object while the visual override is active. Visual model references are released when the vehicle RW object is deleted.
- Unverified risks: driver/passenger seat placement, model dimensions, light/component hierarchies, upgrades, and side effects of the streaming flag. This is a controlled prototype, not a validated 100% solution.
- Next: run source audit and ARM64 build; fix compile/integration errors before device testing.

### 2026-12-27 — Pending-system audit; APK generation explicitly disabled
- User asked to continue work on pending systems. Re-read this project map and inspected the current branch's config, mission-vehicle visual prototype, NPC implementation, coronas and audit workflow.
- Confirmed `.github/workflows/build-rainbomizer-android.yml` is restricted to `workflow_dispatch`; source pushes and audit runs do not trigger APK packaging. No build was started during this work. Do not invoke the build workflow until the user explicitly authorizes a test APK.
- Confirmed corona colour randomization already exists in `Coronas.cpp`: a deterministic RGB palette derived from the corona ID is applied in `CCoronas::RegisterCorona` when `coronaColors` is enabled. The feature was missing from the old feature table, not from source.
- Confirmed `fireColors`, `explosionColors`, and `randomPedBehavior` are currently only config fields/parser options and are not wired into gameplay code. `randomPedBehavior` has no reference in `Ped.cpp`.
- Inspected pinned upstream Fire.cpp and FxSystem APIs. Fire visuals are created from named FX blueprints (`fire`, `fire_med`, `fire_large`); `FxSystem_c` exposes particle iteration but no public colour setter. Therefore, directly claiming full flame recolouring or applying a speculative field write would be unsafe. Next step is to inspect FX emitter/particle and blueprint colour data and determine a safe per-fire override path.
- Confirmed world pickup model randomization is present and category constrained; the earlier table entry was stale.
- No source code changed in this audit; no APK generated or requested.
- Next implementation order: (1) safe fire particle recolouring after FX layout is understood; (2) explosion particle/flash/light palette; (3) vehicle/object 2D light colours; (4) NPC task/behavior variation with strict mission/player exclusions; (5) text/audio, map/radar icons and mission item/cutscene systems.
- Follow-up FX investigation: `FxEmitterBP_c::Render` has access to each particle's owning `FxSystem_c` and its blueprint (`m_fxSysPtr->m_bpPtr`) through declared friendship; `FxEmitterBP_c` also owns `RenderInfo_t` processing. This is a plausible centralized hook for recolouring fire particles without altering physics or global TXD assets. Before editing, confirm the exact blueprint-name hash used by `FxManager_c::CreateFxSystem` and restrict the override to `fire`, `fire_med`, and `fire_large`; do not recolour unrelated smoke/steam or explosion effects accidentally.


### 2026-12-27 — CJ and cutscene actor randomization
- Added `randomCJModel` and `randomCutsceneActors` config flags, both enabled by default and documented in `rainbomizer.ini.example`.
- `Ped.cpp`: player `CPed::SetModelIndex` now selects from the same currently-loaded ordinary ped model pool used by ambient NPC randomization when `RandomCJModel` is enabled. The player keeps the player ped type/decision logic; only the model index changes. Candidate pool still excludes cutscene/special model IDs and only uses loaded models. Risk: player clothing/component systems may assume CJ's original clump; test wardrobe, hair, tattoos, save/load, death/respawn and cutscenes. If no candidate is loaded, original model remains.
- Added upstream `CutsceneMgr_overlay.cpp` as a maintained overlay and registered it in the installer manifest. During cutscene preload, actor names beginning with `cs` are shuffled among the actor names already present in the current scene. `csplay` is excluded; only names beginning `cs` are considered, which avoids changing ordinary scene props. This does not add unknown model names or force extra model streaming. Risk: actor-specific skeletons, facial animations, attachments and scene choreography may not be interchangeable; test multiple cutscenes and watch for missing actors/crashes.
- Updated source audit assertions for both features. Initial audit failed first because installer manifest omitted the new overlay, then because the old audit expected `GetConfig().randomPeds` rather than the new local `rainConfig.randomPeds` reference. Both issues were corrected. Source audit run `52120391902` (#114) completed successfully, including overlay installation and all integration assertions. No Android build has started yet.
- APK generation is now explicitly authorized by the user once these two imports are validated. Keep build workflow manual-only; do not re-enable automatic push builds. After audit passes, invoke the manual build workflow if the connected GitHub actions interface supports it; otherwise ask the user to tap Run workflow on mobile. Do not claim APK availability until the build artifact exists.

- Audit result: run `52120391902` (#114), commit `dd84b86a5ebd94e8b0c3a895186b3c553ec5bec2`, all steps successful. The latest branch head after the map update is `50ce8db3fd7e4aae6a60939e93895dbd3d432af4`; that update only changes project documentation.
- Build dispatch limitation: the available GitHub connection exposes run/artifact inspection and job reruns, but no workflow-dispatch action. The build workflow remains `workflow_dispatch` only as previously required. User must start it from GitHub Actions UI; do not temporarily enable push triggers.


### 2026-12-27 — Ambient NPC behavior variation implemented
- User asked to implement the previously unwired `randomPedBehavior` option.
- Inspected the pinned-source `CPed::SetModelIndex` lifecycle and confirmed model stats and the native decision maker are assigned there. Added a per-instance behavior profile immediately after those native defaults are established.
- `overlays/sa_modern/src/Game/Peds/Ped.cpp`: eligible ambient NPCs (civilian/pedestrian type range, not player, not `MISSION_CHAR`) receive one of four profiles:
  - Timid: more likely to flee and use cover; lower shooting accuracy.
  - Cautious: defensive cover behavior without automatic fleeing.
  - Aggressive: stands ground, higher shooting accuracy.
  - Reckless: stands ground, lower shooting accuracy.
  - Also varies shooting rate and heading-turn responsiveness within bounded ranges.
- The implementation does not change ped type, faction/acquaintance relationships, native decision-maker selection, weapon inventory, or mission actors. It changes per-instance flags and combat/turn tuning only.
- `rainbomizer.ini.example` now explains what `RandomPedBehavior` changes. Source audit workflow now checks the behavior hook and key fields.
- Commits: `1bff526a16021e5b86eb75df9da587d533c661cf` (Ped.cpp), `901bdf018a9741518dc3ccc6eccf82f7cbd4d323` (INI), `b7ea3ccdf09726dd13cdbfefaf0928bf9148ca91` (audit).
- Source audit run `52120800795` (#116) completed successfully on the final code commit; all Asset Inspector, upstream patch, overlay installation and integration checks passed. No Android build or APK was started.
- Status: implemented in source and source-audit verified; runtime behavior remains unverified. Test civilian fleeing/cover, gang/police combat, accuracy, mission actors remaining unchanged, and long-session stability before treating as validated.


### 2026-12-27 — Regression response to build #75 device report
- User tested manual Android ARM64 build #75 (run ID `52122856796`, branch `rainbomizer-next-phase`, commit `99d5a6922ae8619ec9057a3f4cd9a9911e56839f`). Build completed and produced artifact `rainbomizer-sa-android-arm64`; user reported ordinary traffic disappeared, CJ model was deformed, and cutscene actors were overlapping/deformed. This is device/runtime evidence; the previous source audit success did not establish gameplay correctness.
- Re-read this project map and inspected the exact live branch files before editing.
- `overlays/sa_modern/src/Game/Control/rainbomizer_android_config.hpp`: changed `randomCJModel` and `randomCutsceneActors` defaults to false. Their experimental code remains available only if explicitly enabled in the INI; do not call them safe or complete.
- `overlays/sa_modern/src/Game/Control/carctrl.cpp`: restricted the ordinary road-traffic selector to road vehicle groups (cars, bikes/BMX, and eligible road exotics). It no longer selects boats, aircraft, trains or trailers through the road-traffic hook, because those need dedicated native generation systems and may break/suppress ordinary traffic. Excluded emergency/police/tow role vehicles from the exotic list so they are not assigned normal civilian traffic rating.
- `rainbomizer.ini.example`: safe defaults now use road-only distribution (cars 55, bikes 20, exotics 25; boats/aircraft/trains/trailers 0) and CJ/cutscene randomization off.
- `.github/workflows/audit-rainbomizer-patches.yml`: added assertions for safe defaults.
- Commits: `50d1f96c22e4968a1519c49dbb33c0e11712bd56` (config), `a7377cab4e1219e40563cf0c1256d5990fcf0c54` (traffic selector), `a3e7efd135289a917db353056fdc79908f560e83` (INI), `993edaca5917e1a8e2152fdc5e7e282a153bd561` (audit).
- Status: source changes committed; **not yet audited, compiled or device-tested**. This does not yet restore observed traffic on device; it removes incompatible vehicle classes from the ordinary road generator and restores native fallback whenever no loaded eligible candidate is available. Dedicated random boat/aircraft/train generation is not implemented.
- No APK build was started. User's current instruction is to continue fixing regressions; do not package another APK until the source audit and code review pass, and obtain explicit authorization for the next test build.
- Next: inspect the new selector and exact config parsing; run source audit; inspect mission vehicle visual override for unrelated rendering/lifecycle risks; then fix any compile/audit failure. Runtime traffic restoration can only be confirmed by the user's next device test.


### 2026-12-27 — Additional hard safety gates after audit review
- Source audit run `52146125423` (#119) failed only in the integration assertion step: the INI example had correctly changed `CarsPercent` from 25 to 55, but the audit still expected 25. Asset Inspector tests, upstream patch application and overlay installation all passed. The assertion was corrected in commit `93b97ceed9063d87384d89bc05542994c6cc4345`.
- Further review identified that an existing user INI could still explicitly re-enable the broken CJ/cutscene experiments. In `rainbomizer_android_config.hpp`, `LoadConfig` now forcibly sets `randomCJModel` and `randomCutsceneActors` to false after parsing, so stale INI values cannot reactivate them. Their code remains in source but is dormant until a compatibility-safe implementation replaces it.
- Disabled the experimental mission vehicle render-only replacement by default (`missionVehicleVisuals(false)`) and in the example INI; same-class mission vehicle randomization remains separately enabled. This avoids exposing another unvalidated clump replacement experiment during stabilization.
- Commits: `62eccf71340121d86ab01eef51ee748964661baf` (hard safety gates + mission visual default), `d33a305ed0388714f8dc754ecaa754653a81e1b9` (INI), `622fc6ed0ac2edf6c3892eaf7594387369a1ddab` (audit assertions).
- Current branch head at this update: `622fc6ed0ac2edf6c3892eaf7594387369a1ddab`.
- Source audit for the final head has not yet been observed; commit `a7377cab4e1219e40563cf0c1256d5990fcf0c54` did pass audit run `52146088773` (#118), but that run predates the config hard-gate changes. Run #119 is a known audit failure due only to the stale 25% assertion, not a compiler failure.
- No Android build has been started. Next: confirm a fresh source audit for the final head, then inspect/compile only after audit passes. No APK until the user explicitly requests another test build.


### 2026-12-27 — Preserve native traffic role selection
- Further inspected `CCarCtrl::GenerateOneRandomCar` and `CCarCtrl::ChooseModel` after the initial road-class restriction. The randomizer was overriding the engine's role selection at the top of `ChooseModel`, replacing dealer, gang and cop vehicle slots with civilian traffic and forcing `CARRATING_NORMAL`. This was unnecessarily invasive and could break the native traffic generation/role pipeline.
- Updated `overlays/sa_modern/src/Game/Control/carctrl.cpp`: the engine now chooses its native vehicle role first; randomization is applied only to the ordinary civilian return path after a valid native civilian model has been selected. Gang, dealer, police and script-forced selections are left intact. The replacement selector still filters out aircraft, boats, trains and trailers from the road generator and uses only compatible road vehicles.
- Commit: `31383df30d0a4498116d9a758c3fa91efc4fafdd`.
- Latest source audit run #123 (`52146329570`) is queued/in progress for this commit. The preceding audit #122 (`52146232075`) passed all steps, including new hard safety assertions for disabled CJ/cutscene swaps and unsupported traffic categories.
- This is a code-level correction aimed at preserving normal traffic; it does not prove that traffic is restored until an Android build is tested in-game.
- No APK/build workflow started. Next: wait for audit #123, inspect the mission vehicle visual override and script/generator randomization for further risky render/model substitutions, and keep packaging disabled until user explicitly requests another test APK.

### 2026-12-27 — Second stabilization review: preserve native traffic classes and suspend mission swaps
- Re-read this project map and reviewed the live branch source for the traffic selector, mission vehicle creation, generator replacements, player/cutscene model hooks, and the current source audit.
- Confirmed the hard config gate already forces randomCJModel and randomCutsceneActors off even if an old INI enables them. This prevents those two known-corrupting experiments from reactivating.
- Found another compatibility risk in ordinary road traffic: the selector could replace a native car slot with a bike/BMX or another vehicle class. Even though the selected model was a road vehicle, the traffic population cycle had chosen a specific original vehicle class. Changed the selector to receive the native model and only consider candidates whose GetVehicleClass() exactly matches that model. If no compatible loaded candidate exists, the original native model is retained.
- Found that same-class mission replacement still does not preserve model-specific roles (ambulance, tow truck, fire truck, police, scripted delivery/mission vehicle). Changed the config default and a post-INI hard gate to force both missionVehicles and missionVehicleVisuals off until role-aware candidate pools and mission-specific tests exist. Updated the example INI accordingly. The native mission vehicle path is preserved for now.
- Updated .github/workflows/audit-rainbomizer-patches.yml with assertions for the class-preserving traffic selector and the mission vehicle safety gate.
- Commits: df61fdb02e34ebf3ad0eff22656b2c2c0e306eeb (traffic class filter), 8e408b56d915912c40775b402205050318d353e0 (hard-disable mission substitutions), 96a346a46132b28c97ebc7425852ce1aa1f22dd0 (example INI), d623854bd874d84b0057256c406ab97ee573dff5 (audit assertions).
- Current status: source edits committed. They are not yet compiled or device-tested. Earlier audit #123 passed the previous native-role-selection change, but does not cover these new commits. No APK workflow was started.
- Runtime limitation: these changes reduce class/role incompatibility but cannot prove traffic has returned until a fresh Android build is tested on-device. If traffic remains absent with these gates, investigate the underlying native m_AppropriateLoadedCars population and GenerateOneRandomCar lifecycle rather than adding more random substitutions.
- Next: verify a fresh source audit on the updated branch, inspect its logs if any assertion fails, then review remaining random-ped/drop hooks for lifecycle hazards. Keep APK packaging off until the user explicitly authorizes a new test build.

### 2026-12-27 — NPC behavior state safety and audit diagnosis
- Reviewed the ambient NPC temperament hook against CPed constructor initialization and turn-control use. m_fHeadingChangeRateAccel is live AI turning state (initialized in the constructor, then continuously changed by turning logic), not a static personality parameter. Removed the random multiplicative write to this field to avoid carrying or compounding stale turn state when a ped model is reset. Shooting rate, accuracy, flee/cover flags and bounded heading-change-rate variation remain.
- Source audit run 52146578228 failed in the final integration-assertion step after all earlier steps passed. The job log did not identify the failed grep because the workflow did not trace individual commands. Added shell tracing to the integration assertion step so the next run reports the exact failing assertion; no audit success is claimed.
- Commit: NPC state safety and audit trace commits are recorded in GitHub after this entry is updated. No APK build was started.
- Next: inspect the traced audit failure, correct only the failing assertion or source integration issue, then wait for a clean audit. Continue source review; runtime validation still requires a user device test and a separately authorized APK.

### 2026-12-27 — Corrected traced source-audit failure
- Inspected the traced log for audit run #124 (`52146734507`). All upstream fetch, patch validation, Asset Inspector and overlay installation stages passed; the final integration check failed specifically at `grep -q 'MissionVehicles = false' rainbomizer.ini.example`.
- Root cause confirmed in the live branch: `rainbomizer_android_config.hpp` initializes and forcibly gates both `missionVehicles` and `missionVehicleVisuals` to false after INI parsing, but `rainbomizer.ini.example` still advertised `MissionVehicles = true`. This was a real documentation/config-example mismatch, not a missing source hook.
- Corrected `rainbomizer.ini.example` to `MissionVehicles = false` in commit `4289a6337a3c5b2fa28f44d0c7118dd19d226eea`.
- Found the audit workflow path filters did not include `rainbomizer.ini.example`, so future config-example-only changes could silently skip CI. Added that file to both pull-request and push path filters in `.github/workflows/audit-rainbomizer-patches.yml`, commit `e064e0e6a265060bdd64e57579ae1f168403f3dd`.
- The workflow file change should trigger a push audit on `rainbomizer-next-phase`; this is source audit only. No Android package/build workflow was started.
- Next: inspect the fresh audit result and fix any further exact assertion failures; only after a clean audit continue code review/compile planning. Runtime traffic restoration and mission behaviour still require a separately authorized APK and device test.

### 2026-12-27 — Fresh audit passed; traffic selector reviewed
- Source audit run #129 (`52147980676`) completed successfully on commit `e064e0e6a265060bdd64e57579ae1f168403f3dd`; the `audit-source-integration` job passed all integration assertions, including the previously failing mission vehicle INI check.
- Reviewed the live `CCarCtrl::ChooseModel`, `RainbomizerChooseTrafficVehicleModel` and `GenerateOneRandomCar` paths. The randomizer is called only after the native civilian model has been selected; it returns a compatible loaded candidate or falls back to the original native model. A selector failure (`-1`) is explicitly not propagated by `ChooseModel`; it returns `nativeModel` instead. Therefore the current replacement selector alone does not reveal a direct path that suppresses vehicle creation.
- The current traffic code keeps native dealer/gang/police/script-forced roles intact and filters replacements to the exact native vehicle class. This is source review only; it does not prove traffic has returned in-game.
- Next investigation: trace how `CPopulation::m_AppropriateLoadedCars` is populated and how `GenerateOneRandomCar` handles the native model/rating before vehicle creation. Check for any overlay edits affecting list population, model streaming or creation. Do not weaken class/role safeguards without evidence.
- Audit only was run. Android build remains manual-only and was not started; no new APK was generated.

### 2026-12-27 — User authorized next APK test; dispatch limitation
- User explicitly asked to correct remaining issues and request a new APK.
- Verified current branch head `e73f9a2c1f59ca37958fc974071aa3718c9b9517`. The source audit #129 passed on code commit `e064e0e6a265060bdd64e57579ae1f168403f3dd`; the subsequent `e73f9a2` commit only updates this project memory.
- Reviewed the current build workflow: `.github/workflows/build-rainbomizer-android.yml` is enabled and strictly `workflow_dispatch` only. The connected GitHub actions available in this session expose read and rerun operations but no `workflow_dispatch` action, so a fresh build cannot be started from this connection. Do not change the workflow to auto-build on push; preserve manual-only packaging.
- Current source safeguards: native traffic role selection is preserved; only civilian ambient road traffic gets same-vehicle-type replacements; if no compatible replacement is loaded, the native model is retained. CJ model and cutscene actor swaps are forcibly disabled due prior visible deformation/cutscene corruption. Mission vehicle substitutions remain disabled pending role-aware pools.
- No new APK was created and no Android compilation has been started. User must manually press Actions → Build Rainbomizer Android ARM64 → Run workflow on `rainbomizer-next-phase` to request the authorized test package. After the run, inspect build logs and artifact; do not claim runtime correctness until the user tests it in-game.


### 2026-12-27 — Crash log: police weapon-animation fault and ped model compatibility guard
- User reported intermittent crashes and that the game felt too stripped down after disabling CJ, cutscene and mission vehicle swaps.
- Inspected uploaded `ultimo.log`. The process terminated with `SIGSEGV` (signal 11), fault address `0xe`. Stack:
  `CAnimManager::BlendAnimation` → `CTaskSimpleUseGun::StartAnim` → `CTaskSimpleUseGun::ProcessPed` → `CTaskManager::ManageTasks` → `CPedIntelligence::Process` → `CPed::ProcessControl` → `CCopPed::ProcessControl`.
- This establishes that the crash occurred while a police ped was processing a weapon-use animation. It does not, by itself, prove which randomizer caused the invalid animation/clump reference. The most relevant active experiment is broad ambient ped model replacement: it can assign any loaded ped model to a logical police/gang ped, while the ped continues using role-specific weapon tasks.
- Changed `overlays/sa_modern/src/Game/Peds/Ped.cpp` in commit `f340f12c624b8669809525dd878a5be1e34b71d1`: ambient ped model candidates must now share the original model's `GetMotionAnimGroup()`. If the original model info is unavailable or no compatible candidate is loaded, the native model is retained. This preserves appearance randomization among compatible models instead of disabling it globally.
- This is a targeted compatibility guard based on the crash stack, not a confirmed root-cause fix. It must pass source audit and Android compilation, then be tested in-game during police/gang combat and extended play. Do not claim the crash is fixed until device testing.
- The log also shows sustained gameplay at roughly 27–60 FPS before the crash; it does not show an obvious memory-exhaustion message. The missing `models/generic/player.bmp` and localization files appear as fopen diagnostics, but the stack points to the weapon-animation path rather than proving those missing files caused the crash.
- No APK build was started. Preserve the existing manual-only build workflow; user must explicitly start the next test build after audit/compile readiness.


### 2026-12-27 — Restore randomization with safer Android adaptations
- User explicitly asked to restore the gameplay variety lost by disabling CJ model swaps, cutscene actor swaps and mission vehicle substitutions; if exact PC Rainbomizer behavior is unsafe on Android, implement a compatible adaptation.
- Re-read this project map and current source before editing.
- Crash context remains: user's `ultimo.log` ended in `CAnimManager::BlendAnimation` → `CTaskSimpleUseGun::StartAnim` → `CCopPed::ProcessControl`. The earlier guard required matching motion animation group but did not preserve the ped model's native role.
- `overlays/sa_modern/src/Game/Peds/Ped.cpp`, commit `71cbac30f756d61c036f889593b1b04d15ccc904`: ambient ped model candidates now must match both the original model's `GetDefaultPedType()` and `GetMotionAnimGroup()`, in addition to being a loaded ped model. This preserves role-specific model pools (civilian remains civilian, cop remains cop, gang type remains same gang type, etc.) and narrows the chance of weapon-task animation mismatch. This is a targeted compatibility improvement, not yet runtime-proven.
- `overlays/sa_modern/src/Game/Control/carctrl.cpp`, commit `93e617816d7da80190b585643472febf0e03fba5`: ordinary civilian road traffic remains randomized only after native police/gang/dealer/script role selection, but the previous exact vehicle-class restriction was removed. The selector now chooses among loaded road-compatible cars, bikes/BMX, quads/monster trucks and exotic road vehicles using the configured 55/20/25 weights. The native factory `GetNewVehicleDependingOnCarModel` dispatches by selected model class to the correct CAutomobile/CBike/CBmx/CQuadBike/CMonsterTruck type. Boats, aircraft, trains and trailers remain excluded from this road generator because they need dedicated generation/AI paths; this does not implement them yet.
- `.github/workflows/audit-rainbomizer-patches.yml`, commit `858dc7c5cfcbb0ef8b5c1730780865091219cd46`: replaced the obsolete exact-class traffic assertion with checks for model-type filtering, bike/BMX factory dispatch and role+animation-group ped constraints.
- Audit run #132 (`52152003528`) failed because it started on the intermediate traffic commit before the audit assertion update; the trace showed only the stale assertion `candidateInfo->GetVehicleClass() != originalClass`. The subsequent audit run #133 (`52152018229`) on final code/audit commit `858dc7c5cfcbb0ef8b5c1730780865091219cd46` passed all stages and integration assertions.
- No Android build or APK was started. The build workflow remains manual-only.
- Remaining work to restore disabled features safely:
  1. CJ: replace NPC model swapping with clothing-descriptor-based random outfits, using the existing `CPedClothesDesc` and `CClothes::RebuildPlayer` lifecycle; inspect how to enumerate valid clothing keys without corrupting shop state or losing the player's owned clothing.
  2. Cutscenes: create a skeleton/animation compatibility whitelist for cutscene actor DFFs. Same-scene actor swapping alone is not sufficient; do not enable until actor skeletons and scene animation requirements match.
  3. Mission vehicles: implement appearance-only swaps restricted by model class/body geometry and a per-model role denylist, while keeping the original vehicle model index, subclass, handling and collision. Audit the current visual-clump attach/release lifecycle before enabling.
  4. Traffic: test that mixed road-class candidates preserve AI/driver creation and that ordinary traffic is visible. If the runtime report still shows no traffic, trace `CPopulation::LoadCarGroups`, `m_AppropriateLoadedCars` and streaming rather than weakening native fallbacks.
  5. After audit, obtain a manual ARM64 build and test on the user's device; do not call the crash fixed before sustained gameplay confirms it.


### 2026-12-27 — Mission-vehicle appearance adaptation and native water-traffic randomization
- Continued the user's instruction to restore gameplay variety using Android-safe adaptations rather than simply leaving risky systems disabled.
- Mission vehicles: kept physical model-index substitutions disabled (`missionVehicles=false`) because scripts can test exact model IDs. Enabled an independent render-only mode (`missionVehicleVisuals=true`) for script-created vehicles:
  - `overlays/sa_modern/src/Game/Vehicles/Vehicle.cpp`, commit `1e0cd22ce34f7e9a2419e2677fe71c967fdc575a`: visual candidates are restricted to the same vehicle class as the original; only supported car, monster truck, quad, helicopter, plane, boat, bike and BMX classes are allowed. The actual vehicle retains its original model index, subclass, collision and handling.
  - `overlays/sa_modern/src/Game/Control/rainbomizer_android_config.hpp`, commit `23e1a66095320bce58af06050ff698bd02dee331`: visual-only mission mode defaults on; physical model swaps remain hard-disabled.
  - `rainbomizer.ini.example`, commit `1ae2462897c1b2a06e0d323b6fea62c60a885661`: documents the separate modes.
  - `overlays/sa_modern/src/Game/Control/carctrl.cpp`, commit `c060178ac9ce2ef2084f7d33f2abb077b7f9cd92`: removed the visual override from ambient traffic creation; added it after world insertion for script-created boats and vehicles. Thus ordinary traffic is not accidentally routed through the mission visual-clump path.
  - Audit workflow updated in commit `0188198ead20b3729f839152e53fee69506d48bc`. Intermediate audit #138 failed only because the check expected the script car hook before it was added; final audit below validates the corrected hooks.
- Traffic: ordinary civilian road traffic still preserves native police/gang/dealer/script selection, but its replacement pool now mixes road-compatible cars, bikes/BMX, quads, monster trucks and exotics. The native factory chooses the correct vehicle subclass from the selected model. Boats are handled separately by the native water-path generator:
  - `CCarCtrl::ChooseBoatModel` now optionally selects a loaded model from all registered boat models, requests one more asynchronously for future spawns, and falls back to the native selected boat when no alternate is loaded. This keeps the native `CBoat` path and limits randomization to actual water traffic.
  - Code commit `34eec0fa9f0e08e56962ec70bc4486435590c5ec`; default config commit `82ae570204e43b4a08761b534f59204f08e4d5ca`; example INI commit `196096c64916b12c5da6d1f7bda88e3268823f19`; audit assertions commit `678dbec636716d8d248b8aaa79711dcf63e171b4`.
- Final source audit run #144 (`52152682233`) on commit `678dbec636716d8d248b8aaa79711dcf63e171b4` passed all stages and integration assertions. Earlier #135–#138 failures were traced to stale audit assertions during the multi-commit change sequence; the final audit validates the current code.
- No Android compile, APK or device test has been performed for these new changes. The visual-only mission implementation and mixed-class traffic require runtime validation. Do not describe them as working until tested on the user's device.
- Still not restored:
  - CJ's full NPC skin swap remains disabled because NPC clumps are incompatible with the player's clothing-built model. A clothing-descriptor random outfit adaptation needs a safe, non-invasive way to enumerate valid clothing entries without disrupting shop state.
  - Cutscene actor swaps remain disabled pending a real skeleton/animation compatibility whitelist. Same-scene actor replacement alone is insufficient.
  - Ambient planes/helicopters and trains/trailers are not added to the road traffic selector. Boats now use the native water path; aircraft need a dedicated AI spawn path and must not be injected into road traffic.
- Next: audit the visual-clump attach/release lifecycle and check that the new script hooks run only after the entity is world-inserted; then prepare a manual ARM64 build for user testing. The build workflow remains `workflow_dispatch` only, and the available GitHub connection cannot dispatch it. No auto-build-on-push changes.
