"""Proper GSEB Board-Exam-Grade Vector Diagrams for all 16 Practicals (fpdf2)."""

from __future__ import annotations

from fpdf import FPDF


def _draw_battery(pdf: FPDF, cx: float, cy: float, label: str = "E") -> None:
    """Draw a standard horizontal cell/battery symbol centered at (cx, cy) spanning cx-4..cx+4."""
    pdf.set_line_width(0.45)
    pdf.line(cx - 2.5, cy - 4.5, cx - 2.5, cy + 4.5)  # long (+) plate
    pdf.set_line_width(0.95)
    pdf.line(cx + 2.5, cy - 2.3, cx + 2.5, cy + 2.3)  # short thick (-) plate
    pdf.set_line_width(0.45)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.text(cx - 6, cy - 3.5, "+")
    pdf.text(cx + 4, cy - 3.5, "-")
    pdf.set_xy(cx - 8, cy + 4.5)
    pdf.cell(16, 4, label, align="C")


def _draw_key(pdf: FPDF, cx: float, cy: float, label: str = "K") -> None:
    """Draw a standard plug key symbol spanning cx-6..cx+6."""
    pdf.set_fill_color(15, 23, 42)
    pdf.circle(cx - 5, cy, 0.9, style="F")
    pdf.circle(cx + 5, cy, 0.9, style="F")
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.set_xy(cx - 8, cy - 5.5)
    pdf.cell(16, 4, "( . )", align="C")
    pdf.set_xy(cx - 8, cy + 2.5)
    pdf.cell(16, 4, label, align="C")


def _draw_zigzag(pdf: FPDF, x1: float, x2: float, y: float, amp: float = 2.6) -> None:
    """Draw a clean horizontal zig-zag resistor from x1 to x2 at height y."""
    dx = (x2 - x1) / 8.0
    pts = [
        (x1, y),
        (x1 + dx, y - amp),
        (x1 + 2 * dx, y + amp),
        (x1 + 3 * dx, y - amp),
        (x1 + 4 * dx, y + amp),
        (x1 + 5 * dx, y - amp),
        (x1 + 6 * dx, y + amp),
        (x1 + 7 * dx, y - amp),
        (x2, y),
    ]
    for i in range(len(pts) - 1):
        pdf.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])


def draw_practical_diagram_by_num(
    pdf: FPDF, practical_number: int, x0: float, y0: float, w: float, h: float
) -> None:
    pdf.set_draw_color(14, 116, 144)
    pdf.set_fill_color(248, 250, 252)
    pdf.rect(x0, y0, w, h, style="DF")

    pdf.set_font("Helvetica", "B", 9)
    pdf.set_text_color(15, 23, 42)
    pdf.set_xy(x0 + 4, y0 + 2)
    pdf.set_draw_color(15, 23, 42)
    pdf.set_line_width(0.45)

    # Exp 2 & 3: 2-Gap Meter Bridge (Series / Parallel)
    if practical_number in (2, 3):
        is_series = practical_number == 2
        pdf.cell(
            w - 8,
            5,
            f"Circuit Diagram: Meter Bridge ({'Series R1 + R2' if is_series else 'Parallel R1 || R2'})",
            align="C",
        )
        lx, rx = x0 + 24, x0 + w - 24
        top_y, wire_y, bat_y = y0 + 27, y0 + 48, y0 + 12
        mid_x = (lx + rx) / 2

        # Top battery + key loop
        bat_cx = mid_x - 18
        key_cx = mid_x + 18
        pdf.line(lx, top_y, lx, bat_y)
        pdf.line(lx, bat_y, bat_cx - 2.5, bat_y)
        _draw_battery(pdf, bat_cx, bat_y, "E")
        pdf.line(bat_cx + 2.5, bat_y, key_cx - 5, bat_y)
        _draw_key(pdf, key_cx, bat_y, "K")
        pdf.line(key_cx + 5, bat_y, rx, bat_y)
        pdf.line(rx, bat_y, rx, top_y)

        # Thick copper strips with 2 distinct gaps
        pdf.set_line_width(1.3)
        pdf.line(lx, top_y, lx + 16, top_y)       # Left L-strip
        pdf.line(lx, top_y, lx, wire_y)
        pdf.line(lx + 46, top_y, rx - 46, top_y)  # Center strip
        pdf.line(rx - 16, top_y, rx, top_y)       # Right L-strip
        pdf.line(rx, top_y, rx, wire_y)
        pdf.set_line_width(0.45)

        # Left Gap: Resistance Box (R)
        pdf.set_fill_color(255, 255, 255)
        pdf.rect(lx + 16, top_y - 4.5, 30, 9, style="DF")
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_xy(lx + 16, top_y - 2.5)
        pdf.cell(30, 5, "R-Box (R)", align="C")

        # Right Gap: Series (R1+R2) or Parallel (R1||R2)
        gx1, gx2 = rx - 46, rx - 16
        if is_series:
            _draw_zigzag(pdf, gx1, gx1 + 13, top_y, 2.2)
            pdf.line(gx1 + 13, top_y, gx1 + 17, top_y)
            _draw_zigzag(pdf, gx1 + 17, gx2, top_y, 2.2)
            pdf.set_font("Helvetica", "B", 7)
            pdf.set_xy(gx1, top_y - 8)
            pdf.cell(30, 4, "R1 + R2 (Series)", align="C")
        else:
            pdf.line(gx1, top_y, gx1 + 4, top_y)
            pdf.line(gx1 + 4, top_y - 4, gx1 + 4, top_y + 4)
            pdf.line(gx2 - 4, top_y - 4, gx2 - 4, top_y + 4)
            pdf.line(gx2 - 4, top_y, gx2, top_y)
            _draw_zigzag(pdf, gx1 + 4, gx2 - 4, top_y - 4, 1.6)
            _draw_zigzag(pdf, gx1 + 4, gx2 - 4, top_y + 4, 1.6)
            pdf.set_font("Helvetica", "B", 7)
            pdf.set_xy(gx1, top_y - 10)
            pdf.cell(30, 4, "R1 || R2 (Parallel)", align="C")

        # 100 cm Constantan wire + Meter Scale
        pdf.set_line_width(0.6)
        pdf.line(lx, wire_y, rx, wire_y)
        pdf.set_line_width(0.35)
        pdf.set_fill_color(226, 232, 240)
        pdf.rect(lx, wire_y + 2, rx - lx, 5, style="DF")
        pdf.set_font("Helvetica", "", 6.5)
        for cm in (0, 20, 40, 60, 80, 100):
            tx = lx + (cm / 100.0) * (rx - lx)
            pdf.line(tx, wire_y + 2, tx, wire_y + 4)
            pdf.text(tx - 2, wire_y + 6.5, str(cm))

        # Binding post terminals A, B, C, D
        pdf.set_fill_color(15, 23, 42)
        for px, lbl in ((lx, "A"), (mid_x, "B"), (rx, "C")):
            pdf.circle(px, top_y, 1.1, style="F")
            pdf.set_font("Helvetica", "B", 7)
            pdf.text(px - 1.5, top_y - 2.2, lbl)

        # Galvanometer (G) + Jockey (J)
        g_y = top_y + 11
        pdf.line(mid_x, top_y, mid_x, g_y - 4)
        pdf.set_fill_color(255, 255, 255)
        pdf.circle(mid_x, g_y, 4, style="DF")
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_xy(mid_x - 4, g_y - 2)
        pdf.cell(8, 4, "G", align="C")
        j_x = mid_x + 16
        pdf.line(mid_x, g_y + 4, j_x, wire_y)
        pdf.set_fill_color(15, 23, 42)
        pdf.circle(j_x, wire_y, 1.0, style="F")
        pdf.set_font("Helvetica", "B", 7)
        pdf.text(j_x + 1.5, wire_y - 1.5, "J (Jockey)")
        pdf.text((lx + j_x) / 2 - 4, wire_y - 1.5, "l cm")
        pdf.text((j_x + rx) / 2 - 8, wire_y - 1.5, "(100-l) cm")
        return

    # Exp 4, 5, 6: Galvanometer Experiments
    if practical_number in (4, 5, 6):
        titles = {
            4: "Circuit Diagram: Galvanometer Resistance (Half-Deflection)",
            5: "Circuit Diagram: Conversion of Galvanometer into Ammeter",
            6: "Circuit Diagram: Conversion of Galvanometer into Voltmeter",
        }
        pdf.cell(w - 8, 5, titles[practical_number], align="C")
        lx, rx = x0 + 36, x0 + w - 36
        ty, by = y0 + 16, y0 + h - 13
        mid_x = (lx + rx) / 2

        # Outer loop
        pdf.line(lx, ty, mid_x - 16, ty)
        _draw_zigzag(pdf, mid_x - 16, mid_x + 16, ty, 2.5)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_xy(mid_x - 22, ty - 7.5)
        pdf.cell(44, 4, "High R-Box (R)" if practical_number == 4 else "Rheostat / Load", align="C")
        pdf.line(mid_x + 16, ty, rx, ty)
        pdf.line(rx, ty, rx, by)
        pdf.line(lx, ty, lx, by)

        # Bottom battery + Key K1
        pdf.line(lx, by, mid_x - 18, by)
        _draw_battery(pdf, mid_x - 15.5, by, "E")
        pdf.line(mid_x - 13, by, mid_x + 12, by)
        _draw_key(pdf, mid_x + 17, by, "K1")
        pdf.line(mid_x + 22, by, rx, by)

        # Galvanometer on left branch
        gy = (ty + by) / 2
        pdf.set_fill_color(255, 255, 255)
        pdf.circle(lx, gy, 5, style="DF")
        pdf.set_font("Helvetica", "B", 8)
        pdf.set_xy(lx - 5, gy - 2.5)
        pdf.cell(10, 5, "G", align="C")

        # Shunt / Series branch
        pdf.line(lx, gy - 9, lx + 34, gy - 9)
        pdf.line(lx + 34, gy - 9, lx + 34, gy + 9)
        pdf.line(lx, gy + 9, lx + 34, gy + 9)
        _draw_zigzag(pdf, lx + 8, lx + 26, gy - 9, 2.0)
        _draw_key(pdf, lx + 17, gy + 9, "K2")
        pdf.set_font("Helvetica", "B", 7)
        pdf.text(lx + 36, gy + 1, "Shunt S" if practical_number != 6 else "Series R & Std V")
        return

    # Exp 7: Sonometer
    if practical_number == 7:
        pdf.cell(w - 8, 5, "Diagram: AC Frequency using Sonometer & Electromagnet", align="C")
        bx1, bx2 = x0 + 25, x0 + w - 45
        by = y0 + 34
        pdf.set_fill_color(226, 232, 240)
        pdf.rect(bx1, by, bx2 - bx1, 14, style="DF")
        # Bridges A & B
        ax, bx = bx1 + 22, bx2 - 22
        pdf.line(ax - 3, by, ax, by - 6)
        pdf.line(ax + 3, by, ax, by - 6)
        pdf.line(bx - 3, by, bx, by - 6)
        pdf.line(bx + 3, by, bx, by - 6)
        # Vibrating string standing wave
        mid = (ax + bx) / 2
        pdf.line(bx1 + 4, by - 6, ax, by - 6)
        pdf.line(bx, by - 6, bx2 + 12, by - 6)
        pdf.line(ax, by - 6, mid, by - 11)
        pdf.line(mid, by - 11, bx, by - 6)
        pdf.line(ax, by - 6, mid, by - 1)
        pdf.line(mid, by - 1, bx, by - 6)
        # Electromagnet
        pdf.set_fill_color(255, 255, 255)
        pdf.rect(mid - 12, y0 + 10, 24, 9, style="DF")
        pdf.set_font("Helvetica", "B", 7)
        pdf.set_xy(mid - 12, y0 + 12)
        pdf.cell(24, 5, "AC Magnet", align="C")
        # Pulley & Mass
        px = bx2 + 12
        pdf.circle(px, by - 3, 4, style="DF")
        pdf.line(px + 4, by - 3, px + 4, by + 13)
        pdf.rect(px - 1, by + 13, 10, 8, style="DF")
        pdf.text(px + 1, by + 19, "Mg")
        pdf.text(mid - 8, by + 9, "Length L")
        return

    # Exp 15 & 16: P-N Junction Diode
    if practical_number in (15, 16):
        is_fwd = practical_number == 15
        pdf.cell(w - 8, 5, f"Circuit Diagram: P-N Junction Diode ({'Forward Bias' if is_fwd else 'Reverse Bias'})", align="C")
        lx, rx = x0 + 36, x0 + w - 36
        ty, by = y0 + 16, y0 + h - 13
        mid_x = (lx + rx) / 2

        pdf.line(lx, ty, mid_x - 8, ty)
        pdf.line(mid_x + 8, ty, rx, ty)
        # Diode triangle + bar
        pdf.set_fill_color(15, 23, 42)
        if is_fwd:
            pdf.line(mid_x - 6, ty - 4, mid_x - 6, ty + 4)
            pdf.line(mid_x - 6, ty - 4, mid_x + 4, ty)
            pdf.line(mid_x - 6, ty + 4, mid_x + 4, ty)
            pdf.line(mid_x + 4, ty - 4, mid_x + 4, ty + 4)
        else:
            pdf.line(mid_x + 6, ty - 4, mid_x + 6, ty + 4)
            pdf.line(mid_x + 6, ty - 4, mid_x - 4, ty)
            pdf.line(mid_x + 6, ty + 4, mid_x - 4, ty)
            pdf.line(mid_x - 4, ty - 4, mid_x - 4, ty + 4)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.set_xy(mid_x - 14, ty - 9)
        pdf.cell(28, 4, "P-N Diode", align="C")

        # Voltmeter in parallel
        vy = ty + 15
        pdf.line(mid_x - 20, ty, mid_x - 20, vy)
        pdf.line(mid_x + 20, ty, mid_x + 20, vy)
        pdf.line(mid_x - 20, vy, mid_x - 4.5, vy)
        pdf.line(mid_x + 4.5, vy, mid_x + 20, vy)
        pdf.set_fill_color(255, 255, 255)
        pdf.circle(mid_x, vy, 4.5, style="DF")
        pdf.set_xy(mid_x - 4.5, vy - 2)
        pdf.cell(9, 4, "V", align="C")

        # Milliammeter / Microammeter on left
        pdf.line(lx, ty, lx, by)
        pdf.line(rx, ty, rx, by)
        pdf.circle(lx, (ty + by) / 2, 4.5, style="DF")
        pdf.set_xy(lx - 4.5, (ty + by) / 2 - 2)
        pdf.cell(9, 4, "mA" if is_fwd else "uA", align="C")

        # Variable DC Supply at bottom
        pdf.line(lx, by, mid_x - 3, by)
        _draw_battery(pdf, mid_x, by, "DC Supply")
        pdf.line(mid_x + 3, by, rx, by)
        return

    # Exp 12: Prism
    if practical_number == 12:
        pdf.cell(w - 8, 5, "Ray Diagram: Refraction through Glass Prism (A = 60 deg)", align="C")
        px, py = x0 + w / 2, y0 + 13
        pdf.line(px, py, px - 24, py + 38)
        pdf.line(px, py, px + 24, py + 38)
        pdf.line(px - 24, py + 38, px + 24, py + 38)
        pdf.line(px - 45, py + 28, px - 12, py + 19)
        pdf.line(px - 12, py + 19, px + 12, py + 19)
        pdf.line(px + 12, py + 19, px + 45, py + 28)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.text(px - 2, py + 9, "A")
        pdf.text(px - 36, py + 23, "i")
        pdf.text(px + 32, py + 23, "e")
        return

    # Exp 13: Travelling Microscope Glass Slab
    if practical_number == 13:
        pdf.cell(w - 8, 5, "Ray Diagram: Apparent Depth in Glass Slab", align="C")
        sx1, sx2 = x0 + 55, x0 + w - 55
        sy1, sy2 = y0 + 24, y0 + 46
        pdf.set_fill_color(224, 242, 254)
        pdf.rect(sx1, sy1, sx2 - sx1, sy2 - sy1, style="DF")
        mid = (sx1 + sx2) / 2
        pdf.line(mid, sy2, mid - 12, sy1)
        pdf.line(mid - 12, sy1, mid - 18, y0 + 12)
        pdf.line(mid, sy2, mid + 12, sy1)
        pdf.line(mid + 12, sy1, mid + 18, y0 + 12)
        pdf.set_font("Helvetica", "B", 7.5)
        pdf.text(mid - 12, sy2 + 5, "Cross Mark (R1)")
        pdf.text(mid + 16, sy1 + 10, "Apparent (R2)")
        pdf.text(sx2 + 4, sy1 + 3, "Top (R3)")
        return

    # Exp 8, 9, 10, 11, 14: Mirror / Lens Optical Bench Ray Diagram
    pdf.cell(w - 8, 5, "Ray Diagram: Optical Bench Setup (u & v)", align="C")
    cy = y0 + h / 2 + 3
    mid_x = x0 + w / 2
    pdf.line(x0 + 22, cy, x0 + w - 22, cy)
    if practical_number in (8, 10):
        pdf.line(mid_x, cy - 16, mid_x, cy + 16)
        pdf.line(mid_x, cy - 16, mid_x + 3, cy - 16)
        pdf.line(mid_x, cy + 16, mid_x + 3, cy + 16)
    else:
        pdf.ellipse(mid_x - 3, cy - 16, 6, 32)
    obj_x = x0 + 44
    img_x = x0 + w - 44 if practical_number != 8 else x0 + 70
    pdf.line(obj_x, cy, obj_x, cy - 11)
    pdf.line(obj_x, cy - 11, mid_x, cy - 11)
    pdf.line(mid_x, cy - 11, img_x, cy + 11)
    pdf.line(obj_x, cy - 11, img_x, cy + 11)
    pdf.line(img_x, cy, img_x, cy + 11)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.text(obj_x - 8, cy + 6, "Object (u)")
    pdf.text(img_x - 8, cy - 3, "Image (v)")
