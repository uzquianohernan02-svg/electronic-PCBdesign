"""Engineering Specification Rev 5 (Final issue) for the 24 V WS2815 architectural LED system.

All voltage-drop tables are computed here from the conductor resistances, so the numbers stay consistent.
Usage: python gen_spec_rev5.py <out.pdf>
"""
import sys
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether)
from reportlab.graphics.shapes import Drawing, Rect, Line, String, Circle

OUT = sys.argv[1]
DATE = "November 17, 2026"
TITLE = "Engineering Specification, Rev 5 (FINAL, issued for use)"

ss = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=16, spaceAfter=4, leading=19)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11.5, spaceAfter=3, spaceBefore=9,
                    textColor=colors.HexColor("#1F3A5F"))
BD = ParagraphStyle("b", parent=ss["Normal"], fontSize=8.8, leading=11.6, spaceAfter=3)
BL = ParagraphStyle("bl", parent=BD, leftIndent=10, bulletIndent=2)
SM = ParagraphStyle("s", parent=ss["Normal"], fontSize=7.6, leading=9.4)
HD = ParagraphStyle("hd", parent=SM, fontName="Helvetica-Bold", textColor=colors.white)
NOTE = ParagraphStyle("n", parent=SM, textColor=colors.HexColor("#444444"), spaceAfter=4)
NAVY = colors.HexColor("#1F3A5F")
GRN, YEL, RED = colors.HexColor("#D9F0D9"), colors.HexColor("#FFF2C2"), colors.HexColor("#F8D3D0")
NEW = colors.HexColor("#E4EEFA")
WARN = colors.HexColor("#FDF0DC")

# ------------------------------------------------------------------ engineering numbers
R1000 = {"16 AWG": 4.02, "14 AWG": 2.53, "12 AWG": 1.59, "10 AWG": 1.00, "8 AWG": 0.628, "6 AWG": 0.395}
ALPHA = 0.00393
HOT = 1 + ALPHA * 40          # 60 C conductor vs 20 C
V24, I_SEG, I_12, I_RUN = 24.0, 2.5, 5.0, 10.0
VD24, VD12 = 0.05 * 24, 0.05 * 12


def drop(awg, ft, amps, hot=False):
    return 2 * ft * R1000[awg] / 1000 * amps * (HOT if hot else 1)


def lmax(awg, amps, vlim, hot=False):
    return vlim / (2 * amps * R1000[awg] / 1000 * (HOT if hot else 1))


def P(t, s=BD):
    return Paragraph(t, s)


def B(t):
    return Paragraph(t, BL, bulletText="•")


def tbl(rows, widths, shade=None, newrows=()):
    data = [[Paragraph(str(c), HD if i == 0 else SM) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1)
    st = [("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#9AA5B1")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("BACKGROUND", (0, 0), (-1, 0), NAVY), ("TOPPADDING", (0, 0), (-1, -1), 2.2),
          ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2)]
    for i in range(1, len(rows)):
        if i % 2 == 0:
            st.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#F1F4F7")))
    for r in newrows:
        st.append(("BACKGROUND", (0, r), (-1, r), NEW))
    for (c, r, col) in (shade or []):
        st.append(("BACKGROUND", (c, r), (c, r), col))
    t.setStyle(TableStyle(st))
    return t


def colour_pct(p):
    return GRN if p <= 5.0 else (YEL if p <= 10.0 else RED)


def colour_len(ft, good=150, ok=100):
    return GRN if ft >= good else (YEL if ft >= ok else RED)


W = letter[0] - 36 * mm

# ------------------------------------------------------------------ one-line diagram
def one_line():
    d = Drawing(W, 205)
    navy, red, org, blu, grey = NAVY, colors.HexColor("#C0392B"), colors.HexColor("#E67E22"), \
        colors.HexColor("#2E6FB7"), colors.HexColor("#555555")
    # PSU enclosure
    d.add(Rect(4, 40, 110, 158, strokeColor=navy, fillColor=colors.HexColor("#F3F6FA"), strokeWidth=1))
    d.add(String(8, 188, "Driver enclosure (outside attic,", fontSize=6.5, fillColor=navy))
    d.add(String(8, 180, "50 C max ambient), 120 V AC, 20 A", fontSize=6.5, fillColor=navy))
    ys = [160, 135, 110, 85]
    for i, y in enumerate(ys):
        d.add(Rect(10, y - 8, 70, 18, strokeColor=navy, fillColor=colors.white))
        d.add(String(13, y - 2, "HLG-100H-24 #%d" % (i + 1), fontSize=6.2))
        d.add(String(83, y + 3, "Class 2", fontSize=5.2, fillColor=grey))
    d.add(Rect(10, 46, 70, 22, strokeColor=blu, fillColor=colors.white))
    d.add(String(13, 59, "Controller + RS-485", fontSize=6.2))
    d.add(String(13, 50, "TX (5 V data out)", fontSize=6.2))
    # segments
    x0, segw = 170, (W - 180) / 4
    for i in range(4):
        sx = x0 + i * segw
        mid = sx + segw / 2
        # strip
        d.add(Rect(sx + 4, 14, segw - 8, 8, strokeColor=grey, fillColor=colors.HexColor("#FBEED9")))
        d.add(String(sx + 6, 6, "Segment %d: ~37.5 ft," % (i + 1), fontSize=5.3))
        d.add(String(sx + 6, 0, "180 px, 5 A @ 12 V", fontSize=5.3))
        # node board
        d.add(Rect(mid - 24, 44, 48, 34, strokeColor=navy, fillColor=colors.white, strokeWidth=1))
        d.add(String(mid - 20, 68, "SNB-1 #%d" % (i + 1), fontSize=6.3, fillColor=navy))
        d.add(String(mid - 20, 59, "4 A T, 24->12 V", fontSize=5.3))
        if i == 0:
            d.add(String(mid - 20, 49, "+ RS-485 RX", fontSize=5.3, fillColor=blu))
        # 12 V injection: 4 points per segment
        pts = [sx + 4 + k * (segw - 8) / 3 for k in range(4)]
        for k, px in enumerate(pts):
            src = mid - 12 if k < 2 else mid + 12
            d.add(Line(src, 44, px, 22, strokeColor=org, strokeWidth=1.1))
            d.add(Circle(px, 22, 1.6, fillColor=org, strokeColor=org))
        # 24 V feed from driver i
        y = ys[i]
        d.add(Line(80, y, 120 + i * 9, y, strokeColor=red, strokeWidth=1.3))
        d.add(Line(120 + i * 9, y, mid, y, strokeColor=red, strokeWidth=1.3))
        d.add(Line(mid, y, mid, 78, strokeColor=red, strokeWidth=1.3))
        if i > 0:
            d.add(Line(sx + 4, 12, sx + 4, 24, strokeColor=red, strokeWidth=1.2))
            d.add(String(sx - 4, 26, "V+ cut", fontSize=5, fillColor=red))
    # data
    d.add(Line(80, 54, x0 + segw / 2 - 24, 54, strokeColor=blu, strokeWidth=1, strokeDashArray=[3, 2]))
    d.add(String(84, 44, "Cat5e: A/B pair + GND pair", fontSize=5.5, fillColor=blu))
    feeds = ["14/2 or 16/2 (<= 50 ft)", "14/2 (50-90 ft)", "12/2 (90-130 ft)", "12/2; 10/2 hot > 130 ft"]
    for i, y in enumerate(ys):
        d.add(String(x0 + i * segw + segw / 2 - 4, y + 2, feeds[i], fontSize=5.3, fillColor=red, textAnchor="end"))
    d.add(String(x0 - 40, 198, "Red: 24 V Class 2 feed, one driver per segment.  Orange: 12 V injection points from SNB-1 J3/J4.", fontSize=5.8, fillColor=grey))
    d.add(String(x0 - 40, 190, "Blue dashed: RS-485 data to node 1.  GND continuous along the run; V+ cut at segment boundaries.", fontSize=5.8, fillColor=grey))
    return d


# ------------------------------------------------------------------ document
def footer(c, d):
    c.saveState()
    c.setFont("Helvetica", 6.8)
    c.setFillColor(colors.HexColor("#555555"))
    c.drawString(18 * mm, 10 * mm, "Permanent Architectural LED Lighting Systems - " + TITLE + " - not PE-stamped")
    c.drawRightString(letter[0] - 18 * mm, 10 * mm, "Page %d" % d.page)
    c.restoreState()


def build():
    s = []
    s.append(P("Engineering Assessment and Recommended Specification", H1))
    s.append(P("<b>Permanent Architectural LED Lighting Systems: 24 V DC, 10 A, 150 ft, WS2815</b><br/>"
               "REVISION 5: FINAL, ISSUED FOR USE (supersedes Rev 4) | Code reference: 2023 NEC | " + DATE, BD))
    st = Table([[P("<b>Status.</b> Rev 5 is the Final issue. It closes the 16 open items of Rev 4 Section 11 using the "
                   "engineer's assumptions of November 13, 2026. The client did not answer them and later delegated "
                   "engineering decisions to the engineer. Each closed item can still be overridden by the client "
                   "through a Rev 6. Three <b>procurement hold points</b> (Section 11) must be cleared before parts are "
                   "bought or installed. The main one is the UL Product iQ confirmation, which could not be done "
                   "without a UL account. This is a technical report, not PE-stamped (approved assumption 11). "
                   "Calculations use nominal copper resistance (temperature coefficient 0.00393/C).", SM)]],
               colWidths=[W])
    st.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), WARN),
                            ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#D08A2E"))]))
    s += [st, Spacer(1, 4)]
    s.append(P("<b>What changed in Rev 5:</b> (1) all Rev 4 open items closed (Section 2); (2) 36 V option removed, 24 V "
               "only; (3) the per-segment converter is now the SNB-1 Segment Node Board, which combines fuse, reverse-"
               "polarity protection, 24-to-12 V buck (12 V / 6 A) and, on node 1, the RS-485 receiver (Section 7); "
               "(4) riser-rated cable (CL3R/CMR) for all interior and attic runs; (5) 12 V injection rule fixed: "
               "both ends of each segment and at most every 16 ft; (6) driver enclosure located outside the attic by "
               "default; (7) per-run bill of materials and installation/commissioning checklist added (Sections 9, 10). "
               "New or changed rows are shaded blue.", BD))

    # 1 summary
    s.append(P("1. Specification Summary", H2))
    for t in [
        "<b>System voltage: 24 V DC in all locations.</b> 36 V is withdrawn. Under Class 2 it gives no current "
        "advantage (about 2.7 A per output), it is limited to dry locations by NEC 411.3, and no compatible converter exists.",
        "<b>Power: each 10 A run = 4 segments x 2.5 A</b>, each fed by its own Mean Well HLG-100H-24 Class 2 driver "
        "(60 W on a 96 W driver, 62.5 % load). Class 2 outputs are never paralleled; V+ is cut between segments.",
        "<b>24 V feeds (5 % = 1.2 V):</b> 14/2 up to 90 ft, 12/2 up to 150 ft (20 C); hot attic or direct sun: "
        "12/2 up to 130 ft, 10/2 beyond. Interior/attic cable CL3R or CMR, 75 C or higher.",
        "<b>Per segment: one SNB-1 node board</b> in an IP67 box, at the middle of the segment. Its two 12 V outputs "
        "inject at both ends of the segment and at most every 16 ft (four points on a 37.5 ft segment), 14 AWG minimum.",
        "<b>Data:</b> controller within 15 ft of the first pixel: direct 5 V data. Otherwise RS-485 over outdoor "
        "shielded Cat5e to the SNB-1 node 1 receiver (vendor extender as alternate). One controller output per run "
        "(720 pixels, about 45 fps; 30 fps required).",
        "<b>Protection:</b> 4 A time-delay fuse (DC >= 32 V) at each converter input, on the SNB-1 (F1).",
    ]:
        s.append(B(t))

    # 2 design basis + closed items
    s.append(P("2. Design Basis and Closure of Rev 4 Open Items", H2))
    s.append(P("Approved design basis (unchanged from Rev 4 except item 0): 0. 24 V DC only (Rev 5); 1. 10 A is total "
               "run current, split over 4 Class 2 outputs; 2. UL-listed Class 2 single-output IP67 drivers; 3. WS2815 "
               "(12 V) with local conversion; 4. 5 V data within 15 ft, RS-485 beyond; 5. 150 ft one way, full load at "
               "the end; 6. 5 % maximum drop (24 V and 12 V sides); 7. up to 12 AWG preferred; 8. remain Class 2; "
               "9. worst case: exposed, 60 C attic, no conduit; 10. US sources, 500/1,000 ft spools; 11. technical "
               "report, no PE stamp.", BD))
    closed = [
        ["#", "Rev 4 open item", "Final decision (Rev 5)", "Basis"],
        ["1", "Pixel count and power", "0.3 W/pixel full white; 720 pixels per 10 A run (180 per segment)",
         "WS2815 about 18 W/m at 60 px/m. Verify on 1 m of the purchased strip (commissioning C3)"],
        ["2", "Strip injection interval", "12 V at both ends of each segment and at most every 16 ft (5 m); "
         "supplier interval if shorter", "5 m is the usual 12 V strip feed limit"],
        ["3", "5 % on the 12 V side", "Accepted: 0.6 V", "WS2815 operates well below 11.4 V"],
        ["4", "Frame rate", "30 fps minimum; one controller output per run", "720 px x 30 us = 21.6 ms (46 fps)"],
        ["5", "WS2815 or 24 V-native IC", "Keep WS2815 with SNB-1 converters. 24 V-native IC recommended for the "
         "next product generation", "Approved assumption 3"],
        ["6", "Unlisted converters", "Accepted as interim, flagged as inspection risk (NEC 411.4). SNB-1 is "
         "unlisted; see Section 7.3 for the listing path", "AHJ has final authority"],
        ["7", "36 V option", "Removed", "See Section 1"],
        ["8", "Runs between floors", "Assume yes: CL3R/CMR for all interior and attic runs",
         "Low-cost worst case; Primus 14/2 CL3 is outdoor-only"],
        ["9", "Driver enclosure location", "Outside the attic, 50 C maximum ambient. In an attic only in a vented "
         "metal enclosure with installer Tc check", "HLG derates above about 50 C"],
        ["10", "Converter-input fuse", "4 A time-delay, DC >= 32 V (SNB-1 F1)", "2.5 A = 62.5 % of rating"],
        ["11", "AC supply", "120 V AC, dedicated 20 A breaker per driver enclosure; check HLG 'units per breaker'",
         "Inrush governs"],
        ["12", "Single-driver failure", "Common AC switching of all 4 drivers is sufficient; strip must have DI "
         "series resistors", "Residual risk low"],
        ["13", "PE stamp", "Not stamped; PE review only if the permit requires it", "AHJ-dependent"],
        ["14", "UL Product iQ checks", "Engineer could not complete (no UL account): hold point H1 (Section 11)",
         "Distributor data only"],
        ["15", "Distributors and quantities", "Drivers: TRC Electronics, Bravo Electro, Digi-Key, Mouser. Cable: "
         "Primus, Wire & Cable Your Way, Home Depot Pro. Quote at 1, 10 and 50 runs", "-"],
        ["16", "Relax 24 V 5 % criterion", "No; keep 5 %", "Margin for 60 C attics"],
    ]
    s.append(tbl(closed, [8 * mm, 34 * mm, 82 * mm, W - 124 * mm], newrows=range(1, 17)))

    # 3 code basis
    s.append(P("3. Circuit Classification and Code Basis (2023 NEC)", H2))
    s.append(tbl([
        ["Topic", "Requirement", "Application"],
        ["Class 2 limit (Ch. 9 Table 11(B))", "100 VA; above 20 V current limited to 100/Vmax",
         "At 24 V: 4.2 A; at 27 V: 3.7 A, both above the 2.5 A load. Do not adjust drivers above 27 V. A single "
         "10 A output cannot be Class 2"],
        ["Low-voltage lighting (Art. 411, 411.3)", "Dry 60 V DC; wet contact likely 30 V DC",
         "24 V compliant in all locations"],
        ["Listing (411.4)", "Listed system, or assembled from listed parts", "Drivers listed; SNB-1 and strip "
         "listing per Section 7.3 and hold H2"],
        ["Class 2 outputs", "Each listed output is a separate Class 2 circuit; never parallel", "One driver per "
         "segment; V+ isolated between segments"],
        ["Class 2 cables (Art. 725 / 722)", "CL2/CL3 (R, P) or CM substitutes, listed for the location",
         "CL3R/CMR interior and attic; sunlight-resistant wet-rated CL3 direct-burial outdoors"],
        ["Grounding", "Class 2 DC not required to be earthed", "DC not bonded to earth (SNB-1 mounting holes "
         "isolated); driver enclosures grounded on the AC side"],
    ], [38 * mm, 52 * mm, W - 90 * mm], newrows=[3]))
    s.append(P("Section numbers are cited from secondary summaries of the 2023 edition; confirm against NFPA 70 and "
               "local amendments (hold H3).", NOTE))

    # 4 single feed
    s.append(P("4. Voltage Drop: Single 10 A Feed over 150 ft (why one feed fails)", H2))
    rows = [["Gauge", "Ohm/1000 ft", "Drop @20 C", "% of 24 V", "Drop @60 C", "% of 24 V hot"]]
    sh = []
    for i, g in enumerate(R1000, 1):
        a, b = drop(g, 150, I_RUN), drop(g, 150, I_RUN, True)
        rows.append([g, "%.3f" % R1000[g], "%.2f V" % a, "%.1f %%" % (a / 24 * 100), "%.2f V" % b,
                     "%.1f %%" % (b / 24 * 100)])
        sh += [(3, i, colour_pct(a / 24 * 100)), (5, i, colour_pct(b / 24 * 100))]
    s.append(tbl(rows, [W / 6] * 6, shade=sh))
    s.append(P("Round trip 300 ft. Green <= 5 %, yellow <= 10 %, red > 10 %. Only 6 AWG meets 5 % (at 20 C): the load "
               "must be split. 16/3 and 16/4 must never be used as a 10 A feeder.", NOTE))

    # 5 distribution
    s.append(P("5. Power Distribution (24 V side)", H2))
    rows = [["Per-feed 2.5 A, 5 % (1.2 V)", "16 AWG", "14 AWG", "12 AWG", "10 AWG"]]
    sh = []
    for r, hot in enumerate([False, True], 1):
        row = ["24 V, conductor %s" % ("60 C" if hot else "20 C")]
        for c, g in enumerate(["16 AWG", "14 AWG", "12 AWG", "10 AWG"], 1):
            L = lmax(g, I_SEG, VD24, hot)
            row.append("%d ft" % int(L))
            sh.append((c, r, colour_len(L)))
        rows.append(row)
    s.append(tbl(rows, [W * 0.32] + [W * 0.17] * 4, shade=sh))
    s.append(P("Maximum one-way feed length. Green reaches 150 ft; yellow 100-149 ft; red under 100 ft.", NOTE))
    s.append(tbl([
        ["Feed length (driver to SNB-1)", "Normal locations", "Hot attic / direct sun (60 C)"],
        ["Up to 50 ft", "16/2 or 14/2 (16/4 power + data only if controller within 15 ft of first pixel)", "14/2"],
        ["50 to 90 ft", "14/2", "14/2 up to 80 ft, otherwise 12/2"],
        ["90 to 150 ft", "12/2", "12/2 up to 130 ft, otherwise 10/2"],
    ], [45 * mm, 75 * mm, W - 120 * mm]))
    s.append(Spacer(1, 4))
    s.append(KeepTogether([P("<b>Typical 10 A run, 150 ft (Rev 5):</b>", BD), one_line()]))
    for t in [
        "V+ is cut between segments on both 24 V and 12 V sides. GND is continuous along the run and common to all "
        "drivers and SNB-1 boards (non-isolated buck), so data keeps one reference. Feed calculations assume the full "
        "segment current returns in its own feed (conservative).",
        "All 4 drivers are switched together from one switched AC circuit (120 V, dedicated 20 A breaker).",
        "Outdoor connections: IP67/IP68 connectors or gel-filled splices in listed wet-location enclosures, with drip "
        "loops; enclosure cable entries through IP68 glands, facing down.",
        "Limitations: 4 drivers, 4 feeds and 4 node boards per 10 A run; segment boundaries must follow the LED layout.",
    ]:
        s.append(B(t))

    # 5A 12 V side
    s.append(P("5A. 12 V Segment Side", H2))
    rows = [["12 V conductor (5 A, 0.6 V)", "Max one way @20 C", "Max one way @60 C", "Drop over 10 ft @20 C"]]
    sh = []
    for r, g in enumerate(["16 AWG", "14 AWG", "12 AWG"], 1):
        a, b = lmax(g, I_12, VD12), lmax(g, I_12, VD12, True)
        d10 = drop(g, 10, I_12)
        rows.append([g, "%d ft" % int(a), "%d ft" % int(b), "%.2f V (%.1f %%)" % (d10, d10 / 12 * 100)])
        sh += [(1, r, colour_len(a, 25, 15)), (2, r, colour_len(b, 25, 15))]
    s.append(tbl(rows, [W * 0.31, W * 0.23, W * 0.23, W * 0.23], shade=sh))
    half = drop("14 AWG", 19, I_12 / 2, True)
    s.append(P("Full segment load at the end of the cable (conservative). Green >= 25 ft, yellow 15-24 ft, red < 15 ft.",
               NOTE))
    for t in [
        "<b>Rev 5 rule:</b> mount the SNB-1 at the middle of its segment. J3 feeds the first two injection points "
        "(segment start and 1/3), J4 the last two (2/3 and end); 14 AWG, each 12 V lead at most 20 ft. With half the "
        "segment current per output, a 19 ft 14 AWG lead at 60 C drops %.2f V, inside 0.6 V." % half,
        "Strip copper between injection points (at most 12.5 ft at about 1.25 A) must be confirmed against the "
        "supplier's trace resistance (commissioning check C4: measure 11.4 V minimum at the farthest pixel at full white).",
    ]:
        s.append(B(t))

    # 6 thermal
    s.append(P("6. Current-Carrying Capacity and Temperature", H2))
    for t in [
        "At 2.5 A (24 V) and 5 A (12 V) every candidate gauge is far inside its thermal rating; gauge is set by voltage "
        "drop. Cable loss per 150 ft feed at 2.5 A: 14 AWG %.1f W, 12 AWG %.1f W, 10 AWG %.1f W."
        % tuple(drop(g, 150, I_SEG) * I_SEG for g in ["14 AWG", "12 AWG", "10 AWG"]),
        "Cable rating: 75 C or higher for attics. 60 C landscape cable is for outdoor/underground use only.",
        "Driver enclosure: 4 drivers at 60 W dissipate about 20 W. Default location outside the attic, 50 C maximum "
        "ambient; in an attic only in a vented metal enclosure with the Tc point checked at full load (commissioning C6).",
        "SNB-1: about 2 W loss at 12 V / 5 A (96-97 % efficient). In a closed IP67 box in 60 C ambient the board "
        "must keep L1, Q2, Q3 and U1 below 105 C; this is the thermal bench test of the SNB-1 design package, Sec. 10.",
    ]:
        s.append(B(t))

    # 7 WS2815 and SNB-1
    s.append(P("7. WS2815 Data and Power Integration: SNB-1 Segment Node Board", H2))
    s.append(P("7.1 Converter. The commercial IP67 converters of Rev 4 are unlisted and none was found from a US "
               "source. Rev 5 specifies the SNB-1, designed for this system (design package "
               "<i>SNB-1_Segment_Node_Board_Design.pdf</i>, Rev B):", BD))
    s.append(tbl([
        ["Parameter", "SNB-1 Rev B"],
        ["Input", "24 V Class 2 (operating 18-30 V; UVLO off at 16 V); 60 V-rated stage, SMBJ33A clamp, damped for "
         "150 ft hot-plug"],
        ["Output", "12.0 V, 6 A continuous (6.2 A minimum current limit); two outputs J3/J4"],
        ["Protection", "4 A T 5x20 mm fuse (field-replaceable), P-MOSFET reverse polarity, current limit, soft start"],
        ["Data (node 1 only)", "TI THVD1450 RS-485 receiver, SM712 TVS, 120 Ohm termination jumper JP1, BI selector "
         "JP2 (default BI = GND), output J5 (DI/BI/GND)"],
        ["Board", "125 x 85 mm, 2 layers, 2 oz Cu; KiCad 10 ERC/DRC 0 errors / 0 warnings; Gerbers, BOM and "
         "pick-and-place per variant in pcb/fab"],
        ["Enclosure", "UV-stabilized polycarbonate IP67 box, internal at least 130 x 90 x 45 mm, IP68 cable glands, "
         "mounted shaded, glands facing down"],
        ["Variants", "node1 (with receiver): 1 per run; node2-4 (power only): 3 per run"],
    ], [32 * mm, W - 32 * mm]))
    s.append(Spacer(1, 3))
    s.append(P("Alternate: the Rev 4 IP67 DC 9-36 V to 12 V converter [13] plus separate 4 A T fuse and vendor RS-485 "
               "receiver [11], at the same location. Use it only if SNB-1 prototypes are not yet qualified.", BD))
    s.append(P("7.2 Data path.", BD))
    for t in [
        "Controller within 15 ft of the first pixel: direct 5 V data; 16/4 may then carry V+, GND, DI, BI.",
        "Otherwise: RS-485 transmitter at the controller (for example the NLED Pixel Data Extender TX [11], or any "
        "TIA-485 driver that passes the WS2815 waveform unmodified) to SNB-1 node 1, J2. Cable: outdoor shielded "
        "Cat5e, one twisted pair for A/B, a second pair (both wires) for GND reference; shield grounded at the "
        "controller end only. Close JP1 on node 1 (end of line). Vendor-rated reach 300-1,000 ft.",
        "BI: tied to GND at node 1 (JP2 1-2). DI, BI and GND run continuously across segment boundaries; only V+ is cut.",
        "Keep data at least 2 in. from power feeds and away from AC wiring.",
        "Ground shift with 2.5 A feeds on 12 AWG over 150 ft is about %.1f V, well inside the RS-485 common-mode range "
        "(-7 to +12 V)." % (150 * R1000["12 AWG"] / 1000 * I_SEG),
    ]:
        s.append(B(t))
    s.append(P("7.3 Listing path for the SNB-1 (NEC 411.4). The SNB-1 is a custom, unlisted assembly. For one-off "
               "installations, ask the AHJ before installation; a field evaluation (UL or another NRTL) is the usual "
               "route. For a product line, either submit the SNB-1 in its enclosure for listing as LED equipment "
               "(UL 8750), or move to a 24 V-native pixel IC so that no converter is needed. This is hold point H2.", BD))

    # 8 cables
    s.append(P("8. Cable Requirements by Location", H2))
    s.append(tbl([
        ["Location", "Requirements", "Recommended cable"],
        ["Interior / attic (all, Rev 5)", "Class 2 listed; 75 C or higher; riser-rated", "CL3R / CMR 16/2, 14/2, 12/2, 10/2"],
        ["Protected exterior (soffit, eave)", "Wet location; condensation; indirect UV",
         "Sunlight-resistant, water-blocked CL3 direct-burial"],
        ["Fully exposed exterior", "Wet; sunlight resistant; -20 to +60 C or wider",
         "Sunlight-resistant CL3 direct-burial, or listed LV lighting cable"],
        ["Outdoor / underground only", "Not in attics or between floors", "Southwire landscape LV cable (60 C)"],
        ["Data, over 15 ft", "Twisted pair, outdoor/direct-burial", "Outdoor shielded Cat5e/Cat6 direct burial"],
        ["12 V injection leads", "As the location above; 14 AWG minimum; at most 20 ft", "Same family as the 24 V feed"],
    ], [42 * mm, 58 * mm, W - 100 * mm], newrows=[1, 6]))

    # 9 BOM
    s.append(P("9. Recommended Products and Per-Run Bill of Materials", H2))
    s.append(tbl([
        ["Item", "Primary", "Alternate", "Qty per 10 A run", "Notes"],
        ["Class 2 driver, 24 V", "Mean Well HLG-100H-24 [1]", "Mean Well LPV-100-24 [2] once Class 2 confirmed",
         "4", "IP67, 96 W; Class 2 per distributor data (hold H1)"],
        ["Driver enclosure", "Listed wet-location NEMA 4X, metal if in attic", "-", "1",
         "Sized for 4 drivers + AC terminal block; 120 V, 20 A dedicated"],
        ["Segment node", "SNB-1 Rev B, node1 variant", "IP67 converter [13] + fuse + receiver [11]", "1",
         "Includes RS-485 RX"],
        ["Segment node", "SNB-1 Rev B, node2-4 variant", "IP67 converter [13] + fuse", "3", "Power only"],
        ["Node enclosure", "IP67 polycarbonate, >= 130 x 90 x 45 mm internal, UV-stabilized", "-", "4",
         "With IP68 glands (24 V in, 2 x 12 V out, data)"],
        ["Fuse", "5x20 mm 4 A time-lag, DC >= 32 V", "-", "4 + spares", "Fitted in SNB-1 F1"],
        ["Feed cable", "14/2 or 12/2 per Section 5 (CL3R/CMR indoors; Primus CL3 direct-burial outdoors [3])",
         "Southwire landscape 12-65 2/C outdoors [5]", "4 feeds", "10/2 for hot runs > 130 ft"],
        ["12 V leads", "14/2, same cable family", "-", "4 per segment", "<= 20 ft each"],
        ["Data", "RS-485 TX [11] + outdoor shielded Cat5e [10]", "Wasatch Pixels TX [12]", "1 + run length",
         "Only if controller > 15 ft from first pixel"],
        ["LED strip", "WS2815 12 V, with DI series resistors, IP67 for exterior", "-", "~150 ft, 720 px", "Confirm W/m"],
    ], [24 * mm, 46 * mm, 36 * mm, 20 * mm, W - 126 * mm], newrows=[2, 3, 4, 5, 6]))
    s.append(P("Prices: obtain quotations at 1, 10 and 50 runs from the distributors in item 15. SNB-1 board cost "
               "depends on the order quantity; quote with the pcb/fab package.", NOTE))

    # 10 commissioning
    s.append(P("10. Installation and Commissioning Checklist", H2))
    s.append(tbl([
        ["#", "Check", "Pass criterion"],
        ["C1", "Before power: V+ continuity between segments", "Open circuit at every segment boundary"],
        ["C2", "Each driver output, no load", "24 V +/- 0.5 V; never adjusted above 27 V"],
        ["C3", "1 m of strip at full white, 12 V", "<= 18 W/m at 60 px/m (0.3 W/pixel)"],
        ["C4", "Full white, all segments", "24 V at each SNB-1 J1 >= 22.8 V; 12 V at farthest pixel >= 11.4 V"],
        ["C5", "Data: chase pattern at 30 fps", "No flicker or wrong colours at any segment boundary"],
        ["C6", "Driver Tc after 2 h full white", "Within the HLG datasheet Tc limit"],
        ["C7", "Remove one driver's AC (simulated failure)", "No damage; other segments keep running"],
        ["C8", "Enclosures", "Glands tight, drip loops, boxes shaded and glands facing down"],
    ], [10 * mm, 70 * mm, W - 80 * mm], newrows=range(1, 9)))

    # 11 acceptance + holds
    s.append(P("11. Acceptance Criteria Status and Procurement Hold Points", H2))
    s.append(tbl([
        ["Criterion", "Status (Rev 5)"],
        ["Evaluate 24 V and 36 V", "Done: 24 V only; 36 V withdrawn"],
        ["10 A maximum current", "Done: 4 x 2.5 A Class 2 feeds"],
        ["Voltage drop, 24 V side (150 ft)", "Done (20 C and 60 C)"],
        ["Voltage drop, 12 V side", "Done: injection rule fixed; verify at commissioning (C4)"],
        ["Power injection", "Done: 4 feeds per run, 4 x 12 V points per segment"],
        ["WS2815 data", "Done: SNB-1 node 1 RS-485 receiver; BI defined"],
        ["24 V to 12 V conversion", "Done: SNB-1 Rev B designed, ERC/DRC clean, fab files issued. Prototype build "
         "and bench tests pending"],
        ["Class 2 ratings of power supplies", "Partly done: distributor data; hold H1"],
        ["Circuit classification", "Done: Class 2 / Art. 411 (24 V)"],
        ["Interior and exterior cables", "Done: CL3R/CMR indoor; outdoor types defined. Specific attic 12/2, 10/2 "
         "part numbers chosen at quotation"],
        ["UL/ETL records", "Hold H1 (cables, drivers); hold H2 (SNB-1)"],
        ["Driver thermal and AC inrush", "Done: location rule; installer check C6 and breaker table"],
    ], [60 * mm, W - 60 * mm], newrows=[7]))
    s.append(Spacer(1, 4))
    s.append(tbl([
        ["Hold", "Before", "Action", "Owner"],
        ["H1", "Purchasing drivers and cable", "Confirm in UL Product iQ: HLG-100H-24 Class 2 output (UL 8750 / "
         "UL 1310), each cable's CL3R/CMR or CL3 direct-burial listing", "Engineer or purchaser with UL account"],
        ["H2", "First installation", "SNB-1: build 5 prototypes, pass the bench tests of design package Sec. 10; "
         "agree the listing path (Sec. 7.3) with the AHJ", "Engineer"],
        ["H3", "Permit submission", "Confirm 2023 NEC section numbers and local amendments; PE review if required",
         "Client / installer"],
    ], [12 * mm, 38 * mm, 90 * mm, W - 140 * mm]))

    # 12 history
    s.append(P("12. Revision History", H2))
    s.append(tbl([
        ["Rev", "Date", "Description"],
        ["0-3", "Nov 10, 2026", "Preliminary assessment through Rev 3; see Rev 4 Section 12"],
        ["4", "Nov 11, 2026", "Issued for client review: 12 V side, fuse, 36 V converter, attic cable, thermal; open items"],
        ["-", "Nov 13, 2026", "Engineer's assumptions for the Rev 4 open items; SNB-1 design started"],
        ["5", "Nov 17, 2026", "FINAL, issued for use: open items closed, 24 V only, SNB-1 node board, commissioning "
         "checklist, hold points"],
    ], [12 * mm, 26 * mm, W - 38 * mm], newrows=[3, 4]))
    s.append(P("Note: the file distributed as 'LED_Engineering_Specification_Rev5.pdf' before this issue contains the Rev 4 "
               "text. This document is the Rev 5 issue.", NOTE))

    # 13 sources
    s.append(P("13. Sources", H2))
    for r in [
        "[1] Mean Well HLG-100H series datasheet; HLG-100H-24 (Bravo Electro): https://www.bravoelectro.com/hlg-100h-24.html",
        "[2] Mean Well LPV-100 series (Bravo Electro): https://www.bravoelectro.com/lpv-100-36.html",
        "[3] Primus 14/2 CL3/FPL water-block, sun-resistant, direct burial: primuscable.com",
        "[4] Southwire landscape low-voltage 150 V lighting cable, spec 10115: southwire.com",
        "[5] Southwire 12-65 CU 2/C low-voltage landscape lighting, 500 ft: southwire.com",
        "[10] Primus outdoor direct-burial shielded Cat5e / Cat6A",
        "[11] NLED Pixel Data Extender: https://www.nledshop.com/pixelproducts",
        "[12] Wasatch Pixels differential receiver/transmitter: tindie.com/products/k7bbr",
        "[13] DC 9-36 V to 12 V IP67 converter (Super Lighting LED), alternate only",
        "[15] NFPA 2023 NEC Panel 18 statement (Art. 411 limits in 411.3); [16] Leviton Captain Code 2023, 411.3; "
        "[17] PULS, NEC Class 2 and Table 11(B)",
        "[18] TI LM5116 datasheet SNVS499; TI THVD1450 datasheet (SNB-1 design basis)",
        "Full URLs for [3]-[17] are listed in Rev 4 Section 13 and are unchanged.",
    ]:
        s.append(P(r, SM))

    doc = SimpleDocTemplate(OUT, pagesize=letter, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=15 * mm,
                            bottomMargin=16 * mm, title="LED Engineering Specification Rev 5 (Final)",
                            author="Engineering")
    doc.build(s, onFirstPage=footer, onLaterPages=footer)


build()
