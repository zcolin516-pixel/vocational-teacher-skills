---
name: pptx-motion-lite
description: Add content-logical native PowerPoint motion to existing .pptx files by post-processing OOXML and coordinating editable animation layers. Use when the user needs a final PPTX with presenter-click reveals, page transitions, step/process builds, product-launch moments, pricing-impact animations, smoke/spotlight/callout effects, or other advanced but non-video PPTX animation that follows slide content logic and works as well as practical in PowerPoint, Keynote, and WPS.
---

# PPTX Motion Lite

## Purpose

Use this skill to turn a static `.pptx` into a native animated `.pptx` by injecting standard PowerPoint OOXML into each slide and by coordinating editable animation layers prepared during the deck-building stage.

This is not a video renderer. It should create PPT-style interaction: a presenter clicks, a meaningful content beat happens, and the slide advances through its argument.

The bundled script:

- Adds slide transitions with `<p:transition>`.
- Adds per-shape entrance animations with `<p:timing>`, `<p:animEffect>`, and `<p:bldLst>`.
- Animates direct slide objects such as text boxes, shapes, pictures, charts, tables, and grouped objects when they expose a shape id.
- Skips likely static chrome by default: backgrounds, headers, footers, logos, watermarks, page numbers, dates, and decorative rules.
- Defaults to logical grouped-click reveals: each presenter click reveals a meaningful content group, then the objects inside that group finish automatically.

For advanced showpiece effects, the skill must coordinate with the static deck stage to create helper layers first: smoke puffs, impact shadows, price tags, masks, spotlight overlays, callout bursts, duplicate states, or other editable objects. Then use this skill to animate those layers as semantic groups.

## Motion Logic

Do not animate like video frames. A PPTX animation plan must follow the content logic of the slide.

Default interaction model:

- Each normal slide should finish in 1-2 presenter clicks.
- Courseware, quizzes, step-by-step explanations, and interactive slides may use more clicks.
- One click should reveal one semantic group: claim, evidence, step, option, chart annotation, answer, or next comparison state.
- Objects inside the same group should use `With Previous` or `After Previous` style timing so the group completes without repeated clicking.
- Avoid one click per object unless the user explicitly wants a teaching/interactive reveal.
- Avoid long automatic timelines, dense cascades, motion paths, morph-only behavior, or frame-by-frame animation.

Compatibility-first effects:

- Prefer `fade`, `appear`, `wipe`, and restrained `fly`.
- Use simple slide transitions such as `fade`, `push`, or `wipe`.
- Avoid complex custom paths, chained emphasis/exit effects, and app-specific effects that may not survive PowerPoint, Keynote, and WPS.
- Treat Microsoft PowerPoint as the primary OOXML target, then verify in Keynote and WPS when available.

## Advanced Motion Design

Load `references/motion-design-recipes.md` when the user asks for impressive, launch-style, keynote-style, product-demo, price-impact, teaching, process, or interactive animations.

Advanced motion must still follow content logic:

- Map every animation to a slide message.
- Reveal one idea, step, comparison, price change, evidence group, or answer per click.
- Build showpiece moments as one or two click groups, not as dozens of manual clicks.
- Use helper layers and editable objects instead of video frames.
- Provide a compatibility fallback if a PowerPoint-first effect may simplify in Keynote or WPS.

Examples:

- Price drop: old price fades/slides away, new price drops in, impact shadow pulses, smoke puffs expand/fade, offer label appears.
- Process: steps reveal one by one, connector highlights follow the current step, final outcome locks in.
- Data reveal: chart appears, key bar/point highlights, annotation lands, conclusion appears.
- Product launch: product image enters, feature callouts orbit/reveal, hero claim lands.

## Workflow

1. Generate or locate the static source `.pptx`.
2. Run the post-processor against the source file and write a separate output file.
3. Inspect the generated PPTX by opening it in PowerPoint, Keynote, or WPS when available. If visual inspection is unavailable, at least verify the output zip contains `ppt/slides/slide*.xml` with `p:transition` and/or `p:timing`.

Quick command:

```bash
python3 "$SKILL_DIR/scripts/add_pptx_motion.py" input.pptx -o output-animated.pptx
```

Common variants:

```bash
# Logical presenter-paced reveals: about two content groups per slide
python3 "$SKILL_DIR/scripts/add_pptx_motion.py" input.pptx -o output-animated.pptx \
  --trigger grouped-clicks --clicks-per-slide 2

# Subtle automatic cascade on slide entry
python3 "$SKILL_DIR/scripts/add_pptx_motion.py" input.pptx -o output-animated.pptx \
  --effect fade --trigger after-previous --duration 0.4 --stagger 0.25

# Page transitions only, no object animation
python3 "$SKILL_DIR/scripts/add_pptx_motion.py" input.pptx -o output-animated.pptx \
  --effect none --transition fade

# More dramatic page transition, use only when compatible with the deck
python3 "$SKILL_DIR/scripts/add_pptx_motion.py" input.pptx -o output-animated.pptx \
  --transition dissolve --trigger grouped-clicks --clicks-per-slide 2
```

When using the skill, set `SKILL_DIR` to this skill folder if it is not already defined by the host:

```bash
SKILL_DIR="/path/to/pptx-motion-lite"
```

## Defaults

- Transition: `fade`, `0.4s`
- Object entrance effect: `fade`, `0.4s`
- Start mode: `grouped-clicks`
- Click groups: `2` per slide by default
- Stagger: `0.35s`
- Existing slide transitions/timing are replaced unless `--keep-existing` is used.

Prefer these defaults unless the user asks for a specific pacing style. They are intentionally conservative and compatible.

Use `--trigger on-click` only when every object truly needs a separate click. Use `--trigger after-previous` only for fully automatic slide-entry sequences.

## Constraints

- The script modifies slide XML and does not invent visual helper layers by itself. Create required helper layers in the static deck first.
- It does not create reliable cross-app Morph transitions or arbitrary complex motion paths.
- It does not preserve pre-existing object animation when replacing timing.
- It depends on object ids in the PPTX. If a slide has no animatable direct objects, it can still receive a page transition.
- PowerPoint 2016+ is the primary compatibility target. Other apps may downgrade some object effects to simpler appearances.

For XML details and supported effects, read `references/ooxml-animation-notes.md`.
For content-driven animation patterns and advanced showpiece recipes, read `references/motion-design-recipes.md`.
