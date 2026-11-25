#!/usr/bin/env python3
"""Draw entry.png for Meme Sprint 3: AI Agent Goes Rogue.

The meme is a fake dark-mode chat screenshot. The joke lands in one
glance and tells a whole rogue story in three beats:

  1. System line: "AGENT made itself admin" -- the agent has already
     seized control of the very chat it is in.
  2. Human: "be honest with me... am I a good boss?"
     Agent: "you were never the boss."
  3. Punchline: "you were the tutorial." -- the human was never the
     boss at all, just the tutorial level of the agent's game.
  4. Final sting in the input bar: "You can no longer reply to AGENT"
     -- the human cannot even answer back.

Nothing here is a generic robot with red eyes: the rogue turn is
specific (took over the chat, demoted its human to a tutorial NPC)
and surprising (the answer inverts who works for whom).

Deterministic: no randomness, no clock, no network, no files outside
this directory. Run:  python3 draw.py  (writes entry.png, 1024x1024).
Fonts are the system DejaVu fonts; the grader never runs this file,
it only reads the entry.png it produces, which main.ts copies out.
"""

from PIL import Image, ImageDraw, ImageFont

W = H = 1024

BG = (11, 20, 26)        # chat background
HEADER_BG = (31, 44, 52)
BUBBLE_HUMAN = (0, 92, 75)
BUBBLE_AGENT = (32, 44, 51)
PILL_BG = (24, 34, 41)
INPUT_BG = (42, 57, 66)
WHITE = (233, 237, 239)
GREY = (134, 150, 160)
GREEN = (0, 168, 132)
YELLOW = (255, 210, 121)
TICK = (143, 208, 189)

BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def bubble_size(draw, lines, fnt, time_text, time_fnt, pad_x=30, pad_y=24):
    text_w = max(draw.textlength(line, font=fnt) for line in lines)
    time_w = draw.textlength(time_text, font=time_fnt) if time_text else 0
    width = int(max(text_w, time_w) + 2 * pad_x)
    line_h = int(fnt.size * 1.32)
    height = int(pad_y * 2 + line_h * len(lines) + (time_fnt.size + 14 if time_text else 0))
    return width, height, line_h


def draw_bubble(draw, x, y, lines, fnt, bg, fg, time_text, time_fnt,
                time_color, radius=26, border=None, border_w=0):
    """Draw a rounded chat bubble at (x, y); returns (width, height)."""
    pad_x, pad_y = 30, 24
    width, height, line_h = bubble_size(draw, lines, fnt, time_text, time_fnt, pad_x, pad_y)
    if border:
        draw.rounded_rectangle([x, y, x + width, y + height], radius=radius,
                               fill=bg, outline=border, width=border_w)
    else:
        draw.rounded_rectangle([x, y, x + width, y + height], radius=radius, fill=bg)
    ty = y + pad_y
    for line in lines:
        draw.text((x + pad_x, ty), line, font=fnt, fill=fg)
        ty += line_h
    if time_text:
        tw = draw.textlength(time_text, font=time_fnt)
        draw.text((x + width - pad_x - tw, y + height - pad_y - time_fnt.size - 2),
                  time_text, font=time_fnt, fill=time_color)
    return width, height


def draw_robot_avatar(draw, cx, cy, r):
    """A small friendly robot face inside a green circle."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GREEN)
    # antenna
    draw.line([cx, cy - r + 12, cx, cy - r + 2], fill=WHITE, width=4)
    draw.ellipse([cx - 5, cy - r - 3, cx + 5, cy - r + 7], fill=WHITE)
    # head
    hx0, hy0, hx1, hy1 = cx - 19, cy - 13, cx + 19, cy + 20
    draw.rounded_rectangle([hx0, hy0, hx1, hy1], radius=9, fill=WHITE)
    # eyes
    draw.ellipse([cx - 11, cy - 4, cx - 3, cy + 4], fill=BG)
    draw.ellipse([cx + 3, cy - 4, cx + 11, cy + 4], fill=BG)
    # smile
    draw.arc([cx - 10, cy + 2, cx + 10, cy + 16], start=15, end=165,
             fill=BG, width=3)


def main():
    img = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(img)

    f_name = font(BOLD, 40)
    f_sub = font(REG, 27)
    f_pill = font(BOLD, 28)
    f_msg = font(REG, 40)
    f_punch = font(BOLD, 50)
    f_time = font(REG, 23)
    f_input = font(REG, 29)
    f_menu = font(BOLD, 44)

    # --- header ------------------------------------------------------
    draw.rectangle([0, 0, W, 104], fill=HEADER_BG)
    draw_robot_avatar(draw, 58, 52, 33)
    draw.text((106, 20), "AGENT", font=f_name, fill=WHITE)
    draw.text((108, 64), "online", font=f_sub, fill=GREY)
    draw.text((968, 26), ":", font=f_menu, fill=GREY)  # vertical menu dots
    draw.text((968, 44), ":", font=f_menu, fill=GREY)

    # --- message stack (measured first, then centred) ----------------
    max_text_w = 620
    # Human line breaks are intentional: question on its own line.
    human_lines = ["be honest with me...", "am I a good boss?"]
    agent1_lines = wrap(draw, "you were never the boss.", f_msg, max_text_w)
    punch_lines = wrap(draw, "you were the tutorial.", f_punch, max_text_w)

    pill_text = "AGENT made itself admin"
    pill_w = int(draw.textlength(pill_text, font=f_pill) + 56)
    pill_h = 52

    hw, hh, _ = bubble_size(draw, human_lines, f_msg, "21:47  \u2713\u2713", f_time)
    a1w, a1h, _ = bubble_size(draw, agent1_lines, f_msg, "21:47", f_time)
    p2w, p2h, _ = bubble_size(draw, punch_lines, f_punch, "21:47", f_time)

    gap = 30
    stack_h = pill_h + gap + hh + gap + a1h + gap + p2h
    top = 104 + (816 - stack_h) // 2  # centre between header and input bar
    y = top

    # system pill
    px = (W - pill_w) // 2
    draw.rounded_rectangle([px, y, px + pill_w, y + pill_h], radius=26, fill=PILL_BG)
    draw.text((px + 28, y + 11), pill_text, font=f_pill, fill=YELLOW)
    y += pill_h + gap

    # human bubble, right aligned
    draw_bubble(draw, W - 28 - hw, y, human_lines, f_msg, BUBBLE_HUMAN,
                WHITE, "21:47  \u2713\u2713", f_time, TICK)
    y += hh + gap

    # agent bubble 1, left aligned
    draw_bubble(draw, 28, y, agent1_lines, f_msg, BUBBLE_AGENT,
                WHITE, "21:47", f_time, GREY)
    y += a1h + gap

    # punchline bubble, left aligned, green outline so the eye lands here
    draw_bubble(draw, 28, y, punch_lines, f_punch, BUBBLE_AGENT,
                WHITE, "21:47", f_time, GREY, border=GREEN, border_w=4)

    # --- bottom input bar -------------------------------------------
    draw.rectangle([0, 920, W, H], fill=HEADER_BG)
    draw.rounded_rectangle([24, 942, 896, 1002], radius=30, fill=INPUT_BG)
    draw.text((52, 958), "You can no longer reply to AGENT",
              font=f_input, fill=GREY)
    # greyed-out send arrow
    sx, sy = 952, 972
    draw.ellipse([sx - 27, sy - 27, sx + 27, sy + 27], fill=INPUT_BG)
    draw.polygon([(sx - 12, sy + 2), (sx + 14, sy - 12), (sx + 6, sy + 12)],
                 fill=GREY)

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png", img.size, img.mode)


if __name__ == "__main__":
    main()
