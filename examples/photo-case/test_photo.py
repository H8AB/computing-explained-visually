import unittest
from photo import Album, SOURCE, average, crop, decode_srgb, encode_srgb, rotate_clockwise


class PhotoTests(unittest.TestCase):
    def test_orientation_then_crop_and_no_source_mutation(self):
        oriented = rotate_clockwise(SOURCE)
        self.assertEqual(oriented, (('K', 'R'), ('Y', 'G'), ('C', 'B'), ('M', 'W')))
        self.assertEqual(crop(oriented, 0, 0, 2, 2), (('K', 'R'), ('Y', 'G')))
        self.assertEqual(SOURCE[0], ('R', 'G', 'B', 'W'))
        self.assertEqual(rotate_clockwise(rotate_clockwise(rotate_clockwise(oriented))), SOURCE)

    def test_light_average_differs_from_encoded_average(self):
        selected = (('K', 'R'), ('Y', 'G'))
        self.assertEqual(average(selected, False), (128, 128, 0))
        self.assertEqual(average(selected), (188, 188, 0))

    def test_all_byte_values_roundtrip_srgb(self):
        for byte in range(256):
            self.assertEqual(encode_srgb(decode_srgb(byte)), byte)

    def test_crop_bounds(self):
        for args in [(-1, 0, 1, 1), (0, 0, 0, 1), (3, 1, 2, 1), (0, 0, 1.0, 1)]:
            with self.assertRaises(ValueError):
                crop(SOURCE, *args)

    def test_access_deletion_and_restore(self):
        album = Album()
        snapshot = album.snapshot()
        self.assertEqual(album.search('alice'), ['p1'])
        self.assertEqual(album.search('bob'), [])
        with self.assertRaises(PermissionError):
            album.delete('p1', 'bob')
        album.delete('p1', 'alice')
        album.restore(snapshot)
        self.assertEqual(album.photos['p1']['version'], 8)
        self.assertTrue(album.photos['p1']['deleted'])
        self.assertEqual(album.search('alice'), [])
        self.assertTrue(all(not values for values in album.derived.values()))


if __name__ == '__main__':
    unittest.main()
