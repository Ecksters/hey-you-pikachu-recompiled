"""Offline checks. No ROM, models, raw logs, network or microphone required."""
import unittest

from trace import address_check, crc8, frames, packet, registration, result, validate


class ReferenceTests(unittest.TestCase):
    def test_config(self):
        for payload, check in [('00000100',0x97), ('02003400',0x35), ('05000000',0x4e),
                               ('00000600',0x78), ('00000700',0xef)]:
            self.assertEqual(crc8(bytes.fromhex(payload)), check)
        for x in (0x1e0c,0x6e07,0x080e,0x5618,0x030f,0x9813,0x0219):
            self.assertEqual(address_check(x >> 5), x & 31)
        for bad in ('03.03.0B0000.010000','03.01.0D1E0D.00','03.01.0B0000.010097'):
            with self.assertRaises(ValueError):
                packet(bad)

    def test_english(self):
        # Synthetic two-unit record. Right aligned with command, reserved and final words.
        rec = [6,2,0x03fc,0x0024]
        rec.append(-sum(rec) & 0xffff)
        validate(rec)
        data = b''.join(x.to_bytes(2,'little') for x in [3,0,*rec,0])
        self.assertEqual(registration(data.rjust(80,b'\0'),'US'),'0006 0002 03FC 0024 FBD8')
        for wrong in [rec[:-1], [7,*rec[1:-1],rec[-1]-1], [*rec[:-1],0]]:
            with self.assertRaises(ValueError):
                validate(wrong)
        self.assertEqual([frames(v) for v in (3,6,9,0x369,0x3d8,0x3db,0x423,0x426)], [1,1,3,2,2,3,3,1])
        for v in [0,4,0x43e]:
            with self.assertRaises(ValueError):
                frames(v)

    def test_japanese(self):
        body = bytes.fromhex('03000000 b582f182b182a482 0000')
        self.assertEqual(registration(body.rjust(20,b'\0'),'JP'),'しんこう')

    def test_result(self):
        frame = '03.25.090000.80000F00000002009D057C07B004000077040400CC041000F9041400030505001205400097'
        op,_,rx = packet(frame)
        self.assertEqual(op,9)
        self.assertEqual(result(rx),['80000f00',0,2,1437,1916,1200,0,1143,4,1228,16,1273,20,1283,5,1298,64])
        with self.assertRaises(ValueError):
            result(rx[:-1]+b'\0')


if __name__ == '__main__':
    unittest.main()
