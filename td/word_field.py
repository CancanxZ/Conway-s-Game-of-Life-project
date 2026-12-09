"""
Word-emergence layer for ASCII / Typographic Conway's Game of Life.

Supports two live-switchable modes:
  0 = Hidden Word Field (Method A):
      Pure Conway's Game of Life reveals a dense hidden matrix of curated words.
      When cells align to complete a word, it highlights in its semantic colour.
  1 = Whispering Letters (Method B):
      No fixed map — newly born cells peek at their left neighbors and preferentially
      pick letters that continue words from the dictionary, so words can emerge anywhere.
"""

import random
import numpy as np
import config

# Glyph indices matching td/font_atlas_spec.tsv:
# 0 = blank, 1..26 = A..Z, 27..31 = . + : - /
GLYPH_EMPTY = 0
GLYPH_DOT = 27
GLYPH_PLUS = 28
GLYPH_COLON = 29
GLYPH_DASH = 30
GLYPH_SLASH = 31


def char_to_glyph(ch):
    code = ord(ch.upper()) - ord('A') + 1
    return code if 1 <= code <= 26 else GLYPH_EMPTY


def glyph_to_char(idx):
    if 1 <= idx <= 26:
        return chr(ord('A') + idx - 1)
    return ' '


class WordField:
    def __init__(self, height, width):
        self.height = int(height)
        self.width = int(width)

        self.words = []
        self.word_to_color = {}
        self.prefix_next = {}
        self.start_letters = []
        self.min_word_len = 3
        self.max_word_len = 5
        self._load_dictionary()

        self.letters = np.ones((self.height, self.width), dtype=np.uint8)
        self.highlight_timer = np.zeros((self.height, self.width), dtype=np.int16)
        self.highlight_max = np.ones((self.height, self.width), dtype=np.int16)
        self.word_color_id = np.zeros((self.height, self.width), dtype=np.uint8)
        self.lock_timer = np.zeros((self.height, self.width), dtype=np.int16)

        # Placed words for Mode 0 (Hidden Word Field): list of [row, col, word, color_idx, cooldown]
        self.placements = []
        self.build_hidden_field()

    def _load_dictionary(self):
        raw_words = list(config.WORD_PALETTE.keys())
        self.words = []
        self.word_to_color = {}
        self.prefix_next = {}
        start_set = set()

        for idx, raw in enumerate(raw_words):
            w = ''.join(ch for ch in raw.upper() if 'A' <= ch <= 'Z')
            if len(w) < 2:
                continue
            color_idx = idx % 12
            self.words.append((w, color_idx))
            self.word_to_color[w] = color_idx
            start_set.add(char_to_glyph(w[0]))

            for k in range(1, len(w)):
                pref = w[:k]
                nxt = char_to_glyph(w[k])
                self.prefix_next.setdefault(pref, []).append(nxt)

        self.start_letters = sorted(start_set) if start_set else list(range(1, 27))
        if self.words:
            self.min_word_len = min(len(w) for w, _ in self.words)
            self.max_word_len = max(len(w) for w, _ in self.words)

    def resize_if_needed(self, height, width):
        height, width = int(height), int(width)
        if self.letters.shape != (height, width):
            self.height = height
            self.width = width
            self.letters = np.ones((height, width), dtype=np.uint8)
            self.highlight_timer = np.zeros((height, width), dtype=np.int16)
            self.highlight_max = np.ones((height, width), dtype=np.int16)
            self.word_color_id = np.zeros((height, width), dtype=np.uint8)
            self.lock_timer = np.zeros((height, width), dtype=np.int16)
            self.build_hidden_field()

    def clear_highlights(self):
        self.highlight_timer.fill(0)
        self.highlight_max.fill(1)
        self.lock_timer.fill(0)
        for p in self.placements:
            p[4] = 0

    def build_hidden_field(self):
        """Pack curated words evenly across the grid with random A-Z filler in gaps."""
        self.letters = np.random.randint(1, 27, size=(self.height, self.width), dtype=np.uint8)
        self.placements = []
        if not self.words or self.width < 6 or self.height < 3:
            return

        # Leave 1-cell border margin so highlighted words look framed
        for r in range(1, self.height - 1):
            c = random.randint(1, 3)
            while c < self.width - self.max_word_len - 1:
                w, color_idx = random.choice(self.words)
                if c + len(w) <= self.width - 1:
                    for i, ch in enumerate(w):
                        self.letters[r, c + i] = char_to_glyph(ch)
                    self.placements.append([r, c, w, color_idx, 0])
                    c += len(w) + random.randint(2, 4)
                else:
                    break

    def randomize_whisper_letters(self):
        """Initialize letters cleanly for Mode 1 (Whispering Letters)."""
        self.letters = np.random.choice(
            np.array(self.start_letters, dtype=np.uint8),
            size=(self.height, self.width),
        )
        self.clear_highlights()

    def apply_locks(self, grid):
        """Keep briefly locked discovered words alive before Conway's rules reclaim them."""
        locked = self.lock_timer > 0
        if np.any(locked):
            grid[locked] = 1
        return grid

    def update(
        self,
        prev_grid,
        new_grid,
        mode=0,
        hold_steps=18,
        match_ratio=0.85,
        whisper_bias=0.86,
        lock_words=True,
        max_new_per_step=4,
    ):
        """
        Update highlight timers, whisper newly born letters (in Mode 1),
        and detect newly emerged words.
        """
        # Decay existing highlight & lock timers
        np.maximum(self.highlight_timer - 1, 0, out=self.highlight_timer)
        np.maximum(self.lock_timer - 1, 0, out=self.lock_timer)

        hold_steps = max(2, int(hold_steps))
        lock_duration = max(1, hold_steps // 3) if lock_words else 0

        if mode == 0:
            self._update_hidden_field(
                new_grid, hold_steps, match_ratio, lock_duration, max_new_per_step
            )
        else:
            self._update_whisper_letters(
                prev_grid, new_grid, hold_steps, whisper_bias, lock_duration, max_new_per_step
            )

    def _trigger_word(self, r, c, length, color_idx, hold_steps, lock_duration, grid):
        self.highlight_timer[r, c:c + length] = hold_steps
        self.highlight_max[r, c:c + length] = hold_steps
        self.word_color_id[r, c:c + length] = color_idx
        if lock_duration > 0:
            self.lock_timer[r, c:c + length] = lock_duration
            grid[r, c:c + length] = 1

    def _update_hidden_field(self, grid, hold_steps, match_ratio, lock_duration, max_new_per_step):
        triggered = 0
        # Shuffle scan order slightly so discoveries spread across the entire canvas
        indices = list(range(len(self.placements)))
        random.shuffle(indices)

        for idx in indices:
            p = self.placements[idx]
            r, c, w, color_idx, cooldown = p
            if cooldown > 0:
                p[4] = cooldown - 1
                continue

            if triggered >= max_new_per_step:
                continue

            length = len(w)
            alive_count = int(grid[r, c:c + length].sum())
            if alive_count / float(length) >= match_ratio:
                self._trigger_word(r, c, length, color_idx, hold_steps, lock_duration, grid)
                p[4] = hold_steps * 2 + 12
                triggered += 1

    def _update_whisper_letters(
        self, prev_grid, new_grid, hold_steps, whisper_bias, lock_duration, max_new_per_step
    ):
        born_rows, born_cols = np.where((prev_grid == 0) & (new_grid == 1))

        # Process newly born cells row-by-row, left-to-right so words can chain organically
        if len(born_rows) > 0:
            order = np.lexsort((born_cols, born_rows))
            for k in order:
                r = int(born_rows[k])
                c = int(born_cols[k])

                # Don't overwrite cells that are currently highlighted
                if self.highlight_timer[r, c] > 0:
                    continue

                # Read contiguous alive prefix immediately to the left
                pref_chars = []
                cc = c - 1
                while cc >= 0 and len(pref_chars) < (self.max_word_len - 1):
                    if new_grid[r, cc] == 1:
                        ch = glyph_to_char(int(self.letters[r, cc]))
                        if ch != ' ':
                            pref_chars.append(ch)
                            cc -= 1
                            continue
                    break

                chosen = None
                if pref_chars and random.random() < whisper_bias:
                    pref = ''.join(reversed(pref_chars))
                    # Try longest matching suffix first (e.g. "CHA" -> "O", else "HA", else "A")
                    for start in range(len(pref)):
                        sub = pref[start:]
                        candidates = self.prefix_next.get(sub)
                        if candidates:
                            chosen = random.choice(candidates)
                            break

                if chosen is None:
                    if random.random() < 0.72:
                        chosen = random.choice(self.start_letters)
                    else:
                        chosen = random.randint(1, 26)

                self.letters[r, c] = chosen

        # Scan alive horizontal runs for completed dictionary words
        triggered = 0
        row_order = list(range(self.height))
        random.shuffle(row_order)

        for r in row_order:
            if triggered >= max_new_per_step:
                break
            row_alive = new_grid[r]
            if int(row_alive.sum()) < self.min_word_len:
                continue

            c = 0
            w_lim = self.width
            while c < w_lim:
                if row_alive[c] == 0:
                    c += 1
                    continue
                start = c
                while c < w_lim and row_alive[c] == 1:
                    c += 1
                run_len = c - start
                if run_len < self.min_word_len:
                    continue

                run_str = ''.join(glyph_to_char(int(self.letters[r, x])) for x in range(start, c))
                for word, color_idx in self.words:
                    pos = run_str.find(word)
                    if pos != -1:
                        wc = start + pos
                        wlen = len(word)
                        # Only trigger if not already highlighted
                        if int(self.highlight_timer[r, wc:wc + wlen].max()) == 0:
                            self._trigger_word(
                                r, wc, wlen, color_idx, hold_steps, lock_duration, new_grid
                            )
                            triggered += 1
                            if triggered >= max_new_per_step:
                                break
                if triggered >= max_new_per_step:
                    break
