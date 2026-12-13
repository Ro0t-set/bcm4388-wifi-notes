import tempfile
import unittest
from pathlib import Path
from struct import pack_into
import check
import inventory
from mask import model


class Notes(unittest.TestCase):
    def test_mask(self):
        self.assertEqual(list(model()), [(0,20,0),(1,40,0),(2,80,1),(3,160,1)])
        self.assertEqual(sum(r[2] for r in model(15)),4)
        self.assertRaises(ValueError,list,model(256))

    def test_aliases_and_duplicates(self):
        with tempfile.TemporaryDirectory() as root:
            folder = Path(root)/'C-4388__s-TEST'
            folder.mkdir()
            (folder/'sample.trx').write_bytes(b'fake phy_rxiqest_sweep')
            (folder/'alias.trx').symlink_to('sample.trx')
            for name in ('one.txt','two.txt'):
                (folder/name).write_bytes(b'enable_ppkt_rxiq=1\r\nppkt_rxiq_bw=12\r\n')
            rows, counts = inventory.inventory(Path(root))
            self.assertEqual(len(rows),1)
            self.assertEqual(rows[0][-1],1)
            self.assertEqual(counts[-1],['ALL',2,1,2])
            (Path(root)/'outside.txt').write_text('test')
            (folder/'bad.txt').symlink_to('../outside.txt')
            self.assertRaises(ValueError, inventory.inventory, Path(root))

    def test_unknown_stops(self):
        with self.assertRaisesRegex(ValueError,'Unknown SHA'):
            check.inspect(b'not an image')

    def test_table_order(self):
        data = bytearray(0x5e114)
        for i in range(5):
            pos = (4-i)*8
            pack_into('<I',data,0x5e100+i*4,check.BASE+pos)
            pack_into('<4H',data,pos,i,i,i+1,i+1)
        self.assertEqual(check.tables(data)[3],(3,3,4,4))
        data[0] = 100
        self.assertRaises(ValueError, check.tables, data)

    def test_branch(self):
        # Synthetic Thumb BL to the next instruction, and a branch back to itself.
        self.assertEqual(check.branch(bytes.fromhex('00f000f8'),0),check.BASE+4)
        self.assertEqual(check.branch(bytes.fromhex('fff7feff'),0),check.BASE)
