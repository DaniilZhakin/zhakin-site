# JAK Digital Avatar — implementation plan

**Project:** ZHAKIN.RF / JAK  
**Status:** Phase 1 visual prototype in review  
**Branch:** `feature/jak-3d-mascot`  
**Pull request:** #260

## Product definition

JAK is the consistent digital character and assistant identity for Жакин.рф and ZHAKIN TEAM. The same character design must be recognizable in the site launcher, assistant panel, full-screen assistant, and editorial video content.

## Visual identity

- Primary palette: deep emerald, graphite, warm gold.
- Character: compact, friendly, professional robot; rounded head, expressive illuminated eyes, subtle antenna.
- Motion: restrained idle movement; no distracting continuous motion.
- Accessibility: respect `prefers-reduced-motion`; preserve keyboard focus and accessible labels.
- Mobile: launcher must not obscure page controls or the assistant composer on narrow iPhone viewports.

## Delivery phases

### Phase 1 — site identity prototype
- Apply a coherent emerald-and-gold avatar treatment to the existing launcher and assistant header.
- Keep existing assistant behavior, endpoint configuration, and server-side secret handling unchanged.
- Avoid third-party scripts and new runtime dependencies.

### Phase 2 — actual 3D asset
- Produce a rigged character model in GLB/glTF, with optimized geometry and textures.
- Define a small animation set: idle, greeting, listening, speaking, and acknowledgement.
- Keep model loading progressive and lazy; provide a static fallback if WebGL is unavailable or reduced motion is preferred.
- Do not load the 3D engine on every page unless the character is opened or visible.

### Phase 3 — interaction and speech
- Integrate the model into the existing assistant panel without replacing its semantic HTML controls.
- Add speaking animation only when a voice output path is actually configured.
- Do not imply live AI or voice capability while the server-side service is disconnected.

### Phase 4 — validation and release
- Run repository CI and relevant static checks.
- Test on iPhone Safari at narrow and standard viewport sizes, desktop Safari/Chrome, keyboard-only navigation, and reduced-motion mode.
- Check layout overlap, page performance, console errors, model fallback, and assistant form behavior.
- Merge and publish only after checks are green and the visual QA is recorded.

## Current implementation boundary

The current PR adds a CSS-rendered, dimensional avatar treatment. It is **not yet a true 3D mesh** and does not include a GLB/GLTF model, rig, speech synthesis, or lip sync. Those capabilities are explicitly reserved for Phases 2–3. The existing AI backend remains unchanged and may still be disconnected.

## Release safety

- Keep the work isolated on the feature branch until validation is complete.
- Do not add API keys or credentials to browser code.
- Do not change the production deployment configuration as part of this feature.
- Do not describe the assistant as voice-enabled or fully AI-connected until those services are implemented and verified.
