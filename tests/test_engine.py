import tempfile
import unittest
from pathlib import Path

from engine.editor_ops import schedule_drag
from engine.qa_verify import check_ledger
from engine.stickman import ARMS, actor
from engine.strokes import Board
from engine.tts_align import caption_box, timestamp


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.board = Board()
        self.board.canvas("one",0)

    def test_all_primitives_share_one_pen(self):
        b = self.board
        b.box("card",100,120,140,70)
        b.grid("weight",300,300,2,3,24)
        b.arrow("relation",(200,200),(220,160),(280,160),(300,200))
        b.equation("sum","Σ α V",400,300,36)
        for pose in ARMS:
            actor(b,pose,300,200,1.5,pose)
        b.canvas("two",b.clock+.5)
        b.label("q","Q",400,300,32)
        self.assertTrue(all(s.end<t.start for s,t in zip(b.strokes,b.strokes[1:])))
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as directory:
            ledger = Path(directory)/"ledger.json"
            b.export(ledger)
            result = check_ledger(ledger,ledger.with_name("review.json"))
        self.assertEqual(result["peak_simultaneous_writing"],1)
        self.assertEqual(result["stroke_count"],len(b.strokes))

    def test_wobble_is_stable_and_path_grows(self):
        for b in (self.board, other := Board()):
            if not b.cuts:
                b.canvas("one",0)
            b.path("paper",[(100,100),(300,112)])
        s = self.board.strokes[0]
        self.assertEqual(s.points,other.strokes[0].points)
        self.assertLess(len(s.visible(s.end/2)),len(s.visible(s.end)))
        self.assertEqual(s.visible(s.end/3),s.visible(s.end/3))

    def test_drag_geometry_and_pause(self):
        b = self.board
        b.box("card",100,120,140,70)
        edit = schedule_drag(b,"card",(230,-30),(1,1.3,2.7,3,3.2),"match")
        self.assertEqual(edit.offset(0),(0,0))
        self.assertEqual(edit.offset(2),(115,-15))
        self.assertEqual(edit.offset(4),(230,-30))
        pos = [edit.offset(f/24)[0] for f in range(24,78)]
        self.assertEqual(pos,sorted(pos))
        self.assertGreater(len(set(pos)),25)
        a,bounds = edit.box(1),edit.box(3.3)
        self.assertEqual([v-u for u,v in zip(a,bounds)],[230,-30,230,-30])
        b.path("result",[(300,200),(350,205)])
        self.assertGreaterEqual(b.strokes[-1].start,edit.end)
        with self.assertRaises(ValueError):
            b.hold_until(1)

    def test_second_drag_starts_at_first_landing(self):
        b = self.board
        b.box("query",120,160,100,60)
        first = schedule_drag(b,"query",(220,40),(1,1.2,2.1,2.4,2.6),"first key")
        second = schedule_drag(b,"query",(150,-30),(3,3.2,4.1,4.4,4.6),"second key")
        self.assertEqual(second.box(second.select),first.box(first.end))
        self.assertEqual(second.offset(second.end),(370,10))
        self.assertEqual(second.evidence()["intermediate_bounds_px"][0],
                         first.box(first.end)[0]+75)

    def test_caption_boundaries(self):
        box = caption_box("小明的值在加权求和时占得越多。")
        self.assertTrue(80<=box[0]<box[2]<=1200)
        self.assertTrue(648<=box[1]<box[3]<=700)
        for invalid in ("查"*50,"小明\n小红","",chr(0x10ffff)):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                caption_box(invalid)
        self.assertEqual(timestamp(59.9999),"00:01:00,000")
