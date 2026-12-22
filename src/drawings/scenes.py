"""The smaller drawings: Gilda's three promises on the home page, and her three programs as one trail."""
import art
from kit import *

SKIN, HAIR, JEANS = '#E3AE86', '#231A2E', '#33427C'

def big_tree(x, y, s=1.0, flip=False):
    g = shape('M-13 0C-9-60-10-150-13-232H13C10-150 9-60 13 0Z', '#0F5F58') + stroke('M2-170C20-186 34-196 46-214', '#0F5F58', 10)
    g += shape('M-96-226C-124-262-104-316-62-318C-52-366 26-378 48-338C94-344 120-292 94-256C104-214 48-196 14-210C-22-190-76-194-96-226Z', '#17766B')
    g += shape('M48-338C94-344 120-292 94-256C104-214 48-196 14-210C54-232 70-290 48-338Z', '#4DB39F')
    return f'<g transform="translate({f(x)} {f(y)}) scale({-s if flip else s} {s})">{g}</g>'

def person(x, y, s=1.0, coat=LAGOON, pose='walk', pack=None, hair=HAIR):
    """A small figure, about 130 tall, standing on (x, y)."""
    if pose == 'cheer':
        g = rect(-15, -44, 11, 44, JEANS) + rect(4, -44, 11, 44, JEANS) + stroke('M-17-88L-40-126M17-88L40-126', SKIN, 9.5)
    else:
        g = stroke('M-4-46L-16-2M6-46L18-4', JEANS, 12)
    g += shape('M-21-40L-18-92C-16-104 16-104 18-92L21-40Z', coat)
    if pack:
        g += shape('M-20-94C-38-96-40-84-39-70V-54C-39-46-30-44-20-46Z', pack) + rect(-37, -76, 17, 5, '#fff', 'opacity=".55"')
    if pose == 'walk':
        g += stroke('M10-88L28-66 40-70', SKIN, 9) + stroke('M44-92L38 0', '#8A5A2B', 5)
    g += shape('M-17-112C-24-146 22-150 18-116C22-100 16-92 8-92C-4-90-14-96-17-112Z', hair) + circle(3, -115, 14.5, SKIN) + shape('M-14-116C-16-138 20-140 18-120C8-124-2-122-6-112C-8-104-12-104-14-116Z', hair)
    return group(g, x, y, s)

# ---------------------------------------------------------------- what she promises

@art.art('reclaim-your-time', 'Someone dozing in a pink hammock with a book, and a dog asleep in the shade', '#FFDC68', (720, 540))
def hammock():
    g = rays(360, 286, 22, '#fff', .32, 900) + circle(360, 286, 132, '#FFF1B8')
    g += hill([(-20, 388), (150, 362), (360, 378), (560, 356), (740, 372)], '#A3DCCB') + hill([(-20, 440), (180, 414), (400, 430), (740, 404)], '#57B5A3')
    g += hill([(-20, 486), (200, 468), (420, 478), (740, 460)], '#2C9A89') + big_tree(112, 484, 1.22, flip=True) + big_tree(612, 478, 1.22)
    g += stroke('M124 262L188 306M600 256L536 304', '#8A5A2B', 6)
    # feet, head and book rest above the cloth
    g += stroke('M430 366L500 322', JEANS, 24) + shape('M492 306C506 292 526 304 520 322L508 334 490 326Z', '#fff')
    g += shape('M214 352C192 318 214 278 250 280C288 282 292 326 274 352Z', HAIR) + circle(262, 322, 27, SKIN) + shape('M236 322C232 292 270 284 284 304C268 304 256 314 254 334C246 338 238 334 236 322Z', HAIR) + stroke('M266 326C269 329 274 329 277 326', INK, 2.6)
    g += shape('M186 304C250 366 474 368 538 302C530 398 452 436 362 436S196 400 186 304Z', LOTUS) + shape('M538 302C530 398 452 436 362 436C440 418 500 372 538 302Z', LOTUS_DARK)
    g += stroke('M206 338C270 396 452 398 518 336', '#fff', 5, 'opacity=".5"')
    g += shape('M306 350L356 322 408 348 402 366 356 342 312 368Z', '#fff') + shape('M306 350L356 322 408 348 356 330Z', LAGOON)
    g += ellipse(372, 498, 92, 8, '#1F7C70') + dog(366, 496, 1.35)
    return g

@art.art('maximize-your-effectiveness', 'A small sailboat with the wind in its sails', SKY, (720, 540))
def sailing():
    g = rays(566, 142, 22, '#fff', .42, 900) + sun(566, 142, 48) + cloud(150, 112, .86, '#fff', '#E1F3F2') + cloud(600, 246, .5, '#fff', '#E1F3F2')
    g += hill([(-20, 344), (140, 306), (300, 330), (480, 338), (620, 300), (740, 318)], '#A3DCCB') + hill([(-20, 362), (200, 342), (420, 356), (740, 336)], '#57B5A3', 380)
    g += rect(0, 360, 720, 180, '#2F93A0') + rect(0, 478, 720, 62, '#23808E')
    for x, y, w in ((60, 392, 60), (560, 386, 74), (628, 430, 46), (90, 462, 84), (470, 508, 96), (264, 518, 56), (20, 428, 44), (612, 494, 60)):
        g += stroke(f'M{x} {y}h{w}', '#fff', 4, 'opacity=".34"')
    boat = stroke('M0-6V-300', '#8A5A2B', 9) + shape('M12-290C102-226 142-130 148-34H12Z', '#fff') + shape('M84-214C122-162 144-96 148-34H100C106-100 100-160 84-214Z', '#E3F1F2') + shape('M12-120H132C138-98 143-76 146-54H12Z', LOTUS)
    boat += shape('M-12-268C-64-196-104-112-116-34H-12Z', SUN) + shape('M-12-268C-40-196-54-112-58-34H-12Z', '#F4C24A') + shape('M4-300L46-314 4-328Z', LOTUS)
    boat += shape('M-74-10V-44C-74-60-42-60-42-44V-10Z', LAGOON) + shape('M-76-66C-78-90-40-92-40-68C-38-54-46-46-52-46C-66-46-74-52-76-66Z', HAIR) + circle(-56, -68, 11.5, SKIN) + shape('M-70-68C-70-84-44-86-43-72C-54-74-60-70-62-62Z', HAIR) + stroke('M-46-34L-24-20', SKIN, 7)
    boat += shape('M-136-16H166L128 46H-96C-118 44-130 14-136-16Z', INK) + shape('M-136-16H166L158-2H-131Z', '#fff')
    g += group(boat, 350, 402, 1, -3)
    g += shape('M206 447C250 436 300 454 344 446S440 438 512 447V474H206Z', '#2F93A0') + stroke('M190 452h56M508 450h72', '#fff', 5, 'opacity=".8"')
    g += stroke('M196 214C204 204 214 204 220 214C226 204 236 204 244 214M250 176C256 168 264 168 269 176C274 168 282 168 288 176', INK, 4.5)
    return g

@art.art('stay-on-track', 'A hiker on a golden trail marked with posts, heading for the sun', '#F6C9DA', (720, 540))
def trail():
    g = rays(486, 196, 22, '#fff', .4, 900) + sun(486, 196, 60)
    g += hill([(-20, 296), (150, 262), (320, 280), (490, 240), (740, 268)], '#A3DCCB')
    g += road([(452, 306, 22), (500, 284, 15), (512, 264, 10), (490, 246, 6)], '#FFC765')
    g += hill([(-20, 358), (160, 330), (330, 326), (520, 306), (740, 340)], '#57B5A3') + tree(604, 330, 1.05) + tree(640, 334, .8) + tree(84, 350, 1.1)
    g += road([(300, 446, 62), (420, 402, 44), (490, 366, 32), (470, 334, 24), (440, 318, 20)], '#FFBE51')
    g += hill([(-20, 440), (180, 402), (380, 418), (740, 392)], '#2C9A89')
    g += road([(30, 600, 230), (160, 536, 150), (300, 480, 96), (372, 440, 62), (392, 418, 46)], PATH)
    for x, y, h, w in ((424, 470, 118, 20), (518, 408, 76, 13), (554, 356, 48, 8.5)):
        g += ellipse(x + w * .3, y, w * 1.3, w * .3, '#1F7C70') + rect(x - w / 2, y - h, w, h, '#8A5A2B') + rect(x, y - h, w / 2, h, '#6E4520') + rect(x - w / 2, y - h * .86, w, h * .26, '#fff')
    g += ellipse(236, 500, 40, 7, '#E39A27') + person(236, 498, 1.32, LAGOON, 'walk', pack=LOTUS)
    return g

# ---------------------------------------------------------------- the three programs, one stretch of trail each

def pebbles(x, y, stones):
    """Balanced stones, built up from the ground. Each is (width, height, light, dark, nudge)."""
    g = ''
    for w, h, light, dark, dx in stones:
        a, b, top = x + dx - w / 2, x + dx + w / 2, y - h
        body = f'M{f(a)} {f(y - h * .46)}C{f(a)} {f(top + h * .06)} {f(a + w * .2)} {f(top)} {f(a + w * .42)} {f(top)}S{f(b)} {f(top + h * .04)} {f(b)} {f(y - h * .5)}S{f(b - w * .2)} {f(y)} {f(b - w * .48)} {f(y)}S{f(a)} {f(y - h * .02)} {f(a)} {f(y - h * .46)}Z'
        g += shape(body, light) + shape(f'M{f(a)} {f(y - h * .46)}C{f(a + w * .2)} {f(y - h * .14)} {f(b - w * .2)} {f(y - h * .14)} {f(b)} {f(y - h * .5)}C{f(b)} {f(y - h * .1)} {f(b - w * .2)} {f(y)} {f(b - w * .48)} {f(y)}S{f(a)} {f(y - h * .02)} {f(a)} {f(y - h * .46)}Z', dark)
        y -= h * .97
    return g

@art.art('program-1', 'A trailhead signpost in the morning mist', '#B4D8DD', (360, 250))
def trailhead():
    g = circle(66, 66, 30, '#fff', 'opacity=".55"')
    g += hill([(-20, 150), (110, 118), (240, 138), (380, 122)], '#9CCBC6', 260) + pine(60, 164, .68) + pine(98, 162, .9)
    g += hill([(-20, 188), (150, 166), (380, 184)], '#57B5A3', 260) + hill([(-20, 220), (150, 200), (380, 212)], '#2C9A89', 260)
    g += road([(-10, 296, 130), (76, 250, 80), (180, 230, 52), (290, 226, 42), (380, 232, 38)], PATH)
    g += cloud(44, 178, .5, '#fff', None) + cloud(146, 192, .3, '#fff', None) + cloud(334, 176, .42, '#fff', None)
    g += ellipse(238, 211, 22, 4.5, '#1F7C70') + rect(231, 52, 14, 159, '#8A5A2B') + rect(239, 52, 6, 159, '#6E4520')
    g += shape('M182 64H292L312 83 292 102H182Z', SUN) + rect(202, 80, 72, 6, INK, 'rx="2"') + shape('M194 112H276L294 129 276 146H194Z', LOTUS) + rect(210, 126, 54, 6, '#fff', 'rx="2"')
    return g

@art.art('program-2', 'Balanced stones beside the trail, with a dog looking on', SKY, (360, 250))
def halfway():
    g = cloud(66, 58, .5, '#fff', '#E1F3F2') + cloud(300, 40, .62, '#fff', '#E1F3F2')
    g += hill([(-20, 146), (120, 150), (250, 118), (380, 134)], '#A3DCCB', 260) + pine(318, 150, .84) + pine(348, 154, .62)
    g += hill([(-20, 184), (160, 176), (380, 172)], '#57B5A3', 260) + hill([(-20, 212), (150, 204), (380, 208)], '#2C9A89', 260)
    g += road([(-20, 236, 38), (100, 240, 38), (220, 236, 34), (380, 226, 30)], PATH) + ellipse(170, 216, 66, 7, '#1F7C70')
    g += pebbles(170, 217, ((112, 36, INK, '#0B0E28', 0), (88, 29, LAGOON, '#084650', -6), (70, 25, '#fff', '#D3E3E5', 6), (50, 21, LOTUS, LOTUS_DARK, -3), (33, 16, '#3FAE9B', '#2C8A7A', 3), (18, 11, SUN, '#EBB53A', 0)))
    g += dog(272, 215, .92, pose='sitting', flip=True)
    return g

@art.art('program-3', 'Someone cheering beside a flag at the top of the hill', '#FFDC68', (360, 250))
def summit():
    g = rays(262, 84, 20, '#fff', .36, 460) + circle(262, 84, 50, '#FFF1B8') + circle(262, 84, 38, '#fff', 'opacity=".5"')
    g += hill([(-20, 150), (90, 128), (220, 150), (380, 126)], '#A3DCCB', 260) + pine(36, 160, .8) + pine(66, 162, .58)
    g += hill([(-20, 196), (70, 182), (132, 146), (196, 108), (262, 136), (380, 172)], '#2C9A89', 260)
    g += road([(-20, 238, 40), (70, 236, 36), (170, 224, 30), (236, 204, 23), (214, 184, 17), (150, 172, 13), (162, 152, 9.5), (194, 136, 7), (198, 112, 5)], PATH)
    g += stroke('M222 116V34', INK, 5.5) + shape('M225 34C244 25 258 47 282 36V66C258 77 244 55 225 64Z', LOTUS) + person(184, 116, .54, LAGOON, 'cheer')
    return g
