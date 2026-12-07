"""Synthetic RGB pipeline and derived-data deletion model. No real photos/GPU."""
import copy
import math

COLORS = {'R': (255, 0, 0), 'G': (0, 255, 0), 'B': (0, 0, 255),
          'W': (255, 255, 255), 'K': (0, 0, 0), 'Y': (255, 255, 0),
          'C': (0, 255, 255), 'M': (255, 0, 255)}
SOURCE = (('R', 'G', 'B', 'W'), ('K', 'Y', 'C', 'M'))


def rotate_clockwise(rows):
    if not rows or not rows[0] or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError('nonempty rectangular input required')
    return tuple(tuple(column) for column in zip(*rows[::-1]))


def crop(rows, x, y, width, height):
    if any(type(n) is not int for n in (x, y, width, height)):
        raise ValueError('integer crop required')
    if min(x, y) < 0 or min(width, height) < 1 or x + width > len(rows[0]) or y + height > len(rows):
        raise ValueError('crop outside image')
    return tuple(tuple(row[x:x + width]) for row in rows[y:y + height])


def decode_srgb(byte):
    value = byte / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


def encode_srgb(value):
    encoded = 12.92 * value if value <= 0.0031308 else 1.055 * value ** (1 / 2.4) - 0.055
    return math.floor(max(0, min(1, encoded)) * 255 + 0.5)


def average(rows, linear_light=True):
    pixels = [COLORS[name] for row in rows for name in row]
    if linear_light:
        return tuple(encode_srgb(sum(decode_srgb(pixel[c]) for pixel in pixels) / len(pixels)) for c in range(3))
    return tuple(math.floor(sum(pixel[c] for pixel in pixels) / len(pixels) + 0.5) for c in range(3))


class Album:
    def __init__(self):
        self.photos = {'p1': {'owner': 'alice', 'version': 7, 'deleted': False}}
        self.derived = {name: {'p1': 7} for name in ('thumbnail', 'index', 'cache')}
        # Held outside a restorable snapshot in this model; a real system needs
        # durable, access-controlled revocation records and restoration procedures.
        self.revocations = {}

    def search(self, actor):
        return sorted(pid for pid in self.derived['index']
                      if pid in self.photos and not self.photos[pid]['deleted']
                      and self.photos[pid]['owner'] == actor)

    def snapshot(self):
        return copy.deepcopy((self.photos, self.derived))

    def delete(self, pid, actor):
        if pid not in self.photos or self.photos[pid]['owner'] != actor:
            raise PermissionError('owner required')
        version = max(self.photos[pid]['version'], self.revocations.get(pid, 0)) + 1
        self.revocations[pid] = version
        self._apply_revocations()

    def _apply_revocations(self):
        for pid, version in self.revocations.items():
            if pid in self.photos:
                self.photos[pid].update(version=version, deleted=True)
            for values in self.derived.values():
                values.pop(pid, None)

    def restore(self, snapshot):
        self.photos, self.derived = copy.deepcopy(snapshot)
        self._apply_revocations()


def demo():
    oriented = rotate_clockwise(SOURCE)
    selected = crop(oriented, 0, 0, 2, 2)
    print('Source 4x2: R G B W / K Y C M')
    print('Rotate clockwise to 2x4: ' + ' / '.join(' '.join(row) for row in oriented))
    print('Crop 2x2: ' + ' / '.join(' '.join(row) for row in selected))
    print('Encoded-channel average: %d %d %d' % average(selected, False))
    print('Linear-light average, encoded as sRGB: %d %d %d' % average(selected))
    print('Raw RGB payload only: input 24 bytes; thumbnail 3 bytes')
    print('Synthetic decode budget: 8 x 36 MB + 64 MB = 352 MB')
    album = Album()
    snapshot = album.snapshot()
    print('Private search: alice %s; bob %s' % (album.search('alice'), album.search('bob')))
    album.delete('p1', 'alice')
    print('Delete p1: version %d; derived copies %d' % (album.photos['p1']['version'], sum(len(v) for v in album.derived.values())))
    album.restore(snapshot)
    print('Restore old snapshot, replay revocation: search %s' % album.search('alice'))


if __name__ == '__main__':
    demo()
