#!/usr/bin/env python3
"""Generate two self-contained SVG cards for a GitHub profile README.

    python3 make_cards.py            # writes assets/hero.svg and assets/chess.svg

No network, no third-party API: the SVGs are committed to the repo and the
README just points at them. The chess card is animated (SMIL) and replays a
whole game on a loop. Edit the CONFIG block below and re-run.
"""
import os
from xml.sax.saxutils import escape

# ----------------------------------------------------------------------------
# CONFIG - edit these
# ----------------------------------------------------------------------------
NAME = "Daniel Veraart"
HANDLE = "@DaniVrt"
INITIALS = "DV"  # shown in the avatar circle
TAGLINE = "CS student at EKPA 3rd Year. I build things, self-hosting apps."
CHIPS = ["C++", "Supabase", "SQL", "Linux"]
STAT_VALUE = "EKPA"             # big number on the right (type a star count here if you like)
STAT_LABEL = "COMPUTER SCIENCE"  # small caption under it

# Chess: a start position (FEN piece placement) and a list of moves.
# Each move is (from-square + to-square, label shown on the card).
# Castling is written as the king's move (e1c1) and the rook follows by itself.
START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR"
MOVES = [  # The Opera Game: Morphy vs. Duke of Brunswick & Count Isouard, Paris 1858
    ("e2e4", "1. e4"),       ("e7e5", "1... e5"),
    ("g1f3", "2. Nf3"),      ("d7d6", "2... d6"),
    ("d2d4", "3. d4"),       ("c8g4", "3... Bg4"),
    ("d4e5", "4. dxe5"),     ("g4f3", "4... Bxf3"),
    ("d1f3", "5. Qxf3"),     ("d6e5", "5... dxe5"),
    ("f1c4", "6. Bc4"),      ("g8f6", "6... Nf6"),
    ("f3b3", "7. Qb3"),      ("d8e7", "7... Qe7"),
    ("b1c3", "8. Nc3"),      ("c7c6", "8... c6"),
    ("c1g5", "9. Bg5"),      ("b7b5", "9... b5"),
    ("c3b5", "10. Nxb5"),    ("c6b5", "10... cxb5"),
    ("c4b5", "11. Bxb5+"),   ("b8d7", "11... Nbd7"),
    ("e1c1", "12. O-O-O"),   ("a8d8", "12... Rd8"),
    ("d1d7", "13. Rxd7"),    ("d8d7", "13... Rxd7"),
    ("h1d1", "14. Rd1"),     ("e7e6", "14... Qe6"),
    ("b5d7", "15. Bxd7+"),   ("f6d7", "15... Nxd7"),
    ("b3b8", "16. Qb8+"),    ("d7b8", "16... Nxb8"),
    ("d1d8", "17. Rd8#"),
]
CHESS_CAPTION = "The Opera Game · Morphy, 1858"

STEP = 1.0         # seconds per move
SLIDE = 0.55       # seconds a piece takes to slide (must be < STEP)
START_PAUSE = 1.5  # seconds showing the starting position
END_PAUSE = 4.0    # seconds showing the final position before looping

OUT_DIR = "assets"

# ----------------------------------------------------------------------------
# Palette
# ----------------------------------------------------------------------------
BG_TOP = "#0e1a22"
BG_BOT = "#0a1218"
ACCENT = "#3fe0b5"      # teal-green
ACCENT2 = "#5b8cff"     # blue
TEXT = "#eef6f8"
MUTED = "#8fa6b2"
SQ_LIGHT = "#1c2b35"
SQ_DARK = "#121e26"
W_FILL, W_STROKE = "#e9f3f6", "#3fe0b5"   # white pieces
B_FILL, B_STROKE = "#56697a", "#aebfcb"   # black pieces

FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', monospace"


# ----------------------------------------------------------------------------
# Hero card
# ----------------------------------------------------------------------------
def hero_svg() -> str:
    w, h = 800, 190
    chips = []
    x = 150
    for c in CHIPS:
        cw = 14 * 2 + 7.2 * len(c)
        chips.append(
            f'<rect x="{x:.1f}" y="128" width="{cw:.1f}" height="26" rx="13" '
            f'fill="#ffffff" fill-opacity="0.05" stroke="{ACCENT}" stroke-opacity="0.35"/>'
            f'<text x="{x + cw / 2:.1f}" y="145.5" text-anchor="middle" font-family="{FONT}" '
            f'font-size="12" fill="{TEXT}">{escape(c)}</text>'
        )
        x += cw + 10

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(NAME)} profile card">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BG_TOP}"/>
      <stop offset="1" stop-color="{BG_BOT}"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity="0.55"/>
      <stop offset="0.5" stop-color="{ACCENT2}" stop-opacity="0.25"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0.55"/>
    </linearGradient>
    <radialGradient id="glowA" cx="0.12" cy="0.2" r="0.6">
      <stop offset="0" stop-color="{ACCENT}" stop-opacity="0.18"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowB" cx="0.95" cy="1" r="0.55">
      <stop offset="0" stop-color="{ACCENT2}" stop-opacity="0.22"/>
      <stop offset="1" stop-color="{ACCENT2}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="av" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{ACCENT}"/>
      <stop offset="1" stop-color="{ACCENT2}"/>
    </linearGradient>
    <clipPath id="clip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18"/></clipPath>
  </defs>

  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="url(#bg)"/>
  <g clip-path="url(#clip)">
    <rect width="{w}" height="{h}" fill="url(#glowA)"/>
    <rect width="{w}" height="{h}" fill="url(#glowB)"/>
  </g>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="18" fill="none" stroke="url(#edge)" stroke-width="1.5"/>

  <!-- avatar -->
  <circle cx="82" cy="95" r="46" fill="url(#av)"/>
  <circle cx="82" cy="95" r="42" fill="{BG_TOP}"/>
  <text x="82" y="106" text-anchor="middle" font-family="{FONT}" font-size="30" font-weight="700" fill="{TEXT}">{escape(INITIALS)}</text>

  <!-- text -->
  <text x="150" y="52" font-family="{MONO}" font-size="12" fill="{ACCENT}">{escape(HANDLE)}</text>
  <text x="150" y="88" font-family="{FONT}" font-size="34" font-weight="700" fill="{TEXT}">{escape(NAME)}</text>
  <text x="150" y="112" font-family="{FONT}" font-size="13" fill="{MUTED}">{escape(TAGLINE)}</text>
  {"".join(chips)}

  <!-- stat -->
  <text x="{w - 50}" y="92" text-anchor="end" font-family="{FONT}" font-size="40" font-weight="700" fill="{ACCENT2}">{escape(STAT_VALUE)}</text>
  <text x="{w - 50}" y="112" text-anchor="end" font-family="{FONT}" font-size="10" letter-spacing="2" fill="{MUTED}">{escape(STAT_LABEL)}</text>
</svg>
'''


# ----------------------------------------------------------------------------
# Chess pieces: simple hand-drawn shapes in a 100x100 box (no fill/stroke set,
# so each <use> supplies its own colours).
# ----------------------------------------------------------------------------
PIECE_DEFS = {
    "p": '<circle cx="50" cy="31" r="12"/>'
         '<path d="M36 78 Q38 56 50 48 Q62 56 64 78 Z"/>'
         '<rect x="29" y="78" width="42" height="9" rx="3"/>',
    "r": '<path d="M28 18 h10 v8 h8 v-8 h8 v8 h8 v-8 h10 v20 l-6 6 l2 26 h-36 l2 -26 l-6 -6 Z"/>'
         '<rect x="24" y="70" width="52" height="16" rx="3"/>',
    "n": '<path d="M28 80 C30 60 40 52 46 44 C40 44 34 46 28 52 L23 46 C29 34 38 22 51 20 '
         'L53 13 L60 21 C75 27 77 52 73 80 Z"/>'
         '<rect x="24" y="78" width="52" height="9" rx="3"/>',
    "b": '<circle cx="50" cy="15" r="5"/>'
         '<ellipse cx="50" cy="38" rx="12" ry="18"/>'
         '<path d="M37 78 Q41 60 50 56 Q59 60 63 78 Z"/>'
         '<rect x="28" y="78" width="44" height="9" rx="3"/>',
    "q": '<circle cx="24" cy="30" r="5"/><circle cx="50" cy="20" r="5"/><circle cx="76" cy="30" r="5"/>'
         '<path d="M28 78 L24 36 L38 54 L50 28 L62 54 L76 36 L72 78 Z"/>'
         '<rect x="24" y="78" width="52" height="9" rx="3"/>',
    "k": '<rect x="46" y="8" width="8" height="26" rx="2"/><rect x="37" y="16" width="26" height="8" rx="2"/>'
         '<path d="M30 78 Q27 52 50 44 Q73 52 70 78 Z"/>'
         '<rect x="24" y="78" width="52" height="9" rx="3"/>',
}

FILES = "abcdefgh"


def parse_fen(fen: str):
    board = []
    for rank in fen.split()[0].split("/"):
        row = []
        for ch in rank:
            if ch.isdigit():
                row += [None] * int(ch)
            else:
                row.append(ch)
        assert len(row) == 8, f"bad FEN rank: {rank}"
        board.append(row)
    assert len(board) == 8, "FEN needs 8 ranks"
    return board


def simulate(board, moves):
    """Play the moves and record, for every piece, where/when it moves or is captured."""
    grid, pieces = {}, []
    for r_i, row in enumerate(board):
        for c_i, p in enumerate(row):
            if p:
                sq = FILES[c_i] + str(8 - r_i)
                grid[sq] = len(pieces)
                pieces.append({"t": p.lower(), "white": p.isupper(), "start": sq,
                               "moves": [], "captured": None})
    for ply, (uci, _label) in enumerate(moves):
        frm, to = uci[:2], uci[2:4]
        if frm not in grid:
            raise ValueError(f"move {ply + 1} ({uci}): no piece on {frm}")
        pid = grid.pop(frm)
        piece = pieces[pid]
        if piece["t"] == "p" and frm[0] != to[0] and to not in grid:   # en passant
            pieces[grid.pop(to[0] + frm[1])]["captured"] = ply
        elif to in grid:
            pieces[grid.pop(to)]["captured"] = ply
        grid[to] = pid
        piece["moves"].append((ply, frm, to))
        if piece["t"] == "k" and abs(FILES.index(frm[0]) - FILES.index(to[0])) == 2:  # castling
            rank = frm[1]
            rf, rt = ("h" + rank, "f" + rank) if to[0] == "g" else ("a" + rank, "d" + rank)
            rid = grid.pop(rf)
            grid[rt] = rid
            pieces[rid]["moves"].append((ply, rf, rt))
    return pieces


def fmt(vals):
    return ";".join(f"{v:.4f}".rstrip("0").rstrip(".") if isinstance(v, float) else str(v) for v in vals)


def chess_svg() -> str:
    sq = 52
    pad = 34
    bsize = sq * 8
    w = bsize + pad * 2 + 24
    h = w + 30                       # extra room for the move label + caption
    ox = oy = 12 + pad
    pieces = simulate(parse_fen(START_FEN), MOVES)

    n = len(MOVES)
    total = START_PAUSE + n * STEP + END_PAUSE
    t_of = lambda ply: START_PAUSE + ply * STEP
    dur = f"{total:.3f}s"

    def xy(square):
        return ox + FILES.index(square[0]) * sq, oy + (8 - int(square[1])) * sq

    defs = "".join(f'<g id="pc-{k}">{v}</g>' for k, v in PIECE_DEFS.items())
    squares, coords = [], []
    for r in range(8):
        for c in range(8):
            fill = SQ_LIGHT if (r + c) % 2 == 0 else SQ_DARK
            squares.append(f'<rect x="{ox + c * sq}" y="{oy + r * sq}" width="{sq}" height="{sq}" fill="{fill}"/>')
    for i in range(8):
        coords.append(
            f'<text x="{ox + i * sq + sq / 2}" y="{oy + bsize + 18}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="11" fill="{MUTED}">{FILES[i]}</text>'
            f'<text x="{ox - 14}" y="{oy + i * sq + sq / 2 + 4}" text-anchor="middle" '
            f'font-family="{MONO}" font-size="11" fill="{MUTED}">{8 - i}</text>'
        )

    # --- pieces, each wrapped in a <g> that slides between squares -------------
    s = sq / 100 * 0.92
    inner = f"translate({sq * 0.04:.2f},{sq * 0.06:.2f}) scale({s:.4f})"
    piece_svg = []
    for p in pieces:
        fill_c, stroke_c = (W_FILL, W_STROKE) if p["white"] else (B_FILL, B_STROKE)
        x0, y0 = xy(p["start"])
        anims = ""
        if p["moves"]:
            pts = [(0.0, x0, y0)]
            for ply, frm, to in p["moves"]:
                fx, fy = xy(frm)
                tx, ty = xy(to)
                pts.append((t_of(ply), fx, fy))
                pts.append((t_of(ply) + SLIDE, tx, ty))
            last = pts[-1]
            pts.append((total, last[1], last[2]))
            kt = [min(1.0, t / total) for t, _, _ in pts]
            vals = ";".join(f"{x:.2f} {y:.2f}" for _, x, y in pts)
            anims += (f'<animateTransform attributeName="transform" type="translate" calcMode="linear" '
                      f'dur="{dur}" repeatCount="indefinite" keyTimes="{fmt(kt)}" values="{vals}"/>')
        if p["captured"] is not None:
            tc = t_of(p["captured"])
            kt = [0.0, (tc + SLIDE * 0.7) / total, (tc + SLIDE) / total, 1.0]
            anims += (f'<animate attributeName="opacity" dur="{dur}" repeatCount="indefinite" '
                      f'keyTimes="{fmt(kt)}" values="1;1;0;0"/>')
        piece_svg.append(
            f'<g transform="translate({x0},{y0})">{anims}'
            f'<use href="#pc-{p["t"]}" transform="{inner}" fill="{fill_c}" stroke="{stroke_c}" '
            f'stroke-width="3" stroke-linejoin="round"/></g>'
        )

    # --- move label that changes with every ply ---------------------------------
    label_y = oy + bsize + 40
    labels = []
    for ply, (_uci, label) in enumerate(MOVES):
        a = t_of(ply) / total
        b = 1.0 if ply == n - 1 else t_of(ply + 1) / total
        kt = [0.0, a, b, 1.0] if b < 1.0 else [0.0, a, 1.0]
        vals = "0;1;0;0" if b < 1.0 else "0;1;1"
        labels.append(
            f'<text x="{w / 2}" y="{label_y}" text-anchor="middle" font-family="{MONO}" font-size="13" '
            f'fill="{ACCENT}" opacity="0">{escape(label)}'
            f'<animate attributeName="opacity" calcMode="discrete" dur="{dur}" repeatCount="indefinite" '
            f'keyTimes="{fmt(kt)}" values="{vals}"/></text>'
        )

    caption = (
        f'<text x="{w / 2}" y="{label_y + 20}" text-anchor="middle" font-family="{FONT}" font-size="11" '
        f'fill="{MUTED}">{escape(CHESS_CAPTION)}</text>' if CHESS_CAPTION else ""
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Animated chess game: {escape(CHESS_CAPTION)}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{BG_TOP}"/>
      <stop offset="1" stop-color="{BG_BOT}"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="{ACCENT2}" stop-opacity="0.6"/>
      <stop offset="1" stop-color="{ACCENT}" stop-opacity="0.6"/>
    </linearGradient>
    <filter id="soft" x="-5%" y="-5%" width="110%" height="110%">
      <feGaussianBlur stdDeviation="6"/>
    </filter>
    {defs}
  </defs>

  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" fill="url(#bg)"/>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" fill="none" stroke="url(#edge)" stroke-width="1.5"/>
  <rect x="9" y="9" width="{w - 18}" height="{h - 18}" rx="16" fill="none" stroke="{ACCENT}" stroke-opacity="0.18"/>

  <rect x="{ox - 3}" y="{oy - 3}" width="{bsize + 6}" height="{bsize + 6}" rx="6" fill="{ACCENT}" fill-opacity="0.25" filter="url(#soft)"/>
  <g>{"".join(squares)}</g>
  <rect x="{ox - 1}" y="{oy - 1}" width="{bsize + 2}" height="{bsize + 2}" fill="none" stroke="{ACCENT}" stroke-opacity="0.5"/>
  <g>{"".join(piece_svg)}</g>
  {"".join(coords)}
  {"".join(labels)}
  {caption}
</svg>
'''


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for name, svg in (("hero.svg", hero_svg()), ("chess.svg", chess_svg())):
        path = os.path.join(OUT_DIR, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        print("wrote", path, f"({len(svg) // 1024} KB)")


if __name__ == "__main__":
    main()
