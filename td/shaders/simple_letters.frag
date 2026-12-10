// Simple Letter-Replacement Shader for Conway's Game of Life (Step 1)
//
// Inputs:
//   Input 0 (sTD2DInputs[0]): script1 (Script TOP in "Pixels (Direct)" mode, e.g. 36x52)
//   Input 1 (sTD2DInputs[1]): letters_strip (Text TOP with NUM_CHARS monospace letters, e.g. "ABCDEFGH")
//
// Set GLSL TOP Common -> Output Resolution -> Custom Resolution -> 900 x 1280 (portrait poster).

// Change this number to match how many characters you typed in your Text TOP!
#define NUM_CHARS 5

// Breathing space inside each cell (0.0 = touching, 0.12 = clean row gap, 0.20 = airy)
#define ROW_PAD 0.12
#define COL_PAD 0.00

out vec4 fragColor;

// Stable per-cell hash so each cell keeps one consistent letter (no random shivering)
int cellHash(ivec2 p) {
    int n = p.x * 374761393 + p.y * 668265263;
    n = (n ^ (n >> 13)) * 1274126177;
    return abs(n ^ (n >> 16));
}

void main() {
    vec2 uv = vUV.st;

    // 1. Find which Game of Life cell we are inside
    ivec2 gridSize = textureSize(sTD2DInputs[0], 0);
    vec2 gridPos = uv * vec2(gridSize);
    ivec2 cell = clamp(ivec2(floor(gridPos)), ivec2(0), gridSize - ivec2(1));
    vec2 cellUV = fract(gridPos);

    // 2. Read the exact pixel colour from script1 (your Background / Birth / Core / Trail colours!)
    vec3 cellCol = texelFetch(sTD2DInputs[0], cell, 0).rgb;

    // Sample corner pixel (0,0) as approximate background reference, or keep dark/bright smoothly:
    // Actually we just mask the cell colour onto a dark/bg canvas via the letter shape!
    // Pick which character slot (0 .. NUM_CHARS-1) goes in this cell:
    //   Sequential option (reads left-to-right):  int charIdx = cell.x % NUM_CHARS;
    //   Scattered option (mixed letters):         int charIdx = cellHash(cell) % NUM_CHARS;
    int charIdx = cell.x % NUM_CHARS;

    // 3. Sample that single crisp letter from Input 1 (letters_strip Text TOP) with clean row/col padding
    float mask = 0.0;
    if (cellUV.x > COL_PAD && cellUV.x < (1.0 - COL_PAD) &&
        cellUV.y > ROW_PAD && cellUV.y < (1.0 - ROW_PAD)) {
        float padX = (cellUV.x - COL_PAD) / (1.0 - 2.0 * COL_PAD);
        float padY = (cellUV.y - ROW_PAD) / (1.0 - 2.0 * ROW_PAD);
        float u = (float(charIdx) + padX) / float(NUM_CHARS);
        vec4 glyphSample = texture(sTD2DInputs[1], vec2(u, padY));
        mask = max(glyphSample.r, max(glyphSample.g, glyphSample.b));
    }

    // 4. Replace each cell square with the crisp letter in that cell's exact colour
    vec3 bgCol = vec3(0.04, 0.05, 0.08);
    vec3 finalCol = mix(bgCol, cellCol, mask);

    fragColor = TDOutputSwizzle(vec4(finalCol, 1.0));
}
