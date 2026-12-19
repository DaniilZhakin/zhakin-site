# JAK Digital Avatar — implementation and release plan

**Asset:** `public/assets/jak/jak-avatar-v0.1.glb`  
**Integration:** lazy-loaded preview in the existing JAK assistant panel  
**Branch:** `feature/jak-glb-avatar`

## Delivered in this prototype
- A binary glTF 2.0 (GLB) character asset with emerald, graphite, brushed-gold and mint optical materials.
- A first robot silhouette with torso, head, visor, illuminated eyes, antenna, shoulders, arms, hands, chest emblem and base.
- A compact 3D preview stage in the assistant panel.
- The 3D viewer runtime is loaded only when the assistant is opened; the model is then fetched from the site's own asset path.
- A text fallback remains if the external viewer library cannot load.
- Reduced-motion preferences disable auto-rotation.
- Existing assistant API configuration and server-side key handling remain unchanged.

## Explicit limitations
This is a first procedural 3D prototype, not a finished character production asset. The geometry is primitive-based and is not yet rigged. It does not include skeletal animation, facial blendshapes, speech synthesis, or lip sync. The current assistant backend status is not changed by this work.

## Next production steps
1. Review model proportions and silhouette on iPhone Safari and desktop.
2. Refine topology, panel details, joints, and material response.
3. Add a proper rig and idle/greeting/listening/speaking/acknowledgement animation clips.
4. Add voice only after a verified server-side speech service is configured.
5. Test loading failures, offline fallback, reduced motion, keyboard navigation, layout overlap and mobile performance.
6. Merge and deploy only after CI and visual QA pass.

## Security and performance
- No API keys or credentials are included in browser assets.
- No change to production deployment configuration.
- The 3D viewer script is deferred until the user opens the assistant; model asset is served from the site's own public path.
- If external script loading is blocked, the assistant continues to work with its text interface and fallback label.
