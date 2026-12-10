import unittest

from Backend.python.services import InvalidState, finance_summary, validate_state


class FinanceSummaryTests(unittest.TestCase):
    def test_summarizes_transactions_for_selected_month(self):
        state = {
            "g": {},
            "i": {},
            "tx": [
                {"f": "2026-12-01", "t": "G", "c": "Comida", "m": 25},
                {"f": "2026-12-15", "t": "I", "c": "Trabajo", "m": 100},
                {"f": "2027-01-01", "t": "G", "c": "Comida", "m": 5},
            ],
        }

        result = finance_summary(state, "2026-12")

        self.assertEqual(result["expenses"], {"Comida": 25})
        self.assertEqual(result["income"], {"Trabajo": 100})
        self.assertEqual(result["net"], 75)

    def test_rejects_invalid_month(self):
        with self.assertRaises(InvalidState):
            finance_summary({"tx": []}, "2026-13")

    def test_rejects_negative_transaction_amount(self):
        with self.assertRaises(InvalidState):
            validate_state(
                {
                    "g": {},
                    "i": {},
                    "tx": [
                        {
                            "f": "2026-12-01",
                            "t": "G",
                            "c": "Comida",
                            "m": -1,
                        }
                    ],
                }
            )


if __name__ == "__main__":
    unittest.main()
