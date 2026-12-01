"""Проверка расчёта, границ и реального запуска через командную строку."""
import os
from pathlib import Path
import subprocess
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from main import calculate_purchase


class PurchaseTests(unittest.TestCase):
    def test_shortage(self):
        self.assertEqual(calculate_purchase("Бумага", 3, 5, 12).quantity, 10)

    def test_exact_minimum_does_not_trigger_order(self):
        self.assertEqual(calculate_purchase("Бумага", 5, 5, 12).quantity, 0)

    def test_stock_above_target(self):
        self.assertEqual(calculate_purchase("Бумага", 20, 5, 12).quantity, 0)

    def test_zero_stock(self):
        self.assertEqual(calculate_purchase("Бумага", 0, 5, 12).quantity, 12)

    def test_zero_thresholds(self):
        self.assertEqual(calculate_purchase("Бумага", 0, 0, 0).quantity, 0)

    def test_equal_target_and_minimum(self):
        self.assertEqual(calculate_purchase("Бумага", 2, 5, 5).quantity, 3)

    def test_name_is_trimmed(self):
        self.assertEqual(calculate_purchase(" Бумага ", 3, 5, 12).name, "Бумага")

    def test_empty_name(self):
        for name in ("", "   ", None):
            with self.subTest(name=name), self.assertRaises(ValueError):
                calculate_purchase(name, 3, 5, 12)

    def test_negative_values(self):
        for values in ((-1, 5, 12), (3, -1, 12), (3, 5, -1)):
            with self.subTest(values=values), self.assertRaises(ValueError):
                calculate_purchase("Бумага", *values)

    def test_wrong_numeric_types(self):
        for invalid in (3.5, "3", True, None):
            for position in range(3):
                values = [3, 5, 12]
                values[position] = invalid
                with self.subTest(invalid=invalid, position=position), self.assertRaises(ValueError):
                    calculate_purchase("Бумага", *values)

    def test_target_below_minimum(self):
        with self.assertRaisesRegex(ValueError, "Целевой запас"):
            calculate_purchase("Бумага", 3, 10, 5)


class CommandLineTests(unittest.TestCase):
    def run_program(self, *args):
        script = Path(__file__).resolve().parents[1] / "src" / "main.py"
        return subprocess.run(
            [sys.executable, str(script), *args], capture_output=True,
            text=True, encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            timeout=10,
        )

    def test_success(self):
        result = self.run_program("--name", "Бумага", "--stock", "3", "--minimum", "5", "--target", "12")
        self.assertEqual(result.returncode, 0)
        self.assertIn("К закупке: 9 шт.", result.stdout)
        self.assertEqual(result.stderr, "")

    def test_cli_invalid_numbers(self):
        for value in ("-1", "abc", "1.5"):
            with self.subTest(value=value):
                result = self.run_program("--name", "Бумага", "--stock", value, "--minimum", "5", "--target", "12")
                self.assertEqual(result.returncode, 2)
                self.assertIn("целое неотрицательное", result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertNotIn("Traceback", result.stderr)

    def test_cli_inconsistent_thresholds(self):
        result = self.run_program("--name", "Бумага", "--stock", "3", "--minimum", "10", "--target", "5")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Целевой запас", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_cli_missing_argument(self):
        result = self.run_program("--name", "Бумага")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, "")

    def test_cli_empty_name(self):
        result = self.run_program("--name", "   ", "--stock", "3", "--minimum", "5", "--target", "12")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Название товара", result.stderr)

    def test_cli_no_purchase(self):
        result = self.run_program("--name", "Бумага", "--stock", "5", "--minimum", "5", "--target", "12")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Закупка не требуется.", result.stdout)


if __name__ == "__main__":
    unittest.main()
