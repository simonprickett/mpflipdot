"""Conway's Game of Life on the 20x14 sign. Starts with a glider, wraps round the edges, and reseeds
randomly when the board settles into a still life or short repeating cycle (or runs too long).
Press Ctrl-C to stop (the sign is cleared)."""
import random
from mpflipdot import FlipDot, open_uart

# Settings for your sign and wiring. Currently: Waveshare Pico-2CH-RS485 channel 1 and the 20x14 sign
# with rotary switch on 5. (Channel 0 is UART 0 on GP0/GP1; channel 1 is UART 1 on GP4/GP5.)
UART_ID, TX, RX = 1, 4, 5
ADDRESS = 6
W, H = 20, 14
ROW_OFFSET = 1  # 1 for the 20x14 sign, 0 for the 84x7

DENSITY = 35  # percent of cells alive in a random reseed
HISTORY = 8  # a repeat of any of this many recent generations counts as settled (periods 1 to 8)
MAX_GENERATIONS = 400  # reseed after this many even if still moving (a lone glider never settles)
QUIET_MS = 150  # silence the sign gets after each frame; the driver default of 100 may be marginal for busy frames
GLIDER = ".#./..#/###"  # moves down and to the right
PATTERNS = (  # reseeds pick one of these (placed in the middle) or a random soup, at random
    ".##/##./.#.",  # R-pentomino: about 60 generations
    ".#...../...#.../##..###",  # acorn: about 70 generations
    "......#./##....../.#...###",  # diehard: about 250 generations when wrapped on 20x14
)

uart = open_uart(UART_ID, tx=TX, rx=RX)
sign = FlipDot(uart, address=ADDRESS, width=W, height=H, row_offset=ROW_OFFSET, quiet_ms=QUIET_MS)


def pattern(art, top=None, left=None):
    """Draw a pattern ('#' alive, rows split by '/') into a new grid, centred unless top and left are given."""
    rows = art.split("/")
    top = (H - len(rows)) // 2 if top is None else top
    left = (W - len(rows[0])) // 2 if left is None else left
    grid = bytearray(W * H)
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "#":
                grid[((y + top) % H) * W + (x + left) % W] = 1
    return grid


def reseed():
    n = random.getrandbits(8) % (len(PATTERNS) + 1)
    return seeded() if n == len(PATTERNS) else pattern(PATTERNS[n])


def seeded():
    grid = bytearray(W * H)
    for i in range(W * H):
        if random.getrandbits(7) * 100 < DENSITY * 128:
            grid[i] = 1
    return grid


def step(grid):
    new = bytearray(W * H)
    for y in range(H):
        up, down = ((y - 1) % H) * W, ((y + 1) % H) * W
        row = y * W
        for x in range(W):
            left, right = (x - 1) % W, (x + 1) % W
            n = (grid[up + left] + grid[up + x] + grid[up + right]
                 + grid[row + left] + grid[row + right]
                 + grid[down + left] + grid[down + x] + grid[down + right])
            if n == 3 or (n == 2 and grid[row + x]):
                new[row + x] = 1
    return new


def draw(grid):
    for y in range(H):
        for x in range(W):
            sign.pixel(x, y, grid[y * W + x])
    sign.show()  # the driver's frame gap keeps this within what the sign can take


try:
    grid = pattern(GLIDER, 2, 2)
    seen = []
    generation = 0
    while True:
        draw(grid)
        grid = step(grid)
        generation += 1
        key = hash(bytes(grid))
        if key in seen or generation >= MAX_GENERATIONS or not any(grid):
            grid = reseed()
            seen = []
            generation = 0
        else:
            seen.append(key)
            if len(seen) > HISTORY:
                seen.pop(0)
except KeyboardInterrupt:
    pass
finally:
    sign.fill(0)
    sign.show()
