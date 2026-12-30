"""python3 -I tools/pilot/test_count.py

SYNTHETIC votes. The columns and the shape of the JSON in them are those of Zooniverse's own program that writes the export:
lib/formatter/csv/classification.rb and annotation_for_csv.rb in github.com/zooniverse/panoptes, read on 2026-12-30. Expected numbers are counted by hand."""
import csv, importlib.util, io, json, os, pathlib, tempfile, unittest
from contextlib import redirect_stderr, redirect_stdout

spec = importlib.util.spec_from_file_location("count_votes", os.path.join(os.path.dirname(os.path.abspath(__file__)), "count.py"))
c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)

COLUMNS = "classification_id user_name user_id user_ip workflow_id workflow_name workflow_version created_at gold_standard expert metadata annotations subject_data subject_ids".split()
TEXT = {v: k for k, v in c.ANSWERS.items()}
START = "2027-01-15T18:00"


class Export:
    """Votes, one a minute from midnight on January 16, unless they say when."""
    def __init__(s): s.rows = []
    def vote(s, person, picture, said, minute=None, workflow="77", text=None, day=16):
        n = len(s.rows) + 1
        m = n if minute is None else minute
        s.rows.append(dict(zip(COLUMNS, [
            str(1000 + n), f"name-of-{person}" if person else "not-logged-in-1a2b3c4d5e", str(500000 + person) if person else "", "1a2b3c4d5e", workflow, "Dips", "3.7",
            f"2027-01-{day} {m // 60:02}:{m % 60:02}:00 UTC", "", "",
            json.dumps({"source": "api", "started_at": "2027-01-16T10:00:00.000Z", "finished_at": "2027-01-16T10:00:24.500Z", "utc_offset": "25200"}),
            json.dumps([{"task": "T0", "task_label": "What does the light do?", "value": TEXT[said] if text is None else text}]),
            json.dumps({str(9000 + int(picture)): {"retired": None, "image": f"{picture}.png", "picture": picture}}), str(9000 + int(picture))])))
        return s
    def read(s): return c.read(s.rows, "77", START)
    def save(s, path):
        with open(path, "w", newline="") as f: w = csv.DictWriter(f, COLUMNS); w.writeheader(); w.writerows(s.rows)


def key():
    """001 to 008 real eclipses, 009 to 015 SIMULATED A, 016 to 030 B, 031 to 040 lopsided, 041 to 045 two bottoms, 046 to 120 open."""
    def of(i):
        if i <= 15: return dict(group="test", answer="A", origin="SIMULATED" if i > 8 else "Real", **({"shape": "even"} if i > 8 else {}))
        if i <= 30: return dict(group="test", answer="B", origin="SIMULATED", shape="pulsating")
        if i <= 45: return dict(group="test", answer="C", origin="SIMULATED", shape="slow_then_fast" if i <= 40 else "two_bottoms")
        return dict(group="open", answer=None, origin="Real")
    return {"salt": "s", "pictures": [{"picture": f"{i:03}", "what": f"star {i}", **of(i)} for i in range(1, 121)] + [{"picture": "A1", "group": "explain", "answer": "A", "origin": "Real", "what": "a pair"}]}


def whole_round():
    """Five votes for each picture. Real eclipses: all are settled as A. SIMULATED A: three of seven get four A and one that cannot tell, four get three A and two C.
    So A has 8 + 3 = 11. B: ten get five B, five get five that cannot tell: 10. Lopsided: nine get four C and one A, one gets five A. Two bottoms: all get
    three C and two B. So C has 9. Open: 40 get five A, 3 get five C, 32 get three A and two B: 43."""
    said = {}
    for i in range(1, 121):
        said[f"{i:03}"] = ("AAAAA" if i <= 8 else "AAAA?" if i <= 11 else "AAACC" if i <= 15 else "BBBBB" if i <= 25 else "?????" if i <= 30 else "CCCCA" if i <= 39 else "AAAAA" if i == 40
                          else "CCCBB" if i <= 45 else "AAAAA" if i <= 85 else "CCCCC" if i <= 88 else "AAABB")
    e = Export()
    for person in range(5):
        for picture, votes in said.items(): e.vote(person + 1, picture, votes[person], minute=person * 120 + int(picture))
    return e


class Texts(unittest.TestCase):
    def test_the_choices_for_zooniverse_are_those_that_are_counted(self):
        # Each choice stands alone in a box of texts.md, because the owner copies it by hand.
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "zooniverse", "texts.md"), encoding="utf-8") as f: boxes = f.read().split("```")[1::2]
        self.assertEqual([b.strip() for b in boxes if b.strip() in c.ANSWERS], list(c.ANSWERS))


class Votes(unittest.TestCase):
    def test_the_first_five_with_an_account_count_and_one_for_each_person(self):
        e = Export().vote(1, "017", "B").vote(2, "017", "B").vote(0, "017", "A").vote(1, "017", "C").vote(3, "017", "A").vote(4, "017", "?").vote(5, "017", "B").vote(6, "017", "C")
        e.vote(1, "018", "A", workflow="78").vote(1, "018", "A", day=15)
        votes, left_out, seconds, people = e.read()
        self.assertEqual(votes, {"017": ["B", "B", "A", "?", "B"]})
        self.assertEqual(dict(left_out), {"without an account": 1, "again by the same person": 1, "after the fifth for that picture": 1, "in another workflow": 1, "before the round began": 1})
        self.assertEqual((people, seconds), (6, [24.5] * 5))

    def test_time_decides_and_not_the_order_in_the_file(self):
        e = Export().vote(1, "001", "C", minute=30).vote(1, "001", "A", minute=20)
        self.assertEqual(e.read()[0], {"001": ["A"]})

    def test_the_round_begins_on_the_minute(self):
        for minute, votes in ((17 * 60 + 59, {}), (18 * 60, {"001": ["A"]})): self.assertEqual(Export().vote(1, "001", "A", minute=minute, day=15).read()[0], votes)

    def test_who_saw_a_picture_in_the_trial_does_not_vote_on_it_again(self):
        for trial in (dict(day=15), dict(workflow="78", day=15)):
            votes, left_out, _, people = Export().vote(1, "001", "A", **trial).vote(1, "001", "C").vote(1, "002", "B").vote(2, "001", "B").read()
            self.assertEqual((votes, people), ({"001": ["B"], "002": ["B"]}, 2))
            self.assertEqual(left_out["by somebody who saw that picture in the trial"], 1)

    def test_the_round_ends_after_four_weeks(self):
        # START is January 15, 18:00, so the end is February 12, 18:00.
        for at, votes in (("2027-02-12 17:59:59 UTC", {"001": ["A"]}), ("2027-02-12 18:00:00 UTC", {})):
            e = Export().vote(1, "001", "A"); e.rows[0]["created_at"] = at
            self.assertEqual(e.read()[0], votes)

    def test_of_two_votes_in_the_same_second_the_one_with_the_smaller_number_is_first(self):
        e = Export().vote(1, "001", "C", minute=5).vote(1, "001", "A", minute=5)
        e.rows[0]["classification_id"], e.rows[1]["classification_id"] = "1000", "999"
        self.assertEqual(e.read()[0], {"001": ["A"]})

    def test_a_number_without_its_zeros_is_the_same_picture(self):
        # A spreadsheet program that has opened manifest.csv makes 1 of 001.
        self.assertEqual(Export().vote(1, "1", "A").vote(2, "001", "B").read()[0], {"001": ["A", "B"]})

    def test_a_picture_with_four_votes_lacks_one(self):
        self.assertIn("Pictures that lack votes: 001, 003, 004", c.progress({"001": list("AAAA"), "002": list("AAAAA")}, {}, 5))

    def test_a_broken_row_is_named_and_left_out_and_the_others_count(self):
        # What a row can hold that is no vote. "unknown answer label" is what Zooniverse writes if it cannot find the text of an answer.
        for column, sent, why in (("annotations", json.dumps([{"task": "T0", "value": "unknown answer label"}]), "an answer that is none of the four"),
                                  ("annotations", json.dumps([{"task": "T0", "value": ["secret words"]}]), "an answer that is none of the four"), ("annotations", "[]", "an answer that is none of the four"),
                                  ("annotations", "[" * 200000, "cannot be read"), ("annotations", "secret words", "cannot be read"), ("annotations", None, "cannot be read"),
                                  ("subject_data", json.dumps({"9001": {"retired": None}}), "no number of a picture, so perhaps manifest.csv was not uploaded with the pictures"),
                                  ("subject_data", json.dumps({"9001": {"picture": "121"}}), "a picture that is none of the 120"), ("subject_data", "{}", "cannot be read"),
                                  ("created_at", "secret words", "cannot be read"), ("classification_id", "", "cannot be read")):
            e, told = Export().vote(1, "001", "A").vote(2, "001", "B").vote(3, "001", "C"), []
            e.rows[1][column] = sent
            votes, left_out, _, people = c.read(e.rows, "77", START, lambda row, why: told.append((row, why)))
            # The names of the columns are row 1 of the file, so the second vote is row 3.
            self.assertEqual((votes, people, told, dict(left_out)), ({"001": ["A", "C"]}, 2, [(3, why)], {f"broken ({why})": 1}), sent)

    def test_broken_rows_do_not_stop_the_count_and_what_was_sent_is_not_repeated(self):
        e = Export().vote(1, "001", "A").vote(2, "001", "A", text="secret words " * 20000).vote(3, "001", "A")     # longer than Python's csv takes by itself
        e.rows[2]["subject_data"] = "secret words"
        with tempfile.TemporaryDirectory() as d:
            e.save(f"{d}/export.csv"); said, named = io.StringIO(), io.StringIO()
            with redirect_stdout(said), redirect_stderr(named): c.main([f"{d}/export.csv", "77", START])
        self.assertIn("1 of 600 votes are in, from 1 people.", said.getvalue())
        self.assertIn("Not counted: 1 broken (an answer that is none of the four), 1 broken (cannot be read).", said.getvalue())
        self.assertEqual(named.getvalue(), "Row 3 is left out: an answer that is none of the four.\nRow 4 is left out: cannot be read.\n")

    def test_a_file_that_is_cut_off_stops_the_count(self):
        # Else the votes behind the cut would be missing, and only one row would be named.
        with tempfile.TemporaryDirectory() as d:
            path = pathlib.Path(f"{d}/export.csv"); Export().vote(1, "001", "A").vote(2, "001", "A").vote(3, "001", "A").save(path)
            whole = path.read_text(encoding="utf-8"); start = whole.index("1002,")
            for end in range(start + 6, whole.index("1003,") - 30, 20):
                path.write_text(whole[:end], encoding="utf-8")
                with self.assertRaisesRegex(SystemExit, "a part of it is missing"): c.main([str(path), "77", START])

    def test_a_broken_row_of_the_trial_stops_nothing(self):
        e = Export().vote(1, "001", "A", day=15).vote(1, "001", "B"); e.rows[0]["subject_data"] = "{}"
        self.assertEqual(e.read()[:2], ({"001": ["B"]}, {"before the round began": 1}))

    def test_who_sent_a_broken_answer_can_still_vote(self):
        self.assertEqual(Export().vote(1, "001", "A", text="?").vote(1, "001", "B").read()[0], {"001": ["B"]})

    def test_a_line_break_behind_an_answer_does_not_matter(self):
        self.assertEqual(Export().vote(1, "001", "A", text=TEXT["A"] + "\n").read()[0], {"001": ["A"]})

    def test_a_look_without_a_time_counts(self):
        for metadata in ("{}", "secret words", None, json.dumps({"started_at": "2027-01-16T10:00:00Z", "finished_at": "secret words"})):
            e = Export().vote(1, "001", "A"); e.rows[0]["metadata"] = metadata
            self.assertEqual(e.read(), ({"001": ["A"]}, {}, [], 1))

    def test_four_of_five_settle(self):
        for votes, end in (("AAAAA", "A"), ("AABAA", "A"), ("AAABB", None), ("CCCC?", "C"), ("????A", None), ("?????", None), ("AAAA", None), ("BBBBB", "B")): self.assertEqual(c.settled(list(votes)), end, votes)

    def test_progress_gives_no_answer_away(self):
        votes, left_out, _, people = Export().vote(1, "002", "C").vote(0, "002", "C").read()
        said = c.progress(votes, left_out, people)
        self.assertTrue(said.startswith("1 of 600 votes are in, from 1 people. 0 of 120 pictures have 5.\nNot counted: 1 without an account.\nPictures that lack votes: 001, 002, "))

    def test_the_result_of_a_whole_round(self):
        votes, left_out, seconds, people = whole_round().read()
        text, end, _ = c.result(votes, key(), seconds, people, left_out)
        self.assertIn("This publication uses data generated via the Zooniverse.org platform", text)
        for line in ("600 of 600 votes are in, from 5 people. 120 of 120 pictures have 5.", "Half of the looks took less than 24 seconds.",
                     "| A, real eclipses | 8 | 40 | 0 | 0 | 0 | 8 | 0 | 0 | 0 |", "| A, SIMULATED | 7 | 24 | 0 | 8 | 3 | 3 | 0 | 0 | 4 |", "| B, SIMULATED | 15 | 0 | 50 | 0 | 25 | 0 | 10 | 0 | 5 |",
                     "| C, lopsided | 10 | 14 | 0 | 36 | 0 | 1 | 0 | 9 | 0 |", "| C, two bottoms | 5 | 0 | 10 | 15 | 0 | 0 | 0 | 0 | 5 |", "| Open dips | 75 | 296 | 64 | 15 | 0 | 40 | 0 | 3 | 32 |",
                     "| Pictures with five votes | 120 | 120 | yes |", "| Test pictures of A that are settled, and rightly | 10 | 11 | yes |", "| Test pictures of B that are settled, and rightly | 10 | 10 | yes |",
                     "| Test pictures of C that are settled, and rightly | 10 | 9 | **no** |", "| Open dips that are settled | 45 | 43 | **no** |"):
            self.assertIn(line + "\n", text)

    def test_a_picture_that_the_key_does_not_know_stops_it(self):
        with self.assertRaisesRegex(ValueError, "121"): c.result({"121": ["A"]}, key(), [], 1, {})

    def test_half_of_each_choice_is_kept_back(self):
        votes, left_out, seconds, people = whole_round().read()
        _, end, pictures = c.result(votes, key(), seconds, people, left_out)
        public, back = c.halves(end, pictures, "s")
        # 40 A and 3 C.
        self.assertEqual((len(public), len(back)), (22, 21))
        self.assertEqual(sorted(end[p] for p in public), ["A"] * 20 + ["C"] * 2)
        self.assertEqual(set(public) & set(back), set())
        self.assertEqual((public, back), c.halves(end, pictures, "s"))
        self.assertNotEqual(public, c.halves(end, pictures, "another")[0])

    def test_what_it_writes_names_nobody_and_says_which_answers_are_kept_back(self):
        with tempfile.TemporaryDirectory() as d:
            whole_round().save(f"{d}/export.csv")
            for name, what in (("key", key()), ("light", {f"{i:03}": {"hours": [0.0], "light": [1.0], "error": [0.01]} for i in range(1, 121)})):
                with open(f"{d}/{name}.json", "w") as f: json.dump(what, f)
            shown = io.StringIO()
            with redirect_stdout(shown): c.main([f"{d}/export.csv", "77", START, f"{d}/key.json", f"{d}/light.json", f"{d}/out"])
            files = {p.name: p.read_text() for p in pathlib.Path(d, "out").iterdir()}
        self.assertEqual(sorted(files), ["judged.json", "kept-back.json", "result.md", "votes.csv"])
        for text in [*files.values(), shown.getvalue()]:
            for word in ("name-of", "50000", "not-logged-in", "1a2b3c4d5e", "2027-01"): self.assertNotIn(word, text)
        rows = list(csv.reader(io.StringIO(files["votes.csv"])))
        self.assertEqual(len(rows), 121)
        self.assertEqual([rows[1], rows[9], rows[12], rows[89]], [["001", "AAAAA", "A"], ["009", "?AAAA", "A"], ["012", "AAACC", "no"], ["089", "AAABB", "no"]])
        back = {p["picture"] for p in json.loads(files["kept-back.json"])}
        self.assertEqual({r[0] for r in rows if r[1] == "kept back"}, back)
        self.assertEqual(len(back), 21)
        first = json.loads(files["judged.json"])[0]
        self.assertEqual((first["star"], first["settled"], first["votes"], first["light"]["error"]), (f"star {int(first['picture'])}", "A", "AAAAA", [0.01]))


if __name__ == "__main__": unittest.main()
