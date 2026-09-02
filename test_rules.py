"""
Unit tests for the IFMA motorsport management application backend logic.
Tests cover: priority constraints, driver value rules, emergency loans,
prior loan repayment, double-processing guard, and duplicate loan dedup.
"""

import os
import shutil
import sys
import tempfile
import unittest
import sqlite3

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import database
import app as ifma_app
from database import init_db


class TestIFMALogic(unittest.TestCase):

    # ------------------------------------------------------------------
    # Database isolation
    #
    # These tests wipe and rebuild the database between cases, so they must
    # never be pointed at ifma.db - that file is the user's real racing
    # history and is not in version control.
    #
    # DATABASE_PATH lives in two places: database.py defines it, and app.py
    # took its own copy via `from database import ... DATABASE_PATH`. Both
    # get_db() and get_flask_db() read their own module-level name at call
    # time, so rebinding both here redirects every connection without any
    # change to production code.
    #
    # Each test gets its own file inside one temp directory, so a file that
    # stays locked (Windows can hold a handle briefly after close) cannot
    # leak state into the next test.
    # ------------------------------------------------------------------

    @classmethod
    def setUpClass(cls):
        cls._tmpdir = tempfile.mkdtemp(prefix="ifma-tests-")
        cls._real_database_path = database.DATABASE_PATH
        cls._real_app_path = ifma_app.DATABASE_PATH

    @classmethod
    def tearDownClass(cls):
        database.DATABASE_PATH = cls._real_database_path
        ifma_app.DATABASE_PATH = cls._real_app_path
        shutil.rmtree(cls._tmpdir, ignore_errors=True)

    def setUp(self):
        """Point the app at a throwaway database, then build it fresh."""
        self.db_path = os.path.join(self._tmpdir, self._testMethodName + ".db")
        database.DATABASE_PATH = self.db_path
        ifma_app.DATABASE_PATH = self.db_path

        # Guard against a future edit reintroducing the live path.
        assert self.db_path != self._real_database_path
        assert os.path.basename(self.db_path) != "ifma.db"

        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except PermissionError:
                pass
        init_db()
        # Push a request context so get_flask_db() works inside business logic
        self.app_context = ifma_app.app.test_request_context()
        self.app_context.push()
        self.db = ifma_app.get_flask_db()

    def tearDown(self):
        self.app_context.pop()

    # ------------------------------------------------------------------
    # Helper: seed base data shared by most tests
    # ------------------------------------------------------------------
    def _seed_base(self):
        self.db.execute("INSERT INTO cycle (name) VALUES ('Cycle 2026')")
        self.db.execute("INSERT INTO championship (name, tier) VALUES ('Formula 1', 1)")
        self.db.execute("INSERT INTO era (championship_id, name) VALUES (1, 'Hybrid Era')")
        self.db.execute("INSERT INTO franchise (original_name) VALUES ('Scuderia Ferrari')")
        self.db.execute("INSERT INTO manufacturer (name) VALUES ('Ferrari Power')")
        self.db.commit()

    # ==================================================================
    #  Test: priority_order UNIQUE constraint at DB level
    # ==================================================================
    def test_priority_order_db_constraint(self):
        self._seed_base()
        self.db.execute(
            "INSERT INTO season (era_id, cycle_id, season_number) VALUES (1, 1, 1)"
        )
        self.db.execute(
            "INSERT INTO team_entry (franchise_id, season_id, manufacturer_id, team_name, current_budget) "
            "VALUES (1, 1, 1, 'Ferrari', 10000000)"
        )
        self.db.execute("INSERT INTO driver (full_name, base_value) VALUES ('Charles', 5000000)")
        self.db.execute("INSERT INTO driver (full_name, base_value) VALUES ('Carlos', 4000000)")
        self.db.execute(
            "INSERT INTO contract (driver_id, team_entry_id, priority_order, salary) VALUES (1, 1, 1, 2000000)"
        )
        self.db.commit()

        # Inserting a second priority_order=1 for the same team_entry should fail
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO contract (driver_id, team_entry_id, priority_order, salary) VALUES (2, 1, 1, 1500000)"
            )

    # ==================================================================
    #  Test: app-level contract duplicate priority handling
    # ==================================================================
    def test_priority_order_app_handling(self):
        self._seed_base()
        self.db.execute(
            "INSERT INTO season (era_id, cycle_id, season_number) VALUES (1, 1, 1)"
        )
        self.db.execute(
            "INSERT INTO team_entry (franchise_id, season_id, manufacturer_id, team_name, current_budget) "
            "VALUES (1, 1, 1, 'Ferrari', 10000000)"
        )
        self.db.execute("INSERT INTO driver (full_name, base_value) VALUES ('Charles', 5000000)")
        self.db.execute("INSERT INTO driver (full_name, base_value) VALUES ('Carlos', 4000000)")
        self.db.commit()

        with ifma_app.app.test_client() as client:
            # Sign first driver as lead
            client.post("/contracts/add", data={
                "driver_id": 1, "team_entry_id": 1,
                "priority_order": 1, "salary": 2000000, "duration_years": 1,
            })
            # Try signing second driver as lead too
            client.post("/contracts/add", data={
                "driver_id": 2, "team_entry_id": 1,
                "priority_order": 1, "salary": 1500000, "duration_years": 1,
            })

        # Only 1 contract should exist
        count = self.db.execute("SELECT COUNT(*) AS c FROM contract WHERE team_entry_id = 1").fetchone()["c"]
        self.assertEqual(count, 1)

    # ==================================================================
    #  Test: driver value payout (below 1.5M and negative)
    # ==================================================================
    def test_process_season_end_driver_value_payout(self):
        self._seed_base()
        self.db.execute(
            "INSERT INTO season (era_id, cycle_id, season_number) VALUES (1, 1, 1)"
        )
        # Initial budget: 10M
        self.db.execute(
            "INSERT INTO team_entry (franchise_id, season_id, manufacturer_id, team_name, current_budget) "
            "VALUES (1, 1, 1, 'Ferrari Team', 10000000)"
        )
        # Driver 1: value 1.2M (below 1.5M floor)
        self.db.execute("INSERT INTO driver (id, full_name, base_value) VALUES (1, 'Low Value Driver', 1200000)")
        # Driver 2: value -500k (negative / debt)
        self.db.execute("INSERT INTO driver (id, full_name, base_value) VALUES (2, 'Debt Driver', -500000)")
        # Contracts
        self.db.execute(
            "INSERT INTO contract (driver_id, team_entry_id, priority_order, salary) VALUES (1, 1, 1, 1000000)"
        )
        self.db.execute(
            "INSERT INTO contract (driver_id, team_entry_id, priority_order, salary) VALUES (2, 1, 2, 2000000)"
        )
        self.db.commit()

        summary = ifma_app.process_season_end(1)

        # Budget: 10M - 1M(salary1) - 2M(salary2) - 300k(shortfall1) - 500k(debt2) = 6.2M
        updated_te = self.db.execute("SELECT * FROM team_entry WHERE id = 1").fetchone()
        self.assertEqual(updated_te["current_budget"], 6200000)

        # Both drivers should be reset to 1.5M
        d1 = self.db.execute("SELECT * FROM driver WHERE id = 1").fetchone()
        d2 = self.db.execute("SELECT * FROM driver WHERE id = 2").fetchone()
        self.assertEqual(d1["base_value"], 1500000)
        self.assertEqual(d2["base_value"], 1500000)

        # Season should be completed
        season = self.db.execute("SELECT * FROM season WHERE id = 1").fetchone()
        self.assertEqual(season["is_completed"], 1)

    # ==================================================================
    #  Test: forced emergency loan
    # ==================================================================
    def test_forced_emergency_loan(self):
        self._seed_base()
        self.db.execute(
            "INSERT INTO season (era_id, cycle_id, season_number) VALUES (1, 1, 1)"
        )
        self.db.execute(
            "INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, team_name, current_budget) "
            "VALUES (1, 1, 1, 1, 'Haas Team', 1000000)"
        )
        self.db.execute("INSERT INTO driver (id, full_name, base_value) VALUES (1, 'Expensive Driver', 2000000)")
        self.db.execute(
            "INSERT INTO contract (driver_id, team_entry_id, priority_order, salary) VALUES (1, 1, 1, 3000000)"
        )
        self.db.commit()

        ifma_app.process_season_end(1)

        updated_te = self.db.execute("SELECT * FROM team_entry WHERE id = 1").fetchone()
        self.assertEqual(updated_te["current_budget"], 0)

        loan = self.db.execute("SELECT * FROM loan WHERE team_entry_id = 1").fetchone()
        self.assertIsNotNone(loan)
        self.assertEqual(loan["principal_amount"], 2000000)
        self.assertEqual(loan["interest_rate"], 0.20)
        self.assertEqual(loan["is_paid"], 0)

    # ==================================================================
    #  Test: prior loan repayment
    # ==================================================================
    def test_prior_loan_repayment(self):
        self._seed_base()
        self.db.execute(
            "INSERT INTO season (id, era_id, cycle_id, season_number, is_completed) VALUES (1, 1, 1, 1, 1)"
        )
        self.db.execute(
            "INSERT INTO season (id, era_id, cycle_id, season_number, is_completed) VALUES (2, 1, 1, 2, 0)"
        )
        # Team Entry S1 (historical) - need different franchise for UNIQUE(franchise_id, season_id)
        # Actually same franchise different season is fine since season_id differs
        self.db.execute(
            "INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, team_name, current_budget) "
            "VALUES (1, 1, 1, 1, 'Sauber Season 1', 0)"
        )
        # Team Entry S2 (current) - budget: 50M
        self.db.execute(
            "INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, team_name, current_budget) "
            "VALUES (2, 1, 2, 1, 'Sauber Season 2', 50000000)"
        )
        # Unpaid loan on S1 team entry
        self.db.execute(
            "INSERT INTO loan (team_entry_id, principal_amount, interest_rate, is_paid) "
            "VALUES (1, 10000000, 0.10, 0)"
        )
        self.db.commit()

        ifma_app.process_season_end(2)

        # Repayment: 10M * 1.10 = 11M.  Budget: 50M - 11M = 39M
        te2 = self.db.execute("SELECT * FROM team_entry WHERE id = 2").fetchone()
        self.assertEqual(te2["current_budget"], 39000000)

        loan = self.db.execute("SELECT * FROM loan WHERE id = 1").fetchone()
        self.assertEqual(loan["is_paid"], 1)

    # ==================================================================
    #  Test: double end-season guard
    # ==================================================================
    def test_double_end_season_blocked(self):
        self._seed_base()
        self.db.execute(
            "INSERT INTO season (era_id, cycle_id, season_number) VALUES (1, 1, 1)"
        )
        self.db.execute(
            "INSERT INTO team_entry (franchise_id, season_id, manufacturer_id, team_name, current_budget) "
            "VALUES (1, 1, 1, 'Ferrari', 10000000)"
        )
        self.db.execute("INSERT INTO driver (full_name, base_value) VALUES ('Test Driver', 5000000)")
        self.db.execute(
            "INSERT INTO contract (driver_id, team_entry_id, priority_order, salary) VALUES (1, 1, 1, 1000000)"
        )
        self.db.commit()

        # First call succeeds
        result1 = ifma_app.process_season_end(1)
        self.assertNotIn("error", result1)

        budget_after_first = self.db.execute(
            "SELECT current_budget FROM team_entry WHERE id = 1"
        ).fetchone()["current_budget"]

        # Second call should be blocked
        result2 = ifma_app.process_season_end(1)
        self.assertIn("error", result2)
        self.assertIn("already completed", result2["error"])

        # Budget should NOT have changed
        budget_after_second = self.db.execute(
            "SELECT current_budget FROM team_entry WHERE id = 1"
        ).fetchone()["current_budget"]
        self.assertEqual(budget_after_first, budget_after_second)

    # ==================================================================
    #  Test: duplicate loan repayment dedup (multi-championship franchise)
    # ==================================================================
    def test_no_duplicate_loan_repayment(self):
        """
        If a franchise has team entries in 2 championships (same cycle),
        prior loans should only be repaid once.
        """
        self._seed_base()
        # Add a second championship
        self.db.execute("INSERT INTO championship (name, tier) VALUES ('Formula 2', 2)")
        self.db.execute("INSERT INTO era (championship_id, name) VALUES (2, 'F2 Era')")

        # Season 1 (completed) and Season 2 (active, both championships)
        self.db.execute(
            "INSERT INTO season (id, era_id, cycle_id, season_number, is_completed) VALUES (1, 1, 1, 1, 1)"
        )
        # Season 2 = F1 active season
        self.db.execute(
            "INSERT INTO season (id, era_id, cycle_id, season_number, is_completed) VALUES (2, 1, 1, 2, 0)"
        )
        # Season 3 = F2 active season
        self.db.execute(
            "INSERT INTO season (id, era_id, cycle_id, season_number, is_completed) VALUES (3, 2, 1, 1, 0)"
        )

        # Same franchise in S1 (historical), S2 (F1 active), S3 (F2 active)
        self.db.execute(
            "INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, team_name, current_budget) "
            "VALUES (1, 1, 1, 1, 'Ferrari S1', 0)"
        )
        self.db.execute(
            "INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, team_name, current_budget) "
            "VALUES (2, 1, 2, 1, 'Ferrari F1-S2', 50000000)"
        )
        self.db.execute(
            "INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, team_name, current_budget) "
            "VALUES (3, 1, 3, 1, 'Ferrari F2-S1', 30000000)"
        )

        # One prior loan on S1 team entry: 10M at 10%
        self.db.execute(
            "INSERT INTO loan (team_entry_id, principal_amount, interest_rate, is_paid) "
            "VALUES (1, 10000000, 0.10, 0)"
        )
        self.db.commit()

        # End season 2 (F1) -- this should repay the loan once
        ifma_app.process_season_end(2)

        # Loan should be marked as paid
        loan = self.db.execute("SELECT * FROM loan WHERE id = 1").fetchone()
        self.assertEqual(loan["is_paid"], 1)

        # F1 team budget: 50M - 11M = 39M
        te2 = self.db.execute("SELECT * FROM team_entry WHERE id = 2").fetchone()
        self.assertEqual(te2["current_budget"], 39000000)

        # Now end season 3 (F2) -- should NOT repay the same loan again
        ifma_app.process_season_end(3)

        # F2 team budget should be unchanged (30M, no loan to repay)
        te3 = self.db.execute("SELECT * FROM team_entry WHERE id = 3").fetchone()
        self.assertEqual(te3["current_budget"], 30000000)


if __name__ == "__main__":
    unittest.main()
