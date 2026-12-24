"""Make the ghost girl's scene from the player's own disc.

Her model, artwork and starting pose are read from the disc. What this file adds is our own: how she sits up, turns,
lowers her arms and settles over 249 film frames. Only + - * / and square roots are used, so that every computer
gets the same bytes."""
import hashlib
import struct
from collections import Counter, defaultdict

FILES = {'anm': (0x322, 235), 'ilm': (0x5951, 59), 'tim': (0x5959, 66)}  # first sector, length in 256-byte steps
RESULT = '4e1dab9cc6299b90e513b211ff680e38c70101e757364926f65bdc14a8593362'
FRAMES = range(1, 213)  # the film frames in which she can be seen
YAW = -47
PI = 3.141592653589793
# How far the forearms are moved clear of the dress, frame by frame, along one direction.
CLEAR_WAY = (-1.0, 0.0, .32)
CLEAR = tuple(map(float, '''
5.86877934 5.86438045 5.88949434 5.93894174 6.03903243 6.20579585 6.64692034 6.64013521 6.6597145
6.71170885 6.66725575 6.5967453 6.56781151 6.55384997 6.55009514 6.55165181 6.55684934 6.56774105
6.59866746 6.59866746 6.60420872 6.60935552 6.64053268 6.204593 6.0496705 5.96435173 5.93104331
5.93812122 5.92203692 5.91324064 5.93821509 5.92225164 5.97532733 5.98215277 5.94250193 5.61048372
5.48025456 5.4095543 5.38789689 5.37028699 5.39736986 5.33953896 5.32813619 5.32813619 5.30811756
5.30134414 5.29473483 5.2927569 5.2927569 5.30854354 5.3762769 5.51958783 5.9223659 5.95183678
5.96728392 5.96063044 5.90605985 5.89194644 5.91758318 5.99161308 6.09975993 6.78697884 6.13570612
6.12374354 6.21693172 6.59895786 6.63271966 6.58398432 6.60467691 6.61890608 6.5841142 6.58503526
6.59483084 6.62521964 6.62521964 6.62334339 6.63860917 6.71170885 6.69151553 6.61121782 6.60935552
6.57438039 6.18516732 6.09226023 6.10867693 6.76873789 6.0855683 5.99855526 5.95632414 5.98270731
6.01476078 6.01379294 6.04200433 6.08076022 6.12674541 5.67275895 5.52482633 5.4595386 5.4669457
5.59540668 5.6556725 5.89083209 6.20345116 6.87558556 7.1782004 6.39495348 6.30588987 6.3884528
6.6324284 7.02934265 8.2583297 7.75072011 8.04045843 8.037384 7.59538362 7.60363261 6.75482109
6.81341454 5.4599736 5.58583026 4.30827262 4.12773163 3.16943309 3.02258607 1.68417711 1.06512937
0.661332323 0.594643269 0.205795828 0.0764609084 0.0190574539 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0 0
0 0 0 0 0 0 0 0 0 0 0 0
'''.split()))


def nearest(x):
    """Round to a whole number, halves to even."""
    return int(round(x))


def sine(x):
    x -= 2 * PI * nearest(x / (2 * PI))
    term = total = x
    for n in range(2, 32, 2):
        term *= -x * x / (n * (n + 1))
        total += term
    return total


def ease(k, a, b):
    x = min(1.0, max(0.0, (k - a) / (b - a)))
    return x * x * (3 - 2 * x)


def turn(axis, degrees):
    a = degrees * PI / 180
    s, c = sine(a), sine(a + PI / 2)
    i, j = (axis + 1) % 3, (axis + 2) % 3
    m = [[0.0] * 3 for _ in range(3)]
    m[axis][axis] = 1.0
    m[i][i] = m[j][j] = c
    m[j][i], m[i][j] = s, -s
    return m


def times(*ms):
    out = ms[0]
    for b in ms[1:]:
        out = [[out[r][0] * b[0][c] + out[r][1] * b[1][c] + out[r][2] * b[2][c] for c in range(3)] for r in range(3)]
    return out


def move(m, v):
    return [m[r][0] * v[0] + m[r][1] * v[1] + m[r][2] * v[2] for r in range(3)]


def flip(m):
    return [[m[c][r] for c in range(3)] for r in range(3)]


def inverse(m):
    (a, b, c), (d, e, f), (g, h, i) = m
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    return [[(e * i - f * h) / det, (c * h - b * i) / det, (b * f - c * e) / det],
            [(f * g - d * i) / det, (a * i - c * g) / det, (c * d - a * f) / det],
            [(d * h - e * g) / det, (b * g - a * h) / det, (a * e - b * d) / det]]


def squared(m):
    """The nearest pure rotation."""
    for _ in range(60):
        n = flip(inverse(m))
        new = [[(m[r][c] + n[r][c]) / 2 for c in range(3)] for r in range(3)]
        done = max(abs(new[r][c] - m[r][c]) for r in range(3) for c in range(3)) < 1e-15
        m = new
        if done:
            break
    return m


def pose(anm, key):
    """Every bone's turn and place for one key, in the game's own whole-number steps."""
    start, turns, moves, size, bones, _, _, _, _, shift, lift = struct.unpack_from('<HBBHBbIIHBB', anm, 0)
    base = start + size * key
    out = [([4096, 0, 0, 0, 4096, 0, 0, 0, 4096], [0, 0, 0])]
    for i in range(1, bones):
        parent, r, t, *at = struct.unpack_from('<6b', anm, 20 + i * 6)
        if t >= 0:
            at = struct.unpack_from('<3b', anm, base + t * 3)
        at = [v << shift for v in at]
        if t == 0:
            at[1] -= lift
        rot = [v << 5 for v in struct.unpack_from('<9b', anm, base + moves * 3 + r * 9)] if r >= 0 else out[0][0]
        if not 0 <= parent < i:
            raise ValueError('Unexpected skeleton')
        p, q = out[parent]
        out.append(([sum(p[a * 3 + k] * rot[k * 3 + b] for k in range(3)) >> 12 for a in range(3) for b in range(3)],
                    [(sum(p[a * 3 + k] * at[k] for k in range(3)) >> 12) + q[a] for a in range(3)]))
    return [([[v / 4096 for v in r[a:a + 3]] for a in (0, 3, 6)], t) for r, t in out]


def perform(anm):
    """Our movement for the 249 film frames, starting from the first pose on the disc."""
    if struct.unpack_from('<HBBHB', anm, 0) != (404, 19, 1, 174, 20) and struct.unpack_from('<H', anm, 0)[0] != 404:
        raise ValueError('Unexpected animation')
    out = bytearray(anm[:404])
    struct.pack_into('<H', out, 16, 249)
    first = struct.unpack_from('<171b', anm, 407)
    base = [[[first[n * 9 + r * 3 + c] / 127 for c in range(3)] for r in range(3)] for n in range(19)]
    parent = [struct.unpack_from('<b', out, 20 + i * 6)[0] for i in range(20)]
    start = [r for r, _ in pose(anm, 0)]
    for k in range(249):
        rise, spin, lower, settle = ease(k, 94, 109), ease(k, 99, 134), ease(k, 110, 135), ease(k, 169, 204)
        lean = -9 * (1 - spin) + 1.1 * sine(k * .106)
        world = [turn(0, 0)]
        out += anm[404:407]
        for i, r in enumerate(base, 1):
            above = world[parent[i]]
            a = times(above, r)
            if i == 1:
                a = times(turn(1, 28 * spin), turn(0, lean), a)
            if i == 2:
                a = times(turn(1, 36 * rise - 7 * spin), turn(0, -32 * (1 - rise) - 8 * rise + 6 * settle), a)
            if i in (4, 8):
                a = times(turn(1, 28 * spin), turn(0, 12 * (1 - lower)), start[i])
            if i in (5, 9):
                a = times(turn(1, 28 * spin + (1 if i == 5 else -1) * 32 * (1 - lower)),
                          turn(0, (96 + 3 * sine(k * .093)) * (1 - lower) + 5 * lower), start[i])
            if i in (12, 15):
                a = times(turn(0, -13 if i == 12 else 11), a)
            if i in (14, 17):
                a = start[i]
            a = squared(a)
            out += struct.pack('<9b', *(nearest(min(1.0, max(-1.0, v)) * 127) for row in times(flip(above), a) for v in row))
            world.append(a)
    struct.pack_into('<I', out, 12, len(out))
    return bytes(out)


def model(ilm, rest):
    """Corners, the bone each belongs to, and the triangles with their place in the artwork."""
    get = lambda fmt, at: struct.unpack_from('<' + fmt, ilm, at)
    if ilm[:2] != b'0\x06':
        raise ValueError('Unexpected model')
    mats, parts, order = get('I', 4)[0], get('I', 12)[0], get('I', 16)[0]
    rows = [get('H', mats + i * 24 + 16)[0] >> 6 for i in range(ilm[3])]
    read, pool = [], {}
    for i in range(ilm[8]):
        at = parts + i * 16
        bone = int(ilm[at:at + 2].decode('ascii'))
        meshes = []
        for n in range(ilm[at + 8]):
            m = get('I', at + 12)[0] + n * 24
            prims, xy, z = get('3I', m + 4)
            meshes.append((ilm[m], prims, [(*get('hh', xy + 4 * v), get('h', z + 2 * v)[0]) for v in range(ilm[m + 1])]))
        read.append((bone, ilm[at + 9], meshes))
    used = {}
    for i in ilm[order:order + ilm[8]]:
        for n, (count, prims, corners) in enumerate(read[i][2]):
            for v in range(len(corners)):
                pool[read[i][1] + v] = (i, n, v)
            for p in range(count):
                quad = ilm[prims + p * 20 + 12:prims + p * 20 + 16]
                used[i, n, p] = [pool[v] for v in quad[:3 if quad[3] == 255 else 4]]
    points, bones, faces = [], [], []
    for i, (bone, _, meshes) in enumerate(read):
        refs = [(i, n, v) for n, m in enumerate(meshes) for v in range(len(m[2]))]
        have = set(refs)
        for n, m in enumerate(meshes):
            for p in range(m[0]):
                for r in used[i, n, p]:
                    if r not in have:
                        have.add(r)
                        refs.append(r)
        index = {r: len(points) + j for j, r in enumerate(refs)}
        for r in refs:
            turned, at = rest[read[r[0]][0]]
            points.append([float('%.6f' % (q + a)) for q, a in zip(move(turned, read[r[0]][2][r[1]][2][r[2]]), at)])
            bones.append(bone)
        for n, (count, prims, _) in enumerate(meshes):
            for p in range(count):
                at = prims + p * 20
                uv = [tuple(ilm[at + o:at + o + 2]) for o in (0, 4, 8, 10)]
                row = (get('H', at + 2)[0] >> 6) - rows[get('H', at + 6)[0] >> 8 & 127]
                refs = used[i, n, p]
                loop = (0, 1, 2) if len(refs) == 3 else (0, 1, 3, 2)
                for tri in ((0, 1, 2),) if len(refs) == 3 else ((0, 1, 2), (0, 2, 3)):
                    faces.append(([index[refs[loop[c]]] for c in tri], [uv[loop[c]] for c in tri], row))
    return points, bones, faces


def join(points, faces):
    """Find corners that share a seam, and close the small openings left in the clothes."""
    edges = Counter(tuple(sorted((ix[c], ix[(c + 1) % 3]))) for ix, _, _ in faces for c in range(3))
    groups = defaultdict(set)
    for (a, b), n in edges.items():
        if n == 1:
            for q in (a, b):
                groups[tuple(nearest(v * 10000) for v in points[q])].add(q)
    owner = list(range(len(points)))
    for g in groups.values():
        for q in g:
            owner[q] = min(g)
    joined = Counter(tuple(sorted((owner[a], owner[b]))) for a, b in edges.elements())
    loose = [e for e, n in joined.items() if n == 1]
    near = defaultdict(list)
    for a, b in loose:
        near[a].append(b)
        near[b].append(a)
    left = {tuple(sorted(e)) for e in loose}
    look = {owner[i]: (uv[c], row) for ix, uv, row in faces for c, i in enumerate(ix)}
    while left:
        a, b = min(left)
        ring = [a, b]
        left.remove((a, b))
        while b != a:
            c = next(i for i in near[b] if tuple(sorted((i, b))) in left)
            left.remove(tuple(sorted((b, c))))
            b = c
            ring.append(b)
        for i in range(1, len(ring) - 2):
            uv, row = look[a]
            faces.append(([a, ring[i], ring[i + 1]], [uv] * 3, row))
    return owner


def shape(anm, key, local, bones):
    """Her corners in one frame, with the finer bends added."""
    k = key
    spin, up = ease(k, 98, 138), ease(k, 93, 109)
    bend = {2: (-2 + 4 * up, -6 * up + 4 * spin, -6 * (up - spin)), 6: (-17 * (1 - spin), 12 * spin, 14 * (1 - spin)),
            10: (-13 * (1 - spin), -10 * spin, -12 * (1 - spin)), 12: (-10 * (1 - spin), 0, -4 * (1 - spin)),
            15: (10 * (1 - spin), 0, 4 * (1 - spin))}
    rest = pose(anm, key)
    world = [rest[0]]
    for i in range(1, len(rest)):
        up_to = struct.unpack_from('<b', anm, 20 + i * 6)[0]
        change = times(world[up_to][0], inverse(rest[up_to][0]))
        step = move(change, [a - b for a, b in zip(rest[i][1], rest[up_to][1])])
        x, y, z = bend.get(i, (0, 0, 0))
        world.append((times(change, turn(2, z), turn(1, y), turn(0, x), rest[i][0]), [a + b for a, b in zip(world[up_to][1], step)]))
    face = turn(1, YAW)
    return [move(face, [a + b - c for a, b, c in zip(move(world[n][0], v), world[n][1], rest[1][1])]) for v, n in zip(local, bones)]


def picture(tim):
    at = 8 + struct.unpack_from('<I', tim, 8)[0]
    colours = struct.unpack_from('<%dH' % ((at - 20) // 2), tim, 20)
    w, h = struct.unpack_from('<2H', tim, at + 8)
    if (w, h) != (64, 128):
        raise ValueError('Unexpected artwork')
    dots = b''.join(bytes((b & 15, b >> 4)) for b in tim[at + 12:at + 12 + w * h * 2])
    return len(colours) // 16, dots, bytes((c >> s & 31) * 8 for c in colours for s in (0, 5, 10))


def make(anm, ilm, tim):
    rest = pose(anm, 0)
    points, bones, faces = model(ilm, rest)
    back = [inverse(r) for r, _ in rest]
    local = [move(back[n], [a - b for a, b in zip(p, rest[n][1])]) for p, n in zip(points, bones)]
    owner = join(points, faces)
    share = Counter(owner)
    arms = {owner[i] for i, n in enumerate(bones) if n in (5, 6)}
    size = (CLEAR_WAY[0] ** 2 + CLEAR_WAY[1] ** 2 + CLEAR_WAY[2] ** 2) ** .5
    acted = perform(anm)
    rows, dots, colours = picture(tim)
    out = bytearray(struct.pack('<4H', len(FRAMES), len(points), len(faces) * 3, rows))
    for k in FRAMES:
        total = {o: [0.0, 0.0, 0.0] for o in share}
        for p, o in zip(shape(acted, k, local, bones), owner):
            for c in range(3):
                total[o][c] += p[c] / share[o]
        floor = max(p[1] for p in total.values())
        for p in total.values():
            p[1] -= floor
        for o in arms:
            for c in range(3):
                total[o][c] += CLEAR[k - 1] * CLEAR_WAY[c] / size
        for o in owner:
            out += struct.pack('<3h', *(nearest(v * 64) for v in total[o]))
    for ix, uv, row in faces:
        head = row == 0 and bones[ix[0]] == 2
        for i, (u, v) in zip(ix, uv):
            out += struct.pack('<H4B', i, u, v, row, head)
    return bytes(out + dots + colours)


def read(disc, first, length):
    with disc.open('rb') as f:
        f.seek(first * 2352)
        return b''.join(f.read(2352)[24:2072] for _ in range((length + 7) // 8))[:length * 256]


def generate(disc, source):
    data = make(*(read(disc, *FILES[n]) for n in ('anm', 'ilm', 'tim')))
    if hashlib.sha256(data).hexdigest() != RESULT:
        raise ValueError('Disc reconstruction mismatch (ghost girl)')
    (source / 'cab/girl95.bin').write_bytes(data)
