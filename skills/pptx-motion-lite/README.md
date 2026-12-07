# PPTX Motion Lite

Add real PowerPoint motion to a static `.pptx` without adopting a heavy presentation framework.

PPTX Motion Lite is a small Codex skill and Python post-processor that opens a PowerPoint file as Office Open XML, injects native slide transitions and object entrance animations, then writes a new animated `.pptx`. It also includes motion-design recipes for content-logical showpiece effects such as price-drop impact, process builds, product hero reveals, smoke puffs, and callout bursts.

## Why this exists

Most lightweight PPTX generators can create slides, but they do not expose reliable PowerPoint animation APIs. Full presentation pipelines can solve that, but they often bring a large workflow with templates, previews, image generation, and custom project structure.

This skill takes the narrow path:

1. Generate your deck with any tool.
2. Run one script.
3. Get a `.pptx` with native PowerPoint transitions and entrance animations.

No video export. No screenshot-only deck. No runtime dependency inside PowerPoint.

## Features

- Native `.pptx` output with real OOXML animation nodes
- Slide transitions: `cut`, `fade`, `push`, `wipe`, `split`, `cover`, `dissolve`, `circle`, `diamond`, `plus`, `wedge`
- Entrance effects: `appear`, `fade`, `wipe`, `fly`, `zoom`
- Start modes: `grouped-clicks`, `after-previous`, `with-previous`, `on-click`
- Logical grouped-click reveals by default: one presenter click reveals one content group, then that group finishes automatically
- Advanced motion recipes for staged launch/keynote effects using editable helper layers
- Automatic skipping for likely static chrome: backgrounds, headers, footers, logos, watermarks, page numbers, dates, and decoration-like objects
- Python standard library only

## Install

```bash
npx skills add yinzige/pptx-motion-lite
```

For a manual install, copy this folder into your agent skills directory, for example:

```bash
cp -R pptx-motion-lite ~/.agents/skills/
```

## Use

```bash
python3 scripts/add_pptx_motion.py input.pptx -o output-animated.pptx
```

Logical presenter-paced reveal, about two content groups per slide:

```bash
python3 scripts/add_pptx_motion.py input.pptx -o output-animated.pptx \
  --trigger grouped-clicks --clicks-per-slide 2
```

Automatic slide-entry cascade:

```bash
python3 scripts/add_pptx_motion.py input.pptx -o output-animated.pptx \
  --effect fade --trigger after-previous --duration 0.4 --stagger 0.25
```

Page transitions only:

```bash
python3 scripts/add_pptx_motion.py input.pptx -o output-animated.pptx \
  --effect none --transition fade
```

## Compatibility

PowerPoint 2016+ is the primary target. Keynote and WPS can open standard `.pptx` files, but may simplify some effects. Older Office versions may downgrade object effects to plain appear.

For broad compatibility, prefer `grouped-clicks`, `fade`, `appear`, `wipe`, restrained `fly`, and simple slide transitions. Avoid video-like frame-by-frame playback, long automatic timelines, complex motion paths, and Morph-only behavior.

For showpiece moments, prepare helper layers in the static deck first, then animate them as content beats. Example: a price-drop slide can include old price, new price, impact shadow, smoke puffs, and offer label; one click clears the old price, the next click drops the new price and completes the smoke/impact group automatically.

## Limits

- Does not create Morph transitions.
- Does not create complex motion paths.
- Does not redesign slides.
- Replaces existing slide transitions/timing unless `--keep-existing` is used.

## License

MIT
