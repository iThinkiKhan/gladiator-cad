Painted-support 3MF of the step-13 neck (Claude, 2026-11-14). Run order is in build_neck13_painted_3mf.sh (paths point at ~/scratch_claude/paint13).
1. Orca CLI exports plate.3mf from the STL with Jim's flattened presets (see scripts in jim-settings-reslice). The flattened presets were STALE (1 Nov): the script patches
   brim 15 / gap 0.1 and elefant foot 0 / 1 / 100% to the values in Jim's own GUI slice neckv2.gcode.  Compare any new 3MF's config block with a fresh GUI slice of his.
2. paint_neck13.py: enforcers on the outside overhang patches listed in paint_neck13_selection.json, blockers on every downward face inside the collar zone,
   per-object enable_support / tree(manual) / build plate only.
3. add_blocker_part.py: cylinder part, subtype support_blocker (needed because paint alone did not stop auto supports in the bore when per-object settings are lost).
4. fix_diff_lists.py then --check; test slice with post_process stripped (scratch only); check bore, footprint and the start code; draw_supports.py draws the picture.
