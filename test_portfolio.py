import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import pandas as pd

from src.model.score import load_model
from src.model.train import train
from src.portfolio import assess, read_batch


def csv(name, rows):
    header = "user_id,txn_id,type,amount,balance\n"
    return name, io.BytesIO((header + rows).encode())


class PortfolioTests(unittest.TestCase):
    def test_split_statements(self):
        data = read_batch([csv("first", "007,1,credit,100,110\nA,1,debit,-7,-7\n"),
                           csv("second", "007,2,debit,-50,60\n")])
        rows = assess(data)
        self.assertEqual([(r["user_id"], r["transactions"]) for r in rows], [("007", 2), ("A", 1)])
        self.assertEqual(rows[0], assess(data[data.user_id == "007"])[0])

    def test_invalid_import(self):
        with self.assertRaisesRegex(ValueError, "Invalid.*row 1"):
            read_batch([csv("invalid", "001,1,debit,inf,2\n")])
        row = "A,1,credit,5,6\n"
        with self.assertRaisesRegex(ValueError, "Duplicate transaction"):
            read_batch([csv("a", row), csv("b", row)])

    def test_model_roundtrip(self):
        with TemporaryDirectory() as directory:
            base = Path(directory)
            ids = [str(i).zfill(3) for i in range(24)]
            pd.DataFrame(dict(user_id=ids, amount=10, type="debit", balance=range(-12, 12))).to_csv(base/"tx.csv", index=False)
            pd.DataFrame(dict(user_id=ids, credit_score=range(500, 524))).to_csv(base/"labels.csv", index=False)
            train(base/"tx.csv", base/"labels.csv", base/"model.json")
            model = load_model(base/"model.json")
            self.assertEqual(model["holdout_borrowers"], 6)
            scored = assess(read_batch([csv("example", "004,1,debit,10,8\n")]), model)
            self.assertTrue(500 <= scored[0]["credit_score"] <= 524)
