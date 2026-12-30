from pathlib import Path
import math
import random
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps


OUT = Path(__file__).resolve().parent
W, H = 900, 420


def font(size, bold=False):
    paths = [
        "/System/Library/Fonts/HelveticaNeue.ttc",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Monaco.ttf",
    ]
    for path in paths:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                pass
    return ImageFont.load_default()


MONO = font(20)
SMALL = font(14)
TITLE = font(54)
MEDIUM = font(26)
SMALL_BOLD = font(16)


def gradient(width, height, phase=0.0):
    image = Image.new("RGB", (width, height))
    px = image.load()
    for y in range(height):
        for x in range(width):
            nx = x / max(width - 1, 1)
            ny = y / max(height - 1, 1)
            wave = (math.sin(nx * 5.2 + phase) + math.sin(ny * 4.1 - phase * 0.7)) * 0.5
            r = int(8 + 18 * nx + 12 * max(wave, 0))
            g = int(10 + 20 * ny + 34 * max(wave, 0))
            b = int(28 + 68 * nx + 30 * max(-wave, 0))
            px[x, y] = (min(r, 255), min(g, 255), min(b, 255))
    return image


def glowing_line(draw, points, color, width=2):
    draw.line(points, fill=tuple(c // 3 for c in color), width=width + 4)
    draw.line(points, fill=color, width=width)


def save_gif(frames, name, duration=90):
    frames[0].save(
        OUT / name,
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0,
        optimize=True,
        disposal=2,
    )


def make_hero(frames_count=44):
    frames = []
    avatar_path = OUT / "avatar.jpg"
    avatar = Image.open(avatar_path).convert("RGB")
    avatar = ImageOps.fit(avatar, (190, 190), method=Image.Resampling.LANCZOS)
    avatar_mask = Image.new("L", avatar.size, 0)
    avatar_mask_draw = ImageDraw.Draw(avatar_mask)
    avatar_mask_draw.rounded_rectangle((0, 0, 189, 189), radius=28, fill=255)
    for i in range(frames_count):
        phase = i * math.tau / frames_count
        image = gradient(W, H, phase)
        draw = ImageDraw.Draw(image, "RGBA")

        for x in range(0, W, 80):
            y = int((x * 0.21 + i * 4) % H)
            draw.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(90, 230, 255, 110))

        for layer in range(18, 0, -3):
            alpha = 100 - layer * 4
            draw.text((48 + layer, 95 + layer), "IMTIAZ", font=TITLE, fill=(40, 120, 180, max(alpha, 20)))
            draw.text((48 + layer, 155 + layer), "SARKAR", font=TITLE, fill=(20, 90, 150, max(alpha, 20)))

        drift = int(math.sin(phase) * 4)
        draw.text((48, 92 + drift), "IMTIAZ", font=TITLE, fill=(225, 248, 255, 255), stroke_width=1, stroke_fill=(76, 194, 255, 255))
        draw.text((48, 152 + drift), "SARKAR", font=TITLE, fill=(225, 248, 255, 255), stroke_width=1, stroke_fill=(80, 240, 210, 255))
        draw.text((52, 225), "COMPUTER SCIENCE ENGINEERING STUDENT", font=SMALL_BOLD, fill=(118, 224, 255, 255))
        draw.text((52, 250), "SOFTWARE DEVELOPER  |  AI ENTHUSIAST", font=SMALL_BOLD, fill=(218, 246, 255, 255))

        pulse = int(16 + (math.sin(phase * 2) + 1) * 10)
        draw.rounded_rectangle((46, 286, 410, 338), radius=24, fill=(20, 84, 120, 90), outline=(92, 221, 255, pulse + 120), width=2)
        draw.text((66, 299), "FOCUS  C++  /  PYTHON  /  DSA  /  AI", font=SMALL, fill=(210, 245, 255, 255))

        panel = (650, 50, 858, 350)
        draw.rounded_rectangle(panel, radius=28, fill=(5, 18, 42, 180), outline=(85, 219, 255, 180), width=2)
        draw.text((670, 64), "IDENTITY  //  BUILDING", font=SMALL, fill=(117, 209, 238, 255))

        cycle = i % 36
        progress = cycle / 35
        progress = max(0.0, min(1.0, progress))

        portrait_x, portrait_y = 659, 100
        grid_cols = grid_rows = 14
        cell = 13
        gap = 1
        revealed = int(grid_cols * grid_rows * progress)
        for gy in range(grid_rows):
            for gx in range(grid_cols):
                idx = gy * grid_cols + gx
                x = portrait_x + gx * (cell + gap)
                y = portrait_y + gy * (cell + gap)

                if idx < revealed:
                    ax = gx * 190 // grid_cols
                    ay = gy * 190 // grid_rows
                    aw = max(1, 190 // grid_cols)
                    ah = max(1, 190 // grid_rows)
                    tile = avatar.crop((ax, ay, min(190, ax + aw), min(190, ay + ah))).resize((cell, cell), Image.Resampling.LANCZOS)
                    image.paste(tile, (x, y))
                    draw.rounded_rectangle((x, y, x + cell - 1, y + cell - 1), radius=2,
                                            outline=(135, 238, 255, 115), width=1)
                else:
                    level = (gx * 7 + gy * 3) % 5
                    empty = ((20, 49, 73, 255), (24, 62, 82, 255), (27, 76, 88, 255),
                             (31, 90, 96, 255), (38, 105, 110, 255))[level]
                    draw.rounded_rectangle((x, y, x + cell - 1, y + cell - 1), radius=2,
                                            fill=empty, outline=(62, 125, 145, 120), width=1)

        if cycle < 35:
            scan_row = int(progress * grid_rows)
            scan_y = portrait_y + scan_row * (cell + gap)
            draw.line((portrait_x - 8, scan_y, portrait_x + 198, scan_y),
                      fill=(150, 246, 255, 210), width=2)
            for gx in range(0, grid_cols, 3):
                sx = portrait_x + gx * (cell + gap)
                draw.ellipse((sx - 3, scan_y - 3, sx + 3, scan_y + 3), fill=(180, 255, 240, 220))

        draw.rounded_rectangle((659, 100, 849, 290), radius=28, outline=(115, 221, 255, 210), width=2)

        status = "CREATING IMAGE" if cycle < 35 else "IMAGE READY"
        status_font = font(11, bold=True)
        bbox = draw.textbbox((0, 0), status, font=status_font)
        status_w = bbox[2] - bbox[0]
        status_x = 754 - status_w // 2
        draw.rounded_rectangle((684, 306, 824, 334), radius=14, fill=(12, 54, 82, 210), outline=(82, 200, 235, 150), width=1)
        draw.text((status_x, 314), status, font=status_font, fill=(205, 247, 255, 255))
        frames.append(image)
    return frames


def make_highlights():
    W0, H0 = 900, 220
    frames = []
    cards = [
        ("01", "BUILD", "Full-stack applications"),
        ("02", "SOLVE", "DSA and C++"),
        ("03", "EXPLORE", "AI engineering"),
        ("04", "SHARE", "Open source"),
    ]
    for i in range(36):
        phase = i * math.tau / 36
        image = gradient(W0, H0, phase)
        draw = ImageDraw.Draw(image, "RGBA")
        draw.text((48, 22), "DEVELOPMENT JOURNEY", font=MEDIUM, fill=(222, 248, 255, 255))
        for idx, (number, title, text) in enumerate(cards):
            x = 48 + idx * 210
            y = 72 + int(math.sin(phase + idx * 0.8) * 4)
            alpha = 145 + int((math.sin(phase + idx) + 1) * 45)
            draw.rounded_rectangle((x, y, x + 194, y + 118), radius=18, fill=(8, 24, 48, 190), outline=(88, 210, 255, alpha), width=2)
            draw.text((x + 16, y + 12), number, font=SMALL_BOLD, fill=(96, 232, 255, 255))
            draw.text((x + 16, y + 43), title, font=MEDIUM, fill=(232, 248, 255, 255))
            draw.text((x + 16, y + 82), text, font=SMALL, fill=(159, 212, 230, 255))
        frames.append(image)
    return frames


def make_stack():
    W0, H0 = 900, 300
    frames = []
    labels = [
        ("C++", 74, 82), ("PYTHON", 220, 82), ("JAVA", 366, 82),
        ("HTML", 512, 82), ("CSS", 658, 82),
        ("JS", 74, 190), ("REACT", 220, 190), ("NEXT.JS", 366, 190),
        ("TAILWIND", 512, 190), ("GIT", 658, 190),
    ]
    for i in range(40):
        phase = i * math.tau / 40
        image = gradient(W0, H0, phase)
        draw = ImageDraw.Draw(image, "RGBA")
        draw.text((48, 25), "TECH STACK", font=MEDIUM, fill=(224, 248, 255, 255))
        for idx, (label, x, y) in enumerate(labels):
            bob = int(math.sin(phase + idx * 0.63) * 5)
            glow = 160 + int((math.sin(phase * 1.3 + idx) + 1) * 47)
            draw.rounded_rectangle((x, y + bob, x + 128, y + 52 + bob), radius=18, fill=(8, 31, 58, 210), outline=(93, 205 + idx % 3 * 12, 255, glow), width=2)
            bbox = draw.textbbox((0, 0), label, font=SMALL_BOLD)
            tw = bbox[2] - bbox[0]
            draw.text((x + (128 - tw) // 2, y + 15 + bob), label, font=SMALL_BOLD, fill=(220, 246, 255, 255))
        frames.append(image)
    return frames


def make_constellation():
    W0, H0 = 900, 420
    frames = []
    nodes = [
        ("SolarPole", 450, 84),
        ("LinkedIn Copilot", 190, 205),
        ("Integra.AI", 710, 205),
        ("PyCode Workbench", 260, 350),
        ("DevTrack", 640, 350),
    ]
    center = (450, 230)
    for i in range(48):
        phase = i * math.tau / 48
        image = gradient(W0, H0, phase)
        draw = ImageDraw.Draw(image, "RGBA")
        draw.text((48, 22), "PROJECT CONSTELLATION", font=MEDIUM, fill=(225, 248, 255, 255))
        draw.text((48, 56), "SELECTED PUBLIC REPOSITORIES", font=SMALL, fill=(115, 206, 226, 255))

        for idx, (_, x, y) in enumerate(nodes):
            fx = x + int(math.cos(phase + idx) * 4)
            fy = y + int(math.sin(phase + idx * 0.7) * 4)
            glowing_line(draw, [center, (fx, fy)], (76, 195, 255), 1)

        draw.ellipse((center[0] - 29, center[1] - 29, center[0] + 29, center[1] + 29), fill=(8, 55, 92, 255), outline=(125, 238, 255, 255), width=3)
        draw.text((424, 221), "IS", font=MEDIUM, fill=(232, 252, 255, 255))

        for idx, (name, x, y) in enumerate(nodes):
            fx = x + int(math.cos(phase + idx) * 4)
            fy = y + int(math.sin(phase + idx * 0.7) * 4)
            pulse = 12 + int((math.sin(phase * 2 + idx) + 1) * 3)
            draw.ellipse((fx - pulse, fy - pulse, fx + pulse, fy + pulse), fill=(82, 183, 224, 70), outline=(112, 232, 255, 170), width=2)
            draw.ellipse((fx - 5, fy - 5, fx + 5, fy + 5), fill=(220, 252, 255, 255))
            box_y = fy - 42 if fy > 300 else fy + 18
            bbox = draw.textbbox((0, 0), name, font=SMALL_BOLD)
            tw = bbox[2] - bbox[0]
            bx = max(8, min(W0 - tw - 24, fx - tw // 2 - 10))
            draw.rounded_rectangle((bx, box_y - 5, bx + tw + 20, box_y + 27), radius=10, fill=(5, 20, 44, 225), outline=(67, 180, 220, 170))
            draw.text((bx + 10, box_y), name, font=SMALL_BOLD, fill=(215, 244, 252, 255))
        frames.append(image)
    return frames


def make_contribution():
    W0, H0 = 900, 260
    frames = []
    random.seed(863)
    levels = [[random.choice([0, 1, 2, 3, 4]) for _ in range(18)] for _ in range(7)]
    colors = [(20, 43, 61, 255), (24, 92, 91, 255), (29, 139, 116, 255), (49, 188, 144, 255), (118, 224, 174, 255)]
    for i in range(40):
        phase = i * math.tau / 40
        image = gradient(W0, H0, phase)
        draw = ImageDraw.Draw(image, "RGBA")
        draw.text((48, 18), "CONTRIBUTION SIGNAL", font=MEDIUM, fill=(224, 248, 255, 255))
        x0, y0 = 48, 64
        for row in range(7):
            for col in range(18):
                x = x0 + col * 20
                y = y0 + row * 20
                level = levels[row][col]
                if (col + row + i // 3) % 23 == 0:
                    level = (level + 1) % 5
                draw.rounded_rectangle((x, y, x + 14, y + 14), radius=3, fill=colors[level])
        draw.rounded_rectangle((510, 62, 852, 218), radius=18, fill=(7, 27, 52, 180), outline=(80, 196, 225, 150), width=2)
        draw.text((535, 78), "LIVE ACTIVITY", font=SMALL_BOLD, fill=(105, 222, 245, 255))
        draw.text((535, 112), "38 PUBLIC REPOSITORIES", font=SMALL, fill=(220, 246, 255, 255))
        draw.text((535, 145), "3 FOLLOWERS  ·  1 FOLLOWING", font=SMALL, fill=(159, 210, 230, 255))
        pulse = int((math.sin(phase * 2) + 1) * 4)
        draw.ellipse((535 - pulse, 185 - pulse, 543 + pulse, 193 + pulse), fill=(98, 230, 192, 220))
        draw.text((554, 180), "BUILDING CONSISTENTLY", font=SMALL, fill=(195, 237, 224, 255))
        frames.append(image)
    return frames


def make_contact():
    W0, H0 = 900, 210
    frames = []
    for i in range(36):
        phase = i * math.tau / 36
        image = gradient(W0, H0, phase)
        draw = ImageDraw.Draw(image, "RGBA")
        drift = int(math.sin(phase) * 5)
        draw.text((52, 38 + drift), "LET'S BUILD", font=TITLE, fill=(220, 247, 255, 255), stroke_width=1, stroke_fill=(62, 176, 232, 255))
        draw.text((52, 98 + drift), "SOMETHING REMARKABLE", font=MEDIUM, fill=(126, 232, 236, 255))
        labels = ["GITHUB", "LINKEDIN", "PORTFOLIO"]
        for idx, label in enumerate(labels):
            x = 52 + idx * 210
            y = 152
            glow = 120 + int((math.sin(phase + idx) + 1) * 60)
            draw.rounded_rectangle((x, y, x + 190, y + 38), radius=19, fill=(8, 36, 62, 220), outline=(91, 210, 245, glow), width=2)
            bbox = draw.textbbox((0, 0), label, font=SMALL_BOLD)
            tw = bbox[2] - bbox[0]
            draw.text((x + (190 - tw) // 2, y + 9), label, font=SMALL_BOLD, fill=(225, 248, 255, 255))
        frames.append(image)
    return frames


def make_channel():
    W0, H0 = 900, 600
    frames = []
    for i in range(40):
        phase = i * math.tau / 40
        image = Image.new("RGB", (W0, H0), (13, 24, 47))
        draw = ImageDraw.Draw(image, "RGBA")
        for y in range(H0):
            glow = int(8 * (1 - y / H0))
            draw.line((0, y, W0, y), fill=(13 + glow, 24 + glow, 47 + glow, 255))

        draw.text((48, 32), "OPEN CHANNEL", font=SMALL_BOLD, fill=(91, 116, 154, 255))
        drift = int(math.sin(phase) * 3)
        draw.text((48, 78 + drift), "Build the next chapter", font=font(42), fill=(229, 238, 252, 255))

        rows = [
            ("GH", "GitHub", "@imtiazsarkar863", "https://github.com/imtiazsarkar863"),
            ("in", "LinkedIn", "@imtiaz-sarkar", "https://www.linkedin.com/in/imtiaz-sarkar-965538385/"),
            ("WWW", "Portfolio", "iamimtiaz.cv", "https://iamimtiaz.cv/"),
        ]
        y = 170
        for idx, (mark, label, handle, _) in enumerate(rows):
            row_y = y + idx * 82
            draw.rounded_rectangle((46, row_y - 8, 540, row_y + 58), radius=12, fill=(19, 33, 61, 210), outline=(42, 70, 112, 180), width=1)
            draw.rounded_rectangle((62, row_y + 5, 112, row_y + 38), radius=19, fill=(28, 43, 74, 255))
            bbox = draw.textbbox((0, 0), mark, font=SMALL_BOLD)
            tw = bbox[2] - bbox[0]
            draw.text((87 - tw // 2, row_y + 11), mark, font=SMALL_BOLD, fill=(126, 166, 215, 255))
            draw.text((130, row_y + 5), label, font=SMALL_BOLD, fill=(114, 145, 183, 255))
            draw.text((300, row_y + 5), handle, font=SMALL_BOLD, fill=(208, 220, 236, 255))

        cx, cy = 730, 205
        orbit = int(math.sin(phase) * 8)
        draw.ellipse((610 + orbit, 86 - orbit, 850 + orbit, 326 - orbit), outline=(55, 79, 126, 190), width=2)
        draw.ellipse((650, 126, 810, 286), outline=(38, 62, 105, 110), width=1)
        dot_x = cx + int(math.cos(phase) * 112)
        dot_y = cy + int(math.sin(phase) * 112)
        draw.ellipse((dot_x - 5, dot_y - 5, dot_x + 5, dot_y + 5), fill=(105, 168, 255, 180))

        draw.text((320, 485), "GitHub  ·  LinkedIn  ·  Portfolio", font=MEDIUM, fill=(83, 117, 160, 255))
        draw.text((48, 548), "Imtiaz Sarkar · WOW Profile generated with GitSkins", font=SMALL, fill=(150, 172, 202, 255))
        draw.text((790, 548), "gitskins.com", font=SMALL, fill=(69, 94, 133, 255))
        frames.append(image)
    return frames


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "--hero":
        save_gif(make_hero(), "hero-wow.gif", 70)
        return
    if len(sys.argv) > 1 and sys.argv[1] == "--channel":
        save_gif(make_channel(), "channel-wow.gif", 90)
        return
    save_gif(make_hero(), "hero-wow.gif", 70)
    save_gif(make_highlights(), "highlights-wow.gif", 100)
    save_gif(make_stack(), "stack-wow.gif", 90)
    save_gif(make_constellation(), "constellation-wow.gif", 90)
    save_gif(make_contribution(), "contribution-wow.gif", 100)
    save_gif(make_contact(), "contact-wow.gif", 100)
    save_gif(make_channel(), "channel-wow.gif", 90)


if __name__ == "__main__":
    main()
