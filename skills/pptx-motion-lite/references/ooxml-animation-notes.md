# OOXML Animation Notes

Read this reference when changing the post-processing script or debugging a generated PPTX.

## Supported Effects

Object entrance effects:

| Name | OOXML behavior |
| --- | --- |
| `appear` | `p:set` visibility flip only |
| `fade` | `p:animEffect transition="in" filter="fade"` |
| `wipe` | `p:animEffect transition="in" filter="wipe(left)"` |
| `fly` | `p:animEffect transition="in" filter="slide(fromBottom)"` |
| `zoom` | `p:animEffect transition="in" filter="image"` |

Slide transitions:

| Name | OOXML element |
| --- | --- |
| `cut` | `p:transition/p:cut` |
| `fade` | `p:transition/p:fade` |
| `push` | `p:transition/p:push dir="r"` |
| `wipe` | `p:transition/p:wipe dir="r"` |
| `split` | `p:transition/p:split orient="horz" dir="out"` |
| `cover` | `p:transition/p:cover dir="r"` |
| `dissolve` | `p:transition/p:dissolve` |
| `circle` | `p:transition/p:circle` |
| `diamond` | `p:transition/p:diamond` |
| `plus` | `p:transition/p:plus` |
| `wedge` | `p:transition/p:wedge` |

## Ordering

Inside `<p:sld>`, PowerPoint expects this relative order:

1. `<p:cSld>`
2. `<p:clrMapOvr>` if present
3. `<p:transition>` if present
4. `<p:timing>` if present
5. `<p:extLst>` if present

Do not append timing after `extLst`.

## Trigger Logic

Use PowerPoint's timing model:

- `On Click`: presenter click starts the animation sequence.
- `With Previous`: runs with the previous animation.
- `After Previous`: runs after the previous animation completes.

The default `grouped-clicks` behavior should combine these ideas:

1. Start each semantic group with an on-click wrapper.
2. Run the rest of that group's objects automatically with short after-previous timing.
3. Keep normal slides to about 1-2 click groups.
4. Allow more click groups only for courseware, quizzes, interaction, or step-by-step explanation.

This produces normal PPT presenter behavior: click once, a meaningful group appears; click again, the next group appears. Do not generate frame-by-frame playback or one click per tiny object unless explicitly requested.

## Cross-App Compatibility

Microsoft PowerPoint is the primary OOXML target. Apple Keynote and WPS may import or simplify some effects differently, so keep effects conservative:

- Prefer `appear`, `fade`, `wipe`, and restrained `fly`.
- Prefer simple slide transitions such as `fade`, `push`, and `wipe`.
- Avoid complex motion paths, Morph-only behavior, chained emphasis/exit effects, and long automatic timelines.
- Verify in PowerPoint, Keynote, and WPS when those apps are available.

## Target Selection

The script targets direct children of `p:cSld/p:spTree`:

- `p:sp`
- `p:pic`
- `p:graphicFrame`
- `p:grpSp`

It reads the descendant `p:cNvPr id="..." name="..."`. Static chrome is skipped by name unless `--include-chrome` is passed.
