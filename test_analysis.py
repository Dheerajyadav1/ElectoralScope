import unittest
from analysis import prepare, within


class Results(unittest.TestCase):
    def test_coverage(self):
        rows = prepare()
        self.assertEqual(len(rows), 542)
        self.assertEqual(len({r['state'] for r in rows}), 36)
        self.assertEqual(sum(r['previous'] is not None for r in rows), 504)
        self.assertEqual(sum((r['change'] or 0)<0 for r in rows), 332)
        self.assertFalse(any(r['state']=='Gujarat' and r['pc']=='24' for r in rows))

    def test_lucknow(self):
        r = next(r for r in prepare() if r['seat']=='Lucknow')
        self.assertEqual(r['change'], -2.33)
        self.assertAlmostEqual(r['gap'], 11.97, places=2)

    def test_centering(self):
        rows = [dict(state=s,turnout=t,gap=offset-2*t)
                for s,offset in [('A',150),('B',200)] for t in [50,60,70]]
        n,slope,p = within(rows,99)
        self.assertEqual((n,slope),(6,-2))
        self.assertTrue(0<p<=1)
