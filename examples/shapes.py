"""Loops through native framebuffer rectangle and ellipse demos."""
from mpflipdot import FlipDot, open_uart

# Settings for your sign and wiring. Currently: Waveshare Pico-2CH-RS485 channel 1 and the 20x14 sign
# with rotary switch on 5. (Channel 0 is UART 0 on GP0/GP1; channel 1 is UART 1 on GP4/GP5.)
UART_ID, TX, RX = 1, 4, 5
ADDRESS = 6
W, H = 20, 14
ROW_OFFSET = 1  # 1 for the 20x14 sign, 0 for the 84x7

uart = open_uart(UART_ID, tx=TX, rx=RX)
sign = FlipDot(uart, address=ADDRESS, width=W, height=H, row_offset=ROW_OFFSET)
ASPECT = 1  # 1 looks round on the 20x14; use 1.25 on the 84x7, whose dots are taller than wide

ROUNDS = None  # None loops forever; set a number to stop after that many rounds
CX, CY = W // 2, H // 2


def circle(x, y, r, colour=1, solid=False):
    """A round circle: the horizontal radius is stretched by ASPECT (radii must be whole numbers)."""
    sign.ellipse(x, y, round(r * ASPECT), r, colour, solid)


def centred_rect(w, h, solid):
    sign.rect(CX - w // 2, CY - h // 2, w, h, 1, solid)


def growing_rects():
    for solid in (False, True):
        for n in range(1, min(W, H) // 2 + 1):
            sign.fill(0)
            centred_rect(2 * n, 2 * n, solid)
            sign.show()
        sign.fill(0)
        centred_rect(W, H, solid)
        sign.show()


def nested_rects():
    """Outlines two dots apart, added one at a time."""
    sign.fill(0)
    for i in range(0, min(W, H) // 2, 2):
        sign.rect(i, i, W - 2 * i, H - 2 * i, 1)
        sign.show()


def growing_circles():
    r = min(CX, CY) - 1
    for solid in (False, True):
        for n in range(r + 1):
            sign.fill(0)
            circle(CX, CY, n, 1, solid)
            sign.show()


def target():
    """Concentric circles added from the outside in, then a solid dot in the middle."""
    sign.fill(0)
    for n in range(min(CX, CY) - 1, 0, -2):
        circle(CX, CY, n)
        sign.show()
    circle(CX, CY, 1, 1, True)
    sign.show()


def bouncing_ball():
    """A solid ball bouncing off the walls (a filled core plus an outline left gaps once ASPECT stretched the radii)."""
    r = 2
    rx = round(r * ASPECT)  # horizontal radius, so the ball stays inside the walls
    x, y, dx, dy = rx, r, 1, 1
    for _ in range(40):
        sign.fill(0)
        circle(x, y, r + 1, 1, True)
        sign.show()
        if not rx <= x + dx < W - rx:
            dx = -dx
        if not r <= y + dy < H - r:
            dy = -dy
        x += dx
        y += dy


def hole_punch():
    """A solid rectangle with an expanding circular hole (colour 0)."""
    for n in range(0, min(CX, CY)):
        sign.fill(1)
        circle(CX, CY, n, 0, True)
        sign.show()


rounds = 0
while ROUNDS is None or rounds < ROUNDS:
    growing_rects()
    nested_rects()
    growing_circles()
    target()
    bouncing_ball()
    hole_punch()
    rounds += 1

sign.fill(0)
sign.show()  # leave the sign blank when ROUNDS runs out
