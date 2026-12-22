"""One drawing per page. Each is 1440 x 560 with calm space on the left for a title and the subject around x = 1070.

Run `python3 build.py` from the top folder and these are written to assets/art/.
"""
import math
from lines import smooth
from kit import *

ART = {}

def art(name, title, background, size=(1440, 560), window=None):
    """Registers a drawing. `window` shows only part of it, as (x, y, width, height)."""
    def add(fn):
        ART[name] = (title, background, fn, size, window)
        return fn
    return add

# ---------------------------------------------------------------- the nine posts

@art('a-forced-reminder-to-rest', 'A lit tent under a crescent moon, with a dog asleep outside', '#0A4650')
def rest():
    back = [(-40, 392), (180, 352), (420, 372), (700, 402), (980, 352), (1240, 330), (1480, 356)]
    mid = [(-40, 452), (240, 420), (520, 436), (800, 462), (1080, 420), (1300, 404), (1480, 424)]
    front = [(-40, 520), (260, 486), (560, 500), (860, 494), (1120, 470), (1480, 498)]
    g = stars(26, 4, 20, 700, 24, 250, big=1.9) + stars(44, 9, 700, 1430, 20, 300)
    g += f'<mask id="m"><rect width="1440" height="560" fill="#fff"/>{circle(1246, 112, 58, "#000")}</mask>'
    g += circle(1218, 128, 62, '#FFF1B8', 'mask="url(#m)"')
    g += hill(back, '#10636B') + pine(812, 396, .62, '#0C515B', '#17757C', '#0A4650') + pine(850, 392, .82, '#0C515B', '#17757C', '#0A4650') + pine(1330, 338, .9, '#0C515B', '#17757C', '#0A4650') + pine(1372, 344, .66, '#0C515B', '#17757C', '#0A4650')
    g += hill(mid, '#0B525C')
    g += '<radialGradient id="glow"><stop stop-color="#FFDC68" stop-opacity=".5"/><stop offset="1" stop-color="#FFDC68" stop-opacity="0"/></radialGradient>' + ellipse(1064, 452, 330, 96, 'url(#glow)')
    # tent
    g += shape('M1064 262L1244 296 1290 458 1180 470Z', '#E59A2B') + shape('M930 470L1064 262 1184 470Z', SUN)
    g += shape('M1024 470L1064 318 1104 470Z', '#FFF6D6') + shape('M1064 318L1104 470H1084Z', '#F7C24A') + stroke('M1064 262V250M930 470L896 484M1290 458L1322 470', '#FFF1B8', 4)
    g += hill(front, '#07363F') + road([(700, 580, 120), (820, 548, 84), (960, 524, 52), (1030, 500, 30), (1060, 480, 18)], PATH)
    g += dog(934, 497, 1.25)
    return g

@art('one-of-those-days', 'Someone under a pink umbrella walking a wet path towards clearing sky', '#A9D6D5')
def days():
    back = [(-40, 372), (220, 346), (520, 366), (820, 392), (1100, 356), (1300, 336), (1480, 344)]
    mid = [(-40, 446), (260, 414), (560, 434), (860, 452), (1120, 424), (1480, 404)]
    front = [(-40, 520), (280, 484), (600, 500), (900, 506), (1180, 484), (1480, 476)]
    g = rays(1404, 232, 20, '#fff', .42) + sun(1404, 232, 62)
    g += hill(back, '#7FBDB6') + hill(mid, '#4C9F95') + tree(1290, 416, 1.05) + tree(1330, 413, .8)
    g += hill(front, '#1F7C70')
    g += road([(1010, 590, 190), (1090, 540, 112), (1190, 508, 62), (1240, 486, 34), (1262, 474, 22)], '#F3B64B')
    rain, lean = '', .325                               # evenly spaced streaks that never touch, and none under the umbrella
    for col in range(12):
        for row in range(5):
            x, y, long = 752 + col * 43 + row % 2 * 19, 200 + row * 68 + col * 37 % 46, 30 + (col * 7 + row * 11) % 15
            if y < 488 and not (y > 262 and 912 < x + (y - 334) * lean < 1218):
                rain += f'M{x} {y}l{f(-long * lean)} {long}'
    g += stroke(rain, '#fff', 3.4, 'opacity=".62"')
    g += cloud(900, 116, 1.45, '#7FB1B7', '#6EA2A9') + cloud(808, 160, 1.1, '#93C1C5', '#80B1B6') + cloud(1096, 118, 1.95, '#fff', '#DCEEEF')
    # walker
    g += ellipse(1066, 520, 70, 11, '#17695F') + rect(1046, 462, 13, 50, '#243056') + rect(1072, 462, 13, 50, '#243056')
    g += shape('M1036 506H1062V520H1030C1028 512 1030 508 1036 506ZM1070 506H1096C1100 510 1102 514 1100 520H1070Z', SUN)
    g += shape('M1034 362C1040 340 1092 340 1098 362L1114 472H1018Z', INK) + shape('M1098 362L1114 472H1080L1072 352C1086 350 1094 352 1098 362Z', '#2A3160')
    g += stroke('M1066 246V392C1066 404 1084 404 1084 392', '#F6EBD0', 5)
    g += shape('M930 336C934 262 992 214 1066 214S1198 262 1202 336C1186 320 1168 318 1150 334C1132 316 1112 314 1094 332H1038C1020 314 1000 316 982 334C964 318 946 320 930 336Z', LOTUS)
    g += shape('M1066 214C1022 236 1000 280 982 334C964 318 946 320 930 336C934 262 992 214 1066 214Z', '#DB4F8B') + shape('M1066 214C1110 236 1132 280 1150 334C1168 318 1186 320 1202 336C1198 262 1140 214 1066 214Z', LOTUS_DARK) + stroke('M1066 214V202', INK, 6)
    return g

@art('elementor-2419', 'One speech bubble full of comic-strip swearing, and another with a sun in it', '#F6C9DA')
def language():
    g = hill([(-40, 470), (240, 442), (560, 470), (880, 486), (1160, 462), (1480, 440)], '#7CC7B6')
    g += hill([(-40, 520), (300, 494), (640, 516), (980, 520), (1480, 490)], '#2C9A89') + tree(742, 502, .9) + tree(778, 508, .7)
    # what you mutter, and what you could say instead
    said = shape('M36 0H304C326 0 340 14 340 36V180C340 202 326 216 304 216H176L130 270 126 216H36C14 216 0 202 0 180V36C0 14 14 0 36 0Z', INK)
    said += stroke('M58 66L46 150M90 66L78 150M36 92H102M32 124H98', SUN, 12)
    said += shape('M162 56L120 118H146L132 162 180 96H152L166 56Z', '#EE7FAB')
    said += shape('M204 62C204 54 226 54 226 62L221 126H209Z', '#fff') + circle(215, 150, 9.5, '#fff')
    said += ''.join(stroke(f'M{f(282 - 32 * math.cos(a))} {f(108 - 32 * math.sin(a))}L{f(282 + 32 * math.cos(a))} {f(108 + 32 * math.sin(a))}', '#7FD3C1', 12) for a in (math.pi / 2, math.pi / 6, 5 * math.pi / 6))
    kinder = 'M36 0H268C290 0 304 14 304 36V158C304 180 290 194 268 194H228L218 242 172 194H36C14 194 0 180 0 158V36C0 14 14 0 36 0Z'
    g += group(said, 866, 80)
    g += group(f'<path d="{kinder}" fill="#fff" stroke="#F6C9DA" stroke-width="16" paint-order="stroke"/>' + rays(152, 97, 12, PATH, 1, 74) + circle(152, 97, 52, '#fff') + circle(152, 97, 43, SUN), 1082, 264)
    return g

@art('the-art-of-letting-go', 'A plane climbing away over a pink suitcase left on a hill', SKY)
def letting_go():
    g = rays(1330, 420, 22, '#fff', .4) + sun(1330, 420, 58) + cloud(1290, 262, 1.05, '#fff', '#E1F3F2') + cloud(800, 92, .9, '#fff', '#E1F3F2') + cloud(1110, 74, .62, '#fff', '#E1F3F2')
    g += hill([(-40, 440), (240, 408), (560, 424), (900, 446), (1200, 420), (1480, 404)], '#A3DCCB') + hill([(-40, 500), (300, 462), (640, 478), (980, 470), (1240, 476), (1480, 460)], '#57B5A3') + tree(1384, 474, 1) + tree(1420, 470, .76)
    g += hill([(-40, 548), (300, 520), (700, 528), (1040, 500), (1480, 536)], '#2C9A89')
    g += road([(700, 306, .5), (800, 300, 4), (930, 276, 8), (1060, 236, 11), (1170, 188, 13), (1256, 144, 14)], '#fff', 1)
    plane = shape('M-70 6C-70-6-52-12-24-12H40C62-12 78-4 82 4C78 12 62 18 40 18H-24C-52 18-70 16-70 6Z', '#fff') + shape('M-70 6C-52 14 40 14 82 4C78 12 62 18 40 18H-24C-52 18-70 16-70 6Z', '#D5E8EC')
    plane += shape('M-62-2L-80-40H-58L-36-10Z', LOTUS) + shape('M2-10L-22-52H-2L36-11Z', '#E8F3F4') + shape('M-4 12L-40 58H-16L34 13Z', '#AFCFD6') + shape('M56-9C64-7 72-3 76 1H58Z', INK)
    plane += ''.join(circle(x, -2, 3.6, LAGOON) for x in range(-26, 48, 14))
    g += group(plane, 1322, 110, 1, -24)
    # suitcase left on the hill
    g += ellipse(1064, 520, 78, 9, '#1F7C70') + stroke('M1040 394V372C1040 364 1046 360 1054 360H1076C1084 360 1090 364 1090 372V394', INK, 8) + rect(1002, 392, 126, 122, LOTUS, 'rx="14"') + rect(1024, 392, 13, 122, LOTUS_DARK) + rect(1093, 392, 13, 122, LOTUS_DARK)
    g += circle(1066, 436, 17, SUN) + shape('M1050 484L1082 470V482L1050 496Z', '#fff') + circle(1022, 518, 6, INK) + circle(1108, 518, 6, INK)
    return g

@art('signs-youre-off-balance-what-to-do-about-it-in-10-15-minutes-or-less', 'A tall stack of stones starting to lean, with the top one falling', '#FFDC68')
def balance():
    g = circle(1080, 246, 226, '#FFE99B')
    g += hill([(-40, 456), (260, 424), (580, 446), (900, 470), (1200, 446), (1480, 420)], '#7FCBBB') + tree(760, 462, .86) + tree(794, 466, .66)
    g += hill([(-40, 520), (300, 490), (640, 510), (1000, 488), (1200, 486), (1480, 508)], '#2C9A89')
    stone = lambda w, h: f'M{f(-w/2)} {f(h*.08)}C{f(-w*.52)} {f(-h*.4)} {f(-w*.3)} {f(-h*.52)} 0 {f(-h*.5)}C{f(w*.34)} {f(-h*.5)} {f(w*.52)} {f(-h*.3)} {f(w*.5)} {f(h*.1)}C{f(w*.46)} {f(h*.48)} {f(w*.24)} {f(h*.5)} 0 {f(h*.5)}C{f(-w*.3)} {f(h*.5)} {f(-w*.46)} {f(h*.44)} {f(-w/2)} {f(h*.08)}Z'
    def put(x, y, w, h, r, c, c2):
        return group(shape(stone(w, h), c) + shape(f'M{f(-w*.44)} {f(h*.2)}C{f(-w*.2)} {f(h*.34)} {f(w*.26)} {f(h*.34)} {f(w*.47)} {f(h*.18)}C{f(w*.4)} {f(h*.48)} {f(w*.24)} {f(h*.5)} 0 {f(h*.5)}C{f(-w*.26)} {f(h*.5)} {f(-w*.4)} {f(h*.42)} {f(-w*.44)} {f(h*.2)}Z', c2), x, y, 1, r)
    g += ellipse(1072, 494, 140, 13, '#1F7C70')
    for s in ((1068, 460, 214, 70, 1, INK, '#0D1130'), (1060, 399, 176, 58, -3, LAGOON, '#0A4A52'), (1070, 348, 150, 50, 4, '#fff', '#DCE9EA'), (1062, 303, 122, 44, -2, LOTUS, LOTUS_DARK),
              (1082, 263, 100, 38, 8, '#36A492', '#248271'), (1104, 229, 78, 32, 14, INK, '#0D1130'), (1186, 214, 60, 28, 48, '#F08A2C', '#C96C17')):
        g += put(*s)
    g += stroke('M1136 176C1160 164 1186 166 1204 180M1226 212C1236 226 1240 242 1238 258', INK, 5)
    return g

@art('missing-the-rainbow-the-magical-moments-of-life', 'A double rainbow behind a house. Only the dog outside is looking at it', '#3C6F7B')
def rainbow():
    g = cloud(812, 92, 1.1, '#54858F', '#4A7983') + cloud(1336, 74, 1.3, '#54858F', '#4A7983')
    cx, cy = 1064, 520
    for r, c in zip(range(392, 280, -17), (LOTUS, '#F0702E', PATH, SUN, '#5CC39A', '#3E9CC4', '#6D5BB0')):
        g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="17.5"/>'
    for r, c in zip(range(500, 440, -9), ('#6D5BB0', '#3E9CC4', '#5CC39A', SUN, PATH, '#F0702E', LOTUS)):
        g += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="9.5" opacity=".42"/>'
    g += hill([(-40, 440), (240, 408), (560, 430), (860, 452), (1140, 424), (1480, 400)], '#24786F') + tree(1366, 410, 1.15) + tree(1408, 410, .86) + tree(748, 446, .8)
    g += hill([(-40, 520), (300, 486), (640, 506), (980, 490), (1240, 498), (1480, 474)], '#1A625A')
    # house, kitchen window lit
    g += rect(948, 392, 190, 112, '#FBF6E6') + rect(1090, 392, 48, 112, '#E7DFC6') + shape('M926 398L1043 312 1160 398Z', INK) + shape('M1043 312L1160 398H1112L1020 329Z', '#262C5A') + rect(1096, 312, 22, 46, LOTUS_DARK)
    g += rect(972, 420, 58, 44, SUN) + stroke('M1001 420V464M972 442H1030', '#FBF6E6', 4) + shape('M986 464C986 448 1016 448 1016 464Z', LOTUS) + circle(1001, 440, 8.5, INK) + rect(1052, 428, 32, 76, LAGOON) + circle(1076, 468, 3, SUN)
    g += dog(1232, 500, 1.02, pose='sitting', flip=True)
    return g

@art('figuring-out-the-work-life-balance-equation', 'A plank balanced on a rock, with boxes of work on one end and a sun on the other', MIST)
def equation():
    g = rays(1238, 268, 24, '#BFEAE6', .55) + hill([(-40, 448), (260, 414), (560, 436), (880, 456), (1200, 430), (1480, 408)], '#A3DCCB') + tree(1390, 420, 1) + tree(1424, 418, .74)
    g += hill([(-40, 520), (300, 486), (640, 504), (1000, 480), (1240, 486), (1480, 504)], '#36A492')
    g += ellipse(1064, 494, 108, 11, '#248271') + shape('M978 492C972 446 1010 402 1062 400C1118 400 1152 444 1150 492Z', INK) + shape('M1062 400C1118 400 1152 444 1150 492H1090C1106 452 1094 416 1062 400Z', '#262C5A')
    plank = rect(-250, -9, 500, 18, PATH, 'rx="5"') + rect(-250, 3, 500, 6, '#E0922A', 'rx="3"')
    box = lambda x, y, w, h, c, c2: rect(x, y - h, w, h, c) + rect(x, y - h, w, 9, c2) + rect(x + w / 2 - 15, y - h + 20, 30, 9, '#fff', 'opacity=".85"')
    plank += box(-240, -9, 104, 62, LAGOON, '#0A4A52') + box(-226, -71, 84, 50, LOTUS, LOTUS_DARK) + box(-216, -121, 62, 40, '#57B5A3', '#3B9484')
    plank += circle(182, -63, 54, SUN) + '<circle cx="182" cy="-63" r="54" fill="none" stroke="#fff" stroke-width="9" opacity=".8"/>' + shape('M182-34C160-52 154-62 154-72C154-82 162-88 170-88C176-88 180-84 182-80C184-84 188-88 194-88C202-88 210-82 210-72C210-62 204-52 182-34Z', LOTUS)
    g += group(plank, 1064, 392, 1, -1.6)
    return g

@art('my-top-faq-what-exactly-is-coaching', 'A trail map with a pink pin, a golden route and a compass', '#DDF1E9')
def coaching():
    import random
    r = random.Random(3)
    def ring(cx, cy, rad, wob, ph):
        pts = []
        for i in range(26):
            a = 2 * math.pi * i / 26
            k = 1 + wob * (.5 * math.sin(3 * a + ph) + .32 * math.sin(5 * a + ph * 2.1) + .3 * math.sin(2 * a - ph))
            pts.append((cx + rad * k * 1.25 * math.cos(a), cy + rad * k * math.sin(a)))
        d = f'M{f((pts[-1][0]+pts[0][0])/2)} {f((pts[-1][1]+pts[0][1])/2)}'
        for i, (x, y) in enumerate(pts):
            nx, ny = pts[(i + 1) % 26]
            d += f'Q{f(x)} {f(y)} {f((x+nx)/2)} {f((y+ny)/2)}'
        return d + 'Z'
    g = shape('M1440 250C1380 270 1330 330 1250 350S1120 420 1080 560H1440Z', SKY) + stroke('M1440 276C1390 294 1346 348 1268 370S1150 436 1112 560M1440 306C1404 320 1364 370 1290 392S1184 452 1150 560', '#fff', 3, 'opacity=".9"')
    for cx, cy, n, ph in ((900, 190, 8, .8), (1250, 96, 6, 2.2), (420, 470, 7, 3.9), (120, 60, 6, 1.7)):
        for i in range(n, 0, -1):
            tint = ('#CDE9DD', '#BDE2D3', '#ABD9C8', '#98CFBC')[min(3, (n - i) // 2)]
            g += shape(ring(cx, cy, 24 + i * 25, .1, ph + i * .05), tint if i <= n - 1 else '#D5EDE3') + f'<path d="{ring(cx, cy, 24 + i * 25, .1, ph + i * .05)}" fill="none" stroke="#6DB9A6" stroke-width="2" opacity=".75"/>'
    route = curve([(760, 452), (842, 420), (868, 352), (960, 330), (1024, 262), (1010, 186), (1086, 132), (1172, 152), (1238, 92)], 12)
    g += f'<path d="{smooth(route)}" fill="none" stroke="#fff" stroke-width="15" stroke-linecap="round" opacity=".85"/><path d="{smooth(route)}" fill="none" stroke="{PATH}" stroke-width="8" stroke-linecap="round" stroke-dasharray="20 15"/>'
    g += ellipse(760, 456, 20, 6, '#6DB9A6') + shape('M760 454C736 420 724 404 724 384C724 364 740 350 760 350S796 364 796 384C796 404 784 420 760 454Z', LOTUS) + circle(760, 384, 13, '#fff')
    g += circle(1238, 92, 25, SUN) + f'<circle cx="1238" cy="92" r="31" fill="none" stroke="#fff" stroke-width="8"/>' + rays(1238, 92, 12, PATH, 1, 0)
    g += circle(1262, 424, 92, INK) + circle(1262, 424, 78, '#fff') + ''.join(group(rect(-2.5, -72, 5, 12 if i % 3 else 18, INK), 1262, 424, 1, i * 30) for i in range(12))
    g += group(shape('M0-58L15 0H-15Z', LOTUS) + shape('M0 58L15 0H-15Z', LAGOON) + circle(0, 0, 8, '#fff') + circle(0, 0, 4, INK), 1262, 424, 1, 32)
    return g

@art('what-covid-isolation-made-me-grateful-for', 'A snowed-in house at dusk with every window lit and a tray left at the door', '#1D2A5A')
def grateful():
    g = stars(20, 7, 20, 690, 30, 280, '#fff', 2) + stars(60, 21, 690, 1430, 20, 440, '#fff', 3.6)
    g += hill([(-40, 416), (240, 380), (560, 402), (860, 424), (1140, 392), (1480, 366)], '#4A6F96') + pine(1330, 388, 1.2, '#2F5F7E', '#D5E8F1', '#24476B') + pine(1384, 384, .9, '#2F5F7E', '#D5E8F1', '#24476B') + pine(800, 420, .9, '#2F5F7E', '#D5E8F1', '#24476B')
    g += hill([(-40, 500), (300, 466), (640, 486), (980, 478), (1240, 484), (1480, 458)], '#CBE1EC')
    g += cloud(1172, 168, .15, '#93A9D6') + cloud(1196, 132, .24, '#7F96C8') + cloud(1240, 86, .36, '#667DB4') + rect(1144, 198, 34, 72, LOTUS_DARK) + shape('M1138 202C1140 190 1182 190 1184 202V210H1138Z', '#fff')
    g += rect(930, 318, 270, 176, '#F3E8CF') + rect(1140, 318, 60, 176, '#DDCFAE') + shape('M898 328L1065 206 1232 328Z', INK) + shape('M890 332C900 308 1040 212 1065 200C1090 212 1230 308 1240 332C1224 338 1206 322 1190 326C1170 330 1156 312 1138 314C1116 316 1094 296 1065 292C1036 296 1014 316 992 314C974 312 960 330 940 326C924 322 906 338 890 332Z', '#fff')
    win = lambda x, y, w=48, h=52: rect(x - 5, y - 5, w + 10, h + 10, '#fff') + rect(x, y, w, h, SUN) + stroke(f'M{x + w / 2} {y}V{y + h}M{x} {y + h / 2}H{x + w}', '#fff', 4)
    g += win(956, 372) + win(1126, 372) + circle(1065, 262, 20, '#fff') + circle(1065, 262, 15, SUN)
    g += rect(1036, 388, 58, 106, LOTUS) + circle(1084, 446, 4, SUN) + f'<circle cx="1065" cy="420" r="13" fill="none" stroke="#2C9A89" stroke-width="8"/>' + circle(1065, 433, 4.5, SUN)
    lights = [(918 + i * 32.7, 342 + 9 * math.sin(i * 1.4)) for i in range(10)]
    g += stroke(smooth(curve([(906, 334)] + lights + [(1224, 334)], 6)), '#14183D', 2.5) + ''.join(circle(x, y + 6, 6.5, c) for (x, y), c in zip(lights, [SUN, LOTUS, '#5CC39A', PATH, '#fff'] * 2))
    g += hill([(-40, 548), (300, 520), (700, 530), (900, 500), (1230, 498), (1480, 528)], '#EAF4F9')
    g += rect(1028, 494, 74, 7, '#8A5A2B', 'rx="3"') + shape('M1040 494C1040 480 1070 480 1070 494Z', LAGOON) + rect(1080, 476, 13, 18, LOTUS) + stroke('M1048 474C1044 468 1052 464 1048 457M1062 474C1058 468 1066 464 1062 457', '#fff', 3)
    g += dog(1196, 507, 1.05)
    return g

# ---------------------------------------------------------------- the other pages

@art('ten-tips', 'A rope bridge with ten golden planks joining two hills', SKY)
def ten_tips():
    g = rays(1068, 250, 24, '#fff', .42) + sun(1068, 250, 66) + cloud(806, 104, .9, '#fff', '#E1F3F2') + cloud(1372, 122, .8, '#fff', '#E1F3F2')
    g += hill([(-40, 470), (260, 440), (560, 458), (900, 474), (1180, 456), (1480, 436)], '#A3DCCB')
    g += shape('M560 580C600 566 700 560 800 560S1300 560 1480 580Z', '#8FD8DE') + rect(560, 520, 900, 60, '#8FD8DE') + stroke('M930 540H990M1040 552H1130M1160 536H1204', '#fff', 4, 'opacity=".8"')
    left = [(-40, 462), (300, 428), (620, 414), (820, 402), (884, 410)]
    p = hill_line(left)
    g += shape(smooth(p) + 'C900 440 878 500 900 580L-40 580Z', '#2C9A89') + shape('M884 410C900 440 878 500 900 580H820C836 520 816 470 838 404Z', '#1F7C70')
    right = [(1246, 410), (1310, 396), (1400, 392), (1480, 386)]
    p = hill_line(right)
    g += shape(smooth(p) + 'L1480 580L1226 580C1252 500 1232 440 1246 410Z', '#2C9A89') + shape('M1246 410C1232 440 1252 500 1226 580H1300C1284 520 1306 460 1290 400Z', '#1F7C70')
    deck = lambda t: (884 + 362 * t, 410 + 4 * 46 * t * (1 - t))
    rope = lambda t: (884 + 362 * t, 338 + 4 * 58 * t * (1 - t))
    g += stroke(smooth([rope(i / 20) for i in range(21)]), INK, 5) + stroke('M884 330V414M1246 330V412', INK, 11)
    for i in range(10):
        t = (i + .5) / 10
        (x, y), (rx, ry) = deck(t), rope(t)
        slope = math.degrees(math.atan2(4 * 46 * (1 - 2 * t), 362))
        g += stroke(f'M{f(rx)} {f(ry)}L{f(x)} {f(y)}', INK, 2.6) + group(rect(-15, -7, 30, 14, PATH, 'rx="2"') + rect(-15, 2, 30, 5, '#E0922A', 'rx="2"'), x, y, 1, slope)
    g += tree(790, 408, 1.5) + tree(742, 412, 1.05) + tree(1346, 398, 1.5, '#C4286A', '#E8709F', '#6E1739') + tree(1396, 396, 1.05, '#C4286A', '#E8709F', '#6E1739')
    return g

@art('leadership-support', 'Someone on a canyon ledge asks a question, and an answer comes back from the other side', '#0C5A63')
def leadership():
    g = rays(1112, 404, 22, '#fff', .07, 1500) + circle(1112, 404, 122, '#FFE27F') + '<circle cx="1112" cy="404" r="122" fill="none" stroke="#fff" stroke-opacity=".3" stroke-width="20"/>'
    g += hill([(-40, 520), (300, 498), (620, 512), (900, 470), (1120, 474), (1300, 452), (1480, 456)], '#207C71')
    def wall(side):
        s = ''
        for i, c in enumerate(('#8E1748', '#A92058', LOTUS, '#D4487F', '#E2729D')):
            y0 = 560 - (i + 1) * 62
            if side == 'l':
                x, z = 906 - i * 17 + (9 if i % 2 else -7), 672 + i * 15 + (6 if i % 2 else -8)
                s += shape(f'M{z} {y0}C{z + 60} {y0 - 7} {x - 70} {y0 + 6} {x} {y0}C{x + 14} {y0 + 16} {x - 6} {y0 + 40} {x + 8} {y0 + 64}L{z - 8} {y0 + 64}C{z + 8} {y0 + 44} {z - 14} {y0 + 20} {z} {y0}Z', c)
            else:
                x = 1300 + i * 13 + (8 if i % 2 else -6)
                s += shape(f'M1480 {y0 - 90}C1420 {y0 - 98} 1360 {y0 - 84} {x} {y0 - 90}C{x - 14} {y0 - 72} {x + 6} {y0 - 50} {x - 8} {y0 - 24}L1480 {y0 - 24}Z', c)
        return s
    g += wall('l') + wall('r') + rect(1276, 440, 200, 140, '#8E1748') + hill([(-40, 552), (400, 540), (700, 530), (960, 536), (1240, 526), (1480, 536)], '#19685F')
    # what goes out, and what comes back
    ask = shape('M924 60H1030C1048 60 1060 72 1060 90V172C1060 190 1048 202 1030 202H944L886 222 906 186V90C906 72 916 60 934 60Z', '#fff')
    ask += stroke('M956 110C958 88 1010 86 1010 114C1010 134 982 132 982 152', INK, 13) + circle(982, 176, 8, INK)
    answer = shape('M1142 118H1240C1258 118 1270 130 1270 148V212L1312 240 1254 246C1250 248 1246 248 1240 248H1142C1124 248 1112 236 1112 218V148C1112 130 1124 118 1142 118Z', SUN)
    answer += shape('M1182 146C1182 138 1200 138 1200 146L1196 200H1186Z', LOTUS_DARK) + circle(1191, 220, 8.5, LOTUS_DARK)
    g += group(ask, 0, 26) + group(answer, 0, 6)
    # the person
    px, py = 822, 250
    g += rect(px - 14, py - 44, 11, 46, INK) + rect(px + 5, py - 44, 11, 46, INK) + shape(f'M{px - 22} {py - 40}L{px - 18} {py - 98}C{px - 16} {py - 110} {px + 18} {py - 110} {px + 20} {py - 98}L{px + 24} {py - 40}Z', SUN)
    g += circle(px + 2, py - 128, 17, '#8A4B2F') + shape(f'M{px - 16} {py - 124}C{px - 20} {py - 156} {px + 18} {py - 156} {px + 18} {py - 138}C{px + 6} {py - 142} {px - 4} {py - 138} {px - 6} {py - 122}Z', INK)
    g += stroke(f'M{px + 14} {py - 96}L{px + 34} {py - 112}L{px + 22} {py - 126}', '#8A4B2F', 9) + stroke(f'M{px - 14} {py - 94}L{px - 26} {py - 66}', '#8A4B2F', 9)
    return g

@art('operation-mission-impact', 'A golden trail zigzagging up to a pink flag on a summit', '#FFD27F')
def course():
    g = rays(1068, 210, 26, '#fff', .34) + circle(1068, 210, 128, '#FFE9A8')
    g += shape('M620 560L800 330 880 400 960 300 1080 420 1240 280 1330 372 1400 320 1480 400V580H620Z', '#F2A95C') + shape('M700 580L1066 128 1424 580Z', LAGOON) + shape('M1066 128L1424 580H1150C1110 470 1130 330 1066 128Z', '#0A4A52')
    g += shape('M1066 128L968 249 1006 236 1030 262 1060 232 1092 268 1118 236 1160 247Z', '#fff') + shape('M1066 128L1160 247 1118 236 1092 268C1096 220 1086 176 1066 128Z', '#D5E8EC')
    trail = [(890, 552, 34), (1130, 500, 27), (930, 452, 22), (1132, 410, 17), (984, 366, 13), (1106, 326, 10), (1026, 288, 7), (1066, 250, 5)]
    g += stroke('M880 560L1140 502 924 452 1138 410 978 366 1112 326 1022 290 1070 262 1060 190', PATH, 11)
    g += stroke('M1066 132V60', INK, 7) + shape('M1070 60C1096 48 1112 76 1142 62V104C1112 118 1096 90 1070 102Z', LOTUS)
    g += hill([(-40, 520), (300, 486), (640, 508), (900, 530), (1180, 512), (1480, 494)], '#36A492') + pine(766, 520, 1.1) + pine(808, 526, .8) + pine(1356, 508, 1.15) + pine(1398, 506, .85)
    return g

@art('thank-you', 'A pink mailbox with its flag up, beside a road running to the sun', SKY)
def thanks():
    g = rays(1288, 304, 24, '#fff', .42) + sun(1288, 304, 66)
    g += hill([(-40, 420), (240, 386), (560, 404), (860, 420), (1140, 372), (1480, 350)], '#A3DCCB') + hill([(-40, 486), (300, 452), (640, 468), (960, 462), (1220, 436), (1480, 424)], '#57B5A3') + tree(1390, 432, 1.1) + tree(1426, 430, .8)
    g += hill([(-40, 540), (300, 512), (700, 520), (1040, 498), (1480, 510)], '#2C9A89')
    g += road([(1090, 600, 190), (1180, 552, 116), (1272, 520, 70), (1286, 500, 48)], PATH) + road([(1236, 470, 34), (1300, 446, 24), (1310, 432, 18)], '#FFBE51')
    g += rect(966, 352, 20, 160, '#8A5A2B') + rect(978, 352, 8, 160, '#6E4520') + ellipse(976, 512, 44, 8, '#1F7C70')
    g += shape('M850 250C850 214 872 196 900 196H1056C1084 196 1106 216 1106 250V356H850Z', LOTUS) + shape('M1000 250C1000 214 1024 196 1052 196H1056C1084 196 1106 216 1106 250V356H1000Z', LOTUS_DARK) + shape('M850 250C850 214 872 196 900 196S950 214 950 250V356H850Z', '#DB4F8B') + shape('M864 252C864 226 880 210 900 210S936 226 936 252V344H864Z', '#5A1230')
    g += shape('M822 268L930 254V330L822 344Z', '#fff') + stroke('M822 268L880 306 930 254', '#C9DADD', 5) + rect(1040, 236, 9, 60, INK) + shape('M1044 166H1094V200H1044Z', SUN) + rect(1040, 164, 9, 90, INK)
    return g

@art('not-found', 'A signpost with three arms pointing different ways, and a trail going round in circles', '#CFE7E4')
def lost():
    g = cloud(1300, 104, 1.1, '#fff', '#E4F1F0') + cloud(780, 90, .8, '#fff', '#E4F1F0')
    g += hill([(-40, 392), (240, 360), (560, 380), (860, 396), (1140, 366), (1480, 350)], '#A3D3C6') + pine(1320, 366, 1) + pine(1364, 364, .76) + pine(786, 396, .8)
    g += hill([(-40, 456), (300, 420), (640, 438), (960, 430), (1220, 418), (1480, 410)], '#57B5A3')
    g += hill([(-40, 476), (300, 452), (700, 458), (1100, 446), (1480, 452)], '#2C9A89') + road([(640, 640, 210), (760, 570, 96), (860, 532, 52), (918, 516, 36)], PATH) + shape('M838 508C838 470 944 452 1076 452S1314 470 1314 508 1208 566 1076 566 838 546 838 508ZM908 503C908 526 984 540 1076 540S1244 526 1244 503 1168 474 1076 474 908 480 908 503Z', PATH, 'fill-rule="evenodd"')
    g += ellipse(1076, 508, 34, 7, '#1F7C70') + rect(1066, 136, 20, 372, LAGOON) + rect(1078, 136, 8, 372, '#0A4A52')
    g += group(shape('M-150-26H96L128 0 96 26H-150Z', SUN), 1106, 186, 1, -4) + group(shape('M150-26H-96L-128 0-96 26H150Z', '#fff'), 1040, 254, 1, 3) + group(shape('M-130-24H92L122 0 92 24H-130Z', LOTUS), 1110, 322, 1, 5)
    for x, y, w, r, c in ((1090, 187, 120, -4, INK), (1050, 253, 130, 3, INK), (1092, 320, 104, 5, '#fff')):
        g += group(rect(-w / 2, -5, w, 10, c, 'opacity=".9" rx="2"'), x, y, 1, r)
    return g

def write(folder):
    import os, scenes            # noqa: F401  (the smaller drawings add themselves to the list)
    os.makedirs(folder, exist_ok=True)
    for name, (title, background, fn, size, window) in ART.items():
        with open(os.path.join(folder, name + '.svg'), 'w') as out:
            out.write(picture(fn(), title, background, *size, window=window))
    return len(ART)
