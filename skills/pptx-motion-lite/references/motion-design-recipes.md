# Motion Design Recipes

Use this reference when the user wants motion that feels impressive, launch-style, keynote-style, product-demo, teaching-oriented, or customer-facing.

## Principles

Good PPTX animation is not more frames. It is clearer content logic with better motion metaphor.

Use these rules:

- One click equals one meaningful beat.
- A beat can contain several objects that complete automatically.
- Each beat should answer: what should the audience notice now?
- Normal slides should finish in 1-2 clicks.
- Teaching, quiz, workflow, or interaction slides may use more clicks.
- Effects should support the content: direction, timing, scale, and emphasis should match the message.
- Keep a compatibility fallback for Apple Keynote and WPS.

Avoid:

- frame-by-frame animation
- long automatic timelines
- one click per tiny object
- motion that does not change understanding
- PowerPoint-only tricks with no fallback

## Motion Levels

### Level 1: Compatibility Native

Use for most business decks.

- Effects: appear, fade, wipe, restrained fly
- Transitions: fade, push, wipe, cut
- Click model: grouped-clicks, 1-2 clicks per slide
- Best for: reports, proposals, strategy decks, class notes

### Level 2: Polished Native

Use for important customer-facing decks.

- Effects: grouped reveal, directional wipe, zoom/fade emphasis, chart/callout sequencing
- Helper layers: masks, highlights, shadows, translucent overlays, duplicate states
- Best for: product demos, investor decks, launch decks, executive narratives

### Level 3: Showpiece Native

Use sparingly for cover, offer, product launch, hero number, or closing slides.

- Effects: impact moments, smoke puffs, spotlight, burst callouts, staged price/product reveal
- Helper layers must be editable PPT objects or standard images.
- Provide a simpler fallback for Keynote/WPS.

## Content Logic Patterns

### Claim Evidence Payoff

Use for persuasive slides.

Click groups:

1. Claim/title or main number.
2. Evidence, chart annotation, or proof.
3. Optional payoff/conclusion if the slide is important.

### Problem Solution Result

Use for proposals and product decks.

Click groups:

1. Problem state.
2. Solution layer or mechanism.
3. Result metric or customer impact.

### Step Process

Use for workflows, methods, and lessons.

Click groups:

1. Step 1 and its active connector.
2. Step 2 and its active connector.
3. Continue per required step.
4. Final outcome or summary lockup.

Use more clicks only if the presenter must explain each step.

### Compare Then Decide

Use for before/after, options, pricing tiers, or tradeoffs.

Click groups:

1. Baseline or old state.
2. New state or selected option.
3. Recommendation highlight.

### Data Reveal

Use for charts and dashboards.

Click groups:

1. Chart structure or main series.
2. Highlighted bar/point/line segment.
3. Annotation and interpretation.

## Showpiece Recipes

### Price Drop Impact

Use for discounts, offer pages, subscription price cuts, or promotional moments.

Prepare helper layers in the static PPTX:

- old price group
- new price group
- impact shadow or ground ellipse
- 3-6 smoke puff shapes or PNGs
- offer label or final CTA

Recommended click groups:

1. Old price fades or slides away.
2. New price drops in; impact shadow pulses; smoke puffs expand/fade; offer label appears.

Compatibility-safe version:

- new price uses fly/fade
- smoke puffs use fade/appear with short stagger
- impact shadow uses fade only

PowerPoint-first version:

- new price can use a stronger fly/drop effect
- smoke can use multiple semi-transparent puffs with staggered fade
- optional bounce-like effect should be represented by two editable price states, not a video

Do not create dozens of price-position frames.

### Product Hero Reveal

Use for launch/keynote slides.

Prepare:

- product image or mockup
- hero claim
- 3-5 feature callouts
- subtle background glow/spotlight

Click groups:

1. Product enters or fades up with background spotlight.
2. Feature callouts reveal in logical order.
3. Hero claim or CTA lands.

### Timeline Build

Use for roadmap or historical progression.

Prepare:

- timeline base
- milestone groups
- current-position marker
- final goal/result

Click groups:

1. Timeline base and first milestone.
2. Each milestone or milestone cluster.
3. Final goal/result highlight.

### Interactive Teaching Reveal

Use for courseware, quizzes, and workshops.

Prepare:

- question
- options
- answer/highlight
- explanation

Click groups:

1. Question.
2. Options.
3. Answer.
4. Explanation.

This is allowed to use more clicks because the content needs presenter control.

### Callout Burst

Use for feature benefits or key takeaways.

Prepare:

- central object
- callout cards
- connector lines
- highlight ring or glow

Click groups:

1. Central object.
2. Callout cards in reading order.
3. Highlight ring and summary statement.

## Page Transition Guidance

Use transitions by section role:

- normal content: fade
- section change: push or wipe
- product/offer reveal: dissolve, circle, diamond, or fade if compatibility matters
- conclusion: fade or wipe

Do not vary transition style on every slide. Microsoft guidance favors restraint; use one or two dominant styles per deck unless the deck intentionally uses showpiece moments.

## Compatibility Fallbacks

When targeting Microsoft PowerPoint, Apple Keynote, and WPS:

- Prefer editable objects, simple images, and standard fonts.
- Use fade/appear/wipe/fly as the safe baseline.
- Treat smoke, spotlight, and burst effects as layered objects that can still make sense if motion is simplified.
- If a showpiece effect may degrade, ensure the final static state is still visually strong.

## Pattern Library

Use this library to match slide content to motion. Pick the pattern before picking the effect.

| Slide content | Motion pattern | Click rhythm | Helper layers |
| --- | --- | --- | --- |
| Big claim or number | Anchor then proof | 1-2 clicks | title, KPI, evidence, conclusion |
| Price or discount | Impact reveal | 2 clicks | old price, new price, shadow, smoke, CTA |
| Product launch | Hero reveal | 2-3 clicks | product, spotlight, feature callouts, CTA |
| Process or method | Step build | one click per step or step cluster | steps, connectors, active marker |
| Data chart | Build then annotate | 2-3 clicks | chart, highlight, annotation, takeaway |
| Before/after | Contrast switch | 2 clicks | before group, after group, delta marker |
| Comparison/options | Progressive choice | 2-3 clicks | option cards, selected state, recommendation |
| Roadmap/timeline | Milestone traversal | one click per milestone cluster | base line, milestones, current marker |
| Architecture/system | Flow trace | 2-4 clicks | nodes, links, moving highlight, result |
| Network/cloud service | Dependency reveal | 2-4 clicks | service icons, paths, status labels |
| Funnel/pipeline | Stage compression | one click per major stage | funnel stages, conversion markers |
| Flywheel/loop | Circular progression | 2-4 clicks | loop segments, active marker, outcome |
| Map/route | Path journey | 2-4 clicks | map, route line, pins, final point |
| Teaching/quiz | Controlled disclosure | 3-5 clicks | question, options, answer, rationale |
| Risk/alert | Escalation pulse | 1-2 clicks | warning state, cause, mitigation |
| Customer journey | Scene sequence | 3-5 clicks | persona, journey stages, pain/solution markers |
| Feature list | Callout burst | 2-3 clicks | feature cards, connectors, central object |
| Quote/testimonial | Focus reveal | 1-2 clicks | portrait, quote, attribution, proof |
| Closing/CTA | Lockup emphasis | 1 click | summary, CTA, logo/next action |

## Advanced Effect Vocabulary

Use these as motion metaphors. Implement them with editable layers where possible.

- **Staggered build**: cards, bullets, steps, or icons appear in reading order.
- **Spotlight reveal**: dim overlay fades in, spotlight/highlight appears on the important object.
- **Mask/wipe reveal**: content appears through a moving mask or directional wipe.
- **Path draw**: line, route, connector, or process path appears from start to finish.
- **Counter/KPI pop**: metric appears with a short zoom/fade, then supporting detail lands.
- **Impact/drop**: object lands, shadow/smoke/halo reinforces the moment.
- **Parallax layer shift**: background and foreground move or reveal at different moments.
- **Zoom focus**: move attention from overview to detail with a zoom/fade or duplicate-state reveal.
- **Orbit/callout reveal**: callouts appear around a product, diagram, or central idea.
- **Comparison swap**: old state exits or fades down, new state enters, delta highlight appears.
- **Cause-effect chain**: node A triggers node B, then result appears.
- **Progressive disclosure**: hide complexity until the presenter reaches it.
- **State machine**: inactive states are muted, active state highlights, final state locks.
- **Cinematic title lockup**: title/claim lands after visual setup, usually cover or section slide only.

## Application Scenarios

### Sales / Offer Deck

Useful patterns:

- Price Drop Impact
- Compare Then Decide
- Claim Evidence Payoff
- Closing/CTA lockup

Animation goal: make value feel decisive, not noisy.

### Product Launch

Useful patterns:

- Product Hero Reveal
- Spotlight Reveal
- Callout Burst
- Timeline Build

Animation goal: establish product, reveal differentiators, land the promise.

### Courseware / Training

Useful patterns:

- Interactive Teaching Reveal
- Step Process
- Quiz controlled disclosure
- Progressive disclosure

Animation goal: control attention and avoid revealing answers too early.

### Consulting / Strategy

Useful patterns:

- Claim Evidence Payoff
- Problem Solution Result
- Data Reveal
- Compare Then Decide

Animation goal: support the argument structure and make the recommendation obvious.

### Technical Architecture

Useful patterns:

- Flow trace
- Dependency reveal
- Network/cloud service animation
- State machine

Animation goal: explain how parts connect without overwhelming the audience.

### Investor / Roadshow

Useful patterns:

- Big number anchor
- Market/problem reveal
- Product hero
- Traction data reveal
- CTA lockup

Animation goal: pace conviction and make the core story memorable.

## Object Naming Guidance

For advanced motion, the static deck should name or order objects so animation can follow content logic.

Preferred object naming:

- `title_*`
- `claim_*`
- `old_price`
- `new_price`
- `impact_shadow`
- `smoke_1`, `smoke_2`, `smoke_3`
- `step_1`, `step_2`, `step_3`
- `connector_1`, `connector_2`
- `chart_main`
- `chart_highlight`
- `annotation_*`
- `cta_*`

If object names are unavailable, arrange the objects in the desired reveal order during static PPTX construction.

## Inspiration Notes

Patterns observed in public PPT/agent resources:

- PPT generation skills often separate static visual source from animation control, using object or group identifiers for per-element timing.
- HTML presentation skills commonly expose a broad vocabulary: staggered lists, spotlight, shimmer, path draw, parallax, page turn, zoom, and canvas-style effects.
- Advanced PowerPoint examples often use Morph/Zoom, 3D object states, process flows, cloud/service diagrams, and staged product reveals.

Translate those ideas into editable PPTX layers and semantic click groups. Do not copy a web/CSS animation literally when the final deliverable must remain a robust `.pptx`.

## Motion Plan Format

Write the plan in plain YAML or markdown before applying animation:

```yaml
slide_5:
  role: offer reveal
  motion_level: showpiece_native
  clicks:
    - beat: old price exits
      objects: [old_price, slash, comparison_note]
      intent: clear the previous anchor
    - beat: new price impact
      objects: [new_price, impact_shadow, smoke_puffs, offer_label]
      intent: make the discount feel decisive
  fallback: fade smoke puffs and use simple fly-in for price in Keynote/WPS
```
