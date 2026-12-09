// TouchDesigner GLSL TOP — Crisp HD ASCII / Typographic Game of Life Renderer
//
// Inputs:
//   Input 0 (sTD2DInputs[0]): script1 (Script TOP in "ASCII Data" output mode, e.g. 64x36)
//   Input 1 (sTD2DInputs[1]): font_atlas (Text TOP 1024x512, 8x4 grid using td/font_atlas_spec.tsv)
//
// Set GLSL TOP Common -> Output Resolution to 1280 x 720 (TD Non-Commercial max is 1280x1280).
// Works out of the box with ZERO manual uniforms!

// --- Quick Visual Style Toggles (edit & save, TD reloads automatically!) ---
// 0 = Dark Exhibition Mode (deep charcoal BG), 1 = Light Print Poster Mode (warm paper BG)
#define LIGHT_PAPER_MODE 0

// 1 = TypoWeek Chromatic Highlight Bar behind found words (high contrast & ultra-legible!)
// 0 = Glowing Chromatic Letters directly on background
#define HIGHLIGHT_BAR 1

out vec4 fragColor;

// 12 semantic word colours (matches td/config.py WORD_PALETTE order 1:1)
vec3 getWordColor(int idx) {
    if (idx == 0)  return vec3(0.22, 0.96, 0.45); // ALIVE  - Electric lime
    if (idx == 1)  return vec3(0.98, 0.12, 0.58); // CHAOS  - Acid magenta
    if (idx == 2)  return vec3(0.15, 0.48, 1.00); // ORDER  - Cobalt blue
    if (idx == 3)  return vec3(0.98, 0.36, 0.12); // DECAY  - Burnt vermilion
    if (idx == 4)  return vec3(1.00, 0.86, 0.20); // LIGHT  - Warm gold
    if (idx == 5)  return vec3(0.58, 0.22, 1.00); // VOID   - Deep violet
    if (idx == 6)  return vec3(0.08, 0.90, 0.94); // FORM   - Electric cyan
    if (idx == 7)  return vec3(1.00, 0.26, 0.38); // TYPE   - Hot coral
    if (idx == 8)  return vec3(1.00, 0.62, 0.08); // COLOR  - Solar orange
    if (idx == 9)  return vec3(0.55, 0.72, 1.00); // ECHO   - Ice periwinkle
    if (idx == 10) return vec3(0.65, 1.00, 0.15); // GROW   - Acid chartreuse
    return vec3(0.94, 0.35, 0.92);                // MIND   - Orchid pink
}

void main() {
    vec2 uv = vUV.st;

    // Grid dimensions directly from script1 (Input 0)
    ivec2 gridSize = textureSize(sTD2DInputs[0], 0);
    vec2 gridPos = uv * vec2(gridSize);
    ivec2 cell = clamp(ivec2(floor(gridPos)), ivec2(0), gridSize - ivec2(1));
    vec2 cellUV = fract(gridPos);

    // Exact texel fetch — zero blur or glyph bleed between adjacent cells
    vec4 data = texelFetch(sTD2DInputs[0], cell, 0);

    int glyphIdx = int(floor(data.r * 32.0));
    float energy = data.g;
    float meta   = data.b;

    // Theme base colours
    #if LIGHT_PAPER_MODE
        vec3 bgCol     = vec3(0.95, 0.94, 0.90); // Warm off-white poster paper
        vec3 birthCol  = vec3(0.16, 0.18, 0.24); // Deep ink
        vec3 coreCol   = vec3(0.05, 0.06, 0.09); // Dense black ink
        vec3 trailCol  = vec3(0.64, 0.66, 0.70); // Subtle graphite ghost
    #else
        vec3 bgCol     = vec3(0.04, 0.05, 0.08); // Deep charcoal
        vec3 birthCol  = vec3(0.76, 0.82, 0.92); // Crisp silver-white
        vec3 coreCol   = vec3(0.45, 0.56, 0.74); // Cool steel blue
        vec3 trailCol  = vec3(0.20, 0.28, 0.46); // Muted indigo trail
    #endif

    // Sample glyph from 8x4 grid font atlas (Input 1, 1024x512 = 32 tiles of 128x128)
    float glyphAlpha = 0.0;
    if (glyphIdx > 0 && glyphIdx < 32 &&
        cellUV.x > 0.04 && cellUV.x < 0.96 &&
        cellUV.y > 0.04 && cellUV.y < 0.96) {
        vec2 padUV = (cellUV - 0.04) / 0.92;
        int col = glyphIdx % 8;
        int row = glyphIdx / 8;
        vec2 atlasUV = (vec2(float(col), float(row)) + padUV) / vec2(8.0, 4.0);
        vec4 texSample = texture(sTD2DInputs[1], atlasUV);
        // Use RGB luminance so it works whether Text TOP Background Alpha is 0 or 1
        glyphAlpha = max(texSample.r, max(texSample.g, texSample.b));
    }

    vec3 finalCol = bgCol;

    if (energy >= 0.58) {
        // --- DISCOVERED WORD HIGHLIGHT ---
        float hl = clamp((energy - 0.58) / 0.42, 0.0, 1.0);
        int colorIdx = clamp(int(floor(meta * 12.0)), 0, 11);
        vec3 wordCol = getWordColor(colorIdx);

        #if HIGHLIGHT_BAR
            // Pick dark or white letter ink automatically based on highlight bar brightness
            float lum = dot(wordCol, vec3(0.299, 0.587, 0.114));
            vec3 inkCol = (lum > 0.52) ? vec3(0.04, 0.05, 0.07) : vec3(0.98, 0.98, 0.99);

            // Slight vertical margin makes horizontal word strips look like typographic tape/labels
            float barMask = step(0.06, cellUV.y) * step(cellUV.y, 0.94);
            vec3 cellBg = mix(bgCol, wordCol, hl * barMask);
            vec3 letterCol = mix(birthCol, inkCol, hl);
            finalCol = mix(cellBg, letterCol, glyphAlpha);
        #else
            // Glowing semantic-coloured letter directly on background
            vec3 glowBg = mix(bgCol, wordCol * 0.25, hl * 0.65);
            finalCol = mix(glowBg, wordCol, glyphAlpha * (0.45 + 0.55 * hl));
        #endif
    } else if (energy > 0.01) {
        // --- NORMAL EVOLVING CELLULAR TYPOGRAPHY ---
        float normE = clamp(energy / 0.55, 0.0, 1.0);
        vec3 liveTint = mix(birthCol, coreCol, meta);
        vec3 cellTint = mix(trailCol, liveTint, smoothstep(0.0, 0.55, normE));
        float visibility = smoothstep(0.02, 0.45, normE) * 0.78;
        finalCol = mix(bgCol, cellTint, glyphAlpha * visibility);
    }

    fragColor = TDOutputSwizzle(vec4(finalCol, 1.0));
}
