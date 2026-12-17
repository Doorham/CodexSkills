# Interface and app design judgment

Use this reference for web pages, mobile or desktop apps, product screens, dashboards, component systems, interactive prototypes, and static artifacts that intentionally borrow interface visual language.

## Begin with the user task

Identify the user, their goal, entry condition, prior knowledge, frequency of use, environment, risk, and success condition. Separate what the organization wants to display from what the user needs to decide or do.

Map the shortest credible path through the task. Do not optimize one attractive screen while leaving navigation, errors, or completion unclear.

## Information architecture

- Group content by the user’s mental model rather than database or org-chart structure.
- Give navigation stable labels and locations.
- Distinguish global, local, contextual, and in-content navigation.
- Use progressive disclosure for secondary complexity, not to hide essential conditions.
- Preserve orientation: users should know where they are, what changed, and how to return.
- Avoid duplicate routes with subtly different labels unless they serve distinct intentions.

## Interaction hierarchy

- Make the primary action clear without making every other action visually weak or hidden.
- Keep destructive, irreversible, and high-risk actions distinct and confirm them proportionally.
- Place actions near the information they affect.
- Use labels that describe outcomes, not vague verbs such as “Submit” or “Continue” when a clearer action exists.
- Do not rely on hover for essential information or controls.
- Use disabled states only when the reason is visible or discoverable; otherwise explain the requirement.

## Component judgment

Components should share tokens and behavior while fitting their content.

Check:

- component role and semantic element;
- content and label length;
- default, hover, focus, pressed, selected, disabled, loading, empty, success, warning, and error states as relevant;
- density, alignment, truncation, wrapping, and responsive behavior;
- keyboard and assistive-technology behavior;
- touch and pointer target size;
- whether repeated variants represent real differences or accidental drift.

Do not solve every grouping problem with a card. Use spacing, headings, rules, background changes, lists, tables, and disclosure patterns according to meaning.

## Forms and errors

- Ask only for information needed at that point.
- Use persistent labels; placeholders are examples, not replacements for labels.
- State format and constraints before failure when possible.
- Validate at a time that helps rather than interrupts.
- Attach errors to the relevant field and provide a summary for long or consequential forms.
- Preserve user input after an error.
- Make recovery steps concrete and avoid blaming language.
- Use suitable input types, autofill, paste, and password-manager behavior.

## Responsive design

Responsive design is not uniform scaling.

- Preserve task priority while recomputing layout, navigation, density, and line breaks.
- Define behavior for narrow, wide, short, zoomed, and large-text conditions.
- Avoid breakpoint decisions based only on popular device widths; respond to content failure.
- Keep critical actions reachable without obscuring content.
- Test real long labels, localization, dynamic data, empty states, and user-generated content.

## Feedback, latency, and state

- Acknowledge actions promptly.
- Show progress for work that is not immediate and prevent accidental duplicate submission.
- Distinguish temporary loading, empty results, unavailable data, permission limits, and errors.
- Preserve context across refresh, navigation, and retry when appropriate.
- Use optimistic updates only when reversal and failure handling are credible.
- Make success clear without blocking the next task unnecessarily.

## Visual quality in interfaces

Apply the shared visual core, typography, image, iconography, and data modules. Use hierarchy and material effects to clarify layers and focus. Do not sacrifice readable text, clear states, focus indicators, or predictable control behavior for a cinematic surface.

An expressive hero may borrow poster composition. Repeated task surfaces usually need calmer rhythm and stronger consistency.

## Static interface-like artifacts

When a poster, PDF, or illustration uses interface language:

- apply component alignment, consistent cards, status semantics, icon grammar, data formatting, and density control;
- preserve a poster-level focal point rather than giving every module equal priority;
- do not imply controls are live unless the artifact is a prototype or product screen;
- exclude interaction-state requirements that have no static representation;
- keep depicted product behavior truthful.

## Interface QA

Inspect critical paths and states at realistic viewports. Verify task completion, navigation, keyboard flow, focus visibility, loading, empty, error, success, long content, localization, zoom, contrast, and responsive reflow. Visual polish is not proof of usability; use interaction or user testing when consequences justify it.
