# procedural-orange-cinema-blender (`v8.1.0` — Narrative-First Snap-Transit 4-Scene Cinema Engine)

All-in-One 16:9 Cinema Explainer Engine directing **4 Scene Families** — **(1) Blender 4.5+ 3D (Mandatory `0–10s` Kinetic Hook)**, **(2) Light Paper 2.5D**, **(3) Dark Noir 2.5D**, and **(4) Video Scenes (frameless `card_box=False` `cinema_scrim` Mode A vs Mode B `raw` + Flow Start+End frame pairs)** — governed by **one unified word-cue timeline (`word_cue.py`)**, **Snap-Transit & Lock cinematography**, **interactive IP choreography**, and **4 mandatory user-sign-off gates (including a fast `480p` full-film audio draft BEFORE `1080p`)**.

## Core Architectural Pillars (`v8.1.0`)
1. **4 Mandatory User-Sign-Off Gates (`Gate 1 -> Gate 2 -> Gate 3 480p Draft -> Gate 4 1080p Master`)**:
   - **Gate 1**: VO-synced blueprint (`visual_enactment`, `camera_intent`, `transition_bridge`, `ip_interaction`) via `build_storyboard_board.py --open`.
   - **Gate 2**: ALL-modality visual sign-off — includes **3D 50% approval stills (`rig.render_approval_stills`)**, audited 2.5D keyframes, frameless `video_real` stills, and **Flow AI Start+End frame pairs (`*_start.png` before action + `*_end.png` after action)**.
   - **Gate 3**: Fast **`480p` full-film audio draft (`draft_480p.mp4`, ~5–8 min)** verified by `audit_cue_sync.py` + `audit_stage_25d.py` + `audio_upbeat_mix.py` BEFORE committing to 1080p!
   - **Gate 4**: User confirms `draft_480p.mp4` -> `1080p@30fps` master render + `audit_voxel_cinema.py --contact-sheet`.
2. **Continuous Spatial Camera + Snap-Transit & Lock (2D & 3D)**:
   - **Same World = Continuous Space**: Zero same-world `mist_card` blackout cuts in 3D; zero stacked `(960, 540)` opacity slide swaps in 2.5D (`no_in_place_slide_swap` hard gate in `audit_stage_25d.py`).
   - **Crisp `0.40s–0.85s` `snap_settle` Transits + Locked Holds**: Front-loaded whip acceleration + zero-rebound brake (`ease_snap_settle`, `add_snap_reframe`, `addSnapTransit`), plus `no_sluggish_creep` hard gate in BOTH 3D (`audit_camera_motion`) and 2.5D (`audit_stage_25d.py`).
3. **All-Modality Zero-Spoiler Word Binding (`engine/word_cue.py` + `scripts/audit_cue_sync.py`)**:
   - Single `WordCueBinder("build/word_timeline.json")` -> `build/cue_sheet.json` binds 3D props, 3D pins, 3D HUDs, real-video Mode A statements, and 2.5D stages (`early <= 0.20s`, `late <= 0.35s`, zero hardcoded `var CUE_X = 76.00` bypasses).
4. **Frameless Video Mode A, Interactive IP & Anti-Repetition Physical Foley**:
   - `draw_video_hero_statement(..., card_box=False)` removes redundant dark cards over `cinema_scrim` footage.
   - `StageIPBridge` adds `peekFromEdge`, `pushCardIn`, `slideToTarget`, `recoilOnImpact`, `exitClean` + `ip_interactive_check`.
   - `audio_upbeat_mix.py` adds 10 distinct physical foley textures, `earshot` WAV support, and `audit_sfx_diversity` (blocks consecutive identical transition SFX and `> 35%` single-SFX spam).

## Quick Self-Test
```bash
python3 scripts/smoke_test.py
```
