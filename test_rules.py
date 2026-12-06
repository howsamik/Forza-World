"""
Unit tests for the IFMA motorsport management application backend logic.
Tests cover: priority constraints, driver value rules, emergency loans,
prior loan repayment, double-processing guard, and duplicate loan dedup.
"""

import os
import re
import hashlib
from html import unescape
import shutil
from werkzeug.datastructures import MultiDict
import sys
import tempfile
import base64
import unittest
import urllib.parse
from html import unescape as html_unescape
from html import escape as html_escape
import sqlite3
import contextlib
import io
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import database
import app as ifma_app
import engine
import release
from database import init_db


class IsolatedDBTestCase(unittest.TestCase):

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

    # The same goes for pictures. Every upload route writes into
    # app.UPLOAD_DIR, read at call time, and until 2026-11-16 that was the
    # real uploads/ folder beside ifma.db: 261 of its 295 files were
    # gallery_*.png left behind by this suite. The folder is rebound to one
    # inside the temp directory, which goes when the class does.

    @classmethod
    def setUpClass(cls):
        cls._tmpdir = tempfile.mkdtemp(prefix="ifma-tests-")
        cls._real_database_path = database.DATABASE_PATH
        cls._real_app_path = ifma_app.DATABASE_PATH
        cls._real_upload_dir = ifma_app.UPLOAD_DIR
        cls._upload_dir = os.path.join(cls._tmpdir, "uploads")
        os.makedirs(cls._upload_dir, exist_ok=True)
        ifma_app.UPLOAD_DIR = cls._upload_dir

    @classmethod
    def tearDownClass(cls):
        database.DATABASE_PATH = cls._real_database_path
        ifma_app.DATABASE_PATH = cls._real_app_path
        ifma_app.UPLOAD_DIR = cls._real_upload_dir
        shutil.rmtree(cls._tmpdir, ignore_errors=True)

    def setUp(self):
        """Point the app at a throwaway database, then build it fresh."""
        self.db_path = os.path.join(self._tmpdir, self._testMethodName + ".db")
        database.DATABASE_PATH = self.db_path
        ifma_app.DATABASE_PATH = self.db_path

        # Guard against a future edit reintroducing the live path.
        assert self.db_path != self._real_database_path
        assert os.path.basename(self.db_path) != "ifma.db"
        # And the live pictures: a guard that has not been seen working is
        # not a guard, so it is asserted where every test starts.
        assert ifma_app.UPLOAD_DIR == self._upload_dir
        assert os.path.abspath(ifma_app.UPLOAD_DIR) != os.path.abspath(self._real_upload_dir)
        assert os.path.abspath(ifma_app.UPLOAD_DIR).startswith(os.path.abspath(self._tmpdir))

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


def set_rule(db, season_id, key, value, table="season_rule_value", owner="season_id"):
    """Set one rule on one season by its key - or clear it, with None.
    Writes the table directly, the way the old tests wrote the columns."""
    rid = db.execute("SELECT id FROM season_rule WHERE rule_key = ?", (key,)).fetchone()[0]
    if value is None:
        db.execute(f"DELETE FROM {table} WHERE {owner} = ? AND rule_id = ?", (season_id, rid))
    else:
        db.execute(f"INSERT INTO {table} ({owner}, rule_id, value) VALUES (?, ?, ?) "
                   f"ON CONFLICT({owner}, rule_id) DO UPDATE SET value = excluded.value",
                   (season_id, rid, value))
    db.commit()
    ifma_app.invalidate_standings()


def set_era_rule(db, era_id, key, value):
    set_rule(db, era_id, key, value, "era_rule_value", "era_id")


class TestIFMALogic(IsolatedDBTestCase):

    # ------------------------------------------------------------------
    # Helper: seed base data shared by most tests
    # ------------------------------------------------------------------
    def _seed_base(self):
        self.db.execute("INSERT INTO year (name) VALUES ('Year 2026')")
        self.db.execute("INSERT INTO championship (name, tier) VALUES ('Formula 1', 1)")
        self.db.execute("INSERT INTO era (championship_id, name) VALUES (1, 'Hybrid Era')")
        self.db.execute("INSERT INTO franchise (original_name) VALUES ('Scuderia Ferrari')")
        self.db.execute("INSERT INTO manufacturer (name) VALUES ('Ferrari Power')")
        # These are tests of the money rules, so money is in play. It is
        # parked by default: see money_on().
        ifma_app.set_setting("money_on", "1")
        self.db.commit()

    # ==================================================================
    #  Test: priority_order UNIQUE constraint at DB level
    # ==================================================================
    def test_priority_order_db_constraint(self):
        self._seed_base()
        self.db.execute(
            "INSERT INTO season (era_id, year_id, season_number) VALUES (1, 1, 1)"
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

        # 3.0 stage 7: a seat can be held by two drivers in different
        # rounds, so the database no longer holds one driver to a seat;
        # the app does, round by round (_seat_clash), and every route that
        # signs or moves asks it. The constraint is gone from the schema.
        sql = self.db.execute("SELECT sql FROM sqlite_master WHERE name = 'contract'").fetchone()[0]
        self.assertNotIn("UNIQUE", sql)
        with ifma_app.app.app_context():
            db = ifma_app.get_flask_db()
            self.assertTrue(ifma_app._seat_clash(db, 1, 1, None, None), "the whole season overlaps")
            self.assertTrue(ifma_app._seat_clash(db, 1, 1, 5, 8), "rounds 5 to 8 overlap the whole season")
            self.assertFalse(ifma_app._seat_clash(db, 1, 2, None, None), "the second seat is free")

    # ==================================================================
    #  Test: app-level contract duplicate priority handling
    # ==================================================================
    def test_priority_order_app_handling(self):
        self._seed_base()
        self.db.execute(
            "INSERT INTO season (era_id, year_id, season_number) VALUES (1, 1, 1)"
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
            client.post("/race-control/contracts/add", data={
                "driver_id": 1, "team_entry_id": 1,
                "priority_order": 1, "salary": 2000000, "duration_years": 1,
            })
            # Try signing second driver as lead too
            client.post("/race-control/contracts/add", data={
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
            "INSERT INTO season (era_id, year_id, season_number) VALUES (1, 1, 1)"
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

        ifma_app.process_season_end(1)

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
            "INSERT INTO season (era_id, year_id, season_number) VALUES (1, 1, 1)"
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
            "INSERT INTO season (id, era_id, year_id, season_number, is_completed) VALUES (1, 1, 1, 1, 1)"
        )
        self.db.execute(
            "INSERT INTO season (id, era_id, year_id, season_number, is_completed) VALUES (2, 1, 1, 2, 0)"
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
            "INSERT INTO season (era_id, year_id, season_number) VALUES (1, 1, 1)"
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
        If a franchise has team entries in 2 championships (same year),
        prior loans should only be repaid once.
        """
        self._seed_base()
        # Add a second championship
        self.db.execute("INSERT INTO championship (name, tier) VALUES ('Formula 2', 2)")
        self.db.execute("INSERT INTO era (championship_id, name) VALUES (2, 'F2 Era')")

        # Season 1 (completed) and Season 2 (active, both championships)
        self.db.execute(
            "INSERT INTO season (id, era_id, year_id, season_number, is_completed) VALUES (1, 1, 1, 1, 1)"
        )
        # Season 2 = F1 active season
        self.db.execute(
            "INSERT INTO season (id, era_id, year_id, season_number, is_completed) VALUES (2, 1, 1, 2, 0)"
        )
        # Season 3 = F2 active season
        self.db.execute(
            "INSERT INTO season (id, era_id, year_id, season_number, is_completed) VALUES (3, 2, 1, 1, 0)"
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


# ======================================================================
#  Staff: year+quarter range overlap
#
#  Pure logic, no database. This is the only fiddly rule in the staff
#  feature: it decides which seasons an appointment covers, and therefore
#  what a staff member's prestige is built from.
# ======================================================================
class TestRangeOverlap(unittest.TestCase):

    def overlap(self, a_start, a_end, b_start, b_end):
        return ifma_app.ranges_overlap(a_start, a_end, b_start, b_end)

    def test_identical_ranges_overlap(self):
        self.assertTrue(self.overlap((1, 1), (1, 4), (1, 1), (1, 4)))

    def test_fully_disjoint_years_do_not_overlap(self):
        self.assertFalse(self.overlap((1, 1), (1, 4), (5, 1), (5, 4)))
        self.assertFalse(self.overlap((5, 1), (5, 4), (1, 1), (1, 4)))

    def test_touching_at_a_single_quarter_overlaps(self):
        # one ends exactly where the other starts -> they share that quarter
        self.assertTrue(self.overlap((1, 1), (2, 2), (2, 2), (3, 4)))

    def test_quarter_granularity_within_one_year(self):
        # Q1-Q2 and Q3-Q4 of the same year must not overlap
        self.assertFalse(self.overlap((1, 1), (1, 2), (1, 3), (1, 4)))
        # Q1-Q3 and Q3-Q4 do
        self.assertTrue(self.overlap((1, 1), (1, 3), (1, 3), (1, 4)))

    def test_open_ended_appointment_covers_later_seasons(self):
        self.assertTrue(self.overlap((2, 1), None, (9, 1), (9, 4)))

    def test_open_ended_appointment_does_not_reach_backwards(self):
        # still open, but started after that season had finished
        self.assertFalse(self.overlap((5, 1), None, (1, 1), (1, 4)))

    def test_open_start_reaches_back(self):
        # null start_year_id: unbounded in the past
        self.assertTrue(self.overlap(None, (3, 4), (1, 1), (1, 4)))

    def test_season_spanning_two_years(self):
        # season runs year 1 Q3 -> year 2 Q2
        season = ((1, 3), (2, 2))
        # an appointment living wholly inside year 2 Q1 still catches it
        self.assertTrue(self.overlap((2, 1), (2, 1), *season))
        # year 1 Q1-Q2 ends before it starts
        self.assertFalse(self.overlap((1, 1), (1, 2), *season))
        # year 2 Q3 onwards begins after it ended
        self.assertFalse(self.overlap((2, 3), None, *season))


# ======================================================================
#  Staff: prestige score
# ======================================================================
class TestStaffPrestige(IsolatedDBTestCase):

    def _seed(self):
        """Two years, one franchise, one staff member."""
        self.db.execute("INSERT INTO year (id, name) VALUES (1, 'Year 1')")
        self.db.execute("INSERT INTO year (id, name) VALUES (2, 'Year 2')")
        self.db.execute("INSERT INTO championship (name, tier) VALUES ('Formula 1', 1)")
        self.db.execute("INSERT INTO era (championship_id, name) VALUES (1, 'Era')")
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (1, 'Ferrari')")
        self.db.execute("INSERT INTO manufacturer (name) VALUES ('Ferrari Power')")
        self.db.execute(
            "INSERT INTO staff (id, full_name, role) VALUES (1, 'Jean Todt', 'ceo')")
        self.db.commit()

    def _season(self, sid, year_id, number, start_q=1, end_q=4, end_year_id=None):
        self.db.execute(
            "INSERT INTO season (id, era_id, year_id, season_number, "
            "start_quarter, end_quarter, end_year_id) VALUES (?, 1, ?, ?, ?, ?, ?)",
            (sid, year_id, number, start_q, end_q, end_year_id),
        )
        self.db.execute(
            "INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
            "team_name, current_budget) VALUES (?, 1, ?, 1, 'Ferrari', 1000000)",
            (sid, sid),
        )
        self.db.commit()

    def _appoint(self, start_year_id, start_q=1, end_year_id=None, end_q=None):
        self.db.execute(
            "INSERT INTO appointment (staff_id, franchise_id, start_year_id, "
            "start_quarter, end_year_id, end_quarter) VALUES (1, 1, ?, ?, ?, ?)",
            (start_year_id, start_q, end_year_id, end_q),
        )
        self.db.commit()

    # ------------------------------------------------------------------

    def test_open_appointment_covers_every_later_season(self):
        """No end date -> both seasons count, with nothing re-entered."""
        self._seed()
        self._season(1, year_id=1, number=1)
        self._season(2, year_id=2, number=2)
        self._appoint(start_year_id=1, start_q=1)  # open-ended

        covered = ifma_app.staff_season_entries(1)
        self.assertEqual(len(covered), 2)
        # no results anywhere, so the score is seasons_served * 5 only
        self.assertEqual(ifma_app.staff_prestige(1), 10)

    def test_closed_appointment_covers_only_its_window(self):
        self._seed()
        self._season(1, year_id=1, number=1)
        self._season(2, year_id=2, number=2)
        self._appoint(start_year_id=1, start_q=1, end_year_id=1, end_q=4)

        covered = ifma_app.staff_season_entries(1)
        self.assertEqual([s["id"] for _a, s in covered], [1])
        self.assertEqual(ifma_app.staff_prestige(1), 5)

    def test_season_spanning_two_years_is_caught(self):
        """Season runs year 1 Q3 -> year 2 Q2; the post starts in year 2."""
        self._seed()
        self._season(1, year_id=1, number=1, start_q=3, end_q=2, end_year_id=2)
        self._appoint(start_year_id=2, start_q=1)

        covered = ifma_app.staff_season_entries(1)
        self.assertEqual(len(covered), 1)
        self.assertEqual(ifma_app.staff_prestige(1), 5)

    def test_appointment_ending_before_the_season_counts_nothing(self):
        self._seed()
        self._season(1, year_id=2, number=1)
        self._appoint(start_year_id=1, start_q=1, end_year_id=1, end_q=4)

        self.assertEqual(ifma_app.staff_season_entries(1), [])
        self.assertEqual(ifma_app.staff_prestige(1), 0)

    def test_results_feed_the_score(self):
        """A win in a covered season adds wins, podiums and both titles."""
        self._seed()
        self._season(1, year_id=1, number=1)
        self._appoint(start_year_id=1, start_q=1)

        self.db.execute("INSERT INTO circuit (name) VALUES ('Monza')")
        self.db.execute(
            "INSERT INTO race (id, season_id, circuit_id, round_number) "
            "VALUES (1, 1, 1, 1)")
        self.db.execute(
            "INSERT INTO driver (id, full_name, base_value) VALUES (1, 'Michael', 5000000)")
        self.db.execute(
            "INSERT INTO race_result (race_id, driver_id, team_entry_id, "
            "finish_position, status) VALUES (1, 1, 1, 1, 'classified')")
        self.db.commit()

        rec = ifma_app.staff_record(1)
        self.assertEqual((rec["wcc"], rec["wdc"]), (1, 1))
        # WCC 100 + WDC 60 + 1 win * 10 + 1 podium * 3 + 1 season * 5 = 178
        self.assertEqual(ifma_app.staff_prestige(1), 178)

    def test_wcc_without_wdc(self):
        """Team tops the standings while a rival's driver takes the WDC."""
        self._seed()
        self._season(1, year_id=1, number=1)
        self._appoint(start_year_id=1, start_q=1)

        # A second team, so the two titles can split.
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (2, 'Rivals')")
        self.db.execute(
            "INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
            "team_name, current_budget) VALUES (9, 2, 1, 1, 'Rivals', 1000000)")
        self.db.execute("INSERT INTO circuit (name) VALUES ('Monza')")
        for rnd in (1, 2):
            self.db.execute(
                "INSERT INTO race (id, season_id, circuit_id, round_number) "
                "VALUES (?, 1, 1, ?)", (rnd, rnd))
        self.db.execute("INSERT INTO driver (id, full_name, base_value) VALUES (1, 'Ace', 5000000)")
        self.db.execute("INSERT INTO driver (id, full_name, base_value) VALUES (2, 'Pair A', 5000000)")
        self.db.execute("INSERT INTO driver (id, full_name, base_value) VALUES (3, 'Pair B', 5000000)")

        # Rivals' single driver wins both races -> WDC.
        for rnd in (1, 2):
            self.db.execute(
                "INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                "finish_position, status) VALUES (?, 1, 9, 1, 'classified')", (rnd,))
        # Our team scores 2nd + 3rd in both races -> more team points -> WCC.
        for rnd in (1, 2):
            self.db.execute(
                "INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                "finish_position, status) VALUES (?, 2, 1, 2, 'classified')", (rnd,))
            self.db.execute(
                "INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                "finish_position, status) VALUES (?, 3, 1, 3, 'classified')", (rnd,))
        self.db.commit()

        rec = ifma_app.staff_record(1)
        self.assertEqual(rec["wcc"], 1, "our entry should take the constructors' title")
        self.assertEqual(rec["wdc"], 0, "the drivers' title went to the rival")

    def test_tier_names_follow_settings(self):
        """Renaming a tier in Settings changes the label, not the threshold."""
        self._seed()
        self.assertEqual(ifma_app.staff_prestige_rank(600)[0], "Diamond")
        self.db.execute(
            "INSERT INTO app_setting (key, value) VALUES ('staff_tier1_name', 'Platinum')")
        self.db.commit()
        ifma_app.g.pop("_tier_names", None)
        self.assertEqual(ifma_app.staff_prestige_rank(600)[0], "Platinum")
        self.assertEqual(ifma_app.staff_prestige_rank(599)[0], "Gold")

    def test_override_survives_a_rename(self):
        """An override is stored by slot, so renaming keeps it attached."""
        self._seed()
        self.db.execute("UPDATE staff SET prestige_override = 'tier1' WHERE id = 1")
        self.db.execute(
            "INSERT INTO app_setting (key, value) VALUES ('staff_tier1_name', 'Platinum')")
        self.db.commit()
        ifma_app.g.pop("_tier_names", None)
        row = self.db.execute("SELECT * FROM staff WHERE id = 1").fetchone()
        label, _color, overridden = ifma_app.staff_tier(row)
        self.assertEqual(label, "Platinum")
        self.assertTrue(overridden)

    def test_two_appointments_at_one_franchise_do_not_double_count(self):
        self._seed()
        self._season(1, year_id=1, number=1)
        self._appoint(start_year_id=1, start_q=1, end_year_id=1, end_q=2)
        self._appoint(start_year_id=1, start_q=3, end_year_id=1, end_q=4)

        covered = ifma_app.staff_season_entries(1)
        self.assertEqual(len(covered), 1)
        self.assertEqual(ifma_app.staff_prestige(1), 5)

    # ------------------------------------------------------------------
    #  Title weighting
    # ------------------------------------------------------------------

    def test_wcc_alone_scores_100(self):
        self.assertEqual(ifma_app.prestige_score(1, 0, 0, 0, 0), 100)

    def test_wdc_alone_scores_60(self):
        self.assertEqual(ifma_app.prestige_score(0, 1, 0, 0, 0), 60)

    def test_a_wdc_is_worth_less_than_a_wcc(self):
        self.assertLess(ifma_app.prestige_score(0, 1, 0, 0, 0),
                        ifma_app.prestige_score(1, 0, 0, 0, 0))

    def test_full_formula(self):
        # 2 WCC + 1 WDC + 3 wins + 7 podiums + 4 seasons
        self.assertEqual(
            ifma_app.prestige_score(2, 1, 3, 7, 4),
            2 * 100 + 1 * 60 + 3 * 10 + 7 * 3 + 4 * 5)

    # ------------------------------------------------------------------
    #  Tiers
    # ------------------------------------------------------------------

    def test_tier_thresholds_match_franchise_thresholds(self):
        for score, expected in [(0, "White"), (29, "White"), (30, "Bronze"),
                                (119, "Bronze"), (120, "Silver"), (299, "Silver"),
                                (300, "Gold"), (599, "Gold"), (600, "Diamond")]:
            self.assertEqual(ifma_app.staff_prestige_rank(score)[0], expected, score)

    def test_override_wins_and_is_flagged(self):
        self._seed()
        row = self.db.execute("SELECT * FROM staff WHERE id = 1").fetchone()
        label, _color, overridden = ifma_app.staff_tier(row)
        self.assertEqual(label, "White")
        self.assertFalse(overridden)

        # A legacy row holding the literal name still resolves.
        self.db.execute("UPDATE staff SET prestige_override = 'Diamond' WHERE id = 1")
        self.db.commit()
        row = self.db.execute("SELECT * FROM staff WHERE id = 1").fetchone()
        label, _color, overridden = ifma_app.staff_tier(row)
        self.assertEqual(label, "Diamond")
        self.assertTrue(overridden)


# ======================================================================
#  Appointment dates: a start is required, and an end may not precede it
# ======================================================================
class TestAppointmentValidation(IsolatedDBTestCase):

    def setUp(self):
        super().setUp()
        self.db.execute("INSERT INTO year (id, name) VALUES (1, 'Year 1')")
        self.db.execute("INSERT INTO year (id, name) VALUES (2, 'Year 2')")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'F1', 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'Era')")
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (1, 'Ferrari')")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        self.db.execute(
            "INSERT INTO staff (id, full_name, role) VALUES (1, 'Jean Todt', 'ceo')")
        self.db.execute(
            "INSERT INTO season (id, era_id, year_id, season_number) VALUES (1, 1, 1, 1)")
        self.db.execute(
            "INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
            "team_name, current_budget) VALUES (1, 1, 1, 1, 'Ferrari', 1000000)")
        self.db.commit()
        self.client = ifma_app.app.test_client()

    def _post(self, **overrides):
        data = {"franchise_id": 1, "role_select": "", "start_year_id": 1,
                "start_quarter": 1, "end_year_id": "", "end_quarter": ""}
        data.update(overrides)
        return self.client.post("/race-control/staff/1/appointments/add", data=data)

    def _count(self):
        return self.db.execute(
            "SELECT COUNT(*) AS c FROM appointment").fetchone()["c"]

    # -- rejections ----------------------------------------------------

    def test_missing_start_is_rejected(self):
        r = self._post(start_year_id="")
        self.assertEqual(r.status_code, 400)
        self.assertIn(b"Start year is required", r.data)
        self.assertEqual(self._count(), 0)

    def test_end_before_start_is_rejected(self):
        r = self._post(start_year_id=2, start_quarter=3,
                       end_year_id=1, end_quarter=4)
        self.assertEqual(r.status_code, 400)
        self.assertIn(b"cannot end before it starts", r.data)
        self.assertEqual(self._count(), 0)

    def test_end_before_start_within_one_year_is_rejected(self):
        r = self._post(start_year_id=1, start_quarter=4,
                       end_year_id=1, end_quarter=2)
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self._count(), 0)

    def test_bad_quarter_is_rejected(self):
        self.assertEqual(self._post(start_quarter=9).status_code, 400)
        self.assertEqual(self._post(end_year_id=2, end_quarter=0).status_code, 400)
        self.assertEqual(self._count(), 0)

    def test_missing_team_is_rejected(self):
        r = self._post(franchise_id="")
        self.assertEqual(r.status_code, 400)
        self.assertEqual(self._count(), 0)

    def test_rejected_input_comes_back(self):
        """The form is re-rendered with what was typed, not emptied."""
        r = self._post(start_year_id=2, start_quarter=2,
                       end_year_id=1, end_quarter=1,
                       role_select="__custom", role_custom="Team Principal")
        self.assertEqual(r.status_code, 400)
        self.assertIn(b"Team Principal", r.data)
        self.assertIn(b'action="/race-control/staff/1/appointments/add"', r.data)

    # -- acceptances ---------------------------------------------------

    def test_open_end_still_saves(self):
        """An empty end stays legal - it is what carries a post forward."""
        r = self._post(end_year_id="", end_quarter="")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self._count(), 1)
        row = self.db.execute("SELECT * FROM appointment").fetchone()
        self.assertIsNone(row["end_year_id"])
        self.assertIsNone(row["end_quarter"])

    def test_open_end_still_scores(self):
        self._post(end_year_id="", end_quarter="")
        self.assertEqual(len(ifma_app.staff_season_entries(1)), 1)
        self.assertEqual(ifma_app.staff_prestige(1), 5)

    def test_end_equal_to_start_is_allowed(self):
        r = self._post(start_year_id=1, start_quarter=2,
                       end_year_id=1, end_quarter=2)
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self._count(), 1)

    def test_a_stray_end_quarter_is_not_stored(self):
        """An end quarter with no end year would be half a date."""
        self._post(end_year_id="", end_quarter=3)
        row = self.db.execute("SELECT * FROM appointment").fetchone()
        self.assertIsNone(row["end_year_id"])
        self.assertIsNone(row["end_quarter"])

    # -- edit route ----------------------------------------------------

    def test_edit_rejects_end_before_start(self):
        self._post(start_year_id=1, start_quarter=1)
        aid = self.db.execute("SELECT id FROM appointment").fetchone()["id"]
        r = self.client.post(f"/race-control/appointments/{aid}/edit", data={
            "franchise_id": 1, "role_select": "", "start_year_id": 2,
            "start_quarter": 4, "end_year_id": 1, "end_quarter": 1,
        })
        self.assertEqual(r.status_code, 400)
        self.assertIn(b"cannot end before it starts", r.data)
        row = self.db.execute("SELECT * FROM appointment WHERE id = ?",
                              (aid,)).fetchone()
        self.assertEqual(row["start_year_id"], 1, "the stored row is untouched")
        self.assertIsNone(row["end_year_id"])

    def test_edit_rejects_missing_start(self):
        self._post()
        aid = self.db.execute("SELECT id FROM appointment").fetchone()["id"]
        r = self.client.post(f"/race-control/appointments/{aid}/edit", data={
            "franchise_id": 1, "role_select": "", "start_year_id": "",
            "start_quarter": 1, "end_year_id": "", "end_quarter": "",
        })
        self.assertEqual(r.status_code, 400)
        self.assertIn(b"Start year is required", r.data)

    def test_edit_accepts_a_valid_change(self):
        self._post()
        aid = self.db.execute("SELECT id FROM appointment").fetchone()["id"]
        r = self.client.post(f"/race-control/appointments/{aid}/edit", data={
            "franchise_id": 1, "role_select": "", "start_year_id": 1,
            "start_quarter": 2, "end_year_id": 2, "end_quarter": 3,
        })
        self.assertEqual(r.status_code, 302)
        row = self.db.execute("SELECT * FROM appointment WHERE id = ?",
                              (aid,)).fetchone()
        self.assertEqual((row["start_quarter"], row["end_year_id"],
                          row["end_quarter"]), (2, 2, 3))

    # -- the /end shortcut obeys the same rule --------------------------

    def test_end_route_rejects_ending_before_the_start(self):
        self._post(start_year_id=2, start_quarter=2)
        aid = self.db.execute("SELECT id FROM appointment").fetchone()["id"]
        self.client.post(f"/race-control/appointments/{aid}/end",
                         data={"end_year_id": 1, "end_quarter": 1})
        row = self.db.execute("SELECT * FROM appointment WHERE id = ?",
                              (aid,)).fetchone()
        self.assertIsNone(row["end_year_id"], "the post should still be open")

    def test_end_route_accepts_a_later_end(self):
        self._post(start_year_id=1, start_quarter=1)
        aid = self.db.execute("SELECT id FROM appointment").fetchone()["id"]
        self.client.post(f"/race-control/appointments/{aid}/end",
                         data={"end_year_id": 2, "end_quarter": 2})
        row = self.db.execute("SELECT * FROM appointment WHERE id = ?",
                              (aid,)).fetchone()
        self.assertEqual((row["end_year_id"], row["end_quarter"]), (2, 2))

    # -- rows that predate the rule are left alone ----------------------

    def test_an_open_post_saved_as_it_opened_keeps_its_stored_quarter(self):
        """Thirty posts of the real record are still held and carry an end
        quarter all the same. Saving one untouched must not wipe it."""
        self.db.execute("INSERT INTO appointment (id, staff_id, franchise_id, start_year_id, "
                        "start_quarter, end_year_id, end_quarter) VALUES (77, 1, 1, 1, 1, NULL, 4)")
        self.db.commit()
        html = self.client.get("/race-control/appointments/77/edit").get_data(as_text=True)
        _links, forms = page_checks.read_page(html)
        form = next(f for f in forms if f["action"] == "/race-control/appointments/77/edit")
        self.client.post("/race-control/appointments/77/edit", data=MultiDict(form["fields"]))
        row = self.db.execute("SELECT end_year_id, end_quarter FROM appointment WHERE id = 77").fetchone()
        self.assertEqual(tuple(row), (None, 4))

    def test_existing_null_start_row_is_not_touched(self):
        """_migrate rewrites nothing; a legacy null start still loads."""
        self.db.execute(
            "INSERT INTO appointment (staff_id, franchise_id, start_year_id, "
            "start_quarter) VALUES (1, 1, NULL, 1)")
        self.db.commit()
        row = self.db.execute("SELECT * FROM appointment").fetchone()
        self.assertIsNone(row["start_year_id"])
        # and it still renders, where it is read and where it is edited
        self.assertEqual(self.client.get("/staff/1", follow_redirects=True).status_code, 200)
        self.assertEqual(self.client.get("/race-control/staff/1/edit").status_code, 200)


# ======================================================================
#  Crown = both titles in one season
#
#  The old test compared the champion driver's id with a team entry id.
#  Those are different id spaces, so it fired whenever the two integers
#  happened to match.
# ======================================================================
class TestCrownStat(IsolatedDBTestCase):

    def _world(self):
        self.db.execute("INSERT INTO year (id, name) VALUES (1, 'Year 1')")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'F1', 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'Era')")
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (1, 'Ours')")
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (2, 'Rivals')")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (1, 1, 1, 1)")
        self.db.execute("INSERT INTO circuit (id, name) VALUES (1, 'Monza')")
        for rnd in (1, 2):
            self.db.execute("INSERT INTO race (id, season_id, circuit_id, "
                            "round_number) VALUES (?, 1, 1, ?)", (rnd, rnd))

    def _entry(self, te_id, franchise_id, name):
        self.db.execute(
            "INSERT INTO team_entry (id, franchise_id, season_id, "
            "manufacturer_id, team_name, current_budget) "
            "VALUES (?, ?, 1, 1, ?, 1000000)", (te_id, franchise_id, name))

    def _driver(self, did, name):
        self.db.execute("INSERT INTO driver (id, full_name, base_value) "
                        "VALUES (?, ?, 1500000)", (did, name))

    def _finish(self, race_id, driver_id, te_id, pos):
        self.db.execute(
            "INSERT INTO race_result (race_id, driver_id, team_entry_id, "
            "finish_position, status) VALUES (?, ?, ?, ?, 'classified')",
            (race_id, driver_id, te_id, pos))

    # ------------------------------------------------------------------

    def test_both_titles_is_a_crown(self):
        self._world()
        self._entry(1, 1, "Ours")
        self._driver(1, "Ace")
        for rnd in (1, 2):
            self._finish(rnd, 1, 1, 1)
        self.db.commit()
        self.assertEqual(ifma_app.team_entry_stats(1, 1)["crowns"], 1)

    def test_wcc_without_wdc_is_not_a_crown(self):
        """Our team outscores the rival, but the rival's driver takes the WDC."""
        self._world()
        self._entry(1, 1, "Ours")
        self._entry(2, 2, "Rivals")
        self._driver(1, "Rival Ace")
        self._driver(2, "Ours A")
        self._driver(3, "Ours B")
        for rnd in (1, 2):
            self._finish(rnd, 1, 2, 1)      # rival wins: 25 each
            self._finish(rnd, 2, 1, 2)      # ours 2nd: 18
            self._finish(rnd, 3, 1, 3)      # ours 3rd: 15  -> 33 a race
        self.db.commit()

        _d, teams, _u, _t = ifma_app.compute_standings(1, 1.0)
        self.assertEqual(teams[0]["id"], 1, "our entry should lead the teams")
        self.assertEqual(ifma_app.team_entry_stats(1, 1)["crowns"], 0)

    def test_colliding_driver_and_entry_ids_do_not_fake_a_crown(self):
        """The exact shape the old comparison got wrong.

        The champion driver's id is 5 and our team entry's id is also 5,
        but that driver races for entry 9. Comparing the two integers said
        'crown'; comparing the right things says otherwise."""
        self._world()
        self._entry(5, 1, "Ours")           # team entry id 5
        self._entry(9, 2, "Rivals")
        self._driver(5, "Rival Ace")        # driver id 5 - same integer
        self._driver(2, "Ours A")
        self._driver(3, "Ours B")
        for rnd in (1, 2):
            self._finish(rnd, 5, 9, 1)      # driver 5 wins for entry 9
            self._finish(rnd, 2, 5, 2)
            self._finish(rnd, 3, 5, 3)
        self.db.commit()

        drivers, teams, _u, _t = ifma_app.compute_standings(1, 1.0)
        self.assertEqual(teams[0]["id"], 5, "entry 5 leads the teams")
        self.assertEqual(drivers[0]["id"], 5, "driver 5 leads the drivers")
        # Same integer on both sides, but the driver is not ours.
        self.assertEqual(ifma_app.team_entry_stats(5, 1)["crowns"], 0)

    def test_no_crown_without_a_season(self):
        self._world()
        self._entry(1, 1, "Ours")
        self._driver(1, "Ace")
        self._finish(1, 1, 1, 1)
        self.db.commit()
        self.assertEqual(ifma_app.team_entry_stats(1)["crowns"], 0)


# ======================================================================
#  Test data removal: is_seed = 1 rows and nothing else
# ======================================================================
class TestSeedRemoval(IsolatedDBTestCase):

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()

    def _mixed_world(self):
        """Two of everything: one seeded, one not."""
        self.db.execute("INSERT INTO year (id, name, is_seed) VALUES (1, 'Fake', 1)")
        self.db.execute("INSERT INTO year (id, name, is_seed) VALUES (2, 'Real', 0)")
        self.db.execute("INSERT INTO driver (id, full_name, base_value, is_seed) "
                        "VALUES (1, 'Invented', 1500000, 1)")
        self.db.execute("INSERT INTO driver (id, full_name, base_value, is_seed) "
                        "VALUES (2, 'Genuine', 1500000, 0)")
        self.db.execute("INSERT INTO circuit (id, name, is_seed) VALUES (1, 'Fake Ring', 1)")
        self.db.execute("INSERT INTO circuit (id, name, is_seed) VALUES (2, 'Real Ring', 0)")
        self.db.execute("INSERT INTO staff (id, full_name, role, is_seed) "
                        "VALUES (1, 'Invented CEO', 'ceo', 1)")
        self.db.execute("INSERT INTO staff (id, full_name, role, is_seed) "
                        "VALUES (2, 'Genuine CEO', 'ceo', 0)")
        self.db.commit()

    def _remove(self, confirm="REMOVE"):
        return self.client.post("/race-control/settings/remove-test-data",
                                data={"confirm": confirm}, follow_redirects=True)

    # ------------------------------------------------------------------

    def test_removes_only_seeded_rows(self):
        self._mixed_world()
        self._remove()
        for table, keep in [("year", "Real"), ("driver", "Genuine"),
                            ("circuit", "Real Ring"), ("staff", "Genuine CEO")]:
            rows = self.db.execute(f"SELECT * FROM {table}").fetchall()
            self.assertEqual(len(rows), 1, table)
            name = rows[0]["name"] if table in ("year", "circuit") else rows[0]["full_name"]
            self.assertEqual(name, keep, table)

    def test_wrong_confirmation_deletes_nothing(self):
        self._mixed_world()
        for bad in ("", "remove", "REMOVE ME", "yes"):
            self._remove(bad)
            self.assertEqual(
                self.db.execute("SELECT COUNT(*) AS c FROM driver").fetchone()["c"],
                2, "deleted on confirmation %r" % bad)

    def test_reports_what_it_removed(self):
        self._mixed_world()
        r = self._remove()
        self.assertIn(b"Removed 4 test rows", r.data)

    def test_removal_is_idempotent(self):
        self._mixed_world()
        self._remove()
        r = self._remove()
        self.assertIn(b"No test data found", r.data)
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) AS c FROM driver").fetchone()["c"], 1)

    def test_new_rows_are_not_seed(self):
        """Anything created through the app takes the column default."""
        self.client.post("/race-control/drivers/add", data={"full_name": "Fresh Signing",
                                               "base_value": 1500000})
        row = self.db.execute(
            "SELECT is_seed FROM driver WHERE full_name = 'Fresh Signing'").fetchone()
        self.assertEqual(row["is_seed"], 0)

    def test_a_real_row_pointing_at_seed_data_blocks_removal(self):
        """Better to refuse than to half-delete."""
        self.db.execute("INSERT INTO year (id, name, is_seed) VALUES (1, 'Fake', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier, is_seed) "
                        "VALUES (1, 'Fake Champ', 1, 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name, is_seed) "
                        "VALUES (1, 1, 'Fake Era', 1)")
        # A real season hanging off the seeded era.
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number, "
                        "is_seed) VALUES (1, 1, 1, 1, 0)")
        self.db.commit()

        r = self._remove()
        self.assertIn(b"Could not remove", r.data)
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) AS c FROM era").fetchone()["c"], 1,
            "the seeded era should still be there")
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) AS c FROM season").fetchone()["c"], 1)

    def test_every_seedable_table_has_the_column(self):
        for table in ifma_app.SEEDABLE_TABLES:
            cols = {r[1] for r in self.db.execute(f"PRAGMA table_info({table})")}
            self.assertIn("is_seed", cols, table)

    def test_delete_order_never_breaks_a_foreign_key(self):
        """Children come before parents in SEEDABLE_TABLES."""
        order = ifma_app.SEEDABLE_TABLES
        self.assertLess(order.index("race_result"), order.index("race"))
        self.assertLess(order.index("race_result"), order.index("team_entry"))
        self.assertLess(order.index("contract"), order.index("driver"))
        self.assertLess(order.index("appointment"), order.index("staff"))
        self.assertLess(order.index("staff"), order.index("franchise"))
        self.assertLess(order.index("team_entry"), order.index("season"))
        self.assertLess(order.index("season"), order.index("era"))
        self.assertLess(order.index("era"), order.index("championship"))
        self.assertLess(order.index("circuit"), order.index("driver"))
        self.assertLess(order.index("season"), order.index("year"))


# ======================================================================
#  The four fields added in the cleanup spec
# ======================================================================
class TestNewFields(IsolatedDBTestCase):

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()

    def _base(self):
        self.db.execute("INSERT INTO year (id, name) VALUES (1, 'Year 1')")
        self.db.execute("INSERT INTO year (id, name) VALUES (2, 'Year 2')")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'F1', 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'Era')")
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (1, 'Ferrari')")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number, "
                        "start_quarter) VALUES (1, 1, 2, 1, 3)")
        self.db.execute("INSERT INTO team_entry (id, franchise_id, season_id, "
                        "manufacturer_id, team_name, current_budget) "
                        "VALUES (1, 1, 1, 1, 'Ferrari', 50000000)")
        self.db.commit()

    # -- loan type + date backfill -------------------------------------

    def test_loan_backfill_from_a_pre_cleanup_database(self):
        """A loan table without the new columns gains them, correctly filled."""
        self._base()
        # Rebuild `loan` in its old shape, then let _migrate upgrade it.
        self.db.execute("DROP TABLE loan")
        self.db.execute("""
            CREATE TABLE loan (
                id               INTEGER PRIMARY KEY AUTOINCREMENT,
                team_entry_id    INTEGER NOT NULL,
                principal_amount REAL NOT NULL,
                interest_rate    REAL NOT NULL DEFAULT 0.1,
                is_paid          INTEGER NOT NULL DEFAULT 0
            )
        """)
        self.db.execute("INSERT INTO loan (id, team_entry_id, principal_amount, "
                        "interest_rate) VALUES (1, 1, 5000000, 0.20)")
        self.db.execute("INSERT INTO loan (id, team_entry_id, principal_amount, "
                        "interest_rate) VALUES (2, 1, 3000000, 0.10)")
        self.db.commit()

        cols = {r[1] for r in self.db.execute("PRAGMA table_info(loan)")}
        self.assertNotIn("loan_type", cols, "precondition: old shape")

        init_db()   # runs _migrate, which adds the columns and backfills

        rows = {r["id"]: r for r in self.db.execute("SELECT * FROM loan")}
        self.assertEqual(rows[1]["loan_type"], "emergency", "20% is emergency")
        self.assertEqual(rows[2]["loan_type"], "voluntary", "10% is voluntary")
        # Dated from the season the team entry belongs to.
        self.assertEqual(rows[1]["taken_year_id"], 2)
        self.assertEqual(rows[1]["taken_quarter"], 3)
        self.assertEqual(rows[2]["taken_year_id"], 2)

    def test_backfill_does_not_rerun_and_overwrite_edits(self):
        """It runs when the column appears, not on every launch."""
        self._base()
        self.db.execute("INSERT INTO loan (id, team_entry_id, principal_amount, "
                        "interest_rate, loan_type) VALUES (1, 1, 5000000, 0.20, "
                        "'voluntary')")
        self.db.commit()
        init_db()
        row = self.db.execute("SELECT * FROM loan WHERE id = 1").fetchone()
        self.assertEqual(row["loan_type"], "voluntary",
                         "a hand-corrected type must survive the next launch")

    def test_emergency_loan_records_its_type_and_date(self):
        self._base()
        self.db.execute("INSERT INTO driver (id, full_name, base_value) "
                        "VALUES (1, 'Pricey', 1500000)")
        self.db.execute("INSERT INTO contract (driver_id, team_entry_id, "
                        "priority_order, salary) VALUES (1, 1, 1, 90000000)")
        self.db.execute("UPDATE team_entry SET current_budget = 1000000 WHERE id = 1")
        self.db.commit()

        ifma_app.process_season_end(1, money=True)
        loan = self.db.execute("SELECT * FROM loan").fetchone()
        self.assertEqual(loan["loan_type"], "emergency")
        self.assertEqual(loan["taken_year_id"], 2)

    def test_voluntary_loan_records_its_type_and_date(self):
        self._base()
        ifma_app.take_voluntary_loan(1, 4000000)
        loan = self.db.execute("SELECT * FROM loan").fetchone()
        self.assertEqual(loan["loan_type"], "voluntary")
        self.assertEqual(loan["taken_year_id"], 2)
        self.assertEqual(loan["taken_quarter"], 3)

    def test_loan_can_be_corrected(self):
        self._base()
        ifma_app.take_voluntary_loan(1, 4000000)
        lid = self.db.execute("SELECT id FROM loan").fetchone()["id"]
        r = self.client.post(f"/race-control/loans/{lid}/edit", data={
            "loan_type": "emergency", "taken_year_id": 1, "taken_quarter": 4})
        self.assertEqual(r.status_code, 302)
        row = self.db.execute("SELECT * FROM loan WHERE id = ?", (lid,)).fetchone()
        self.assertEqual((row["loan_type"], row["taken_year_id"],
                          row["taken_quarter"]), ("emergency", 1, 4))

    def test_loan_type_is_validated(self):
        self._base()
        ifma_app.take_voluntary_loan(1, 4000000)
        lid = self.db.execute("SELECT id FROM loan").fetchone()["id"]
        self.client.post(f"/race-control/loans/{lid}/edit", data={"loan_type": "nonsense"})
        row = self.db.execute("SELECT * FROM loan WHERE id = ?", (lid,)).fetchone()
        self.assertEqual(row["loan_type"], "voluntary")

    # -- franchise country ---------------------------------------------

    def test_franchise_country_saves_and_shows(self):
        self.client.post("/race-control/constructors/add", data={
            "original_name": "Monaco Racing", "country": "mc", "status": "active"})
        row = self.db.execute("SELECT * FROM franchise "
                              "WHERE original_name = 'Monaco Racing'").fetchone()
        self.assertEqual(row["country"], "mc")
        page = self.client.get("/race-control/constructors")
        self.assertEqual(page.status_code, 200)
        # The flag is drawn, not an emoji: Windows renders the regional-
        # indicator pair as two letters, so the list carries an SVG.
        self.assertIn(b'aria-label="Monaco"', page.data)
        self.assertIn(b'<option value="mc" selected>',
                      self.client.get(f"/race-control/constructors/{row['id']}/edit").data)

    def test_franchise_country_is_optional(self):
        self.client.post("/race-control/constructors/add", data={
            "original_name": "Stateless GP", "country": "", "status": "active"})
        row = self.db.execute("SELECT * FROM franchise "
                              "WHERE original_name = 'Stateless GP'").fetchone()
        self.assertIsNone(row["country"])

    # -- circuit lap record date ---------------------------------------

    def test_lap_record_date_is_optional_and_shows_unknown(self):
        self._base()
        self.db.execute("INSERT INTO circuit (id, name, lap_record_time) "
                        "VALUES (1, 'Undated Ring', '1:20.000')")
        self.db.commit()
        page = self.client.get("/race-control/circuits")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b"date unknown", page.data)

    def test_lap_record_date_saves(self):
        self._base()
        self.db.execute("INSERT INTO circuit (id, name) VALUES (1, 'Dated Ring')")
        self.db.commit()
        self.client.post("/race-control/circuits/1/edit", data={
            "name": "Dated Ring", "lap_record_time": "1:19.500",
            "lap_record_year_id": 2, "lap_record_quarter": 3})
        row = self.db.execute("SELECT * FROM circuit WHERE id = 1").fetchone()
        self.assertEqual((row["lap_record_year_id"], row["lap_record_quarter"]),
                         (2, 3))
        page = self.client.get("/race-control/circuits")
        self.assertIn(b"Year 2 Q3", page.data)


# ======================================================================
#  Regressions found by auditing the cleanup spec
# ======================================================================
class TestCleanupRegressions(IsolatedDBTestCase):

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        self.db.execute("INSERT INTO year (id, name, is_seed) VALUES (1, 'Fake', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier, is_seed) "
                        "VALUES (1, 'Fake Champ', 1, 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name, is_seed) "
                        "VALUES (1, 1, 'Fake Era', 1)")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number, "
                        "is_seed) VALUES (1, 1, 1, 1, 1)")
        self.db.commit()

    def _rule(self, name):
        self.db.execute("INSERT INTO season_rule (name) VALUES (?)", (name,))
        self.db.commit()
        return self.db.execute("SELECT id FROM season_rule WHERE name = ?",
                               (name,)).fetchone()["id"]

    # -- bug 1 ---------------------------------------------------------

    def test_a_rule_toggle_on_a_seeded_season_does_not_block_removal(self):
        """season_rule_state hangs off season, which is seedable.

        Its rows are not seed data themselves, so nothing cleared them and
        the foreign key check aborted the entire removal."""
        rid = self._rule("Refuelling")
        self.db.execute("INSERT INTO season_rule_state (season_id, "
                        "season_rule_id, is_on) VALUES (1, ?, 1)", (rid,))
        self.db.commit()

        r = self.client.post("/race-control/settings/remove-test-data",
                             data={"confirm": "REMOVE"}, follow_redirects=True)
        self.assertNotIn(b"Could not remove", r.data)
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) AS c FROM season").fetchone()["c"], 0,
            "the seeded season should be gone")
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) AS c FROM season_rule_state")
            .fetchone()["c"], 0, "its rule state should have gone with it")

    def test_removal_keeps_the_rule_itself(self):
        """The catalogue is the user's, not test data."""
        rid = self._rule("Refuelling")
        self.db.execute("INSERT INTO season_rule_state (season_id, "
                        "season_rule_id, is_on) VALUES (1, ?, 1)", (rid,))
        self.db.commit()
        self.client.post("/race-control/settings/remove-test-data", data={"confirm": "REMOVE"})
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) AS c FROM season_rule WHERE id = ?",
                            (rid,)).fetchone()["c"],
            1, "the rule definition must survive")

    def test_rule_state_on_a_real_season_is_untouched(self):
        rid = self._rule("Refuelling")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number, "
                        "is_seed) VALUES (2, 1, 1, 2, 0)")
        self.db.execute("INSERT INTO season_rule_state (season_id, "
                        "season_rule_id, is_on) VALUES (2, ?, 1)", (rid,))
        self.db.commit()
        # A real season on a seeded era still blocks, which is correct.
        r = self.client.post("/race-control/settings/remove-test-data",
                             data={"confirm": "REMOVE"}, follow_redirects=True)
        self.assertIn(b"Could not remove", r.data)
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) AS c FROM season_rule_state "
                            "WHERE season_id = 2").fetchone()["c"], 1)


class TestFranchiseLineage(IsolatedDBTestCase):
    """The succession chain and the name history behind a franchise profile."""

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        # Velocity -> Vanwall -> Successor, plus a second child on Vanwall so
        # the chain walker has a fork to choose from.
        self.db.execute("INSERT INTO year (id, name) VALUES (1, 'Year 1')")
        self.db.execute("INSERT INTO year (id, name) VALUES (2, 'Year 2')")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (2, 'Formula S', 3)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'GEN 1')")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (2, 2, 'Junior')")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        for fid, name, parent in [(1, "Velocity Racing", None),
                                  (2, "Vanwall Racing", 1),
                                  (3, "Aardvark GP", 2),
                                  (4, "Successor", 2)]:
            self.db.execute("INSERT INTO franchise (id, original_name, "
                            "parent_franchise_id) VALUES (?, ?, ?)", (fid, name, parent))
        for sid, era, cyc, num in [(1, 1, 1, 1), (2, 1, 2, 2), (3, 2, 1, 1)]:
            self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                            "VALUES (?, ?, ?, ?)", (sid, era, cyc, num))
        self.db.commit()

    def _entry(self, eid, fid, sid, name):
        self.db.execute("INSERT INTO team_entry (id, franchise_id, season_id, "
                        "manufacturer_id, team_name) VALUES (?, ?, ?, 1, ?)",
                        (eid, fid, sid, name))
        self.db.commit()

    def test_chain_runs_from_oldest_ancestor_to_last_successor(self):
        with ifma_app.app.test_request_context():
            names = [r["original_name"] for r in ifma_app.franchise_chain(2)]
        self.assertEqual(names, ["Velocity Racing", "Vanwall Racing", "Aardvark GP"])

    def test_chain_of_a_standalone_franchise_is_just_itself(self):
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (9, 'Lone GP')")
        self.db.commit()
        with ifma_app.app.test_request_context():
            self.assertEqual(len(ifma_app.franchise_chain(9)), 1)

    def test_chain_survives_a_parent_year(self):
        """A franchise pointing at its own descendant must not hang."""
        self.db.execute("UPDATE franchise SET parent_franchise_id = 4 WHERE id = 1")
        self.db.commit()
        with ifma_app.app.test_request_context():
            chain = ifma_app.franchise_chain(2)
        self.assertIn("Vanwall Racing", [r["original_name"] for r in chain])

    def test_name_history_collapses_consecutive_seasons(self):
        self._entry(1, 1, 1, "Velocity Racing")
        self._entry(2, 1, 2, "Velocity Racing")
        with ifma_app.app.test_request_context():
            spans = ifma_app.franchise_name_history(1)
        self.assertEqual(len(spans), 1)
        self.assertEqual((spans[0]["name"], spans[0]["first"], spans[0]["last"]),
                         ("Velocity Racing", 1, 2))

    def test_name_history_splits_on_a_rename(self):
        self._entry(1, 1, 1, "Velocity Racing")
        self._entry(2, 1, 2, "Velocity GP")
        with ifma_app.app.test_request_context():
            spans = ifma_app.franchise_name_history(1)
        self.assertEqual([s["name"] for s in spans], ["Velocity Racing", "Velocity GP"])

    def test_name_history_keeps_the_two_championships_apart(self):
        """One franchise entering both series must not merge the two runs."""
        self._entry(1, 1, 1, "Velocity Racing")     # Formula X S1
        self._entry(2, 1, 3, "Velocity Racing")     # Formula S S1
        with ifma_app.app.test_request_context():
            spans = ifma_app.franchise_name_history(1)
        self.assertEqual(len(spans), 2)
        self.assertEqual({s["champ"] for s in spans}, {"Formula X", "Formula S"})

    def test_profile_prints_the_chain(self):
        self._entry(1, 2, 1, "Vanwall Racing")
        page = self.client.get("/franchises/2", follow_redirects=True)
        self.assertEqual(page.status_code, 200)
        self.assertIn(b"Velocity Racing", page.data)
        self.assertIn(b"Aardvark GP", page.data)


class TestFlagArt(unittest.TestCase):
    """Flags are drawn, because the emoji renders as two letters on Windows."""

    def test_band_flag_is_an_svg_with_a_label(self):
        out = str(ifma_app.flag_svg("it"))
        self.assertTrue(out.startswith("<svg"))
        self.assertIn('aria-label="Italy"', out)
        self.assertIn("#008c45", out)          # the green band

    def test_size_is_inline_so_a_context_rule_cannot_shrink_it(self):
        out = str(ifma_app.flag_svg("de", 40))
        self.assertIn("width:40px", out)
        self.assertNotIn('width="40"', out)

    def test_unknown_code_falls_back_to_a_plate(self):
        out = str(ifma_app.flag_svg("zz"))
        self.assertIn("flag-plate", out)
        self.assertIn("ZZ", out)

    def test_missing_code_still_renders_something(self):
        for value in (None, "", "x"):
            self.assertIn("flag-plate", str(ifma_app.flag_svg(value)))

    def test_every_country_in_the_picker_renders(self):
        for code in ifma_app.COUNTRIES:
            out = str(ifma_app.flag_svg(code))
            self.assertTrue(out.startswith("<svg") or "flag-plate" in out, code)

    def test_label_is_escaped(self):
        ifma_app.COUNTRIES["q1"] = '<script>"x"'
        try:
            self.assertNotIn("<script>", str(ifma_app.flag_svg("q1")))
        finally:
            del ifma_app.COUNTRIES["q1"]


class TestPureHelpers(unittest.TestCase):
    """Helpers with no database behind them."""

    def test_season_ranges_collapses_runs(self):
        self.assertEqual(ifma_app.season_ranges([1, 2, 3, 5, 7, 8]), "S1–S3, S5, S7–S8")
        self.assertEqual(ifma_app.season_ranges([4]), "S4")
        self.assertEqual(ifma_app.season_ranges([]), "")

    def test_season_ranges_sorts_and_dedupes(self):
        self.assertEqual(ifma_app.season_ranges([3, 1, 2, 2]), "S1–S3")

    def test_circuit_iteration_reads_the_suffix(self):
        self.assertEqual(ifma_app.circuit_iteration("Mesa Motorway v3"), 3)
        self.assertEqual(ifma_app.circuit_iteration("Mesa Motorway"), 1)
        # A "v" inside a word is not an iteration marker.
        self.assertEqual(ifma_app.circuit_iteration("Velocity Valley"), 1)

    def test_nice_label_normalises_the_values_in_use(self):
        self.assertEqual(ifma_app.nice_label("dedicated-lane"), "Dedicated lane")
        self.assertEqual(ifma_app.nice_label("semi-street"), "Semi-street")
        self.assertEqual(ifma_app.nice_label("TBD"), "To be decided")
        self.assertEqual(ifma_app.nice_label(""), "")
        self.assertEqual(ifma_app.nice_label(None), "")

    def test_role_label_keeps_ceo_upper(self):
        self.assertEqual(ifma_app.role_label("ceo"), "CEO")
        self.assertEqual(ifma_app.role_label("engineer"), "Technical Director")
        self.assertEqual(ifma_app.role_label("Team principal"), "Team principal")
        self.assertEqual(ifma_app.role_label(""), "")

    def test_livery_falls_back_to_a_stable_hue(self):
        # A real colour is returned untouched.
        self.assertEqual(ifma_app.livery("#abcdef", "Anything"), "#abcdef")
        # The fallback is stable for a name and different between names.
        a = ifma_app.livery(None, "McLaren")
        self.assertEqual(a, ifma_app.livery("", "McLaren"))
        self.assertNotEqual(a, ifma_app.livery(None, "Ferrari"))
        self.assertTrue(a.startswith("hsl("))

    def test_search_rows_is_tolerant_and_case_insensitive(self):
        rows = [{"a": "Jodie Higgins", "b": "gb"}, {"a": "John Macak", "b": "cz"}]
        rows = [_FakeRow(r) for r in rows]
        self.assertEqual(len(ifma_app.search_rows(rows, "higg", "a")), 1)
        self.assertEqual(len(ifma_app.search_rows(rows, "HIGG", "a")), 1)
        # A field this query did not select must not raise.
        self.assertEqual(len(ifma_app.search_rows(rows, "x", "missing")), 0)
        # An empty query is a no-op, not a filter to nothing.
        self.assertEqual(len(ifma_app.search_rows(rows, "", "a")), 2)


class _FakeRow(dict):
    """A sqlite3.Row stand-in: keys() plus item access."""
    def keys(self):
        return list(super().keys())


class TestTimelineLanes(unittest.TestCase):
    """Spells, not seasons, and never two championships in one column."""

    def _row(self, champ_id, champ, season, key, tier=1):
        return _FakeRow({"champ_id": champ_id, "champ_name": champ, "champ_tier": tier,
                         "season_number": season, "team_name": key, "entry_name": None})

    def test_consecutive_seasons_collapse_into_one_stint(self):
        rows = [self._row(1, "Formula X", n, "Lotus") for n in (1, 2, 3)]
        lanes = ifma_app.timeline_lanes(rows, ifma_app.entry_key)
        self.assertEqual(len(lanes), 1)
        self.assertEqual(len(lanes[0]["stints"]), 1)
        self.assertEqual((lanes[0]["stints"][0]["first"], lanes[0]["stints"][0]["last"]), (1, 3))

    def test_a_gap_starts_a_new_stint(self):
        # Left and came back: two spells, not one long one.
        rows = [self._row(1, "Formula X", n, "Lotus") for n in (1, 2, 5, 6)]
        lanes = ifma_app.timeline_lanes(rows, ifma_app.entry_key)
        spans = [(s["first"], s["last"]) for s in lanes[0]["stints"]]
        self.assertEqual(spans, [(1, 2), (5, 6)])

    def test_championships_get_their_own_lane(self):
        rows = ([self._row(1, "Formula X", 1, "Lotus")]
                + [self._row(2, "Formula S", 1, "Lotus", tier=3)])
        lanes = ifma_app.timeline_lanes(rows, ifma_app.entry_key)
        self.assertEqual([l["champ"] for l in lanes], ["Formula X", "Formula S"])

    def test_lanes_sort_by_league_tier(self):
        rows = ([self._row(2, "Formula S", 1, "Lotus", tier=3)]
                + [self._row(1, "Formula X", 1, "Lotus", tier=1)])
        lanes = ifma_app.timeline_lanes(rows, ifma_app.entry_key)
        self.assertEqual([l["champ"] for l in lanes], ["Formula X", "Formula S"])

    def test_entry_name_overrides_the_team_name(self):
        rows = [self._row(1, "Formula X", 1, "CycloneFox"),
                self._row(1, "Formula X", 2, "NEOM CycloneFox")]
        rows[1]["entry_name"] = "CycloneFox"
        lanes = ifma_app.timeline_lanes(rows, ifma_app.entry_key)
        self.assertEqual(len(lanes[0]["stints"]), 1)

    def test_stints_not_items(self):
        """The key must not be `items`: Jinja resolves dict.items first."""
        rows = [self._row(1, "Formula X", 1, "Lotus")]
        lane = ifma_app.timeline_lanes(rows, ifma_app.entry_key)[0]
        self.assertIn("stints", lane)
        self.assertNotIn("items", lane)


class TestStandingsPrecedence(IsolatedDBTestCase):
    """A recorded finishing position outranks the reconstructed one."""

    def setUp(self):
        super().setUp()
        self.db.execute("INSERT INTO year (id, name) VALUES (1, 'Year 1')")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'GEN 1')")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number, "
                        "is_completed) VALUES (1, 1, 1, 1, 1)")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        for fid, nm in ((1, "Alpha"), (2, "Beta")):
            self.db.execute("INSERT INTO franchise (id, original_name) VALUES (?, ?)", (fid, nm))
        self.db.execute("INSERT INTO circuit (id, name) VALUES (1, 'Track')")
        for rid in (1, 2):
            self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                            "VALUES (?, 1, 1, ?)", (rid, rid))
        for did, nm in ((1, "Ann"), (2, "Bob")):
            self.db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (did, nm))
        self.db.commit()

    def _entry(self, teid, fid, name, wcc=None):
        self.db.execute("INSERT INTO team_entry (id, franchise_id, season_id, "
                        "manufacturer_id, team_name, wcc_position) VALUES (?, ?, 1, 1, ?, ?)",
                        (teid, fid, name, wcc))

    def _result(self, race, driver, te, pos):
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (?, ?, ?, ?, 'classified')",
                        (race, driver, te, pos))

    def test_recorded_position_beats_computed_points(self):
        """Alpha out-scores Beta but the record says Beta won the title."""
        self._entry(1, 1, "Alpha", wcc=2)
        self._entry(2, 2, "Beta", wcc=1)
        self._result(1, 1, 1, 1); self._result(1, 2, 2, 2)
        self._result(2, 1, 1, 1); self._result(2, 2, 2, 2)
        self.db.commit()
        _d, teams, _u, _t = ifma_app.compute_standings(1)
        self.assertEqual(teams[0]["id"], 1, "Alpha leads on reconstructed points")
        titles = ifma_app.season_titles()
        self.assertEqual(titles[1]["wcc"], 2, "but the recorded order names Beta")
        self.assertEqual(titles[1]["trank"][1], 2)

    def test_without_a_record_the_computed_order_stands(self):
        self._entry(1, 1, "Alpha")
        self._entry(2, 2, "Beta")
        self._result(1, 1, 1, 1); self._result(1, 2, 2, 2)
        self.db.commit()
        self.assertEqual(ifma_app.season_titles()[1]["wcc"], 1)

    def test_a_running_season_has_no_champion(self):
        self.db.execute("UPDATE season SET is_completed = 0 WHERE id = 1")
        self._entry(1, 1, "Alpha")
        self._result(1, 1, 1, 1)
        self.db.commit()
        t = ifma_app.season_titles()[1]
        self.assertIsNone(t["wcc"])
        self.assertIsNone(t["wdc"])


class TestStandingsCache(IsolatedDBTestCase):
    """The per-request memo must never outlive the data it summarises."""

    def setUp(self):
        super().setUp()
        self.db.execute("INSERT INTO year (id, name) VALUES (1, 'Year 1')")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'FX', 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'E')")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (1, 1, 1, 1)")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'P')")
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (1, 'A')")
        self.db.execute("INSERT INTO circuit (id, name) VALUES (1, 'T')")
        self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                        "VALUES (1, 1, 1, 1)")
        self.db.execute("INSERT INTO driver (id, full_name) VALUES (1, 'Ann')")
        self.db.execute("INSERT INTO team_entry (id, franchise_id, season_id, "
                        "manufacturer_id, team_name) VALUES (1, 1, 1, 1, 'A')")
        self.db.commit()

    def test_cache_returns_the_same_answer_twice(self):
        first = ifma_app.compute_standings(1)
        self.assertIs(ifma_app.compute_standings(1), first)

    def test_invalidate_makes_the_next_read_see_the_write(self):
        self.assertEqual(ifma_app.compute_standings(1)[3], 1)
        before = ifma_app.compute_standings(1)[0]
        self.assertEqual(len(before), 0, "no results yet")
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (1, 1, 1, 1, 'classified')")
        self.db.commit()
        # Still the stale answer until the cache is dropped...
        self.assertEqual(len(ifma_app.compute_standings(1)[0]), 0)
        ifma_app.invalidate_standings()
        self.assertEqual(len(ifma_app.compute_standings(1)[0]), 1)

    def test_interval_standings_are_not_cached(self):
        half = ifma_app.compute_standings(1, 0.5)
        self.assertIsNot(ifma_app.compute_standings(1, 0.5), half)


class TestFranchiseEntries(IsolatedDBTestCase):
    """A team entry is a run of seasons under one name."""

    def setUp(self):
        super().setUp()
        self.db.execute("INSERT INTO year (id, name) VALUES (1, 'C1')")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (2, 'Formula S', 3)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'E1')")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (2, 2, 'E2')")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'P')")
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (1, 'Lineage')")
        for sid, era, num in ((1, 1, 1), (2, 1, 2), (3, 1, 3), (4, 2, 1)):
            self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                            "VALUES (?, ?, 1, ?)", (sid, era, num))
        self.db.commit()

    def _entry(self, teid, sid, name, entry_name=None):
        self.db.execute("INSERT INTO team_entry (id, franchise_id, season_id, "
                        "manufacturer_id, team_name, entry_name) "
                        "VALUES (?, 1, ?, 1, ?, ?)", (teid, sid, name, entry_name))
        self.db.commit()

    def test_a_rename_starts_a_new_entry(self):
        self._entry(1, 1, "Old Name"); self._entry(2, 2, "New Name")
        entries, _ = ifma_app.franchise_entries(1)
        self.assertEqual([e["name"] for e in entries], ["Old Name", "New Name"])

    def test_entry_name_holds_a_sponsor_rename_together(self):
        self._entry(1, 1, "Fox"); self._entry(2, 2, "NEOM Fox", entry_name="Fox")
        entries, _ = ifma_app.franchise_entries(1)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["seasons"], 2)
        self.assertIn("NEOM Fox", entries[0]["names"])

    def test_totals_are_kept_per_championship(self):
        self._entry(1, 1, "Team"); self._entry(2, 4, "Team")
        _entries, totals = ifma_app.franchise_entries(1)
        self.assertEqual({t["champ"] for t in totals}, {"Formula X", "Formula S"})

    def test_an_entry_can_span_championships(self):
        self._entry(1, 1, "Team"); self._entry(2, 4, "Team")
        entries, _ = ifma_app.franchise_entries(1)
        self.assertEqual(len(entries), 1)
        self.assertEqual(len(entries[0]["spans"]), 2)

    def test_colour_falls_back_rather_than_coming_back_empty(self):
        self._entry(1, 1, "Team")
        entries, _ = ifma_app.franchise_entries(1)
        self.assertTrue(entries[0]["cp"])


class TestExportAndHealth(IsolatedDBTestCase):
    """The copy you can get out, and the page that says what is missing."""

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        self.db.execute("INSERT INTO driver (id, full_name) VALUES (1, 'Ann')")
        self.db.commit()

    def test_snapshot_is_a_readable_database(self):
        r = self.client.get("/race-control/export/database")
        self.assertEqual(r.status_code, 200)
        path = os.path.join(self._tmpdir, "snap.db")
        with open(path, "wb") as fh:
            fh.write(r.data)
        con = sqlite3.connect(path)
        try:
            self.assertEqual(con.execute("PRAGMA integrity_check").fetchone()[0], "ok")
            self.assertEqual(con.execute("SELECT full_name FROM driver").fetchone()[0], "Ann")
        finally:
            con.close()

    def test_csv_bundle_has_a_file_per_table(self):
        import zipfile, io as _io
        r = self.client.get("/race-control/export/csv")
        self.assertEqual(r.status_code, 200)
        z = zipfile.ZipFile(_io.BytesIO(r.data))
        self.assertIn("driver.csv", z.namelist())
        self.assertIn("README.txt", z.namelist())
        body = z.read("driver.csv").decode("utf-8")
        self.assertIn("full_name", body.splitlines()[0])
        self.assertIn("Ann", body)

    def test_health_reports_a_contradiction_it_can_see(self):
        # A driver whose stored wins disagree with having no results at all.
        self.db.execute("UPDATE driver SET stat_wins = 9 WHERE id = 1")
        self.db.commit()
        groups = ifma_app.health_checks()
        contradictions = dict((c[0], c[1]) for c in groups[0][3])
        self.assertGreaterEqual(contradictions["Driver stats vs their results"], 1)

    def test_health_is_clear_when_the_numbers_agree(self):
        groups = ifma_app.health_checks()
        contradictions = dict((c[0], c[1]) for c in groups[0][3])
        self.assertEqual(contradictions["Driver stats vs their results"], 0)


class TestGalleries(IsolatedDBTestCase):
    """Pictures attached to a championship or to one of its seasons.

    These are write routes that put files on disk, which is exactly the
    kind of thing that fails quietly: a rejected extension, a row with
    no owner, a delete that removes the row and leaves the file.
    """

    # A one-pixel PNG. Base64 because escaped bytes do not survive
    # being written through a shell.
    PNG = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAAC0lEQVR4nGMAAQAABQAB"
        "DQottAAAAABJRU5ErkJggg==")

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        self.db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 1', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula T', 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'Gen 1')")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (1, 1, 1, 1)")
        self.db.commit()

    def _upload(self, url, name="shot.png", data=None):
        import io as _io
        return self.client.post(
            url, data={"images": (_io.BytesIO(data or self.PNG), name)},
            content_type="multipart/form-data", follow_redirects=True)

    def test_a_picture_attaches_to_a_championship(self):
        self._upload("/championships/1/images/add")
        row = self.db.execute("SELECT * FROM gallery_image").fetchone()
        self.assertIsNotNone(row)
        self.assertEqual(row["championship_id"], 1)
        self.assertIsNone(row["season_id"])
        self.assertTrue(row["image"].startswith("gallery_"))

    def test_a_picture_attaches_to_a_season(self):
        self._upload("/seasons/1/images/add")
        row = self.db.execute("SELECT * FROM gallery_image").fetchone()
        self.assertEqual(row["season_id"], 1)
        self.assertIsNone(row["championship_id"])

    def test_a_non_image_is_refused(self):
        self._upload("/championships/1/images/add", name="notes.txt", data=b"hello")
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) c FROM gallery_image").fetchone()["c"], 0)

    def test_deleting_removes_the_row_and_the_file(self):
        self._upload("/championships/1/images/add")
        row = self.db.execute("SELECT * FROM gallery_image").fetchone()
        path = os.path.join(ifma_app.UPLOAD_DIR, row["image"])
        self.assertTrue(os.path.exists(path))
        self.client.post("/images/%d/delete" % row["id"], follow_redirects=True)
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) c FROM gallery_image").fetchone()["c"], 0)
        self.assertFalse(os.path.exists(path))

    def test_deleting_a_picture_that_is_gone_is_not_an_error(self):
        r = self.client.post("/images/9999/delete", follow_redirects=True)
        self.assertEqual(r.status_code, 200)

    def test_the_schema_refuses_a_picture_with_no_owner(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO gallery_image (image) VALUES ('x.png')")

    def test_the_schema_refuses_a_picture_with_two_owners(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO gallery_image "
                            "(championship_id, season_id, image) VALUES (1, 1, 'x.png')")

    def test_the_timeline_carries_the_pictures_it_finds(self):
        self._upload("/seasons/1/images/add")
        with ifma_app.app.test_request_context():
            m = ifma_app.timeline_model()
        self.assertEqual(len(m["lanes"]), 1)
        self.assertEqual(len(m["lanes"][0]["seasons"][0]["pics"]), 1)


class TestYearCalendar(IsolatedDBTestCase):
    """Years are not managed; they exist because a season entered one."""

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula T', 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'Gen 1')")
        self.db.commit()

    def test_entering_a_season_into_a_new_year_creates_it(self):
        """The form speaks the number the customer READS, counted from 0."""
        self.client.post("/race-control/seasons/add", data={
            "era_id": 1, "year_number": 3, "season_number": 1}, follow_redirects=True)
        years = self.db.execute(
            "SELECT year_number, name FROM year ORDER BY year_number").fetchall()
        # Typed "3" - so years 0 through 3 exist, stored 1 through 4.
        self.assertEqual([y["year_number"] for y in years], [1, 2, 3, 4])
        self.assertEqual([y["name"] for y in years],
                         ["Year 0", "Year 1", "Year 2", "Year 3"])

    def test_the_season_lands_in_the_year_it_named(self):
        self.client.post("/race-control/seasons/add", data={
            "era_id": 1, "year_number": 2, "season_number": 1}, follow_redirects=True)
        row = self.db.execute(
            "SELECT y.year_number n, y.name FROM season s "
            "JOIN year y ON y.id = s.year_id").fetchone()
        self.assertEqual(row["name"], "Year 2")
        self.assertEqual(row["n"], 3)          # stored one higher

    def test_an_existing_year_is_reused_not_duplicated(self):
        for i in (1, 2):
            self.client.post("/race-control/seasons/add", data={
                "era_id": 1, "year_number": 2, "season_number": i},
                follow_redirects=True)
        # Years 0, 1 and 2 exist once each.
        self.assertEqual(
            self.db.execute("SELECT COUNT(*) c FROM year").fetchone()["c"], 3)

    def test_years_cannot_be_managed_by_hand_any_more(self):
        for url in ("/years/add", "/years/1/edit", "/years/1/delete"):
            self.assertEqual(self.client.post(url).status_code, 404)


class TestConstructorRanks(IsolatedDBTestCase):
    """One merged order per season, and everything reads it.

    The bug these exist for: the championship hub merged a recorded
    wcc_position into its ranking and team_entry_titles did not, so a
    team profile printed a crown beside a recorded second place.
    """

    def setUp(self):
        super().setUp()
        self.db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 1', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'GEN 1')")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number, "
                        "is_completed) VALUES (1, 1, 1, 1, 1)")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        self.db.execute("INSERT INTO circuit (id, name) VALUES (1, 'Track')")
        self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                        "VALUES (1, 1, 1, 1)")
        for i, nm in ((1, "Alpha"), (2, "Beta"), (3, "Gamma")):
            self.db.execute("INSERT INTO franchise (id, original_name) VALUES (?, ?)", (i, nm))
            self.db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (i, nm + " driver"))
            self.db.execute(
                "INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
                "team_name) VALUES (?, ?, 1, 1, ?)", (i, i, nm))
        # Alpha wins, Beta second, Gamma third - on points.
        for te, pos in ((1, 1), (2, 2), (3, 3)):
            self.db.execute(
                "INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                "finish_position, status) VALUES (1, ?, ?, ?, 'classified')", (te, te, pos))
        self.db.commit()

    def _record(self, **positions):
        for te, pos in positions.items():
            self.db.execute("UPDATE team_entry SET wcc_position = ? WHERE id = ?",
                            (pos, int(te.split('_')[1])))
        self.db.commit()
        ifma_app.invalidate_standings()

    def test_no_record_leaves_the_points_order_alone(self):
        ranks, order = ifma_app.constructor_ranks(1)
        self.assertEqual(order, [1, 2, 3])
        self.assertEqual(ranks, {1: 1, 2: 2, 3: 3})

    def test_a_full_record_is_reproduced_exactly(self):
        self._record(te_1=3, te_2=1, te_3=2)
        ranks, order = ifma_app.constructor_ranks(1)
        self.assertEqual(order, [2, 3, 1])
        self.assertEqual(ranks, {2: 1, 3: 2, 1: 3})

    def test_one_recorded_position_does_not_promote_that_team(self):
        """Recording the points leader as SECOND must not leave them first.

        Layering the record over the reconstruction and renumbering did
        exactly that: nobody else claimed first, so the team recorded at
        two was promoted straight back to one.
        """
        self._record(te_1=2)
        ranks, order = ifma_app.constructor_ranks(1)
        self.assertEqual(ranks[1], 2, "the recorded team sits where it was recorded")
        self.assertEqual(order[0], 2, "the next on points takes the title")

    def test_a_partial_record_still_names_a_champion(self):
        """Layering left nobody at position 1 and the season lost its title."""
        self._record(te_1=2)
        ranks, _order = ifma_app.constructor_ranks(1)
        self.assertIn(1, ranks.values())
        self.assertIsNotNone(ifma_app.season_titles()[1]["wcc"])

    def test_ranks_are_contiguous_even_with_a_gap_in_the_record(self):
        self._record(te_1=3)
        ranks, _order = ifma_app.constructor_ranks(1)
        self.assertEqual(sorted(ranks.values()), [1, 2, 3])
        self.assertEqual(ranks[1], 3)

    def test_team_entry_titles_agrees_with_the_merged_order(self):
        """The cross-page check: two callers, one answer.

        This is the shape of the bug - the hub said one thing and the
        team profile another.
        """
        self._record(te_1=2, te_2=1, te_3=3)
        ranks, _order = ifma_app.constructor_ranks(1)
        for te in (1, 2, 3):
            wcc, _wdc = ifma_app.team_entry_titles(te, 1)
            self.assertEqual(wcc, ranks[te] == 1,
                             "entry %d: titles() and the merged order disagree" % te)

    def test_a_crown_needs_both_titles_in_one_season(self):
        """Alpha's driver wins the WDC; the record gives the WCC to Beta."""
        self._record(te_1=2, te_2=1, te_3=3)
        self.assertEqual(ifma_app.team_entry_stats(1, 1)["crowns"], 0)
        self.assertEqual(ifma_app.team_entry_stats(2, 1)["crowns"], 0)

    def test_season_detail_does_not_reorder_the_cached_standings(self):
        """The list season_detail sorts is the one memoised in g."""
        self._record(te_1=3, te_2=1, te_3=2)
        client = ifma_app.app.test_client()
        with ifma_app.app.test_request_context():
            _d, before, _u, _t = ifma_app.compute_standings(1)
            first = [r["id"] for r in before]
            ranks, _o = ifma_app.constructor_ranks(1, before)
            sorted(before, key=lambda x: ranks[x["id"]])      # what the page does
            _d2, after, _u2, _t2 = ifma_app.compute_standings(1)
            self.assertIs(before, after)
            self.assertEqual([r["id"] for r in after], first)
        self.assertEqual(
            client.get("/seasons/1", follow_redirects=True).status_code, 200)

    def test_health_sees_a_partial_record(self):
        groups = ifma_app.health_checks()
        counts = dict((c[0], c[1]) for c in groups[0][3])
        self.assertEqual(counts["Seasons with a partial WCC record"], 0)
        self._record(te_1=1)
        counts = dict((c[0], c[1]) for c in ifma_app.health_checks()[0][3])
        self.assertEqual(counts["Seasons with a partial WCC record"], 1)


class TestDerivedConstructorTotals(IsolatedDBTestCase):
    """Constructor totals are recomputed, never added to.

    An increment drifts: end a season twice and it counts twice, edit a
    result after the season closed and nothing subtracts. Drivers were
    already recomputed; franchises and manufacturers were not.
    """

    def setUp(self):
        super().setUp()
        self.db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 1', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'GEN 1')")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (1, 'Alpha')")
        self.db.execute("INSERT INTO driver (id, full_name) VALUES (1, 'Ann')")
        for sn in (1, 2):
            self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                            "VALUES (?, 1, 1, ?)", (sn, sn))
            self.db.execute(
                "INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
                "team_name, current_budget) VALUES (?, 1, ?, 1, 'Alpha', 1000000)", (sn, sn))
            self.db.execute("INSERT INTO contract (driver_id, team_entry_id, salary) "
                            "VALUES (1, ?, 0)", (sn,))
            self.db.execute("INSERT INTO circuit (id, name) VALUES (?, ?)", (sn, "T%d" % sn))
            self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                            "VALUES (?, ?, ?, 1)", (sn, sn, sn))
            self.db.execute(
                "INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                "finish_position, status) VALUES (?, 1, ?, 1, 'classified')", (sn, sn))
        self.db.commit()

    def _stored(self):
        f = self.db.execute("SELECT stat_total_wins FROM franchise WHERE id = 1").fetchone()[0]
        m = self.db.execute("SELECT stat_total_wins FROM manufacturer WHERE id = 1").fetchone()[0]
        return f, m

    def _truth(self):
        return self.db.execute(
            "SELECT COUNT(*) FROM race_result rr JOIN team_entry te ON te.id = rr.team_entry_id "
            "WHERE te.franchise_id = 1 AND rr.finish_position = 1 "
            "AND rr.status = 'classified'").fetchone()[0]

    def test_totals_agree_with_the_results_after_a_season_ends(self):
        ifma_app.process_season_end(1)
        self.assertEqual(self._stored(), (self._truth(), self._truth()))

    def test_ending_the_same_season_twice_does_not_double_the_total(self):
        ifma_app.process_season_end(1)
        once = self._stored()
        ifma_app.process_season_end(1)
        self.assertEqual(self._stored(), once)

    def test_a_result_edited_after_the_season_closed_is_picked_up(self):
        ifma_app.process_season_end(1)
        self.db.execute("UPDATE race_result SET finish_position = 2 WHERE race_id = 1")
        self.db.commit()
        ifma_app.process_season_end(2)
        self.assertEqual(self._stored(), (self._truth(), self._truth()))

    def test_a_disqualified_win_does_not_count(self):
        self.db.execute("UPDATE race_result SET status = 'DSQ' WHERE race_id = 1")
        self.db.commit()
        ifma_app.process_season_end(1)
        self.assertEqual(self._stored(), (self._truth(), self._truth()))

    def test_recompute_can_be_run_over_everything(self):
        """The repair pass the database sweep will use."""
        self.db.execute("UPDATE franchise SET stat_total_wins = 99 WHERE id = 1")
        self.db.commit()
        ifma_app.recompute_constructor_stats([1], [1])
        self.assertEqual(self._stored()[0], self._truth())


# ======================================================================
#  A season's address
# ======================================================================
class TestSeasonAddress(IsolatedDBTestCase):
    """/formula-x/season12, and the id form forwarded to it.

    The address is built in exactly one place - the url_defaults hook -
    so that every caller can keep saying which season it means by id.
    These pin the two ends of that translation.
    """

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        self.db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 1', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier) "
                        "VALUES (1, 'Formula X', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier) "
                        "VALUES (2, 'Formula S', 3)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'GEN 1')")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (2, 2, 'Junior')")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (1, 1, 1, 12)")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (2, 2, 1, 12)")
        self.db.commit()

    def test_slugify(self):
        self.assertEqual(ifma_app.slugify("Formula X"), "formula-x")
        self.assertEqual(ifma_app.slugify("GP-Sprint  '99"), "gp-sprint-99")
        self.assertEqual(ifma_app.slugify(""), "championship")

    def test_url_for_builds_the_pretty_address(self):
        with ifma_app.app.test_request_context():
            self.assertEqual(ifma_app.url_for("season_detail", sid=1),
                             "/formula-x/season12")
            self.assertEqual(ifma_app.url_for("season_detail", sid=2),
                             "/formula-s/season12")

    def test_the_same_number_in_two_series_is_two_pages(self):
        """Season 12 exists twice. The championship is what tells them apart."""
        a = self.client.get("/formula-x/season12", follow_redirects=True)
        b = self.client.get("/formula-s/season12", follow_redirects=True)
        self.assertEqual((a.status_code, b.status_code), (200, 200))
        self.assertTrue(a.request.path.endswith("/formula-x/season/12"), a.request.path)
        self.assertIn(b"Formula X", a.data)
        self.assertIn(b"Formula S", b.data)

    def test_the_id_form_forwards(self):
        r = self.client.get("/seasons/2")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/formula-s/season12"),
                        r.headers["Location"])

    def test_an_unknown_address_is_not_found(self):
        self.assertEqual(self.client.get("/formula-x/season99").status_code, 404)
        self.assertEqual(self.client.get("/no-such-series/season1").status_code, 404)

    def test_a_missing_season_builds_an_address_that_404s(self):
        """Rendering a page that mentions a deleted season must not raise."""
        with ifma_app.app.test_request_context():
            url = ifma_app.url_for("season_detail", sid=999)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_the_list_page_is_gone(self):
        r = self.client.get("/seasons")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/timeline"))

    def test_colliding_names_get_separate_addresses(self):
        self.db.execute("UPDATE championship SET name = 'Formula X' WHERE id = 2")
        self.db.commit()
        with ifma_app.app.test_request_context():
            self.assertEqual(ifma_app.url_for("season_detail", sid=1),
                             "/formula-x/season12")
            self.assertEqual(ifma_app.url_for("season_detail", sid=2),
                             "/formula-x-2/season12")


# ======================================================================
#  The season board
# ======================================================================
class TestSeasonSplits(unittest.TestCase):
    """How a season divides into progressive leaderboards.

    First rule that matches wins, which is why twenty-four rounds are
    quarters and not thirds even though both divide it evenly.
    """

    def labels(self, n):
        return [lab for lab, _ in ifma_app.season_splits(n)]

    def marks(self, n):
        return [m for _, m in ifma_app.season_splits(n)]

    def test_nothing_to_divide(self):
        self.assertEqual(ifma_app.season_splits(0), [])

    def test_under_six_is_the_full_season_only(self):
        for n in (1, 3, 5):
            self.assertEqual(self.marks(n), [n], n)

    def test_six_to_fifteen_is_half_then_full(self):
        self.assertEqual(self.marks(10), [5, 10])
        self.assertEqual(self.marks(15), [8, 15])
        self.assertEqual(self.labels(10), ["Half", "Full season"])

    def test_sixteen_up_divisible_by_four_is_quarters(self):
        self.assertEqual(self.marks(24), [6, 12, 18, 24])
        self.assertEqual(self.marks(20), [5, 10, 15, 20])

    def test_divisible_by_three_is_thirds(self):
        self.assertEqual(self.marks(21), [7, 14, 21])
        self.assertEqual(self.marks(30), [10, 20, 30])   # 30 % 4 = 2, so thirds

    def test_quarters_beat_thirds_when_both_divide(self):
        """24 divides by both. The brief lists quarters first."""
        self.assertEqual(len(self.marks(24)), 4)

    def test_awkward_counts_get_an_estimated_half(self):
        self.assertEqual(self.marks(19), [10, 19])
        self.assertEqual(self.labels(19), ["Half (est.)", "Full season"])

    def test_every_split_ends_on_the_full_distance(self):
        for n in range(1, 60):
            self.assertEqual(self.marks(n)[-1], n, n)


class TestSeasonBoard(IsolatedDBTestCase):
    """One pass, four views, and they agree with each other."""

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        self.db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 1', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'GEN 1')")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (1, 1, 1, 7)")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        self.db.execute("INSERT INTO circuit (id, name, gp_tag) VALUES (1, 'Long Circuit Name', 'LCN')")
        self.db.execute("INSERT INTO circuit (id, name) VALUES (2, 'Untagged Circuit')")
        for r in range(1, 7):
            self.db.execute(
                "INSERT INTO race (id, season_id, circuit_id, round_number, weather_tag) "
                "VALUES (?, 1, ?, ?, ?)",
                (r, 1 if r % 2 else 2, r, "Heavy rain" if r == 3 else "Clear - Dawn"))
        for i, nm in ((1, "Alpha"), (2, "Beta")):
            self.db.execute("INSERT INTO franchise (id, original_name) VALUES (?, ?)", (i, nm))
            self.db.execute(
                "INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
                "team_name) VALUES (?, ?, 1, 1, ?)", (i, i, nm))
        for i, nm, te in ((1, "One Driver", 1), (2, "Two Driver", 1),
                          (3, "Three Driver", 2), (4, "Four Driver", 2)):
            self.db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (i, nm))
            self.db.execute("INSERT INTO contract (driver_id, team_entry_id, "
                            "priority_order, race_number) VALUES (?, ?, ?, ?)",
                            (i, te, 1 if i % 2 else 2, 10 + i))
        self.db.commit()

    def _result(self, race, driver, pos, status="classified", fl=0, pen=None, pp=0):
        te = 1 if driver <= 2 else 2
        self.db.execute(
            "INSERT INTO race_result (race_id, driver_id, team_entry_id, "
            "finish_position, status, fastest_lap, penalty, penalty_pts) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (race, driver, te, pos, status, fl, pen, pp))
        self.db.commit()
        ifma_app.invalidate_standings()

    def _board(self):
        with ifma_app.app.test_request_context():
            return ifma_app.season_board(1)

    def test_a_round_carries_its_tag_and_its_conditions(self):
        b = self._board()
        self.assertEqual(len(b["rounds"]), 6)
        first = b["rounds"][0]
        self.assertEqual(first["tag"], "LCN")
        self.assertTrue(first["tagged"])
        # No tag: the column falls back to the full name and says so, so
        # /health's untagged count has something visible behind it.
        self.assertEqual(b["rounds"][1]["tag"], "Untagged Circuit")
        self.assertFalse(b["rounds"][1]["tagged"])
        self.assertEqual(b["rounds"][2]["weather"]["key"], "hrain")
        # time_of_day is empty everywhere; the weather tag carries it.
        self.assertEqual(b["rounds"][0]["time"]["key"], "dawn")

    def test_a_contracted_driver_with_no_start_is_still_on_the_grid(self):
        b = self._board()
        self.assertEqual(len(b["drivers"]), 4)
        self.assertEqual({r["pts"] for r in b["drivers"]}, {0})

    def test_a_cell_knows_what_happened(self):
        self._result(1, 1, 1, fl=1)
        self._result(1, 2, None, status="DNF")
        self._result(1, 3, 2, pen="Track limits", pp=2)
        b = self._board()
        cells = {r["id"]: r["cells"].get(1) for r in b["drivers"]}
        self.assertEqual(cells[1]["pos"], 1)
        self.assertTrue(cells[1]["win"])
        self.assertTrue(cells[1]["fl"])
        self.assertEqual(cells[2]["status"], "DNF")
        self.assertIsNone(cells[2]["pos"])
        # `pen` is now "was this penalised at all", because the badge has
        # to light for a catalogue penalty that carries no note. The text
        # moved to pen_note and the offence to pen_kind.
        self.assertTrue(cells[3]["pen"])
        self.assertEqual(cells[3]["pen_note"], "Track limits")
        self.assertEqual(cells[3]["pen_pts"], 2)
        self.assertIsNone(cells[4])

    def test_the_fastest_lap_point_is_gated_by_the_season(self):
        self._result(1, 1, 5, fl=1)
        self.db.execute("UPDATE season SET points_scheme = '25,18,15,12,10' WHERE id = 1")
        self.db.commit()
        ifma_app.invalidate_standings()
        self.assertEqual(self._board()["drivers"][0]["pts"], 10)

        set_rule(self.db, 1, "fl_points", "Yes")
        b = self._board()
        self.assertTrue(b["fl_on"])
        self.assertEqual(b["drivers"][0]["pts"], 11)
        self.assertEqual(b["drivers"][0]["fl_pts"], 1)

    def test_penalty_points_are_a_tally_not_a_deduction(self):
        """They sit in their own column and change nobody's points."""
        set_rule(self.db, 1, "penalty_points", "Yes")
        self._result(1, 1, 1, pen="Causing a collision", pp=3)
        b = self._board()
        row = [r for r in b["drivers"] if r["id"] == 1][0]
        self.assertEqual(row["pen_pts"], 3)
        self.assertEqual(row["pts"], ifma_app.points_for_position(1, b["scheme"]))

    def test_the_constructors_table_totals_its_seats(self):
        self._result(1, 1, 1)
        self._result(1, 2, 2)
        self._result(1, 3, 3)
        b = self._board()
        alpha = [t for t in b["teams"] if t["name"] == "Alpha"][0]
        self.assertEqual(alpha["rank"], 1)
        self.assertEqual(alpha["pts"], sum(s["pts"] for s in alpha["seats"]))
        self.assertEqual(b["seat_max"], 2)

    def test_the_constructors_order_is_the_recorded_one(self):
        """constructor_ranks is the single answer, here as everywhere."""
        self._result(1, 1, 1)
        self._result(1, 3, 2)
        self.db.execute("UPDATE team_entry SET wcc_position = 1 WHERE id = 2")
        self.db.commit()
        ifma_app.invalidate_standings()
        b = self._board()
        self.assertEqual(b["teams"][0]["name"], "Beta")

    def test_the_leaderboards_track_movement_and_gains(self):
        # Six rounds: half, then full.
        self._result(1, 1, 1)
        self._result(1, 2, 2)
        b = self._board()
        self.assertEqual([s["upto"] for s in b["splits"]], [3, 6])
        self.assertTrue(b["splits"][0]["first"])
        self.assertTrue(all(r["move"] == "first" for r in b["splits"][0]["rows"]))

        # Second half: the other driver outscores the leader and passes.
        for race in (4, 5, 6):
            self._result(race, 2, 1)
        b = self._board()
        second = {r["id"]: r for r in b["splits"][1]["rows"]}
        self.assertEqual(second[2]["rank"], 1)
        self.assertEqual(second[2]["move"], "up")
        self.assertEqual(second[2]["places"], 1)
        self.assertEqual(second[1]["move"], "down")
        # Nothing gained in the second half for the old leader.
        self.assertEqual(second[1]["gained"], 0)
        self.assertGreater(second[2]["gained"], 0)
        self.assertEqual(second[2]["gain_rank"], 1)

    def test_the_last_leaderboard_is_the_full_standings(self):
        self._result(1, 1, 1)
        self._result(1, 2, 2)
        self._result(2, 3, 1)
        b = self._board()
        final = [r["id"] for r in b["splits"][-1]["rows"]]
        self.assertEqual(final[:len(b["drivers"])],
                         [r["id"] for r in b["drivers"]])

    def test_the_fastest_lapper_is_most_fastest_laps(self):
        self._result(1, 1, 5, fl=1)
        self._result(2, 2, 1, fl=1)
        self._result(3, 2, 1, fl=1)
        b = self._board()
        self.assertEqual(b["awards"]["fastest_lapper"]["id"], 2)
        self.assertEqual(b["awards"]["fl_total"], 3)

    def test_no_fastest_lap_means_no_award(self):
        self._result(1, 1, 1)
        self.assertIsNone(self._board()["awards"]["fastest_lapper"])

class TestSeasonResultsEntry(IsolatedDBTestCase):
    """The grid that replaced /results."""

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        self.db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 1', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'GEN 1')")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (1, 1, 1, 3)")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        self.db.execute("INSERT INTO circuit (id, name, gp_tag) VALUES (1, 'Track', 'TRK')")
        self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                        "VALUES (1, 1, 1, 1)")
        self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                        "VALUES (2, 1, 1, 2)")
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (1, 'Alpha')")
        self.db.execute("INSERT INTO team_entry (id, franchise_id, season_id, "
                        "manufacturer_id, team_name) VALUES (1, 1, 1, 1, 'Alpha')")
        for i, nm in ((1, "One"), (2, "Two")):
            self.db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (i, nm))
            self.db.execute("INSERT INTO contract (id, driver_id, team_entry_id, "
                            "priority_order) VALUES (?, ?, 1, ?)", (i, i, i))
        self.db.commit()

    def test_it_opens_on_the_first_empty_round(self):
        page = self.client.get("/race-control/seasons/formula-x/3/results")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b'<h2 id="h-cond">Round 1</h2>', page.data)

    def test_saving_writes_the_grid_and_the_conditions(self):
        r = self.client.post("/race-control/seasons/1/results/save", data={
            "race_id": 1, "circuit_id": 1, "laps_count": "30",
            "weather_tag": "Storm", "time_of_day": "Night",
            "pos_1": "1", "status_1": "classified",
            "pos_2": "2", "status_2": "classified",
            "fastest_lap": "2",
        })
        self.assertEqual(r.status_code, 302)
        rows = self.db.execute(
            "SELECT driver_id, finish_position, fastest_lap FROM race_result "
            "WHERE race_id = 1 ORDER BY finish_position").fetchall()
        self.assertEqual([(x[0], x[1], x[2]) for x in rows], [(1, 1, 0), (2, 2, 1)])
        race = self.db.execute(
            "SELECT laps_count, weather_tag, time_of_day FROM race WHERE id = 1").fetchone()
        self.assertEqual(tuple(race), (30, "Storm", "Night"))

    def test_only_one_driver_holds_the_fastest_lap(self):
        self.client.post("/race-control/seasons/1/results/save", data={
            "race_id": 1, "circuit_id": 1, "pos_1": "1", "status_1": "classified",
            "pos_2": "2", "status_2": "classified", "fastest_lap": "1"})
        self.client.post("/race-control/seasons/1/results/save", data={
            "race_id": 1, "circuit_id": 1, "pos_1": "1", "status_1": "classified",
            "pos_2": "2", "status_2": "classified", "fastest_lap": "2"})
        held = self.db.execute(
            "SELECT driver_id FROM race_result WHERE race_id = 1 AND fastest_lap = 1"
        ).fetchall()
        self.assertEqual([h[0] for h in held], [2])

    def test_an_emptied_row_is_deleted(self):
        """The grid prefills, so a row that comes back blank was cleared."""
        self.client.post("/race-control/seasons/1/results/save", data={
            "race_id": 1, "circuit_id": 1, "pos_1": "1", "status_1": "classified",
            "pos_2": "2", "status_2": "classified"})
        self.assertEqual(self.db.execute(
            "SELECT COUNT(*) FROM race_result WHERE race_id = 1").fetchone()[0], 2)
        self.client.post("/race-control/seasons/1/results/save", data={
            "race_id": 1, "circuit_id": 1, "pos_1": "1", "status_1": "classified"})
        left = self.db.execute(
            "SELECT driver_id FROM race_result WHERE race_id = 1").fetchall()
        self.assertEqual([x[0] for x in left], [1])

    def test_save_and_next_lands_on_the_next_round(self):
        r = self.client.post("/race-control/seasons/1/results/save", data={
            "race_id": 1, "circuit_id": 1, "pos_1": "1", "status_1": "classified",
            "go": "2"})
        self.assertTrue(r.headers["Location"].endswith("/results?race_id=2"),
                        r.headers["Location"])

    def test_a_round_of_another_season_is_refused(self):
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (2, 1, 1, 4)")
        self.db.commit()
        r = self.client.post("/race-control/seasons/2/results/save", data={
            "race_id": 1, "circuit_id": 1, "pos_1": "1"})
        self.assertEqual(r.status_code, 404)


# ======================================================================
#  Penalties, thresholds and bans
# ======================================================================
class TestPenalties(IsolatedDBTestCase):
    """An offence is a catalogue entry; the points follow from it.

    The two things worth pinning: a result keeps the number it was given
    when it was saved, so editing the tariff cannot rewrite a season that
    has been raced; and the ban lands on the next season of the SAME
    championship that actually exists.
    """

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        self.db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 1', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (2, 'Formula S', 3)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'GEN 1')")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (2, 2, 'Junior')")
        # Three seasons of Formula X, numbered with a GAP: 1, 2, 5.
        for sid, num in ((1, 1), (2, 2), (3, 5)):
            self.db.execute(
                "INSERT INTO season (id, era_id, year_id, season_number) "
                "VALUES (?, 1, 1, ?)", (sid, num))
        # One season of the other series, to prove a ban does not cross.
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (4, 2, 1, 1)")
        for sid in (1, 2, 3, 4):
            set_rule(self.db, sid, "penalty_points", "Yes")
            set_rule(self.db, sid, "penalty_threshold", "5")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        self.db.execute("INSERT INTO circuit (id, name) VALUES (1, 'Track')")
        for sid in (1, 2, 3, 4):
            for rnd in (1, 2):
                self.db.execute(
                    "INSERT INTO race (season_id, circuit_id, round_number) "
                    "VALUES (?, 1, ?)", (sid, rnd))
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (1, 'Alpha')")
        for sid in (1, 2, 3, 4):
            self.db.execute(
                "INSERT INTO team_entry (id, franchise_id, season_id, "
                "manufacturer_id, team_name) VALUES (?, 1, ?, 1, 'Alpha')", (sid, sid))
        for did, nm in ((1, "Reckless"), (2, "Clean")):
            self.db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (did, nm))
        for sid in (1, 2, 3, 4):
            for did in (1, 2):
                self.db.execute(
                    "INSERT INTO contract (driver_id, team_entry_id, priority_order) "
                    "VALUES (?, ?, ?)", (did, sid, did))
        self.db.commit()

    def _kind(self, name, points):
        self.client.post("/race-control/penalties/add", data={"name": name, "points": points})
        return self.db.execute(
            "SELECT id FROM penalty_kind WHERE name = ?", (name,)).fetchone()[0]

    def _races(self, sid):
        return [r[0] for r in self.db.execute(
            "SELECT id FROM race WHERE season_id = ? ORDER BY round_number",
            (sid,)).fetchall()]

    def _give(self, sid, race_id, driver_id, kind_id, points=None):
        """Post the grid for one round with a penalty on one driver."""
        form = {"race_id": race_id, "circuit_id": 1}
        for c in self.db.execute(
                "SELECT c.id, c.driver_id FROM contract c "
                "JOIN team_entry te ON te.id = c.team_entry_id "
                "WHERE te.season_id = ?", (sid,)).fetchall():
            form["status_%d" % c[0]] = "classified"
            form["pos_%d" % c[0]] = str(c[1])
            if c[1] == driver_id:
                form["penkind_%d" % c[0]] = kind_id
                if points is not None:
                    form["penpts_%d" % c[0]] = points
        return self.client.post("/race-control/seasons/%d/results/save" % sid, data=form)

    # -- the catalogue -------------------------------------------------

    def test_a_penalty_carries_its_points(self):
        pid = self._kind("Causing a collision", 3)
        row = self.db.execute("SELECT * FROM penalty_kind WHERE id = ?", (pid,)).fetchone()
        self.assertEqual((row["name"], row["points"]), ("Causing a collision", 3))

    def test_an_offence_sets_the_points_on_the_result(self):
        pid = self._kind("Causing a collision", 3)
        self._give(1, self._races(1)[0], 1, pid)
        row = self.db.execute(
            "SELECT penalty_kind_id, penalty_pts FROM race_result WHERE driver_id = 1"
        ).fetchone()
        self.assertEqual((row[0], row[1]), (pid, 3))

    def test_a_typed_number_beats_the_tariff(self):
        """A one-off can differ from the catalogue without editing it."""
        pid = self._kind("Causing a collision", 3)
        self._give(1, self._races(1)[0], 1, pid, points=7)
        self.assertEqual(self.db.execute(
            "SELECT penalty_pts FROM race_result WHERE driver_id = 1").fetchone()[0], 7)

    def test_editing_the_tariff_does_not_rewrite_history(self):
        pid = self._kind("Causing a collision", 3)
        self._give(1, self._races(1)[0], 1, pid)
        self.client.post("/race-control/penalties/%d/edit" % pid,
                         data={"name": "Causing a collision", "points": "9"})
        self.assertEqual(self.db.execute(
            "SELECT penalty_pts FROM race_result WHERE driver_id = 1").fetchone()[0], 3)

    def test_a_used_penalty_cannot_be_deleted(self):
        pid = self._kind("Causing a collision", 3)
        self._give(1, self._races(1)[0], 1, pid)
        self.client.post("/race-control/penalties/%d/delete" % pid)
        self.assertTrue(self.db.execute(
            "SELECT 1 FROM penalty_kind WHERE id = ?", (pid,)).fetchone())

    def test_an_unused_penalty_can_be_deleted(self):
        pid = self._kind("Unsafe release", 2)
        self.client.post("/race-control/penalties/%d/delete" % pid)
        self.assertIsNone(self.db.execute(
            "SELECT 1 FROM penalty_kind WHERE id = ?", (pid,)).fetchone())

    def test_archiving_keeps_it_off_the_list_but_on_the_result(self):
        pid = self._kind("Track limits", 1)
        self._give(1, self._races(1)[0], 1, pid)
        self.client.post("/race-control/penalties/%d/archive" % pid)
        with ifma_app.app.test_request_context():
            live = [k["id"] for k in ifma_app.penalty_kinds()]
            everything = [k["id"] for k in ifma_app.penalty_kinds(include_archived=True)]
        self.assertNotIn(pid, live)
        self.assertIn(pid, everything)
        self.assertEqual(self.db.execute(
            "SELECT penalty_kind_id FROM race_result WHERE driver_id = 1").fetchone()[0],
            pid)

    # -- the tally -----------------------------------------------------

    def test_the_tally_adds_a_season_up(self):
        three = self._kind("Causing a collision", 3)
        two = self._kind("Ignoring blue flags", 2)
        races = self._races(1)
        self._give(1, races[0], 1, three)
        self._give(1, races[1], 1, two)
        with ifma_app.app.test_request_context():
            tally = ifma_app.season_penalty_tally(1)
        self.assertEqual(tally[1]["points"], 5)
        self.assertEqual(tally[1]["count"], 2)
        self.assertNotIn(2, tally)

    def test_the_tally_counts_even_when_the_switch_is_off(self):
        """The switch decides what the page prints, not what happened."""
        set_rule(self.db, 1, "penalty_points", "No")
        pid = self._kind("Track limits", 1)
        self._give(1, self._races(1)[0], 1, pid)
        with ifma_app.app.test_request_context():
            self.assertEqual(ifma_app.season_penalty_tally(1)[1]["points"], 1)

    # -- the ban -------------------------------------------------------

    def test_reaching_the_threshold_bans_from_the_next_season(self):
        three = self._kind("Causing a collision", 3)
        two = self._kind("Ignoring blue flags", 2)
        races = self._races(1)
        self._give(1, races[0], 1, three)
        self._give(1, races[1], 1, two)
        with ifma_app.app.test_request_context():
            bans = ifma_app.season_bans(1)
            serving = ifma_app.season_ban_list(2)
        self.assertEqual([b["name"] for b in bans], ["Reckless"])
        self.assertEqual(bans[0]["misses"]["season_number"], 2)
        self.assertEqual([b["name"] for b in serving], ["Reckless"])

    def test_below_the_threshold_is_not_a_ban(self):
        two = self._kind("Ignoring blue flags", 2)
        self._give(1, self._races(1)[0], 1, two)
        with ifma_app.app.test_request_context():
            self.assertEqual(ifma_app.season_bans(1), [])

    def test_no_threshold_bans_nobody(self):
        set_rule(self.db, 1, "penalty_threshold", None)
        big = self._kind("Everything", 50)
        self._give(1, self._races(1)[0], 1, big)
        with ifma_app.app.test_request_context():
            ifma_app.invalidate_standings()
            self.assertEqual(ifma_app.season_bans(1), [])

    def test_the_ban_lands_on_the_next_season_that_exists(self):
        """Season 2 is followed by season 5. The ban follows the row, not
        the number, so a gap cannot swallow it."""
        big = self._kind("Everything", 50)
        self._give(2, self._races(2)[0], 1, big)
        with ifma_app.app.test_request_context():
            bans = ifma_app.season_bans(2)
        self.assertEqual(bans[0]["misses"]["season_number"], 5)

    def test_a_ban_does_not_cross_championships(self):
        big = self._kind("Everything", 50)
        self._give(1, self._races(1)[0], 1, big)
        with ifma_app.app.test_request_context():
            self.assertEqual(ifma_app.season_ban_list(4), [])

    def test_the_last_season_has_nothing_to_ban_from(self):
        big = self._kind("Everything", 50)
        self._give(3, self._races(3)[0], 1, big)
        with ifma_app.app.test_request_context():
            bans = ifma_app.season_bans(3)
        self.assertEqual(len(bans), 1)
        self.assertIsNone(bans[0]["misses"])

    def test_a_banned_driver_under_contract_is_reported_not_refused(self):
        big = self._kind("Everything", 50)
        self._give(1, self._races(1)[0], 1, big)
        with ifma_app.app.test_request_context():
            racing = ifma_app.banned_but_racing(2)
        self.assertEqual([b["name"] for b in racing], ["Reckless"])
        # The contract is still there - nothing was refused.
        self.assertTrue(self.db.execute(
            "SELECT 1 FROM contract c JOIN team_entry te ON te.id = c.team_entry_id "
            "WHERE te.season_id = 2 AND c.driver_id = 1").fetchone())

    def test_health_counts_a_ban_being_driven_through(self):
        with ifma_app.app.test_request_context():
            before = self._health_count(ifma_app.health_checks())
        enough = self._kind("Enough", 5)       # the threshold, once: one season
        self._give(1, self._races(1)[0], 1, enough)
        with ifma_app.app.test_request_context():
            after = self._health_count(ifma_app.health_checks())
        self.assertEqual((before, after), (0, 1))

    def test_health_counts_every_season_of_a_longer_ban(self):
        """Fifty points at a threshold of five is ten seasons out, and
        Reckless is under contract in both of the seasons that follow."""
        big = self._kind("Everything", 50)
        self._give(1, self._races(1)[0], 1, big)
        with ifma_app.app.test_request_context():
            ifma_app.invalidate_standings()
            self.assertEqual(ifma_app.season_bans(1)[0]["seasons"], 10)
            self.assertEqual(self._health_count(ifma_app.health_checks()), 2)

    @staticmethod
    def _health_count(groups):
        for _n, _i, _b, checks in groups:
            for c in checks:
                if c[0] == "Banned drivers under contract":
                    return c[1]
        raise AssertionError("the check is missing from /health")

    # -- the pages -----------------------------------------------------

    def test_penalty_points_and_bans_show_on_the_season(self):
        big = self._kind("Everything", 50)
        self._give(1, self._races(1)[0], 1, big)
        html = self.client.get("/championships/formula-x/season/1").get_data(as_text=True)
        panel = html.split('id="stewards"', 1)[1].split("</section>", 1)[0]
        self.assertIn("Reckless", panel)
        self.assertIn("Round 1: Everything (50)", panel)
        self.assertIn("Banned", panel)
        self.assertNotIn("Clean", panel)
        nxt = self.client.get("/championships/formula-x/season/2").get_data(as_text=True)
        self.assertIn("is banned from this season", nxt)
        self.assertIn("despite the ban", nxt)
        # 3.0: every season has the stewards' panel; an empty one says why.
        quiet = self.client.get("/championships/formula-s/season/1").get_data(as_text=True)
        quiet = quiet.split('id="stewards"', 1)[1].split("</section>", 1)[0]
        self.assertIn("No penalty is recorded in season 1", quiet)

    def test_the_entry_grid_offers_the_catalogue(self):
        self._kind("Causing a collision", 3)
        page = self.client.get("/race-control/seasons/formula-x/1/results")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b"pen-pick", page.data)
        self.assertIn(b"Causing a collision (3)", page.data)

    # -- the quick scoring widget --------------------------------------

    def test_the_widget_saves_all_three(self):
        r = self.client.post("/race-control/seasons/1/scoring", data={
            "fl_points": "1", "penalty_points": "1", "penalty_threshold": "6"})
        self.assertEqual(r.status_code, 302)
        ifma_app.invalidate_standings()
        self.assertEqual(ifma_app.season_scoring(1), (True, True))
        self.assertEqual(ifma_app.penalty_threshold(1), 6)

    def test_unticking_actually_clears(self):
        self.client.post("/race-control/seasons/1/scoring", data={
            "fl_points": "1", "penalty_points": "1", "penalty_threshold": "6"})
        self.client.post("/race-control/seasons/1/scoring", data={"penalty_threshold": ""})
        ifma_app.invalidate_standings()
        self.assertEqual(ifma_app.season_scoring(1), (False, False))
        self.assertIsNone(ifma_app.penalty_threshold(1))

    def test_it_touches_nothing_else_on_the_season(self):
        """The edit form rewrites every field; this must not."""
        self.db.execute("UPDATE season SET points_scheme = '9,8,7', spec_hp = 900, "
                        "summary = 'kept' WHERE id = 1")
        self.db.commit()
        self.client.post("/race-control/seasons/1/scoring", data={"fl_points": "1"})
        row = self.db.execute("SELECT points_scheme, spec_hp, summary "
                              "FROM season WHERE id = 1").fetchone()
        self.assertEqual(tuple(row), ("9,8,7", 900, "kept"))
        ifma_app.invalidate_standings()
        self.assertTrue(ifma_app.season_scoring(1)[0])

    def test_the_switch_moves_the_standings_immediately(self):
        """The route must invalidate what compute_standings memoised."""
        self._kind("Track limits", 1)   # any kind; we want an FL
        race = self._races(1)[0]
        self.db.execute(
            "INSERT INTO race_result (race_id, driver_id, team_entry_id, "
            "finish_position, status, fastest_lap) VALUES (?, 1, 1, 1, "
            "'classified', 1)", (race,))
        self.db.commit()
        ifma_app.invalidate_standings()
        with ifma_app.app.test_request_context():
            before = ifma_app.compute_standings(1)[0][0]["points"]
        self.client.post("/race-control/seasons/1/scoring", data={"fl_points": "1"})
        with ifma_app.app.test_request_context():
            after = ifma_app.compute_standings(1)[0][0]["points"]
        self.assertEqual(after, before + 1)

    def test_an_unknown_season_is_not_found(self):
        self.assertEqual(
            self.client.post("/race-control/seasons/999999/scoring", data={}).status_code, 404)

    # -- the bulk fastest-lap grid -------------------------------------

    def _finishers(self, race_id):
        return self.db.execute(
            "SELECT driver_id FROM race_result WHERE race_id = ? "
            "AND status = 'classified' ORDER BY finish_position", (race_id,)).fetchall()

    def _finish(self, race_id, pairs):
        for driver_id, pos in pairs:
            self.db.execute(
                "INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                "finish_position, status) VALUES (?, ?, 1, ?, 'classified')",
                (race_id, driver_id, pos))
        self.db.commit()

    def test_the_grid_lists_only_classified_finishers(self):
        race = self._races(1)[0]
        self._finish(race, [(1, 1), (2, 2)])
        self.db.execute("UPDATE race_result SET status = 'DNF', finish_position = NULL "
                        "WHERE race_id = ? AND driver_id = 2", (race,))
        self.db.commit()
        html = self.client.get("/race-control/bulk/fastestlaps?season_id=1").get_data(as_text=True)
        self.assertIn("Reckless", html)
        self.assertNotIn("P2 &middot; Clean", html)

    def test_saving_sets_exactly_one_holder(self):
        race = self._races(1)[0]
        self._finish(race, [(1, 1), (2, 2)])
        self.client.post("/race-control/bulk/fastestlaps",
                         data={"season_id": 1, "fl_%d" % race: 2})
        held = self.db.execute(
            "SELECT driver_id FROM race_result WHERE race_id = ? AND fastest_lap = 1",
            (race,)).fetchall()
        self.assertEqual([h[0] for h in held], [2])

    def test_changing_the_holder_clears_the_previous_one(self):
        race = self._races(1)[0]
        self._finish(race, [(1, 1), (2, 2)])
        self.client.post("/race-control/bulk/fastestlaps", data={"season_id": 1, "fl_%d" % race: 1})
        self.client.post("/race-control/bulk/fastestlaps", data={"season_id": 1, "fl_%d" % race: 2})
        held = self.db.execute(
            "SELECT driver_id FROM race_result WHERE race_id = ? AND fastest_lap = 1",
            (race,)).fetchall()
        self.assertEqual([h[0] for h in held], [2])

    def test_choosing_none_clears_the_round(self):
        race = self._races(1)[0]
        self._finish(race, [(1, 1), (2, 2)])
        self.client.post("/race-control/bulk/fastestlaps", data={"season_id": 1, "fl_%d" % race: 1})
        self.client.post("/race-control/bulk/fastestlaps", data={"season_id": 1, "fl_%d" % race: ""})
        self.assertEqual(self.db.execute(
            "SELECT COUNT(*) FROM race_result WHERE race_id = ? AND fastest_lap = 1",
            (race,)).fetchone()[0], 0)

    def test_saving_clears_the_invented_mark(self):
        """A hand-entered lap is not invented, whatever was there before."""
        race = self._races(1)[0]
        self._finish(race, [(1, 1), (2, 2)])
        row = self.db.execute(
            "SELECT id FROM race_result WHERE race_id = ? AND driver_id = 1",
            (race,)).fetchone()[0]
        self.db.execute("UPDATE race_result SET fastest_lap = 1 WHERE id = ?", (row,))
        self.db.execute(
            "INSERT INTO data_note (table_name, row_id, column_name, kind, stamped) "
            "VALUES ('race_result', ?, 'fastest_lap', 'arbitrary', '2026-01-01')", (row,))
        self.db.commit()
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM data_note").fetchone()[0], 1)

        self.client.post("/race-control/bulk/fastestlaps", data={"season_id": 1, "fl_%d" % race: 2})
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM data_note").fetchone()[0], 0)

    def test_a_round_left_out_of_the_form_is_not_touched(self):
        """Only the rounds the form posted are rewritten."""
        a, b = self._races(1)[0], self._races(1)[1]
        self._finish(a, [(1, 1)])
        self._finish(b, [(2, 1)])
        self.client.post("/race-control/bulk/fastestlaps", data={"season_id": 1, "fl_%d" % b: 2})
        self.client.post("/race-control/bulk/fastestlaps", data={"season_id": 1, "fl_%d" % a: 1})
        held = {r[0] for r in self.db.execute(
            "SELECT driver_id FROM race_result WHERE fastest_lap = 1")}
        self.assertEqual(held, {1, 2})

    def test_the_bulk_index_counts_invented_laps_as_a_gap(self):
        race = self._races(1)[0]
        self._finish(race, [(1, 1)])
        row = self.db.execute(
            "SELECT id FROM race_result WHERE race_id = ?", (race,)).fetchone()[0]
        self.db.execute("UPDATE race_result SET fastest_lap = 1 WHERE id = ?", (row,))
        self.db.commit()
        with ifma_app.app.test_request_context():
            filled = ifma_app._bulk_gaps(ifma_app.get_flask_db())["fastestlaps"][0]
        self.db.execute(
            "INSERT INTO data_note (table_name, row_id, column_name, kind, stamped) "
            "VALUES ('race_result', ?, 'fastest_lap', 'arbitrary', '2026-01-01')", (row,))
        self.db.commit()
        with ifma_app.app.test_request_context():
            invented = ifma_app._bulk_gaps(ifma_app.get_flask_db())["fastestlaps"][0]
        self.assertEqual(invented, filled + 1)

    # -- the calendar builder ------------------------------------------

    def _empty_season(self):
        """A season of this championship with no rounds at all."""
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (9, 1, 1, 40)")
        self.db.execute("INSERT INTO circuit (id, name, gp_tag) VALUES (7, 'Alpha', 'ALP')")
        self.db.execute("INSERT INTO circuit (id, name, gp_tag) VALUES (8, 'Beta', 'BET')")
        self.db.commit()
        return 9

    def test_it_numbers_the_rounds_in_the_order_given(self):
        sid = self._empty_season()
        self.client.post("/race-control/seasons/%d/calendar" % sid,
                         data=MultiDict([("circuit_ids", "8"), ("circuit_ids", "7")]))
        rows = self.db.execute(
            "SELECT round_number, circuit_id FROM race WHERE season_id = ? "
            "ORDER BY round_number", (sid,)).fetchall()
        self.assertEqual([tuple(r) for r in rows], [(1, 8), (2, 7)])

    def test_blank_pickers_are_ignored(self):
        sid = self._empty_season()
        self.client.post("/race-control/seasons/%d/calendar" % sid,
                         data=MultiDict([("circuit_ids", ""), ("circuit_ids", "7"),
                               ("circuit_ids", "")]))
        rows = self.db.execute(
            "SELECT round_number, circuit_id FROM race WHERE season_id = ?",
            (sid,)).fetchall()
        self.assertEqual([tuple(r) for r in rows], [(1, 7)])

    def test_running_it_again_appends(self):
        """Never renumber a calendar somebody has already built."""
        sid = self._empty_season()
        self.client.post("/race-control/seasons/%d/calendar" % sid, data=MultiDict([("circuit_ids", "7")]))
        self.client.post("/race-control/seasons/%d/calendar" % sid, data=MultiDict([("circuit_ids", "8")]))
        nums = [r[0] for r in self.db.execute(
            "SELECT round_number FROM race WHERE season_id = ? ORDER BY round_number",
            (sid,))]
        self.assertEqual(nums, [1, 2])

    def test_a_circuit_that_does_not_exist_is_skipped(self):
        sid = self._empty_season()
        self.client.post("/race-control/seasons/%d/calendar" % sid,
                         data=MultiDict([("circuit_ids", "999999"), ("circuit_ids", "7")]))
        rows = self.db.execute(
            "SELECT circuit_id FROM race WHERE season_id = ?", (sid,)).fetchall()
        self.assertEqual([r[0] for r in rows], [7])

    def test_nothing_picked_creates_nothing(self):
        sid = self._empty_season()
        r = self.client.post("/race-control/seasons/%d/calendar" % sid, data={})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.db.execute(
            "SELECT COUNT(*) FROM race WHERE season_id = ?", (sid,)).fetchone()[0], 0)

    def test_an_unknown_season_is_refused(self):
        self.assertEqual(self.client.post(
            "/race-control/seasons/999999/calendar", data={"circuit_ids": "7"}).status_code, 404)

    def test_race_edits_keep_the_season_scope(self):
        """The scope is the filter the customer arrived with."""
        race = self._races(1)[0]
        r = self.client.post("/race-control/rounds/%d/edit" % race,
                             data={"circuit_id": 1, "round_number": 1})
        self.assertIn("season_id=1", r.headers["Location"])
        r = self.client.post("/race-control/rounds/%d/delete" % race)
        self.assertIn("season_id=1", r.headers["Location"])

    # -- regressions the adversarial review found ----------------------

    def test_the_note_survives_a_save(self):
        """The grid lost its free-text input once, and every save then
        NULLed race_result.penalty - the column the red P badge reads."""
        pid = self._kind("Causing a collision", 3)
        form = {"race_id": self._races(1)[0], "circuit_id": 1}
        for c in self.db.execute(
                "SELECT c.id, c.driver_id FROM contract c "
                "JOIN team_entry te ON te.id = c.team_entry_id "
                "WHERE te.season_id = 1").fetchall():
            form["status_%d" % c[0]] = "classified"
            form["pos_%d" % c[0]] = str(c[1])
            if c[1] == 1:
                form["penkind_%d" % c[0]] = pid
                form["pen_%d" % c[0]] = "Turn 4, lap 12"
        self.client.post("/race-control/seasons/1/results/save", data=form)
        self.assertEqual(self.db.execute(
            "SELECT penalty FROM race_result WHERE driver_id = 1").fetchone()[0],
            "Turn 4, lap 12")

    def test_the_entry_grid_still_offers_the_note(self):
        page = self.client.get("/race-control/seasons/formula-x/1/results").get_data(as_text=True)
        self.assertIn('name="pen_', page)

    def test_a_deliberate_zero_survives_a_resave(self):
        """A stored 0 rendered as an empty box, and an empty box means
        "take the tariff" - so re-saving the round for an unrelated edit
        turned a deliberate no-points penalty into the full tariff."""
        pid = self._kind("Causing a collision", 3)
        race = self._races(1)[0]
        self._give(1, race, 1, pid, points=0)
        self.assertEqual(self.db.execute(
            "SELECT penalty_pts FROM race_result WHERE driver_id = 1").fetchone()[0], 0)

        # What the browser would send back after a reload: the box holds
        # whatever the template rendered.
        page = self.client.get("/race-control/seasons/formula-x/1/results?race_id=%d" % race
                               ).get_data(as_text=True)
        import re as _re
        box = _re.search(r'name="penpts_1"[^>]*value="([^"]*)"', page)
        self.assertIsNotNone(box, "the points box is missing")
        self.assertEqual(box.group(1), "0", "a stored 0 must render as 0")

        form = {"race_id": race, "circuit_id": 1,
                "status_1": "classified", "pos_1": "1",
                "penkind_1": pid, "penpts_1": box.group(1),
                "status_2": "classified", "pos_2": "2"}
        self.client.post("/race-control/seasons/1/results/save", data=form)
        self.assertEqual(self.db.execute(
            "SELECT penalty_pts FROM race_result WHERE driver_id = 1").fetchone()[0], 0)

    def test_an_archived_penalty_keeps_its_points_on_the_form(self):
        """The fallback option carried no tariff, so the picker had
        nothing to apply on a row holding an archived offence."""
        pid = self._kind("Old rule", 4)
        race = self._races(1)[0]
        self._give(1, race, 1, pid)
        self.client.post("/race-control/penalties/%d/archive" % pid)
        page = self.client.get("/race-control/seasons/formula-x/1/results?race_id=%d" % race
                               ).get_data(as_text=True)
        self.assertIn("(a penalty no longer in the list)", page)
        self.assertRegex(page, r'value="%d" data-points="4"' % pid)

    def test_the_contract_rebuild_keeps_is_seed(self):
        """A pre-v1.1 contract table is rebuilt to make priority_order
        nullable. Leaving is_seed out of the new table dropped a column
        the additions loop had just added, and /settings then died on
        "SELECT COUNT(*) FROM contract WHERE is_seed = 1".

        The fixture is a real current database with only `contract` put
        back to the old shape, rather than a hand-written old schema:
        init_db builds indexes over every table, so a partial fixture
        fails for reasons that have nothing to do with the rebuild.
        """
        import sqlite3 as _sq
        path = self.db_path
        old = _sq.connect(path)
        old.executescript("""
            PRAGMA foreign_keys = OFF;
            DROP TABLE IF EXISTS contract;
            CREATE TABLE contract (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                driver_id       INTEGER NOT NULL,
                team_entry_id   INTEGER NOT NULL,
                role            TEXT,
                priority_order  INTEGER NOT NULL,
                salary          REAL NOT NULL DEFAULT 0,
                duration_years  INTEGER NOT NULL DEFAULT 1,
                race_number     INTEGER);
            INSERT INTO contract (id, driver_id, team_entry_id, priority_order)
                VALUES (1, 1, 1, 1);
        """)
        old.commit()
        self.assertNotIn("is_seed",
                         {r[1] for r in old.execute("PRAGMA table_info(contract)")})
        old.close()

        database.init_db()          # already pointed at this file by setUp

        check = _sq.connect(path)
        cols = {r[1] for r in check.execute("PRAGMA table_info(contract)")}
        self.assertIn("is_seed", cols)
        prio = [r for r in check.execute("PRAGMA table_info(contract)")
                if r[1] == "priority_order"][0]
        self.assertEqual(prio[3], 0, "priority_order should be nullable now")
        # The row survived, and the column /settings queries is there.
        self.assertEqual(check.execute(
            "SELECT COUNT(*) FROM contract WHERE is_seed = 1").fetchone()[0], 0)
        self.assertEqual(check.execute("SELECT COUNT(*) FROM contract").fetchone()[0], 1)
        check.close()


# ======================================================================
#  Launch guards
# ======================================================================
class TestLaunchGuards(IsolatedDBTestCase):
    """The snapshot and the refusal to invent an empty database.

    Both live in the launch path rather than in init_db(), because
    init_db() is what this suite calls against a throwaway file several
    hundred times a run. These call them directly.
    """

    def setUp(self):
        super().setUp()
        self.db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 1', 1)")
        self.db.commit()
        # Every case in the run shares one temp directory, and the backup
        # folder is derived from the DATABASE's folder - correct in
        # production (one database, one folder beside it) and shared
        # here. Start each case from empty.
        shutil.rmtree(ifma_app.backup_dir(), ignore_errors=True)

    def _drop_the_database(self):
        """Windows will not unlink a file this process still holds open."""
        self.db.close()
        os.remove(ifma_app.DATABASE_PATH)

    # -- snapshots -----------------------------------------------------

    def test_a_snapshot_is_a_complete_readable_database(self):
        import sqlite3 as _sq
        path = ifma_app.snapshot_database(stamp="20260101-000000")
        self.assertIsNotNone(path)
        self.assertTrue(os.path.exists(path))
        copy = _sq.connect(path)
        self.assertEqual(copy.execute("PRAGMA integrity_check").fetchone()[0], "ok")
        self.assertEqual(copy.execute("SELECT COUNT(*) FROM year").fetchone()[0], 1)
        copy.close()

    def test_the_snapshot_sits_beside_the_database_it_copies(self):
        path = ifma_app.snapshot_database(stamp="20260101-000001")
        self.assertEqual(os.path.dirname(os.path.dirname(path)),
                         os.path.dirname(os.path.abspath(ifma_app.DATABASE_PATH)))

    def test_only_the_newest_are_kept(self):
        for i in range(8):
            ifma_app.snapshot_database(stamp="20260101-0000%02d" % i, keep=3)
        left = sorted(f for f in os.listdir(ifma_app.backup_dir())
                      if f.startswith("ifma-"))
        self.assertEqual(len(left), 3)
        # The three kept are the NEWEST three, which sort last.
        self.assertEqual(left, ["ifma-20260101-000005.db",
                                "ifma-20260101-000006.db",
                                "ifma-20260101-000007.db"])

    def test_a_named_restore_point_is_never_pruned(self):
        """The five the user named in September were next in line to be
        deleted by date. A name the app did not write is not the app's to
        remove, however old it is, and it does not count towards the 20."""
        os.makedirs(ifma_app.backup_dir(), exist_ok=True)
        named = ["ifma-20250101-000000-before-rule-sheets.db",   # older than all
                 "ifma-20250101-000000 copy.db",
                 "ifma-before-anything.db",
                 "my-own-copy.db"]
        for n in named:
            with open(os.path.join(ifma_app.backup_dir(), n), "wb") as f:
                f.write(b"kept")
        for i in range(6):
            ifma_app.snapshot_database(stamp="20260101-0000%02d" % i, keep=2)
        left = set(os.listdir(ifma_app.backup_dir()))
        for n in named:
            self.assertIn(n, left)
        self.assertEqual(left - set(named),
                         {"ifma-20260101-000004.db", "ifma-20260101-000005.db"})

    def test_what_the_app_writes_is_what_it_prunes(self):
        """The two must not drift apart: a stamp the pattern does not
        recognise would never be pruned, and the folder would only grow."""
        path = ifma_app.snapshot_database()
        self.assertRegex(os.path.basename(path), ifma_app.AUTO_SNAPSHOT)

    def test_a_start_takes_one_snapshot_not_one_per_reload(self):
        """Run from source the reloader runs the launch path again for the
        server it starts, and again after every saved file."""
        real = os.environ.pop("WERKZEUG_RUN_MAIN", None)
        try:
            self.assertIsNotNone(ifma_app.snapshot_on_launch())
            before = set(os.listdir(ifma_app.backup_dir()))
            os.environ["WERKZEUG_RUN_MAIN"] = "true"
            self.assertIsNone(ifma_app.snapshot_on_launch())
            self.assertEqual(set(os.listdir(ifma_app.backup_dir())), before)
        finally:
            os.environ.pop("WERKZEUG_RUN_MAIN", None)
            if real is not None:
                os.environ["WERKZEUG_RUN_MAIN"] = real

    def test_a_missing_database_is_not_a_snapshot(self):
        self._drop_the_database()
        self.assertIsNone(ifma_app.snapshot_database())

    def test_a_failed_snapshot_does_not_stop_the_app(self):
        """A missing backup is a risk; an app that will not open because
        a backup failed is an outage."""
        real = ifma_app.BACKUP_DIRNAME
        try:
            # A name no filesystem will accept.
            ifma_app.BACKUP_DIRNAME = "no:such\0dir"
            self.assertIsNone(ifma_app.snapshot_database())
        finally:
            ifma_app.BACKUP_DIRNAME = real

    def test_newest_backup_reports_the_latest(self):
        self.assertEqual(ifma_app.newest_backup(), (None, None))
        ifma_app.snapshot_database(stamp="20260101-000000")
        ifma_app.snapshot_database(stamp="20260101-000001")
        newest, age = ifma_app.newest_backup()
        self.assertTrue(newest.endswith("ifma-20260101-000001.db"), newest)
        self.assertLess(age, 60)

    def test_health_says_when_there_is_no_backup(self):
        with ifma_app.app.test_request_context():
            self.assertEqual(self._backup_check(ifma_app.health_checks())[0], 1)
        ifma_app.snapshot_database(stamp="20260101-000000")
        with ifma_app.app.test_request_context():
            count, blurb = self._backup_check(ifma_app.health_checks())
        self.assertEqual(count, 0)
        self.assertIn("Last snapshot", blurb)

    @staticmethod
    def _backup_check(groups):
        for _n, _i, _b, checks in groups:
            for c in checks:
                if c[0] == "Backup out of date":
                    return (c[1], c[4])
        raise AssertionError("the backup check is missing from /health")

    # -- the empty-database refusal ------------------------------------

    def test_it_refuses_when_the_database_is_missing(self):
        self._drop_the_database()
        self.assertFalse(ifma_app.refuse_empty_database())

    def test_it_carries_on_when_the_database_is_there(self):
        self.assertTrue(ifma_app.refuse_empty_database())

    def test_a_new_database_can_still_be_asked_for(self):
        self._drop_the_database()
        os.environ["IFMA_NEW_DB"] = "1"
        try:
            self.assertTrue(ifma_app.refuse_empty_database())
        finally:
            del os.environ["IFMA_NEW_DB"]

    def test_the_refusal_names_the_path_it_looked_at(self):
        import io as _io, contextlib
        self._drop_the_database()
        buf = _io.StringIO()
        with contextlib.redirect_stdout(buf):
            ifma_app.refuse_empty_database()
        said = buf.getvalue()
        self.assertIn(ifma_app.DATABASE_PATH, said)
        self.assertIn("IFMA_NEW_DB", said)


# ======================================================================
#  The calendar is stored from 1 and shown from 0
# ======================================================================
class TestYearLabel(IsolatedDBTestCase):
    """GP-Sprint season 1 ran before Formula X, so the first year reads
    "Year 0". It is STORED as 1.

    Storing a literal 0 was tried first and abandoned: zero is falsy, so
    every `if n` becomes a trap, and the row had to be inserted last so
    it carried the highest id - which drew that season at the far right
    of the timeline instead of the far left. The offset lives in exactly
    two functions and nothing else may do the sum.
    """

    def test_the_offset_is_one(self):
        self.assertEqual(ifma_app.year_label(1), 0)
        self.assertEqual(ifma_app.year_label(21), 20)
        self.assertEqual(ifma_app.year_stored(0), 1)
        self.assertEqual(ifma_app.year_stored(20), 21)

    def test_it_round_trips(self):
        for shown in range(0, 25):
            self.assertEqual(ifma_app.year_label(ifma_app.year_stored(shown)), shown)

    def test_nothing_stays_nothing(self):
        """A blank field is not year 0."""
        self.assertIsNone(ifma_app.year_label(None))
        self.assertIsNone(ifma_app.year_stored(None))
        self.assertIsNone(ifma_app.year_stored(""))

    def test_the_derived_name_is_the_label(self):
        self.assertEqual(ifma_app.year_name(1), "Year 0")
        self.assertEqual(ifma_app.year_name(21), "Year 20")

    def test_stored_numbers_never_reach_zero(self):
        with ifma_app.app.test_request_context():
            ifma_app.ensure_years(3)
        nums = [r[0] for r in self.db.execute(
            "SELECT year_number FROM year ORDER BY year_number")]
        self.assertEqual(nums, [1, 2, 3])
        self.assertGreaterEqual(min(nums), 1)

    def test_years_created_by_the_form_carry_the_label_as_their_name(self):
        self.db.execute("INSERT INTO championship (id, name, tier) VALUES (9, 'T', 1)")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (9, 9, 'E')")
        self.db.commit()
        self.client = ifma_app.app.test_client()
        self.client.post("/race-control/seasons/add", data={
            "era_id": 9, "year_number": 0, "season_number": 1}, follow_redirects=True)
        row = self.db.execute(
            "SELECT y.year_number n, y.name FROM season s "
            "JOIN year y ON y.id = s.year_id").fetchone()
        self.assertEqual((row["n"], row["name"]), (1, "Year 0"))

    def test_year_order_still_compares_by_number(self):
        """Ids need not run in step with numbers; the number is what means when."""
        with ifma_app.app.test_request_context():
            ifma_app.ensure_years(2)
            first = self.db.execute(
                "SELECT id FROM year WHERE year_number = 1").fetchone()[0]
            second = self.db.execute(
                "SELECT id FROM year WHERE year_number = 2").fetchone()[0]
            self.assertLess(ifma_app.year_order(first), ifma_app.year_order(second))

    def test_the_migration_never_renumbers_a_numbered_year(self):
        """This is the bug that ate the calendar.

        The cycle-to-year backfill renumbered EVERY row from 1 in id
        order on every launch, which made year_number a synonym for
        "position in the id sequence". A year inserted to sit at the
        FRONT of the calendar carries the highest id, so the next launch
        renumbered it to the back and the season in it jumped to the far
        end of the timeline.
        """
        # A calendar whose numbers deliberately disagree with id order.
        self.db.execute("DELETE FROM year")
        self.db.execute("INSERT INTO year (id, year_number, name) "
                        "VALUES (10, 2, 'Year 1')")
        self.db.execute("INSERT INTO year (id, year_number, name) "
                        "VALUES (20, 1, 'Year 0')")   # newer row, earlier year
        self.db.commit()

        database.init_db()

        rows = {r["id"]: r["year_number"] for r in
                self.db.execute("SELECT id, year_number FROM year")}
        self.assertEqual(rows[20], 1, "the later id must keep the earlier year")
        self.assertEqual(rows[10], 2)

    def test_the_migration_numbers_only_what_has_no_number(self):
        self.db.execute("DELETE FROM year")
        self.db.execute("INSERT INTO year (id, year_number, name) "
                        "VALUES (10, 5, 'Year 4')")
        self.db.execute("INSERT INTO year (id, name) VALUES (11, 'unnamed')")
        self.db.commit()
        database.init_db()
        rows = {r["id"]: (r["year_number"], r["name"]) for r in
                self.db.execute("SELECT id, year_number, name FROM year")}
        self.assertEqual(rows[10], (5, "Year 4"), "an existing number is untouched")
        self.assertEqual(rows[11], (6, "Year 5"), "a missing one continues past it")

    def test_year_order_falls_back_to_the_id(self):
        """A row predating the year_number column must still compare."""
        self.db.execute("INSERT INTO year (id, name) VALUES (99, 'Old')")
        self.db.commit()
        with ifma_app.app.test_request_context():
            self.assertEqual(ifma_app.year_order(99), 99)


# ======================================================================
#  The Super Licence
# ======================================================================
class TestSuperLicence(IsolatedDBTestCase):
    """A ladder that never deducts, and a total that is recomputed.

    The ruleset as first written took points off below 17th in Formula X
    and stripped fifteen from a former top-three finisher, which pushed
    good drivers out of the category for driving a slow car.
    """

    # -- the tables ----------------------------------------------------

    def test_nothing_is_ever_deducted(self):
        for cls in ifma_app.SLP_CLASSES:
            for rank in range(1, 40):
                self.assertGreaterEqual(
                    ifma_app.slp_for_championship(cls, rank, 40), 0,
                    "%s P%d" % (cls, rank))

    def test_the_title_towers(self):
        x = ifma_app.SLP_CLASSES["X"][3]
        self.assertEqual(x[0], 32)
        self.assertGreater(x[0] - x[1], x[1] - x[2], "P1 must stand clear of P2")

    def test_the_curve_never_rises(self):
        """A worse finish may never be worth more."""
        for cls, spec in ifma_app.SLP_CLASSES.items():
            table = spec[3]
            for a, b in zip(table, table[1:]):
                self.assertGreaterEqual(a, b, cls)

    def test_the_formula_x_gaps_narrow(self):
        """The old table fell 8, 4, SIX - a cliff at fourth, not a slope."""
        t = ifma_app.SLP_CLASSES["X"][3]
        gaps = [a - b for a, b in zip(t, t[1:])]
        for a, b in zip(gaps, gaps[1:]):
            self.assertGreaterEqual(a, b, "gaps must narrow: %s" % gaps)

    # -- who gets paid -------------------------------------------------

    def test_formula_x_pays_the_top_half(self):
        self.assertEqual(ifma_app.slp_for_championship("X", 10, 20), 4)
        self.assertEqual(ifma_app.slp_for_championship("X", 11, 20), 0)
        self.assertEqual(ifma_app.slp_for_championship("X", 11, 22), 3)
        self.assertEqual(ifma_app.slp_for_championship("X", 12, 22), 0)

    def test_an_odd_grid_rounds_the_half_up(self):
        self.assertEqual(ifma_app.slp_for_championship("X", 10, 19), 4)
        self.assertEqual(ifma_app.slp_for_championship("X", 11, 19), 0)

    def test_a_small_grid_pays_fewer_people_not_different_ones(self):
        """The value of a position never changes - only how far it reaches."""
        for rank in range(1, 6):
            self.assertEqual(ifma_app.slp_for_championship("X", rank, 12),
                             ifma_app.slp_for_championship("X", rank, 24))
        self.assertEqual(ifma_app.slp_for_championship("X", 6, 12), 8)
        self.assertEqual(ifma_app.slp_for_championship("X", 7, 12), 0)

    def test_formula_s_still_pays_a_fixed_eight(self):
        """Untouched on the user's instruction - no half-field rule."""
        self.assertEqual(ifma_app.slp_for_championship("S2", 8, 24), 1)
        self.assertEqual(ifma_app.slp_for_championship("S2", 9, 24), 0)
        self.assertEqual(ifma_app.slp_for_championship("S2", 8, 10), 1)

    # -- race points ---------------------------------------------------

    def test_a_super_win_beats_a_win(self):
        self.assertEqual(engine.slp_for_result("X", 1, "classified", 1), 8)
        self.assertEqual(engine.slp_for_result("X", 1, "classified", 0), 5)

    def test_formula_s_pays_a_flat_podium(self):
        self.assertEqual(engine.slp_for_result("S2", 1, "classified", 0), 2)
        self.assertEqual(engine.slp_for_result("S2", 2, "classified", 0), 1)
        self.assertEqual(engine.slp_for_result("S2", 3, "classified", 0), 1)
        self.assertEqual(engine.slp_for_result("S2", 4, "classified", 0), 0)

    def test_a_non_finisher_scores_nothing(self):
        self.assertEqual(engine.slp_for_result("X", 1, "DNF", 1), 0)
        self.assertEqual(engine.slp_for_result("X", None, "classified", 0), 0)

    def test_a_fastest_lap_outside_a_win_is_worth_nothing_extra(self):
        self.assertEqual(engine.slp_for_result("X", 2, "classified", 1), 3)

    # -- the class of a championship -----------------------------------

    def test_the_class_comes_from_the_field_that_nothing_used_to_read(self):
        self.db.execute("INSERT INTO championship (id, name, tier, slp_rules_preset) "
                        "VALUES (1, 'A', 3, 'X')")
        self.db.commit()
        row = self.db.execute("SELECT * FROM championship WHERE id = 1").fetchone()
        self.assertEqual(engine.slp_class_of(row), "X")

    def test_the_class_is_the_league_level(self):
        """No separate axis: the level a championship races at decides it."""
        want = {1: "X", 2: "S2", 3: "S1", 4: "A", 5: "A"}
        for tier, cls in want.items():
            self.db.execute("INSERT INTO championship (id, name, tier) VALUES (?, ?, ?)",
                            (100 + tier, "L%d" % tier, tier))
        self.db.commit()
        for tier, cls in want.items():
            row = self.db.execute("SELECT * FROM championship WHERE id = ?",
                                  (100 + tier,)).fetchone()
            self.assertEqual(engine.slp_class_of(row), cls, "league %d" % tier)

    def test_the_requirement_descends_with_the_league(self):
        needs = [ifma_app.SLP_CLASSES[ifma_app.SLP_BY_LEAGUE[t]][1] for t in (1, 2, 3, 4, 5)]
        for a, b in zip(needs, needs[1:]):
            self.assertGreaterEqual(a, b, "a lower league may not demand more: %s" % needs)
        self.assertEqual(needs[0], 15)

    def test_a_preset_still_overrides_the_level(self):
        """Formula S races to S2 rules while sitting at league level 3."""
        self.db.execute("INSERT INTO championship (id, name, tier, slp_rules_preset) "
                        "VALUES (3, 'C', 3, 'S2')")
        self.db.commit()
        row = self.db.execute("SELECT * FROM championship WHERE id = 3").fetchone()
        self.assertEqual(engine.slp_class_of(row), "S2")

    def test_an_unknown_preset_is_ignored_rather_than_trusted(self):
        self.db.execute("INSERT INTO championship (id, name, tier, slp_rules_preset) "
                        "VALUES (4, 'D', 1, 'nonsense')")
        self.db.commit()
        row = self.db.execute("SELECT * FROM championship WHERE id = 4").fetchone()
        self.assertEqual(engine.slp_class_of(row), "X")

    # -- the recompute -------------------------------------------------

    def _season(self):
        self.db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 0', 1)")
        self.db.execute("INSERT INTO championship (id, name, tier, slp_rules_preset) "
                        "VALUES (7, 'Formula X', 1, 'X')")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (7, 7, 'E')")
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (7, 7, 1, 1)")
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'M')")
        self.db.execute("INSERT INTO circuit (id, name) VALUES (1, 'T')")
        self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                        "VALUES (1, 7, 1, 1)")
        self.db.execute("INSERT INTO franchise (id, original_name) VALUES (1, 'F')")
        self.db.execute("INSERT INTO team_entry (id, franchise_id, season_id, "
                        "manufacturer_id, team_name) VALUES (1, 1, 7, 1, 'F')")
        for i in range(1, 5):
            self.db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (i, "D%d" % i))
            self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                            "finish_position, status, fastest_lap) VALUES (1, ?, 1, ?, "
                            "'classified', ?)", (i, i, 1 if i == 1 else 0))
        self.db.commit()
        ifma_app.invalidate_standings()

    def test_the_recompute_writes_both_halves(self):
        self._season()
        self.db.execute("UPDATE season SET is_completed = 1")
        self.db.commit()
        with ifma_app.app.test_request_context():
            totals = ifma_app.recompute_slp()
            ifma_app.get_flask_db().commit()
        # Four drivers, so the top half is two: P1 gets 32, P2 gets 20.
        # Race: P1 super win 8, P2 3, P3 2, P4 0.
        self.assertEqual(totals[1], 8 + 32)
        self.assertEqual(totals[2], 3 + 20)
        self.assertEqual(totals[3], 2 + 0)
        self.assertEqual(totals[4], 0)

    def test_a_season_still_running_pays_no_final_place(self):
        """A final place does not exist until the season is over. With one
        cut to three rounds and left open, its leader already held the
        champion's 32 points (review of 2026-11-15, E03)."""
        self._season()
        with ifma_app.app.test_request_context():
            totals = ifma_app.recompute_slp()
            rows = engine.driver_slp_rows(1)
            ifma_app.get_flask_db().commit()
        self.assertEqual(totals[1], 8)                      # the race half only
        self.assertEqual((rows[0]["bonus"], rows[0]["done"]), (0, False))
        self.db.execute("UPDATE season SET is_completed = 1")
        self.db.commit()
        with ifma_app.app.test_request_context():
            ifma_app.invalidate_standings()
            self.assertEqual(ifma_app.recompute_slp()[1], 8 + 32)
            self.assertEqual(engine.driver_slp_rows(1)[0]["bonus"], 32)

    def test_the_race_half_is_stored_on_the_result(self):
        self._season()
        with ifma_app.app.test_request_context():
            ifma_app.recompute_slp()
            ifma_app.get_flask_db().commit()
        got = {r[0]: r[1] for r in self.db.execute(
            "SELECT driver_id, slp_gained FROM race_result")}
        self.assertEqual(got, {1: 8, 2: 3, 3: 2, 4: 0})

    def test_running_it_twice_gives_the_same_answer(self):
        """Derived, not accumulated - the rule the rest of the app follows."""
        self._season()
        with ifma_app.app.test_request_context():
            first = ifma_app.recompute_slp()
            ifma_app.get_flask_db().commit()
        with ifma_app.app.test_request_context():
            ifma_app.invalidate_standings()
            second = ifma_app.recompute_slp()
            ifma_app.get_flask_db().commit()
        self.assertEqual(first, second)

    def test_a_driver_who_never_raced_holds_no_licence(self):
        self._season()
        self.db.execute("INSERT INTO driver (id, full_name, total_slp) "
                        "VALUES (99, 'Never Raced', 500)")
        self.db.commit()
        with ifma_app.app.test_request_context():
            ifma_app.recompute_slp()
            ifma_app.get_flask_db().commit()
        self.assertEqual(self.db.execute(
            "SELECT total_slp FROM driver WHERE id = 99").fetchone()[0], 0)

    def test_a_career_reads_chronologically(self):
        """Formula S rows were created after every Formula X row, so id
        order would interleave a career wrongly."""
        self._season()
        self.db.execute("INSERT INTO year (id, name, year_number) VALUES (2, 'Year 1', 2)")
        self.db.execute("INSERT INTO championship (id, name, tier, slp_rules_preset) "
                        "VALUES (8, 'Formula S', 3, 'S2')")
        self.db.execute("INSERT INTO era (id, championship_id, name) VALUES (8, 8, 'E')")
        # Higher id, but it ran in the EARLIER year.
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (80, 8, 1, 1)")
        self.db.execute("UPDATE season SET year_id = 2 WHERE id = 7")
        self.db.execute("INSERT INTO team_entry (id, franchise_id, season_id, "
                        "manufacturer_id, team_name) VALUES (80, 1, 80, 1, 'F')")
        self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                        "VALUES (80, 80, 1, 1)")
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (80, 1, 80, 1, 'classified')")
        self.db.commit()
        ifma_app.invalidate_standings()
        with ifma_app.app.test_request_context():
            rows = engine.driver_slp_rows(1)
        self.assertEqual([r["champ"] for r in rows], ["Formula S", "Formula X"])


# ======================================================================
#  The drivers list keeps its place
# ======================================================================
class TestDriversListKeepsItsPlace(IsolatedDBTestCase):
    """The sort is remembered, the nationality filter works, and saving a
    driver goes back to the list it was edited from."""

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        for i, (name, nat, num) in enumerate([
                ("Anna Zeller", "fi", 30), ("Bruno Young", "gb", 20),
                ("Carl Xavier", "fi", 10), ("Dora Walsh", "it", 40)], start=1):
            self.db.execute("INSERT INTO driver (id, full_name, nationality, "
                            "preferred_number, base_value) VALUES (?, ?, ?, ?, 1500000)",
                            (i, name, nat, num))
        self.db.commit()

    def _names(self, url):
        html = self.client.get(url).get_data(as_text=True)
        found = []
        for name in ("Anna Zeller", "Bruno Young", "Carl Xavier", "Dora Walsh"):
            at = html.find('">%s</a>' % name)
            if at >= 0:
                found.append((at, name))
        return [n for _at, n in sorted(found)]

    def _post_edit(self, did, **form):
        data = {"full_name": "Anna Zeller", "nationality": "fi",
                "base_value": 1500000, "status": "active"}
        data.update(form)
        return self.client.post("/race-control/drivers/%d/edit" % did, data=data)

    # -- the sort ------------------------------------------------------

    def test_a_chosen_sort_is_remembered(self):
        self.assertEqual(self._names("/race-control/drivers?sort=number")[0], "Carl Xavier")
        # Coming back with no sort in the address uses the last one chosen.
        self.assertEqual(self._names("/race-control/drivers"),
                         ["Carl Xavier", "Bruno Young", "Anna Zeller", "Dora Walsh"])

    def test_choosing_another_sort_replaces_the_remembered_one(self):
        self._names("/race-control/drivers?sort=number")
        self._names("/race-control/drivers?sort=name")
        self.assertEqual(self._names("/race-control/drivers")[0], "Anna Zeller")

    def test_an_unknown_sort_is_not_remembered(self):
        self._names("/race-control/drivers?sort=number")
        self._names("/race-control/drivers?sort=nonsense")
        self.assertEqual(self._names("/race-control/drivers")[0], "Carl Xavier")

    def test_a_fresh_visitor_gets_the_custom_order(self):
        self.assertEqual(self._names("/race-control/drivers"),
                         ["Anna Zeller", "Bruno Young", "Carl Xavier", "Dora Walsh"])

    # -- the nationality filter ----------------------------------------

    def test_a_nationality_shows_only_its_drivers(self):
        self.assertEqual(self._names("/race-control/drivers?sort=name&nat=fi"),
                         ["Anna Zeller", "Carl Xavier"])

    def test_the_filter_is_not_remembered(self):
        """A list that silently hides drivers next time reads as a bug."""
        self._names("/race-control/drivers?sort=name&nat=fi")
        self.assertEqual(len(self._names("/race-control/drivers")), 4)

    def test_changing_the_sort_keeps_the_filter(self):
        html = self.client.get("/race-control/drivers?sort=name&nat=fi").get_data(as_text=True)
        self.assertIn("/race-control/drivers?sort=number&amp;nat=fi", html)

    # -- the return trip -----------------------------------------------

    def test_row_links_carry_the_lists_exact_address(self):
        html = self.client.get("/race-control/drivers?sort=number&nat=fi").get_data(as_text=True)
        self.assertIn("/race-control/drivers/1/edit?back=/race-control/drivers?sort%3Dnumber%26nat%3Dfi", html)

    def test_saving_returns_to_the_list_it_came_from(self):
        r = self._post_edit(1, back="/race-control/drivers?sort=number&nat=fi")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith(
            "/race-control/drivers?sort=number&nat=fi&row=1&shine=1"), r.headers["Location"])

    def test_saving_without_a_return_address_still_finds_the_row(self):
        r = self._post_edit(1)
        self.assertTrue(r.headers["Location"].endswith("/race-control/drivers?row=1&shine=1"),
                        r.headers["Location"])

    def test_a_return_address_off_the_app_is_refused(self):
        for bad in ("//evil.example/x", "https://evil.example/x",
                    "javascript:alert(1)", "/\\evil.example"):
            r = self._post_edit(1, back=bad)
            loc = r.headers["Location"]
            self.assertTrue(loc.endswith("/race-control/drivers?row=1&shine=1"),
                            "%r went to %r" % (bad, loc))

    def test_the_edit_form_carries_the_address(self):
        html = self.client.get(
            "/race-control/drivers/1/edit?back=/race-control/drivers%3Fsort%3Dname").get_data(as_text=True)
        self.assertIn('name="back" value="/race-control/drivers?sort=name"', html)

    def test_the_edit_itself_is_saved(self):
        self._post_edit(1, full_name="Anna Renamed", back="/race-control/drivers?sort=name")
        self.assertEqual(self.db.execute(
            "SELECT full_name FROM driver WHERE id = 1").fetchone()[0], "Anna Renamed")


# ======================================================================
#  Every list with a country filters by it
# ======================================================================
class TestCountryFilters(IsolatedDBTestCase):
    """Constructors, staff and manufacturers filter by country the way
    the drivers list does - one shared filter, so they cannot drift."""

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        db = self.db
        for i, (name, country) in enumerate([
                ("Scuderia Uno", "it"), ("Scuderia Due", "it"),
                ("Albion Racing", "gb"), ("Nameless Works", None)], start=1):
            db.execute("INSERT INTO franchise (id, original_name, country) "
                       "VALUES (?, ?, ?)", (i, name, country))
        for i, (name, role, nat) in enumerate([
                ("Aiko Mori", "ceo", "jp"), ("Ken Sato", "engineer", "jp"),
                ("Lars Berg", "engineer", "se")], start=1):
            db.execute("INSERT INTO staff (id, full_name, role, nationality) "
                       "VALUES (?, ?, ?, ?)", (i, name, role, nat))
        for i, (name, country) in enumerate([
                ("Maranello Motori", "it"), ("Tokyo Power", "jp"),
                ("Garage Engines", None)], start=1):
            db.execute("INSERT INTO manufacturer (id, name, country) "
                       "VALUES (?, ?, ?)", (i, name, country))
        db.commit()

    def _html(self, url):
        r = self.client.get(url, follow_redirects=True)
        self.assertEqual(r.status_code, 200, url)
        return r.get_data(as_text=True)

    # -- constructors --------------------------------------------------

    def test_constructors_filter_by_country(self):
        html = self._html("/race-control/constructors?nat=it")
        self.assertIn("Scuderia Uno", html)
        self.assertIn("Scuderia Due", html)
        self.assertNotIn("Albion Racing</a>", html)
        self.assertNotIn("Nameless Works</a>", html)

    # -- staff ---------------------------------------------------------

    def test_staff_filter_by_nationality(self):
        html = self._html("/race-control/staff?nat=jp")
        self.assertIn("Aiko Mori", html)
        self.assertIn("Ken Sato", html)
        self.assertNotIn("Lars Berg</a>", html)

    def test_staff_country_and_role_combine(self):
        html = self._html("/race-control/staff?nat=jp&role=engineer")
        self.assertIn("Ken Sato", html)
        self.assertNotIn("Aiko Mori</a>", html)

    def test_staff_role_tabs_keep_the_country(self):
        html = self._html("/race-control/staff?nat=jp")
        seg = html.split('aria-label="Order"', 1)[1].split("</div>", 1)[0]
        self.assertEqual(seg.count('href="'), 4)
        for chunk in seg.split('href="')[1:]:
            self.assertIn("nat=jp", chunk.split('"', 1)[0])

    def test_an_empty_combination_still_offers_the_way_out(self):
        html = self._html("/race-control/staff?nat=se&role=ceo")
        self.assertIn("Nobody matches what the list is narrowed to.", html)
        self.assertIn('<a href="/race-control/staff?sort=custom">Show everyone</a>', html)

    # -- manufacturers -------------------------------------------------

    def test_manufacturers_have_a_country_column(self):
        cols = {r[1] for r in self.db.execute("PRAGMA table_info(manufacturer)")}
        self.assertIn("country", cols)

    def test_manufacturers_filter_by_country(self):
        html = self._html("/race-control/manufacturers?nat=jp")
        self.assertIn("Tokyo Power", html)
        self.assertNotIn("Maranello Motori</a>", html)
        self.assertNotIn("Garage Engines</a>", html)

    def test_adding_a_manufacturer_saves_its_country(self):
        self.client.post("/race-control/manufacturers/add", data={
            "name": "Stuttgart Werke", "base_fee": 0, "status": "active",
            "country": "de"})
        self.assertEqual(self.db.execute(
            "SELECT country FROM manufacturer WHERE name = 'Stuttgart Werke'"
        ).fetchone()[0], "de")

    def test_editing_a_manufacturer_saves_and_clears_its_country(self):
        self.client.post("/race-control/manufacturers/3/edit", data={
            "name": "Garage Engines", "base_fee": 0, "status": "active",
            "country": "us"})
        self.assertEqual(self.db.execute(
            "SELECT country FROM manufacturer WHERE id = 3").fetchone()[0], "us")
        self.client.post("/race-control/manufacturers/3/edit", data={
            "name": "Garage Engines", "base_fee": 0, "status": "active",
            "country": ""})
        self.assertIsNone(self.db.execute(
            "SELECT country FROM manufacturer WHERE id = 3").fetchone()[0])

    def test_the_edit_form_shows_the_country(self):
        html = self._html("/race-control/manufacturers/1/edit")
        self.assertIn('<option value="it" selected>Italy</option>', html)

class TestRulePresets(IsolatedDBTestCase):
    """An era is a preset - spec, scoring, rules - and a season plays by it
    except where it says otherwise. A season stores only its departures."""

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        db = self.db
        db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 0', 1)")
        db.execute("INSERT INTO year (id, name, year_number) VALUES (2, 'Year 1', 2)")
        db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        db.execute("INSERT INTO era (id, championship_id, name, points_scheme, spec_hp, spec_engine) "
                   "VALUES (1, 1, 'GEN 1', '20,16,14', 889, '3.6L V8')")
        db.execute("INSERT INTO era (id, championship_id, name) VALUES (2, 1, 'GEN 2')")
        db.execute("INSERT INTO season (id, era_id, year_id, season_number) VALUES (1, 1, 1, 1)")
        db.execute("INSERT INTO season (id, era_id, year_id, season_number) VALUES (2, 1, 2, 2)")
        db.commit()
        self.rid = lambda key: db.execute(
            "SELECT id FROM season_rule WHERE rule_key = ?", (key,)).fetchone()[0]

    def _own(self, sid):
        return {r[0]: r[1] for r in self.db.execute(
            "SELECT r.rule_key, v.value FROM season_rule_value v "
            "JOIN season_rule r ON r.id = v.rule_id WHERE v.season_id = ?", (sid,))}

    # -- the catalogue -------------------------------------------------

    def test_the_catalogue_starts_with_the_users_rules(self):
        keys = {r[0] for r in self.db.execute("SELECT rule_key FROM season_rule")}
        for k in ("difficulty", "fl_points", "penalty_points", "penalty_threshold", "rewind",
                  "traction_control", "abs", "launch_control", "hud_map", "hud_speedometer",
                  "driving_line", "damage", "damage_dnf", "races_per_day", "max_teams",
                  "weather", "qualification"):
            self.assertIn(k, keys)

    def test_a_deleted_rule_does_not_come_back_on_the_next_launch(self):
        rid = self.rid("rewind")
        self.client.post("/race-control/settings/rules/%d/delete" % rid)
        self.assertIsNone(self.db.execute("SELECT 1 FROM season_rule WHERE id = ?", (rid,)).fetchone())
        ifma_app.init_db()
        self.assertIsNone(self.db.execute(
            "SELECT 1 FROM season_rule WHERE rule_key = 'rewind'").fetchone())

    def test_a_system_rule_cannot_be_deleted(self):
        rid = self.rid("fl_points")
        self.client.post("/race-control/settings/rules/%d/delete" % rid)
        self.assertIsNotNone(self.db.execute("SELECT 1 FROM season_rule WHERE id = ?", (rid,)).fetchone())

    def test_deleting_a_rule_takes_its_values_with_it(self):
        set_era_rule(self.db, 1, "rewind", "No")
        set_rule(self.db, 1, "rewind", "Yes")
        self.client.post("/race-control/settings/rules/%d/delete" % self.rid("rewind"))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM era_rule_value").fetchone()[0], 0)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM season_rule_value").fetchone()[0], 0)

    def test_the_kind_follows_the_options(self):
        k = ifma_app.rule_kind_for
        self.assertEqual(k([], None), "number")
        self.assertEqual(k(["Yes", "No"], None), "switch")
        self.assertEqual(k(["A", "B", "C"], None), "choice")
        self.assertEqual(k(["A", "B", "C"], "scale"), "scale")
        self.assertIsNone(k(["Only"], None))

    def test_options_parse_whatever_separator_was_typed(self):
        p = ifma_app.parse_rule_options
        self.assertEqual(p("Full / Braking only / No"), ["Full", "Braking only", "No"])
        self.assertEqual(p("Yes|No"), ["Yes", "No"])
        self.assertEqual(p("A, B, a"), ["A", "B"])

    def test_adding_a_rule(self):
        self.client.post("/race-control/settings/rules/add", data={
            "name": "Refuelling", "description": "Pit refuelling", "options": "Allowed / Banned"})
        row = self.db.execute("SELECT kind, options FROM season_rule WHERE name = 'Refuelling'").fetchone()
        self.assertEqual(tuple(row), ("switch", "Allowed|Banned"))

    def test_renaming_options_carries_every_value_across(self):
        set_era_rule(self.db, 1, "rewind", "Yes")
        set_rule(self.db, 1, "rewind", "No")
        self.client.post("/race-control/settings/rules/%d/edit" % self.rid("rewind"),
                         data={"name": "Rewind", "options": "Allowed / Banned"})
        self.assertEqual(self.db.execute("SELECT value FROM era_rule_value").fetchone()[0], "Allowed")
        self.assertEqual(self._own(1)["rewind"], "Banned")

    def test_swapping_options_does_not_merge_them(self):
        set_era_rule(self.db, 1, "rewind", "Yes")
        set_rule(self.db, 1, "rewind", "No")
        self.client.post("/race-control/settings/rules/%d/edit" % self.rid("rewind"),
                         data={"name": "Rewind", "options": "No / Yes"})
        self.assertEqual(self.db.execute("SELECT value FROM era_rule_value").fetchone()[0], "No")
        self.assertEqual(self._own(1)["rewind"], "Yes")

    def test_a_system_rule_keeps_its_shape(self):
        self.client.post("/race-control/settings/rules/%d/edit" % self.rid("fl_points"),
                         data={"name": "FL", "options": "A / B / C"})
        row = self.db.execute("SELECT name, kind FROM season_rule WHERE rule_key = 'fl_points'").fetchone()
        self.assertEqual(tuple(row), ("Fastest lap points", "switch"))

    # -- inheritance ---------------------------------------------------

    def test_a_season_plays_by_its_eras_preset(self):
        set_era_rule(self.db, 1, "fl_points", "Yes")
        self.assertEqual(ifma_app.season_scoring(1), (True, False))
        self.assertEqual(self._own(1), {})

    def test_a_season_value_beats_the_era(self):
        set_era_rule(self.db, 1, "fl_points", "Yes")
        set_rule(self.db, 2, "fl_points", "No")
        self.assertEqual(ifma_app.season_scoring(1)[0], True)
        self.assertEqual(ifma_app.season_scoring(2)[0], False)

    def test_a_value_equal_to_the_eras_is_not_stored(self):
        set_era_rule(self.db, 1, "damage", "Cosmetic")
        rid = self.rid("damage")
        ifma_app.save_rule_values("season_rule_value", "season_id", 1,
                                  {"rule_%d" % rid: "Cosmetic"},
                                  inherited=ifma_app.era_rule_values(1))
        self.assertNotIn("damage", self._own(1))

    def test_an_era_change_lets_a_matching_season_follow_it_again(self):
        set_era_rule(self.db, 1, "damage", "Cosmetic")
        set_rule(self.db, 1, "damage", "Simulated")
        set_era_rule(self.db, 1, "damage", "Simulated")
        self.assertEqual(ifma_app.prune_era_copies(1), 1)
        self.assertNotIn("damage", self._own(1))

    def test_not_set_is_off_for_the_scoring(self):
        self.assertEqual(ifma_app.season_scoring(1), (False, False))
        self.assertIsNone(ifma_app.penalty_threshold(1))

    def test_the_threshold_comes_from_the_era_too(self):
        set_era_rule(self.db, 1, "penalty_threshold", "9")
        self.assertEqual(ifma_app.penalty_threshold(2), 9)

    def test_a_bad_value_is_not_stored(self):
        rid = self.rid("damage")
        ifma_app.save_rule_values("era_rule_value", "era_id", 1, {"rule_%d" % rid: "Explosive"})
        self.assertEqual(ifma_app.era_rule_values(1), {})

    # -- scoring and spec ---------------------------------------------

    def test_points_scheme_season_then_era_then_default(self):
        self.assertEqual(ifma_app.points_scheme(1), [20, 16, 14])
        self.db.execute("UPDATE season SET points_scheme = '25,18' WHERE id = 1")
        self.db.commit(); ifma_app.invalidate_standings()
        self.assertEqual(ifma_app.points_scheme(1), [25, 18])
        self.db.execute("UPDATE season SET era_id = 2, points_scheme = NULL WHERE id = 1")
        self.db.commit(); ifma_app.invalidate_standings()
        self.assertEqual(ifma_app.points_scheme(1)[:3], [25, 18, 15])

    def test_spec_season_then_era(self):
        season = self.db.execute("SELECT * FROM season WHERE id = 1").fetchone()
        era = self.db.execute("SELECT * FROM era WHERE id = 1").fetchone()
        spec = {c: (v, from_era) for c, _l, v, from_era in ifma_app.season_spec(season, era)}
        self.assertEqual(spec["spec_hp"], (889, True))
        self.db.execute("UPDATE season SET spec_hp = 900 WHERE id = 1"); self.db.commit()
        season = self.db.execute("SELECT * FROM season WHERE id = 1").fetchone()
        spec = {c: (v, from_era) for c, _l, v, from_era in ifma_app.season_spec(season, era)}
        self.assertEqual(spec["spec_hp"], (900, False))

    # -- the forms -----------------------------------------------------

    def test_the_era_form_saves_spec_scoring_and_rules(self):
        r = self.client.post("/race-control/eras/2/edit", data={
            "name": "GEN 2", "championship_id": "1", "points_scheme": "25, 18, 16",
            "spec_hp": "845", "spec_engine": "6.0L V12",
            "rule_%d" % self.rid("damage"): "Cosmetic",
            "rule_%d" % self.rid("max_teams"): "11"})
        self.assertEqual(r.status_code, 302)
        era = self.db.execute("SELECT points_scheme, spec_hp, spec_engine FROM era WHERE id = 2").fetchone()
        self.assertEqual(tuple(era), ("25,18,16", 845, "6.0L V12"))
        self.assertEqual(ifma_app.era_rule_values(2)[self.rid("damage")], "Cosmetic")

    def test_the_era_form_saves_and_clears_its_tracking_switches(self):
        base = {"name": "GEN 1", "championship_id": "1", "points_scheme": "20,16,14",
                "spec_hp": "889", "spec_engine": "3.6L V8"}
        self.assertEqual(tuple(self.db.execute(
            "SELECT track_qualifying, track_poles FROM era WHERE id = 2").fetchone()), (0, 0),
            "an era that never set them tracks nothing")
        self.client.post("/race-control/eras/1/edit", data=dict(base, track_qualifying="1"))
        self.assertEqual(tuple(self.db.execute(
            "SELECT track_qualifying, track_poles, spec_hp FROM era WHERE id = 1").fetchone()),
            (1, 0, 889))
        html = self.client.get("/race-control/eras/1/edit").get_data(as_text=True)
        self.assertIn('name="track_qualifying" value="1" checked>', html)
        self.assertIn('name="track_poles" value="1">', html)
        # An unticked box posts nothing, and that has to read as off.
        self.client.post("/race-control/eras/1/edit", data=dict(base, track_poles="1"))
        self.assertEqual(tuple(self.db.execute(
            "SELECT track_qualifying, track_poles FROM era WHERE id = 1").fetchone()), (0, 1))

    def test_the_season_form_stores_only_departures(self):
        set_era_rule(self.db, 1, "damage", "Cosmetic")
        self.client.post("/race-control/seasons/1/edit", data={
            "era_id": "1", "year_id": "1", "season_number": "1",
            "rule_%d" % self.rid("damage"): "Cosmetic",
            "rule_%d" % self.rid("rewind"): "Yes",
            "spec_hp": "889"})
        own = self._own(1)
        self.assertNotIn("damage", own, "the era's own value is not a departure")
        self.assertEqual(own.get("rewind"), "Yes")
        self.assertIsNone(self.db.execute("SELECT spec_hp FROM season WHERE id = 1").fetchone()[0],
                          "a spec equal to the era's is not stored either")

    def test_the_season_form_shows_what_it_inherits(self):
        set_era_rule(self.db, 1, "damage", "Cosmetic")
        html = self.client.get("/race-control/seasons/1/edit").get_data(as_text=True)
        self.assertIn('<option value="">As the era: Cosmetic</option>', html)
        self.assertIn("889", html)

    # -- eras ----------------------------------------------------------

    def test_an_eras_dates_come_from_its_seasons(self):
        spans = ifma_app.era_spans()
        self.assertEqual((spans[1]["first"], spans[1]["last"], spans[1]["n"]), (0, 1, 2))
        self.assertNotIn(2, spans, "an era no season uses has no dates")

    def test_a_new_championship_starts_with_era_1(self):
        self.client.post("/race-control/championships/add", data={"name": "Formula Z", "tier": "3"})
        cid = self.db.execute("SELECT id FROM championship WHERE name = 'Formula Z'").fetchone()[0]
        self.assertEqual([r[0] for r in self.db.execute(
            "SELECT name FROM era WHERE championship_id = ?", (cid,))], ["Era 1"])

    def test_the_eras_page_draws_every_championship(self):
        html = self.client.get("/race-control/eras", follow_redirects=True).get_data(as_text=True)
        self.assertIn('href="/race-control/eras/1/edit">GEN 1</a>', html)
        self.assertIn("None yet", html, "an era no season uses says so")

    def test_an_era_in_use_cannot_be_deleted_and_keeps_its_preset(self):
        set_era_rule(self.db, 1, "damage", "Cosmetic")
        self.client.post("/race-control/eras/1/delete")
        self.assertIsNotNone(self.db.execute("SELECT 1 FROM era WHERE id = 1").fetchone())
        self.assertEqual(ifma_app.era_rule_values(1)[self.rid("damage")], "Cosmetic")

    def test_an_unused_era_goes_with_its_preset(self):
        set_era_rule(self.db, 2, "damage", "Cosmetic")
        self.client.post("/race-control/eras/2/delete")
        self.assertIsNone(self.db.execute("SELECT 1 FROM era WHERE id = 2").fetchone())
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM era_rule_value").fetchone()[0], 0)

    def test_a_season_with_rules_can_still_be_deleted(self):
        set_rule(self.db, 2, "rewind", "Yes")
        self.client.post("/race-control/seasons/2/delete")
        self.assertIsNone(self.db.execute("SELECT 1 FROM season WHERE id = 2").fetchone())
        self.assertEqual(self.db.execute(
            "SELECT COUNT(*) FROM season_rule_value WHERE season_id = 2").fetchone()[0], 0)

    # -- the one-time carry -------------------------------------------

    def test_the_old_scoring_columns_are_carried_once(self):
        self.db.execute("DELETE FROM app_setting WHERE key = 'scoring_carried'")
        self.db.execute("UPDATE season SET fl_points = 1, penalty_threshold = 7 WHERE id = 2")
        self.db.commit()
        ifma_app.init_db()
        ifma_app.invalidate_standings()
        self.assertEqual(ifma_app.season_scoring(2), (True, False))
        self.assertEqual(ifma_app.penalty_threshold(2), 7)
        # And never again: a later edit to the dead column changes nothing.
        self.db.execute("UPDATE season SET fl_points = 0 WHERE id = 2")
        self.db.commit()
        ifma_app.init_db()
        ifma_app.invalidate_standings()
        self.assertTrue(ifma_app.season_scoring(2)[0])


class SeasonEntryWorld(IsolatedDBTestCase):
    """Two series, a lineage that raced in both with a gap, one that raced
    once, and one that never entered anything.

        Formula X  S1 done   S2 done   S5 running        Formula S  S1 running
        Alpha      1 'Alpha GP'  2 'Alpha GP'  3 'Alpha'   4 'Alpha Junior'
        Beta       5 'Beta Racing' (recorded P1, livery #112233, Thrust engines)
        Dormant    -

    team_entry ids are the numbers above. Alpha has a win in FX S1 but Beta
    is RECORDED first there, so the merged order puts Alpha second.
    """

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        db = self.db
        db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 1', 1)")
        db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        db.execute("INSERT INTO championship (id, name, tier) VALUES (2, 'Formula S', 3)")
        db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'GEN 1')")
        db.execute("INSERT INTO era (id, championship_id, name) VALUES (2, 2, 'Junior')")
        for sid, era, num, done in ((1, 1, 1, 1), (2, 1, 2, 1), (3, 1, 5, 0), (4, 2, 1, 0)):
            db.execute("INSERT INTO season (id, era_id, year_id, season_number, is_completed) "
                       "VALUES (?, ?, 1, ?, ?)", (sid, era, num, done))
        db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        db.execute("INSERT INTO manufacturer (id, name) VALUES (2, 'Thrust')")
        db.execute("INSERT INTO circuit (id, name) VALUES (1, 'Track')")
        for sid in (1, 2, 3, 4):
            db.execute("INSERT INTO race (season_id, circuit_id, round_number) VALUES (?, 1, 1)", (sid,))
        for fid, nm in ((1, "Alpha"), (2, "Beta"), (3, "Dormant")):
            db.execute("INSERT INTO franchise (id, original_name) VALUES (?, ?)", (fid, nm))
        for teid, sid, nm in ((1, 1, "Alpha GP"), (2, 2, "Alpha GP"), (3, 3, "Alpha"),
                              (4, 4, "Alpha Junior")):
            db.execute("INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
                       "team_name) VALUES (?, 1, ?, 1, ?)", (teid, sid, nm))
        db.execute("INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
                   "team_name, wcc_position, color_primary) "
                   "VALUES (5, 2, 1, 2, 'Beta Racing', 1, '#112233')")
        for did, nm in ((1, "Ada"), (2, "Bo")):
            db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (did, nm))
        for teid in (1, 2, 3, 4):
            for did in (1, 2):
                db.execute("INSERT INTO contract (driver_id, team_entry_id, priority_order) "
                           "VALUES (?, ?, ?)", (did, teid, did))
        # Ada wins FX S1 round 1 for Alpha.
        db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                   "finish_position, status) VALUES (1, 1, 1, 1, 'classified')")
        db.commit()
        ifma_app.invalidate_standings()

    def _html(self, url):
        r = self.client.get(url, follow_redirects=True)
        self.assertEqual(r.status_code, 200, url)
        return r.get_data(as_text=True)

    def _entry(self, teid):
        return self.db.execute("SELECT * FROM team_entry WHERE id = ?", (teid,)).fetchone()

    def _count(self, table="team_entry"):
        return self.db.execute("SELECT COUNT(*) FROM %s" % table).fetchone()[0]


class TestTheFlatTeamListIsGone(SeasonEntryWorld):
    """The user's rule, 2026-10-05: a season's team must not exist as a
    separate entity in a list of its own - each one is part of a lineage."""

    PAGES = ("/", "/world", "/paddock", "/entry", "/race-control/constructors", "/franchises/1",
             "/franchises/3", "/teams/1", "/teams/3", "/race-control/entries/1/edit", "/race-control/entries/new",
             "/race-control/entries/new?season_id=3", "/race-control/entries/new?franchise_id=2", "/race-control/loans", "/race-control/contracts",
             "/race-control/health", "/glossary", "/formula-x/season1", "/formula-x/season5",
             "/championships/1", "/drivers/1", "/manufacturers/1")

    def test_the_old_address_forwards_to_constructors(self):
        r = self.client.get("/teams")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/race-control/constructors"), r.headers["Location"])

    def test_the_forward_keeps_a_search(self):
        r = self.client.get("/teams?q=Alpha")
        self.assertTrue(r.headers["Location"].endswith("/race-control/constructors?q=Alpha"), r.headers["Location"])

    def test_no_template_names_the_list_endpoint(self):
        tdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
        self.assertFalse(os.path.exists(os.path.join(tdir, "teams.html")))
        for name in os.listdir(tdir):
            with open(os.path.join(tdir, name), encoding="utf-8") as f:
                self.assertNotIn("list_teams", f.read(), name)

    def test_the_model_was_not_flattened(self):
        """Still one row per lineage per season - this changed where a row
        is found, not how it is stored."""
        self.assertEqual(self.db.execute(
            "SELECT COUNT(*) FROM team_entry WHERE franchise_id = 1").fetchone()[0], 4)
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("INSERT INTO team_entry (franchise_id, season_id, manufacturer_id, "
                            "team_name) VALUES (1, 1, 1, 'Twice')")
        self.db.rollback()

    def test_an_unknown_season_entry_goes_to_constructors(self):
        for url in ("/teams/99999", "/race-control/entries/99999/edit"):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 302, url)
            self.assertTrue(r.headers["Location"].endswith("/race-control/constructors"), url)

    def test_every_health_link_answers(self):
        """No check may send the reader to a page that is not there - the
        'recorded finish with no results' one used to point at the list."""
        for _title, _icon, _blurb, checks in ifma_app.health_checks():
            for check in checks:
                url = check[3]
                if not url:
                    continue
                self.assertEqual(self.client.get(url, follow_redirects=True).status_code, 200,
                                 "%s -> %s" % (check[0], url))

    def test_the_orphaned_finish_links_the_entry_at_fault(self):
        # Beta is recorded first in FX S1 and has no result there.
        urls = [c[3] for _t, _i, _b, checks in ifma_app.health_checks() for c in checks
                if c[0] == "Recorded finishes with no results"]
        self.assertEqual(urls, ["/race-control/entries/5/edit"])

    def test_a_missing_sponsor_falls_back_to_constructors(self):
        for url in ("/race-control/sponsors/9999/terminate", "/race-control/sponsors/9999/delete"):
            r = self.client.post(url)
            self.assertTrue(r.headers["Location"].endswith("/race-control/constructors"), url)

    def test_the_glossary_keeps_the_three_levels_apart(self):
        import fw_data
        terms = {t: m for _sec, items in fw_data.GLOSSARY for t, m in items}
        for term in ("Constructor (lineage)", "Season entry", "Constructors' champion (WCC)"):
            self.assertIn(term, terms)
        self.assertIn("season of a lineage", terms["Season entry"])


class TestForzaWorld2(SeasonEntryWorld):
    """The reading side of 2.0 (the user, 2026-11-30 and 2026-12-01). That
    every one of its pages answers, on a small world and on an empty one,
    is the job of TestEveryPageAnswers and TestAnEmptyWorldWorks: the walk
    starts at every address without an argument, "/" among them."""

    def _slug(self):
        import fw_data
        with ifma_app.app.test_request_context("/"):
            return fw_data.all_series()[0]["slug"]

    def test_the_front_page_is_the_new_front(self):
        html = self._html("/")
        self.assertIn('class="mast"', html)
        self.assertIn("/static/fw/fw.css", html)
        self.assertIn("/static/fw/fw.js", html)
        self.assertNotIn("/static/ifma.css", html)
        for url in ("/static/fw/fw.css", "/static/fw/fw.js", "/static/fw/icon.svg"):
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            r.close()

    def test_a_series_page_shows_its_grid_and_every_season(self):
        import fw_data
        with ifma_app.app.test_request_context("/"):
            series = fw_data.all_series()
        self.assertTrue(series)
        s = series[0]
        html = self._html("/championships/%s" % s["slug"])
        self.assertIn('class="hg ht"', html)
        for se in s["seasons"]:
            self.assertIn('href="/championships/%s/season/%d"' % (s["slug"], se["n"]), html)

    def test_places_come_from_the_scoring_engine(self):
        """The grid is not a second opinion: its place for a team is
        constructor_ranks' place."""
        import fw_data
        with ifma_app.app.test_request_context("/"):
            for s in fw_data.all_series():
                for row in fw_data.constructor_grid(s):
                    for n, cell in row["cells"].items():
                        sid = next(x["id"] for x in s["seasons"] if x["n"] == n)
                        ranks, _order = ifma_app.constructor_ranks(sid)
                        if cell["rank"] is not None:
                            self.assertEqual(cell["rank"], ranks[cell["te"]["id"]])

    def test_the_search_index_lists_what_has_a_page(self):
        rows = self.client.get("/search.json").get_json()
        kinds = {r["k"] for r in rows}
        self.assertTrue({"Season", "Driver", "Constructor"} <= kinds, kinds)
        for r in rows[:60]:
            self.assertEqual(self.client.get(r["u"]).status_code, 200, r["u"])

    def test_an_unknown_series_or_season_is_not_found(self):
        self.assertEqual(self.client.get("/no-such-series/").status_code, 404)
        self.assertEqual(self.client.get("/championships/%s/season/999" % self._slug()).status_code, 404)
        self.assertEqual(self.client.get("/%s/season/999" % self._slug(),
                                         follow_redirects=True).status_code, 404)
        for kind in ("drivers", "ceos", "directors", "constructors", "manufacturers", "circuits"):
            self.assertEqual(self.client.get("/paddock/%s/99999" % kind).status_code, 404, kind)
        # 2.0's address of a driver forwards to the Paddock, where one not there is not found.
        self.assertEqual(self.client.get("/%s/drivers/99999" % self._slug(),
                                         follow_redirects=True).status_code, 404)

    def test_a_colour_that_is_not_a_colour_never_reaches_the_page(self):
        import fw_data
        self.assertEqual(fw_data.colour("red;background:url(x)"), fw_data.NO_COLOUR)
        self.assertEqual(fw_data.colour("#DC0000"), "#DC0000")
        self.assertEqual(fw_data.ink_on("#ffffff"), "#000000")
        self.assertEqual(fw_data.ink_on("#004225"), "#ffffff")

    def test_the_1_6_addresses_forward_to_the_new_pages(self):
        """A bookmark, and every save that ends on a 1.6 address, lands on
        the page that replaced it."""
        slug = self._slug()
        for old, new in (("/index", "/"), ("/drivers/1", "/paddock/drivers/1"),
                         ("/franchises/1", "/paddock/constructors/1"),
                         ("/teams/1", "/paddock/constructors/1"),
                         ("/manufacturers/1", "/paddock/manufacturers/1"),
                         ("/%s/drivers/1" % slug, "/paddock/drivers/1"),
                         ("/%s/engines/1" % slug, "/paddock/manufacturers/1"),
                         ("/%s/drivers" % slug, "/paddock/drivers?series=%s" % slug),
                         ("/championships/1", "/championships/%s" % slug),
                         ("/%s/" % slug, "/championships/%s" % slug),
                         ("/%s/eras" % slug, "/championships/%s#eras" % slug),
                         ("/%s/season1" % slug, "/championships/%s/season/1" % slug),
                         ("/%s/season/1" % slug, "/championships/%s/season/1" % slug),
                         ("/%s/season/1/round/1" % slug, "/championships/%s/season/1/round/1" % slug),
                         ("/fw/%s/season/1" % slug, "/%s/season/1" % slug),
                         ("/world", "/race-control"), ("/paddock", "/paddock/drivers")):
            r = self.client.get(old)
            self.assertEqual(r.status_code, 302, old)
            self.assertTrue(r.headers["Location"].endswith(new), "%s -> %s" % (old, r.headers["Location"]))
            self.assertEqual(self.client.get(old, follow_redirects=True).status_code, 200, old)

    def test_every_page_of_a_thing_offers_the_way_to_its_form(self):
        slug = self._slug()
        for url, href in (("/paddock/drivers/1", "/race-control/drivers/1/edit"),
                          ("/paddock/constructors/1", "/race-control/constructors/1/edit"),
                          ("/paddock/manufacturers/1", "/race-control/manufacturers/1/edit"),
                          ("/paddock/circuits/1", "/race-control/circuits/1/edit"),
                          ("/%s/season/1" % slug, "/race-control/seasons/%s/1" % slug),
                          ("/championships/%s" % slug, "/race-control/championships/1/edit")):
            self.assertIn('class="edit-pill" href="%s' % href, self._html(url), url)

    def test_the_parts_of_a_series_all_answer(self):
        slug = self._slug()
        for part in ("drivers", "constructors", "engines", "staff", "circuits", "eras",
                     "records", "compare", "news"):
            html = self._html("/%s/%s" % (slug, part))
            self.assertIn('class="lane"', html, part)
        for url in ("/timeline", "/glossary"):
            self.assertIn('class="mast"', self._html(url), url)


class TestTheLookOf2(unittest.TestCase):
    """The stylesheet of 2.0 is built on named values (tokens). A value
    that is used and never given is a rule that silently does nothing."""

    def test_every_token_used_is_given(self):
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "static", "fw", "fw.css"), encoding="utf-8") as f:
            css = f.read()
        given = set(re.findall(r"(--[\w-]+)\s*:", css))
        for name in os.listdir(os.path.join(here, "templates")):
            with open(os.path.join(here, "templates", name), encoding="utf-8") as f:
                given |= set(re.findall(r"(--[\w-]+)\s*:", f.read()))
        used = set(re.findall(r"var\((--[\w-]+)", css))
        self.assertEqual(sorted(used - given), [])

    def test_day_and_night_name_the_same_colours(self):
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "static", "fw", "fw.css"), encoding="utf-8") as f:
            css = f.read()
        night = css.split(':root[data-theme="night"]', 1)[1].split("}", 1)[0]
        day = css.split(":root {", 1)[1].split("}", 1)[0]
        named = lambda block: set(re.findall(r"(--[\w-]+)\s*:", block))
        self.assertTrue(named(night), "the night theme is there")
        self.assertEqual(sorted(named(night) - named(day)), [],
                         "night only re-colours what day defines")


class TestTheLookOf3(SeasonEntryWorld):
    """Stage 0 of 3.0 (PLAN.md sections 2, 6 and 8, agreed by Sam on
    2026-12-04): each championship's own colour, and where italics may
    still be used."""

    @staticmethod
    def _italic(css):
        """Every selector the stylesheet sets in italic, @font-face aside."""
        css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
        found = set()
        for selectors, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
            if "@font-face" in selectors or not re.search(r"font-style:\s*italic", body):
                continue
            found |= {sel.strip() for sel in selectors.split(",")}
        return found

    @staticmethod
    def _rows(*specs):
        return [{"id": i, "name": name, "accent_color": stored}
                for i, (name, stored) in enumerate(specs, start=1)]

    def test_each_named_series_has_its_colour_in_any_order(self):
        import fw_data
        paint = fw_data.series_colours(self._rows(
            ("Formula S", None), ("IFMA Endurance Cup", None), ("Formula X", None)))
        self.assertEqual(paint, {1: "#12915a", 2: "#1668e3", 3: "#e2231a"},
                         "Formula S green, Endurance blue, Formula X red")

    def test_a_colour_stored_on_the_form_wins(self):
        import fw_data
        paint = fw_data.series_colours(self._rows(("Formula X", "#ABCDEF"), ("Formula S", "")))
        self.assertEqual(paint, {1: "#ABCDEF", 2: "#12915a"})

    def test_later_series_never_share_a_free_colour(self):
        import fw_data
        amber = fw_data.LATER_COLOURS[0]
        paint = fw_data.series_colours(self._rows(
            ("Formula X", None), ("Rally", None), ("Drift", amber), ("Karting", None)))
        self.assertEqual(paint[3], amber, "stored")
        self.assertNotIn(amber, (paint[2], paint[4]), "a colour somebody holds is not handed out")
        self.assertEqual([paint[2], paint[4]], list(fw_data.LATER_COLOURS[1:3]),
                         "the rest in the plan's order: teal, then orange")
        self.assertEqual(len(set(paint.values())), 4)

    def test_no_series_colour_is_purple(self):
        import colorsys
        import fw_data
        for col in [c for _k, c in fw_data.NAMED_COLOURS] + list(fw_data.LATER_COLOURS):
            r, g, b = (int(col[i:i + 2], 16) / 255.0 for i in (1, 3, 5))
            hue = colorsys.rgb_to_hsv(r, g, b)[0] * 360
            self.assertFalse(250 <= hue <= 315, "%s is purple (hue %d)" % (col, hue))

    def test_the_pages_paint_formula_x_red_and_formula_s_green(self):
        import fw_data
        with ifma_app.app.test_request_context("/"):
            by_name = {s["name"]: s for s in fw_data.all_series()}
        self.assertEqual(by_name["Formula X"]["colour"], "#e2231a")
        self.assertEqual(by_name["Formula S"]["colour"], "#12915a")
        html = self._html("/championships/%s" % by_name["Formula S"]["slug"])
        self.assertIn("--series: #12915a", html)

    def test_italics_only_where_the_plan_keeps_them(self):
        """Headings are wide and upright; italics stay in the wordmark (the
        mark in the bar, the word on Home) and the slanted plates. A driver
        or team that no longer races is grey and upright (Sam, 2026-12-04)."""
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "static", "fw", "fw.css"), encoding="utf-8") as f:
            italic = self._italic(f.read())
        allowed = {".mark", ".wordmark", ".plate b", ".sb b"}
        self.assertEqual(sorted(italic - allowed), [])
        self.assertIn(".mark", italic, "the wordmark keeps its italic")

    def test_the_italics_check_catches_an_italic_heading(self):
        """The check above, shown failing on purpose."""
        css = ("/* a note { font-style: italic } */\n"
               "@font-face { font-family: X; font-style: italic; }\n"
               ".mark, h1 { font-weight: 800; font-style: italic; }\n"
               "h2 { font-style: normal; }")
        self.assertEqual(self._italic(css), {".mark", "h1"})


class TestTheCarPictures(SeasonEntryWorld):
    """Stage 0 of 3.0 (PLAN.md section 7): Astra's two pictures, Formula X's
    blue car and Formula S's red one, each repainted by the page in its
    series' colour."""

    HERE = os.path.dirname(os.path.abspath(__file__))

    def _webp_size(self, path):
        with open(path, "rb") as f:
            head = f.read(30)
        self.assertEqual((head[0:4], head[8:12]), (b"RIFF", b"WEBP"), path)
        self.assertEqual(head[12:16], b"VP8 ", "a plain lossy WebP: %s" % path)
        return (int.from_bytes(head[26:28], "little") & 0x3FFF,
                int.from_bytes(head[28:30], "little") & 0x3FFF)

    def test_the_two_pictures_are_there_as_made(self):
        for key in ("f1", "f2"):
            path = os.path.join(self.HERE, "static", "art", "cars", key + ".webp")
            self.assertEqual(self._webp_size(path), (1200, 400), key)

    def _car(self, **row):
        import fw_data
        base = {"name": "Formula X", "showcar": None, "showcar_image": None}
        base.update(row)
        with ifma_app.app.test_request_context("/"):
            return fw_data.car_picture(base)

    def test_a_championship_shows_the_picture_of_its_car_type(self):
        self.assertEqual(self._car(showcar="f1"),
                         {"src": "/static/art/cars/f1.webp", "alt": "The Formula X car"})
        self.assertEqual(self._car(name="Formula S", showcar="f2")["src"], "/static/art/cars/f2.webp")

    def test_a_picture_uploaded_on_its_form_comes_first(self):
        self.assertEqual(self._car(showcar="f1", showcar_image="mine.webp")["src"], "/uploads/mine.webp")

    def test_no_picture_is_assumed(self):
        self.assertIsNone(self._car(), "no car type, no picture")
        self.assertIsNone(self._car(showcar="mono"), "a car type Astra has not made yet")
        self.assertIsNone(self._car(showcar="../fw/icon"), "only the car types there are")

    def test_the_slot_asks_the_page_to_paint_it_in_the_series_colour(self):
        from flask import render_template_string
        self.db.execute("UPDATE championship SET showcar = 'f1' WHERE name = 'Formula X'")
        self.db.commit()
        src = '{% import "fw_m.html" as m %}{% for s in all_series %}{{ m.car(s) }}{% endfor %}'
        with ifma_app.app.test_request_context("/"):
            html = render_template_string(src)
        self.assertIn('<img class="car" src="/static/art/cars/f1.webp" alt="The Formula X car" '
                      'data-paint="#e2231a"', html)
        self.assertIn('<span class="car car-empty" role="img" aria-label="No picture of the '
                      'Formula S car yet"></span>', html, "an empty slot says why it is empty")

    def test_the_page_script_paints_and_the_page_waits_for_it(self):
        with open(os.path.join(self.HERE, "static", "fw", "fw.js"), encoding="utf-8") as f:
            js = f.read()
        self.assertIn('querySelectorAll("img.car[data-paint]")', js)
        self.assertIn('classList.add("painted")', js)
        with open(os.path.join(self.HERE, "static", "fw", "fw.css"), encoding="utf-8") as f:
            self.assertIn(".js .car[data-paint]:not(.painted) { visibility: hidden; }", f.read())
        self.assertIn('r.classList.add("js")', self._html("/"),
                      "the mark is set before the first paint")


class TestTheFront(SeasonEntryWorld):
    """Stage 1 of 3.0 (PLAN.md sections 3, 4.1, 4.2 and 4.3): the frame,
    Home, Championships and a championship. Each page names the parts the
    plan lists for it with a data-part mark, and these tests hold every
    part to its page, so a part that goes missing fails the suite."""

    HOME = ("wordmark", "cards", "timeline", "coming-up", "running", "tiles", "newsstand")
    CHAMPIONSHIPS = ("title", "cards", "new", "leagues")
    CHAMPIONSHIP = ("banner", "figures", "champions", "timeline", "constructors", "drivers",
                    "circuits", "records", "leaders", "eras")

    @staticmethod
    def _missing(html, parts):
        """The planned parts a page does not carry."""
        return [p for p in parts if 'data-part="%s"' % p not in html]

    def test_the_parts_check_reports_a_missing_part(self):
        """The check the three tests below rest on, shown failing on purpose."""
        html = '<header data-part="wordmark"></header><section data-part="cards"></section>'
        self.assertEqual(self._missing(html, ("wordmark", "cards", "newsstand")), ["newsstand"])
        self.assertEqual(self._missing(html, ("wordmark", "cards")), [])

    # -- the frame (PLAN.md 3) ---------------------------------------------

    def test_the_frame_has_six_doors_search_and_race_control(self):
        html = self._html("/")
        doors = re.findall(r'<a class="door[^"]*" href="[^"]*"[^>]*>([^<]+)</a>', html)
        self.assertEqual(doors, ["Home", "Championships", "Paddock", "Timeline", "Hall of fame", "Newsroom"])
        self.assertIn('<a class="door on" href="/" aria-current="true">Home</a>', html)
        self.assertIn('id="find"', html)
        self.assertIn('class="find-key" aria-hidden="true">/</kbd>', html)
        self.assertIn('id="theme"', html)
        self.assertIn('>Race control</a>', html)
        page = self._html("/championships/formula-x")
        self.assertIn('class="door on" href="/championships" aria-current="true">Championships', page)

    def test_the_championships_door_lists_every_championship_and_its_seasons(self):
        html = self._html("/championships/formula-x")
        self.assertIn('href="/championships">All championships</a>', html)
        self.assertIn('class="lane-a lane-s on" style="--c: #e2231a" href="/championships/formula-x"', html)
        self.assertIn('href="/championships/formula-s"', html)
        for n in (1, 2, 5):
            self.assertIn('href="/championships/formula-x/season/%d"' % n, html)

    def test_the_series_switch_narrows_and_is_remembered(self):
        tl = self._html("/timeline?series=formula-s")
        self.assertIn('class="switch seg"', tl)
        self.assertIn('aria-current="true"><i class="dotc" aria-hidden="true"></i>Formula S', tl)
        # The choice is kept, so the doors of the next page open on it.
        home = self._html("/")
        self.assertIn('class="door" href="/paddock/drivers">Paddock', home)
        self.assertIn('class="door" href="/hall-of-fame">Hall of fame', home)
        self.assertIn('aria-current="true"><i class="dotc" aria-hidden="true"></i>Formula S',
                      self._html("/hall-of-fame"), "the Hall of fame opens on the series chosen")
        self.assertIn('aria-current="true"><i class="dotc" aria-hidden="true"></i>Formula S',
                      self._html("/paddock/drivers"), "the Paddock opens on the series chosen")
        self._html("/timeline?series=all")
        self.assertIn('class="door" href="/paddock/drivers">Paddock', self._html("/"))
        self.assertIn('href="/paddock/drivers?series=all" aria-current="true">All',
                      self._html("/paddock/drivers"))

    def test_a_switch_to_a_series_that_is_not_there_is_ignored(self):
        self._html("/timeline?series=formula-s")
        self._html("/timeline?series=nowhere")
        self.assertIn('aria-current="true"><i class="dotc" aria-hidden="true"></i>Formula S',
                      self._html("/hall-of-fame"))

    def test_search_finds_championships_papers_and_manufacturers(self):
        self.db.execute("INSERT INTO news_channel (id, name, tagline) VALUES (1, 'Helios', 'The record')")
        self.db.commit()
        rows = json.loads(self._html("/search.json"))
        found = {(r["k"], r["n"]): r["u"] for r in rows}
        self.assertEqual(found[("Championship", "Formula X")], "/championships/formula-x")
        self.assertEqual(found[("Championship", "Formula S")], "/championships/formula-s")
        self.assertIn(("Paper", "Helios"), found)
        self.assertIn(("Manufacturer", "Power"), found)
        self.assertNotIn("Engine maker", {r["k"] for r in rows})

    # -- Home (PLAN.md 4.1) --------------------------------------------------

    def test_home_has_its_planned_parts(self):
        html = self._html("/")
        self.assertEqual(self._missing(html, self.HOME), [])
        for label in ("Championships", "Circuits", "Constructors", "Drivers", "Races raced"):
            self.assertIn("<dt>%s</dt>" % label, html, "a world figure")
        for label in ("Circuits", "Drivers", "Constructors", "Races this year", "Rounds scheduled",
                      "Rounds with a result"):
            self.assertIn("<span>%s</span>" % label, html, "a tile")
        for name in ("Formula X", "Formula S"):
            self.assertIn(">Enter %s</a>" % name, html, "the way into a championship")
        self.assertIn("Drivers' champion, season 1", html, "the reigning champions on the card")
        self.assertIn("Season 5 running", html)

    def test_home_shows_the_next_round_of_each_running_season(self):
        html = self._html("/")
        self.assertEqual(html.count('<li class="up"'), 2, "Formula X season 5 and Formula S season 1")
        self.assertIn('href="/championships/formula-x/season/5/round/1">Track</a>', html)
        # Once every running round has a result, it says so instead.
        for race_id in (3, 4):
            self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, finish_position, "
                            "status) VALUES (?, 1, ?, 1, 'classified')", (race_id, race_id))
        self.db.commit()
        ifma_app.invalidate_standings()
        html = self._html("/")
        self.assertNotIn('<li class="up"', html)
        self.assertIn("Every round of every running season has a result.", html)

    # -- Championships (PLAN.md 4.2) -----------------------------------------

    def test_championships_has_its_planned_parts(self):
        html = self._html("/championships")
        self.assertEqual(self._missing(html, self.CHAMPIONSHIPS), [])
        self.assertIn("<title>Championships · Forza World</title>", html)
        self.assertIn('href="/race-control/championships?add=1#add"', html, "New championship opens its form")
        for league in ("Masterclass", "Professional", "Extra", "4th League", "Experimental"):
            self.assertIn("<h3>%s</h3>" % league, html)
        for label in ("Class", "Licence points for the title", "Prize"):
            self.assertIn("<dt>%s</dt>" % label, html)
        ladder = html[html.index('id="ladder"'):]
        self.assertLess(ladder.index('data-tier="1"'), ladder.index('data-id="1"'))
        self.assertLess(ladder.index('data-tier="3"'), ladder.index('data-id="2"'))
        self.assertLess(ladder.index('data-id="1"'), ladder.index('data-tier="2"'))

    def test_the_race_control_list_of_championships_moved_beside_it(self):
        html = self._html("/race-control/championships")
        self.assertIn("Race control", html)
        self.assertIn('action="/race-control/championships/add"', html)

    def test_a_drag_moves_a_championship_and_orders_the_cards(self):
        body = {"columns": {"1": [2, 1], "3": []}}
        r = self.client.post("/race-control/championships/tiers", json=body)
        # Formula S has no class of its own, so league 1 changes its licence
        # class: the move asks first and saves nothing (PLAN.md 4.13).
        self.assertEqual(r.status_code, 409)
        self.assertEqual([m["id"] for m in r.get_json()["ask"]], [2])
        self.assertEqual(self.db.execute("SELECT tier FROM championship WHERE id = 2").fetchone()[0], 3)
        r = self.client.post("/race-control/championships/tiers", json=dict(body, licence={"2": "recount"}))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.get_json()["updated"], 2)
        rows = {row["id"]: (row["tier"], row["sort_order"]) for row in
                self.db.execute("SELECT id, tier, sort_order FROM championship")}
        self.assertEqual(rows, {1: (1, 1), 2: (1, 0)})
        html = self._html("/championships")
        cards = html[html.index('data-part="cards"'):]
        self.assertLess(cards.index('data-id="2"'), cards.index('data-id="1"'), "Formula S's card first now")

    def test_a_drag_writes_nothing_it_does_not_understand(self):
        before = [tuple(row) for row in self.db.execute("SELECT id, tier, sort_order FROM championship")]
        for body in ({"columns": {"9": [1]}}, {"columns": {"x": [1]}}, {"columns": {"1": "2"}},
                     {"columns": {"1": [99, "y"]}}, {}, {"columns": []}):
            self.client.post("/race-control/championships/tiers", json=body)
        after = [tuple(row) for row in self.db.execute("SELECT id, tier, sort_order FROM championship")]
        self.assertEqual(before, after)
        self.assertEqual(self.client.post("/race-control/championships/tiers", json={"columns": []}).status_code, 400)
        self.assertEqual(self.client.post("/race-control/championships/tiers", json=[1]).status_code, 400)

    # -- a championship (PLAN.md 4.3) ----------------------------------------

    def test_a_championship_has_its_planned_parts(self):
        html = self._html("/championships/formula-x")
        self.assertEqual(self._missing(html, self.CHAMPIONSHIP), [])
        self.assertIn('class="edit-pill" href="/race-control/championships/1/edit"', html)
        for label in ("Seasons", "Eras", "Constructors", "Drivers", "Races raced", "Circuits"):
            self.assertIn("<dt>%s</dt>" % label, html, "a figure")
        cons = html[html.index('data-part="constructors"'):html.index('data-part="drivers"')]
        for head in ("Titles", "Wins", "Podiums", "1–2", "Double podiums"):
            self.assertRegex(cons, r'scope="col"( title="[^"]*")?>%s</th>' % re.escape(head))
        drv = html[html.index('data-part="drivers"'):html.index('data-part="circuits"')]
        for head in ("No.", "Best place", "Titles", "Wins", "Podiums", "Fastest laps", "Retirements", "Starts"):
            self.assertRegex(drv, r'scope="col"( title="[^"]*")?>%s</th>' % re.escape(head))
        self.assertIn('class="nil"', cons, "a dot where a constructor did not enter")
        self.assertIn('href="/hall-of-fame?series=formula-x">Hall of fame</a>', html)
        self.assertIn("GEN 1", html[html.index('data-part="eras"'):])

    def test_a_championship_keeps_2_0_s_champions_and_leaders_smaller(self):
        """Sam, 2026-12-04: 2.0's champions table (with the margin) and its
        two leaders tables stay, as a smaller element; the full ones belong
        to the Hall of fame."""
        html = self._html("/championships/formula-x")
        part = html[html.index('data-part="leaders"'):html.index('data-part="eras"')]
        for title in ("Every champion", "Most wins", "Most successful constructors"):
            self.assertIn(">%s</h2>" % title, part)
        self.assertIn(">Won by</th>", part)
        rows = re.findall(r'<td class="pos"><a href="/championships/formula-x/season/(\d+)">', part)
        self.assertEqual(rows, ["5", "2", "1"], "newest season first")
        self.assertIn("Running, no round run yet.", part, "season 5 has a round and no result")
        self.assertIn('href="/paddock/drivers/1">Ada</a>', part, "Ada, the only winner, leads the wins")
        self.assertNotIn('class="more-rows"', part, "three seasons need no second list")

    def test_every_season_block_opens_its_overview(self):
        html = self._html("/championships/formula-x")
        for sid in (1, 2, 3):
            self.assertIn('data-ov="ov-%d"' % sid, html)
            self.assertIn('<div class="ov" id="ov-%d" hidden>' % sid, html)
        self.assertIn("Open season 5", html)

    def test_seasons_of_one_year_share_its_width(self):
        """Formula X's three seasons are all in year 1 with no quarters: a
        third of the year each, not three blocks on top of each other."""
        import fw_data
        with ifma_app.app.test_request_context("/"):
            fx = fw_data.series_by_slug("formula-x")
            blocks = fw_data.timeline_strip(fx)["lanes"][0]["blocks"]
        self.assertEqual([(b["season"]["n"], b["left"], b["width"]) for b in blocks],
                         [(1, 0.0, 33.333), (2, 33.333, 33.333), (5, 66.667, 33.333)])

    def test_the_grid_order_puts_who_is_racing_now_first(self):
        """Alpha is entered in the running season 5, Beta raced season 1 only."""
        html = self._html("/championships/formula-x")
        cons = html[html.index('data-part="constructors"'):html.index('data-part="drivers"')]
        self.assertLess(cons.index("<span>Alpha</span>"), cons.index("<span>Beta</span>"))
        self.assertIn('<tbody class="grp out">', cons, "Beta is below the line")
        by_name = self._html("/championships/formula-x?sort=name")
        self.assertIn('class="on" href="/championships/formula-x?sort=name#constructors"', by_name)

    def test_a_constructor_s_names_are_grouped_beneath_it(self):
        html = self._html("/championships/formula-x")
        self.assertIn('data-names="names-1"', html, "Alpha raced as Alpha GP, then as Alpha")
        rows = re.findall(r'<tr class="alias-row" data-of="names-1">.*?<span class="alias-name">.*?</i>([^<]+)<', html, re.S)
        self.assertEqual(rows, ["Alpha GP", "Alpha"])
        self.assertNotIn('data-names="names-2"', html, "Beta raced under one name")

    def test_the_2_0_addresses_of_a_championship_forward(self):
        r = self.client.get("/formula-x/?sort=wins")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/championships/formula-x?sort=wins"))

    def test_an_empty_world_still_shows_the_leagues_and_the_way_to_add(self):
        for table in ("race_result", "contract", "race", "team_entry", "season", "era", "championship"):
            self.db.execute("DELETE FROM %s" % table)
        self.db.commit()
        home = self._html("/")
        self.assertEqual(self._missing(home, ("wordmark", "cards", "timeline", "coming-up", "running",
                                              "tiles", "newsstand")), [])
        self.assertIn("No championship yet.", home)
        page = self._html("/championships")
        self.assertEqual(self._missing(page, self.CHAMPIONSHIPS), [])
        self.assertEqual(page.count('<li class="rung-empty">'), 5)


class TestThePaddock(SeasonEntryWorld):
    """Stage 2 of 3.0 (PLAN.md sections 4.6 and 4.7): the six lists of the
    Paddock and the five pages behind them. Each list and each page names
    the parts the plan gives it with a data-part mark, and these tests hold
    every part to its page, so a part that goes missing fails the suite."""

    LISTS = ("drivers", "ceos", "directors", "constructors", "manufacturers", "circuits")
    LIST = ("head", "tiles", "nationalities", "find", "views")
    DRIVER = ("head", "compare", "figures", "strip", "seasons", "rounds", "licence", "numbers", "news")
    PERSON = ("head", "figures", "posts", "strip", "seasons", "achievements", "news")
    CONSTRUCTOR = ("head", "compare", "figures", "lineage", "names", "by-championship", "entries",
                   "over-time", "history", "news")
    MANUFACTURER = ("head", "figures", "strip", "customers", "by-championship", "engines", "news")
    CIRCUIT = ("head", "map", "record", "drivers", "teams", "rounds")

    PNG = TestGalleries.PNG

    _missing = staticmethod(TestTheFront._missing)

    def setUp(self):
        super().setUp()
        db = self.db
        db.execute("INSERT INTO staff (id, full_name, role) VALUES (1, 'Cara Boss', 'CEO')")
        db.execute("INSERT INTO staff (id, full_name, role) VALUES (2, 'Dev Wrench', 'engineer')")
        for sid, fid in ((1, 1), (2, 2)):
            db.execute("INSERT INTO appointment (staff_id, franchise_id, role, start_year_id) "
                       "VALUES (?, ?, (SELECT role FROM staff WHERE id = ?), 1)", (sid, fid, sid))
        db.commit()

    def _rows(self, html):
        return html.split('id="pd-rows"', 1)[1].split("</tbody>", 1)[0]

    # -- the lists -------------------------------------------------------
    def test_every_list_carries_its_parts_in_both_views(self):
        for part in self.LISTS:
            for view in ("figures", "career"):
                html = self._html("/paddock/%s?view=%s" % (part, view))
                self.assertEqual(self._missing(html, self.LIST + (view,)), [], (part, view))

    def test_the_door_opens_on_drivers_and_the_lane_holds_the_six(self):
        r = self.client.get("/paddock")
        self.assertTrue(r.headers["Location"].endswith("/paddock/drivers"), r.headers["Location"])
        html = self._html("/paddock/drivers")
        for part, label in (("drivers", "Drivers"), ("ceos", "CEOs"), ("directors", "Directors"),
                            ("constructors", "Constructors"), ("manufacturers", "Manufacturers"),
                            ("circuits", "Circuits")):
            self.assertIn('href="/paddock/%s"' % part, html, label)

    def test_each_list_links_every_row_to_its_page(self):
        for part, ids in (("drivers", (1, 2)), ("constructors", (1, 2, 3)),
                          ("manufacturers", (1, 2)), ("circuits", (1,)),
                          ("ceos", (1,)), ("directors", (2,))):
            rows = self._rows(self._html("/paddock/%s" % part))
            for i in ids:
                self.assertIn('href="/paddock/%s/%d"' % (part, i), rows, (part, i))

    def test_a_ceo_and_a_director_stand_in_their_own_lists(self):
        self.assertNotIn('href="/paddock/directors/1"', self._rows(self._html("/paddock/directors")))
        self.assertNotIn('href="/paddock/ceos/2"', self._rows(self._html("/paddock/ceos")))
        r = self.client.get("/paddock/directors/1")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/paddock/ceos/1"))

    def test_a_click_on_a_column_sorts_and_a_second_turns_it(self):
        self.db.execute("INSERT INTO driver (id, full_name) VALUES (3, 'Cy')")
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (1, 2, 1, 2, 'classified')")
        self.db.commit()
        ifma_app.invalidate_standings()
        ada, bo = 'href="/paddock/drivers/1"', 'href="/paddock/drivers/2"'
        rows = self._rows(self._html("/paddock/drivers?sort=wins"))
        self.assertLess(rows.index(ada), rows.index(bo), "the most wins first")
        html = self._html("/paddock/drivers?sort=wins")
        self.assertIn('href="/paddock/drivers?sort=-wins"', html, "a second click turns it")
        self.assertIn('aria-sort="descending"', html)
        rows = self._rows(self._html("/paddock/drivers?sort=-wins"))
        self.assertLess(rows.index(bo), rows.index(ada))
        rows = self._rows(self._html("/paddock/drivers?sort=name"))
        self.assertLess(rows.index(ada), rows.index(bo))
        # A driver with no start goes last whichever way, and a column
        # that is not there falls back to the first season.
        for sort in ("wins", "-wins"):
            rows = self._rows(self._html("/paddock/drivers?sort=" + sort))
            self.assertGreater(rows.index('href="/paddock/drivers/3"'), rows.index(bo), sort)
        self.assertEqual(self.client.get("/paddock/drivers?sort=nonsense").status_code, 200)

    def test_a_tile_and_a_flag_narrow_the_list_and_say_so(self):
        self.db.execute("UPDATE driver SET status = 'retired', nationality = 'GB' WHERE id = 2")
        self.db.commit()
        html = self._html("/paddock/drivers?only=retired")
        rows = self._rows(html)
        self.assertIn('href="/paddock/drivers/2"', rows)
        self.assertNotIn('href="/paddock/drivers/1"', rows)
        self.assertIn("1 of 2 drivers", html)
        self.assertIn('class="tile on"', html)
        rows = self._rows(self._html("/paddock/drivers?nat=GB"))
        self.assertIn('href="/paddock/drivers/2"', rows)
        self.assertNotIn('href="/paddock/drivers/1"', rows)
        # A choice that is not offered is ignored, not an empty list.
        rows = self._rows(self._html("/paddock/drivers?only=nothing&nat=ZZ"))
        self.assertIn('href="/paddock/drivers/1"', rows)

    def test_a_name_that_no_longer_races_is_grey_and_upright(self):
        self.db.execute("UPDATE driver SET status = 'retired' WHERE id = 2")
        self.db.commit()
        rows = self._rows(self._html("/paddock/drivers"))
        self.assertIn('class="pn gone" href="/paddock/drivers/2"', rows)
        self.assertIn('class="pn" href="/paddock/drivers/1"', rows)
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "static", "fw", "fw.css"), encoding="utf-8") as f:
            css = f.read()
        rule = re.search(r"\.pn\.gone \{([^}]*)\}", css).group(1)
        self.assertIn("color: var(--ink-3)", rule)
        self.assertNotIn("italic", rule)

    def test_the_switch_narrows_a_list_to_one_championship(self):
        self.db.execute("INSERT INTO driver (id, full_name) VALUES (3, 'Cy')")
        self.db.commit()
        everyone = self._rows(self._html("/paddock/drivers?series=all"))
        self.assertIn('href="/paddock/drivers/3"', everyone, "All shows every driver")
        fx = self._html("/paddock/drivers?series=formula-x&view=career")
        self.assertNotIn('href="/paddock/drivers/3"', self._rows(fx), "one series: those who raced in it")
        # Its seasons are the columns; with All, the years.
        self.assertIn('href="/championships/formula-x/season/5"', fx)
        # The switch keeps the view and drops a narrowing that may not hold there.
        fx = self._html("/paddock/drivers?series=formula-x&view=career&nat=GB&only=retired")
        switch = fx.split('class="switch seg"', 1)[1].split("</div>", 1)[0]
        self.assertIn('href="/paddock/drivers?view=career&amp;series=formula-s"', switch)

    def test_a_manufacturer_list_leaves_out_the_placeholder_maker(self):
        self.db.execute("INSERT INTO manufacturer (id, name) VALUES (3, 'Unspecified')")
        self.db.commit()
        self.assertNotIn('href="/paddock/manufacturers/3"', self._rows(self._html("/paddock/manufacturers")))
        self.assertIn("stands for", self._html("/paddock/manufacturers/3"))

    def test_money_columns_show_only_with_the_money_rules_on(self):
        """PLAN.md 4.6 leaves the Value column out unless money is on."""
        for part, label in (("drivers", ">Value<"), ("manufacturers", ">Supply fee<")):
            self.assertNotIn(label, self._html("/paddock/%s" % part), part)
        self.db.execute("INSERT OR REPLACE INTO app_setting (key, value) VALUES ('money_on', '1')")
        self.db.commit()
        for part, label in (("drivers", ">Value<"), ("manufacturers", ">Supply fee<")):
            self.assertIn(label, self._html("/paddock/%s" % part), part)

    # -- the pages ---------------------------------------------------------
    def test_every_page_carries_its_parts(self):
        for url, parts in (("/paddock/drivers/1", self.DRIVER), ("/paddock/ceos/1", self.PERSON),
                           ("/paddock/directors/2", self.PERSON),
                           ("/paddock/constructors/1", self.CONSTRUCTOR),
                           ("/paddock/manufacturers/1", self.MANUFACTURER),
                           ("/paddock/circuits/1", self.CIRCUIT)):
            self.assertEqual(self._missing(self._html(url), parts), [], url)

    def test_a_page_with_nothing_recorded_keeps_every_part(self):
        """The same structure whatever the data: an empty part says why."""
        db = self.db
        db.execute("INSERT INTO driver (id, full_name) VALUES (3, 'Cy')")
        db.execute("INSERT INTO staff (id, full_name, role) VALUES (3, 'Eve Idle', 'engineer')")
        db.execute("INSERT INTO manufacturer (id, name) VALUES (3, 'Nobody Motors')")
        db.execute("INSERT INTO circuit (id, name) VALUES (2, 'Unraced')")
        db.commit()
        for url, parts in (("/paddock/drivers/3", self.DRIVER), ("/paddock/directors/3", self.PERSON),
                           ("/paddock/constructors/3", self.CONSTRUCTOR),
                           ("/paddock/manufacturers/3", self.MANUFACTURER),
                           ("/paddock/circuits/2", self.CIRCUIT)):
            html = self._html(url)
            self.assertEqual(self._missing(html, parts), [], url)
            self.assertIn('class="empty"', html, url)

    def test_the_parts_check_catches_a_page_without_its_news(self):
        """The check above, shown failing on purpose."""
        html = self._html("/paddock/drivers/1").replace('data-part="news"', "")
        self.assertEqual(self._missing(html, self.DRIVER), ["news"])

    def test_a_driver_shows_each_season_with_its_team_and_rounds(self):
        html = self._html("/paddock/drivers/1")
        seasons = html.split('data-part="seasons"', 1)[1].split('data-part="licence"', 1)[0]
        for n in (1, 2, 5):
            self.assertIn('href="/championships/formula-x/season/%d"' % n, seasons)
        self.assertIn('href="/championships/formula-s/season/1"', seasons)
        self.assertIn('href="/paddock/constructors/1"', seasons)
        self.assertIn('class="rc rc-p1"', seasons, "the win, round by round")
        strip = html.split('data-part="strip"', 1)[1].split("</section>", 1)[0]
        self.assertIn('class="thin-b', strip)
        self.assertIn('href="/championships/formula-x/season/1"', strip)

    def test_a_constructor_shows_its_lineage_names_and_staff(self):
        self.db.execute("UPDATE franchise SET parent_franchise_id = 1 WHERE id = 3")
        self.db.commit()
        html = self._html("/paddock/constructors/1")
        lineage = html.split('data-part="lineage"', 1)[1].split("</section>", 1)[0]
        self.assertIn('href="/paddock/constructors/3"', lineage, "who took it over")
        names = html.split('data-part="names"', 1)[1].split("</section>", 1)[0]
        for name in ("Alpha GP", "Alpha", "Alpha Junior"):
            self.assertIn("<b>%s</b>" % name, names)
        self.assertIn("Seasons 1&ndash;2", names, "a run of seasons under one name is one line")
        over = html.split('data-part="over-time"', 1)[1].split("</section>", 1)[0]
        self.assertIn('href="/paddock/ceos/1"', over)
        heir = self._html("/paddock/constructors/3").split('data-part="lineage"', 1)[1]
        self.assertIn('href="/paddock/constructors/1"', heir.split("</section>", 1)[0], "whom it took over from")

    def test_a_manufacturer_grid_has_every_team_it_supplied(self):
        html = self._html("/paddock/manufacturers/1")
        grid = html.split('data-part="customers"', 1)[1].split("</section>", 1)[0]
        self.assertIn('href="/paddock/constructors/1"', grid)
        self.assertNotIn('href="/paddock/constructors/2"', grid, "Beta ran Thrust")
        self.assertIn('href="/championships/formula-s/season/1"', grid, "both series on one grid")
        self.assertIn('href="/championships/formula-x/season/1"', grid)

    def test_a_circuit_lists_every_round_and_its_winner(self):
        html = self._html("/paddock/circuits/1")
        rounds = html.split('data-part="rounds"', 1)[1].split("</section>", 1)[0]
        self.assertIn('href="/championships/formula-x/season/1/round/1"', rounds)
        self.assertIn('href="/championships/formula-s/season/1/round/1"', rounds)
        self.assertIn('href="/paddock/drivers/1"', rounds, "Ada won here")
        kings = html.split('data-part="drivers"', 1)[1].split("</section>", 1)[0]
        self.assertIn('href="/paddock/drivers/1"', kings)

    def test_a_person_shows_posts_and_team_now(self):
        html = self._html("/paddock/ceos/1")
        head = html.split('data-part="head"', 1)[1].split("</header>", 1)[0]
        self.assertIn("Team now", head)
        self.assertIn('href="/paddock/constructors/1"', head)
        posts = html.split('data-part="posts"', 1)[1].split("</section>", 1)[0]
        self.assertIn('class="thin-b', posts)
        self.assertIn("In post", posts)

    def test_every_page_offers_its_form_and_compare(self):
        for url, href in (("/paddock/drivers/1", "/race-control/drivers/1/edit"), ("/paddock/ceos/1", "/race-control/staff/1/edit"),
                          ("/paddock/constructors/1", "/race-control/constructors/1/edit"),
                          ("/paddock/manufacturers/1", "/race-control/manufacturers/1/edit"),
                          ("/paddock/circuits/1", "/race-control/circuits/1/edit")):
            self.assertIn('class="edit-pill" href="%s' % href, self._html(url), url)
        for url, kind in (("/paddock/drivers/1", "drivers"), ("/paddock/constructors/1", "constructors")):
            self.assertIn('href="/hall-of-fame/compare?kind=%s&amp;a=1"' % kind, self._html(url))

    # -- in the news ---------------------------------------------------------
    def test_the_news_names_a_driver_in_full_and_as_a_word(self):
        db = self.db
        db.execute("INSERT INTO news_channel (id, name) VALUES (1, 'Helios')")
        for i, text in ((1, "ADA wins at Track"), (2, "An adagio for Bo"), (3, "Alpha GP signs Bo")):
            db.execute("INSERT INTO news_log (id, year_id, championship_id, description, channel_id) "
                       "VALUES (?, 1, 1, ?, 1)", (i, text))
        db.commit()
        # Since stage 5 a page sets its own name bold in a post (the Newsroom's post).
        news = self._html("/paddock/drivers/1").split('data-part="news"', 1)[1]
        self.assertIn('<b class="mention-own">ADA</b> wins at Track', news, "any case")
        self.assertNotIn("adagio", news, "a whole word only")
        team = self._html("/paddock/constructors/1").split('data-part="news"', 1)[1]
        self.assertIn('<b class="mention-own">Alpha GP</b> signs Bo', team, "under any name it raced under")

    # -- the manufacturer's badge ------------------------------------------------
    def test_a_manufacturer_badge_goes_on_and_comes_off(self):
        import io as _io
        form = {"name": "Power", "status": "active", "base_fee": "0", "country": ""}
        self.client.post("/race-control/manufacturers/1/edit", data=dict(form, logo_image=(_io.BytesIO(self.PNG), "b.png")),
                         content_type="multipart/form-data")
        logo = self.db.execute("SELECT logo_image FROM manufacturer WHERE id = 1").fetchone()[0]
        self.assertTrue(logo and logo.startswith("maker_"), logo)
        self.assertTrue(os.path.isfile(os.path.join(ifma_app.UPLOAD_DIR, logo)))
        self.assertIn('<img class="badge badge-big" src="/uploads/%s"' % logo, self._html("/paddock/manufacturers/1"))
        # A save without a new picture keeps it; "remove" takes it off.
        self.client.post("/race-control/manufacturers/1/edit", data=form)
        self.assertEqual(self.db.execute("SELECT logo_image FROM manufacturer WHERE id = 1").fetchone()[0], logo)
        self.client.post("/race-control/manufacturers/1/edit", data=dict(form, remove_logo="1"))
        self.assertIsNone(self.db.execute("SELECT logo_image FROM manufacturer WHERE id = 1").fetchone()[0])
        self.assertFalse(os.path.isfile(os.path.join(ifma_app.UPLOAD_DIR, logo)))
        self.assertIn('class="badge badge-drawn badge-big"', self._html("/paddock/manufacturers/1"))

    def test_search_leads_to_the_paddock(self):
        rows = json.loads(self._html("/search.json"))
        found = {(r["k"], r["n"]): r["u"] for r in rows}
        self.assertEqual(found[("Driver", "Ada")], "/paddock/drivers/1")
        self.assertEqual(found[("Constructor", "Alpha")], "/paddock/constructors/1")
        self.assertEqual(found[("Manufacturer", "Power")], "/paddock/manufacturers/1")
        self.assertEqual(found[("Staff", "Cara Boss")], "/paddock/ceos/1")
        self.assertEqual(found[("Staff", "Dev Wrench")], "/paddock/directors/2")
        self.assertEqual(found[("Circuit", "Track")], "/paddock/circuits/1")


class TestTheWorkshop(SeasonEntryWorld):
    """The working side of 2.0: every form rebuilt by hand, posting to the
    handlers 1.6 already had. What a form saves is tested where its handler
    is; here, that the pages hold together."""

    def test_the_overview_links_every_lane_and_the_record_every_list(self):
        html = self._html("/race-control")
        self.assertIn('aria-label="Race control"', html)
        self.assertIn('href="/race-control/seasons/formula-x/5"', html, "a running season opens its desk")
        for href in ("/race-control/seasons", "/race-control/market", "/race-control/newsdesk", "/race-control/record",
                     "/race-control/bulk", "/race-control/health", "/race-control/export", "/race-control/settings"):
            self.assertIn('href="%s"' % href, html, href)
        self.assertIn('href="/race-control/seasons/formula-x/1"', self._html("/race-control/seasons"))
        record = self._html("/race-control/record")
        for href in ("/race-control/drivers", "/race-control/constructors", "/race-control/circuits", "/race-control/staff",
                     "/race-control/manufacturers", "/race-control/championships", "/race-control/rounds"):
            self.assertIn('href="%s"' % href, record, href)

    def test_a_constructor_lists_its_seasons_and_each_opens_its_entry(self):
        html = self._html("/race-control/constructors/1/edit")
        self.assertIn('action="/race-control/constructors/1/edit"', html)
        self.assertIn('enctype="multipart/form-data"', html)
        for tid in (1, 2):
            self.assertIn('href="/race-control/entries/%d/edit"' % tid, html)
        self.assertIn('href="/race-control/entries/new?franchise_id=1"', html)
        self.assertIn('action="/race-control/constructors/1/delete"', html)

    def test_the_constructors_list_finds_by_any_name_raced_under(self):
        """The find box reads the whole row, so a row carries, unseen, every
        name the constructor raced under, whose engines it ran and its country."""
        html = self._html("/race-control/constructors")
        self.assertIn('data-filter="#rows &gt; tr"', html)
        self.assertIn('action="/race-control/constructors/add"', html)
        self.assertIn('href="/race-control/constructors/1/edit"', html)
        row = html.split('href="/race-control/constructors/1/edit"', 1)[1].split("</tr>", 1)[0]
        self.assertIn("Formula X 1 to 2", row)
        self.assertIn("Power", row)

    def test_the_constructors_list_can_show_only_the_running_grid(self):
        html = self._html("/race-control/constructors?grid=1")
        self.assertIn("On the grid now</h2>", html)
        body = html.split('id="rows"', 1)[1].split("</tbody>", 1)[0]
        with ifma_app.app.test_request_context():
            running = {r["franchise_id"] for r in self.db.execute(
                "SELECT te.franchise_id FROM team_entry te JOIN season s ON s.id = te.season_id "
                "WHERE s.is_completed = 0")}
        self.assertEqual(body.count("<tr>"), len(running))

    def test_a_wrong_address_is_said_in_the_new_frame(self):
        r = self.client.get("/no/such/page")
        self.assertEqual(r.status_code, 404)
        self.assertIn(b'class="mast"', r.data)
        self.assertIn(b"That page is not here", r.data)


class TestTheSharedPieces(SeasonEntryWorld):
    """Built once, in the new look, for every page (plan 4C, merged)."""

    def test_a_delete_asks_in_the_apps_own_sheet(self):
        html = self._html("/race-control/drivers/1/edit")
        self.assertIn('data-confirm="Delete Ada?', html)
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "static", "fw", "fw.js"), encoding="utf-8") as f:
            js = f.read()
        self.assertIn("ask.showModal()", js)

    def test_the_tab_says_forza_world(self):
        self.assertIn("<title>Drivers · Race control · Forza World</title>", self._html("/race-control/drivers"))


class TestRegisteringASeasonEntry(SeasonEntryWorld):
    """A new season entry starts from its lineage."""

    BASE = {"franchise_id": "2", "season_id": "2", "team_name": "Beta Racing",
            "manufacturer_id": "2"}

    def test_from_a_season_it_first_asks_whose_season(self):
        html = self._html("/race-control/entries/new?season_id=2&back=/formula-x/season2")
        self.assertIn("Enter a constructor", html)
        # Beta raced the season before and is not in this one: it leads.
        self.assertIn('href="/race-control/entries/new?franchise_id=2&amp;season_id=2&amp;back=/formula-x/season2"', html)
        returning = html[html.index("Raced season 1</h2>"):html.index("Every other constructor")]
        self.assertIn("Beta", returning)
        self.assertNotIn("Dormant", returning)
        # Alpha is already in it: shown as done, not offered again.
        self.assertNotIn("franchise_id=1&amp;season_id=2", html)
        self.assertIn("Already entered", html)

    def test_the_form_opens_on_what_the_lineage_carried(self):
        html = self._html("/race-control/entries/new?franchise_id=2&season_id=2")
        self.assertIn('<input type="hidden" name="franchise_id" value="2">', html)
        self.assertIn('<option value="2" selected>Season 2, Year 1</option>', html)
        self.assertIn('name="team_name" value="Beta Racing"', html)
        self.assertIn('<option value="2" selected>Thrust</option>', html)
        # A livery it really has is carried. It is data, not a placeholder.
        self.assertIn('name="color_primary" value="#112233"', html)
        self.assertIn("Opened on what it raced with in Formula X season 1", html)

    def test_nothing_is_invented_for_a_lineage_with_no_livery(self):
        html = self._html("/race-control/entries/new?franchise_id=3")     # Dormant: nothing to carry
        for key in ("color_primary", "color_secondary", "color_accent"):
            self.assertIn('name="%s" value=""' % key, html)
        self.assertIn('name="team_name" value="Dormant"', html)
        self.assertIn("first season on record", html)

    def test_the_colour_pickers_send_nothing(self):
        """A colour input can never be empty, so it must not have a name:
        the old form's pickers are how pink, violet and cyan were stored
        as every new team's livery."""
        import re
        html = self._html("/race-control/entries/new?franchise_id=3")
        pickers = re.findall(r'<input type="color"[^>]*>', html)
        self.assertEqual(len(pickers), 3)
        for p in pickers:
            self.assertNotIn("name=", p)

    def test_seasons_already_entered_are_not_offered(self):
        html = self._html("/race-control/entries/new?franchise_id=2")
        form = html[html.index('name="season_id"'):html.index("</select>", html.index('name="season_id"'))]
        self.assertNotIn(">Season 1, Year 1<", form, "Beta is in FX S1 already")
        self.assertIn(">Season 5, Year 1 (running)<", form)
        self.assertIn('<optgroup label="Formula S">', form)

    def test_asking_for_a_season_it_is_already_in_opens_that_entry(self):
        r = self.client.get("/race-control/entries/new?franchise_id=1&season_id=1")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/teams/1"))

    def test_unknown_ids_fall_back_to_choosing(self):
        self.assertIn("Enter a constructor", self._html("/race-control/entries/new?franchise_id=999&season_id=999"))

    def test_registering_stores_no_colour_nobody_chose(self):
        r = self.client.post("/race-control/entries/add", data=dict(self.BASE, color_primary="", color_secondary="  "))
        self.assertEqual(r.status_code, 302)
        row = self.db.execute("SELECT * FROM team_entry WHERE franchise_id = 2 AND season_id = 2").fetchone()
        self.assertEqual((row["color_primary"], row["color_secondary"], row["color_accent"]),
                         (None, None, None))
        self.assertEqual(row["current_budget"], 0)

    def test_posting_the_form_as_it_opened_stores_only_what_was_carried(self):
        import re
        html = self._html("/race-control/entries/new?franchise_id=3&season_id=3")
        data = {"franchise_id": "3", "season_id": "3", "manufacturer_id": "1"}
        for name, value in re.findall(r'<input[^>]*type="(?:text|number)"[^>]*name="([a-z_]+)"[^>]*value="([^"]*)"', html):
            data[name] = value
        self.client.post("/race-control/entries/add", data=data)
        row = self.db.execute("SELECT * FROM team_entry WHERE franchise_id = 3").fetchone()
        self.assertIsNotNone(row)
        self.assertEqual((row["color_primary"], row["color_secondary"], row["color_accent"]),
                         (None, None, None))

    def test_a_chosen_colour_and_the_car_are_stored(self):
        self.client.post("/race-control/entries/add", data=dict(
            self.BASE, color_primary="#abcdef", car_model="BR2", engine_model="T-2",
            entry_name="Beta", current_budget="5000000", wcc_position="3"))
        row = self.db.execute("SELECT * FROM team_entry WHERE franchise_id = 2 AND season_id = 2").fetchone()
        self.assertEqual((row["color_primary"], row["color_secondary"]), ("#abcdef", None))
        self.assertEqual((row["car_model"], row["engine_model"], row["entry_name"]), ("BR2", "T-2", "Beta"))
        self.assertEqual((row["current_budget"], row["wcc_position"]), (5000000, 3))

    def test_it_lands_on_the_new_entry(self):
        r = self.client.post("/race-control/entries/add", data=self.BASE)
        new = self.db.execute("SELECT id FROM team_entry WHERE franchise_id = 2 AND season_id = 2").fetchone()["id"]
        self.assertTrue(r.headers["Location"].endswith("/teams/%d" % new), r.headers["Location"])

    def test_it_returns_to_where_it_was_opened_from(self):
        r = self.client.post("/race-control/entries/add", data=dict(self.BASE, back="/formula-x/season2"))
        self.assertTrue(r.headers["Location"].endswith("/formula-x/season2"))

    def test_a_return_address_off_the_app_is_not_followed(self):
        for i, bad in enumerate(("//evil.example/x", "https://evil.example/x",
                                 "javascript:alert(1)", "/\\evil.example")):
            self.db.execute("DELETE FROM team_entry WHERE franchise_id = 2 AND season_id = 2")
            self.db.commit()
            r = self.client.post("/race-control/entries/add", data=dict(self.BASE, back=bad))
            self.assertRegex(r.headers["Location"], r"/teams/\d+$", bad)
            self.assertNotIn(bad, self._html("/race-control/entries/new?franchise_id=3&back=" + bad))

    def test_register_and_enter_another_goes_back_to_choosing(self):
        r = self.client.post("/race-control/entries/add", data=dict(self.BASE, again="1", back="/formula-x/season2"))
        loc = r.headers["Location"]
        self.assertIn("/race-control/entries/new?season_id=2", loc)
        self.assertIn("back=/formula-x/season2", loc.replace("%2F", "/"))

    def test_a_second_entry_in_one_season_is_refused_and_keeps_the_form(self):
        before = self._count()
        r = self.client.post("/race-control/entries/add", data={
            "franchise_id": "1", "season_id": "1", "team_name": "Alpha Typed", "manufacturer_id": "1"})
        self.assertEqual(r.status_code, 200, "refused in place, not sent to a list")
        self.assertEqual(self._count(), before)
        html = r.get_data(as_text=True)
        self.assertIn("Alpha already has an entry in Formula X season 1", html)
        self.assertIn('name="team_name" value="Alpha Typed"', html)

    def test_a_missing_field_keeps_what_was_typed(self):
        before = self._count()
        r = self.client.post("/race-control/entries/add", data={
            "franchise_id": "2", "season_id": "2", "team_name": "Beta Typed", "car_model": "BR9"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self._count(), before)
        html = r.get_data(as_text=True)
        self.assertIn("needs a season, a name and a manufacturer", html)
        self.assertIn('name="team_name" value="Beta Typed"', html)
        self.assertIn('name="car_model" value="BR9"', html)

    def test_no_lineage_means_back_to_choosing(self):
        r = self.client.post("/race-control/entries/add", data={"season_id": "2", "team_name": "Nobody"})
        self.assertEqual(r.status_code, 302)
        self.assertIn("/race-control/entries/new", r.headers["Location"])

    def test_a_finished_season_can_be_filled_in(self):
        """This is a history: an entry missing from a season years ago has
        to be addable, so finished seasons are on offer."""
        self.client.post("/race-control/entries/add", data=self.BASE)     # FX S2 is completed
        self.assertIsNotNone(self.db.execute(
            "SELECT 1 FROM team_entry WHERE franchise_id = 2 AND season_id = 2").fetchone())


class TestEditingASeasonEntry(SeasonEntryWorld):

    def _own_values(self, teid):
        """The edit form's own fields, as a browser would post them back."""
        import re
        html = self._html("/race-control/entries/%d/edit" % teid)
        data = {}
        for name, value in re.findall(r'<input[^>]*type="(?:text|number)"[^>]*name="([a-z_]+)"[^>]*value="([^"]*)"', html):
            data[name] = value
        for name in ("franchise_id", "manufacturer_id"):
            sel = html[html.index('name="%s"' % name):]
            data[name] = re.search(r'<option value="(\d+)" selected', sel).group(1)
        return data

    def test_it_says_what_it_edits(self):
        html = self._html("/race-control/entries/1/edit")
        self.assertIn("<title>Edit Alpha GP, Formula X, season 1 · Race control · Forza World</title>", html)
        self.assertIn("Save the entry", html)
        self.assertNotIn("Edit team entry", html)
        self.assertIn('href="/race-control/constructors/1/edit#seasons">Alpha</a>', html)
        self.assertIn("One season of Alpha", html)
        self.assertIn("Entered as", html, "the run of seasons it belongs to")

    def test_saving_the_form_unchanged_changes_nothing(self):
        for teid in (1, 5):
            before = tuple(self._entry(teid))
            r = self.client.post("/race-control/entries/%d/edit" % teid, data=self._own_values(teid))
            self.assertEqual(r.status_code, 302)
            self.assertEqual(tuple(self._entry(teid)), before)
        self.assertIsNone(self._entry(1)["color_primary"], "an unset livery stays unset")

    def test_it_returns_to_where_it_was_opened_from(self):
        html = self._html("/race-control/entries/1/edit?back=/franchises/1%3Frow%3D1")
        self.assertIn('name="back" value="/franchises/1?row=1"', html)
        r = self.client.post("/race-control/entries/1/edit", data=dict(self._own_values(1), back="/franchises/1?row=1"))
        self.assertTrue(r.headers["Location"].endswith("/franchises/1?row=1"))
        r = self.client.post("/race-control/entries/1/edit", data=self._own_values(1))
        self.assertTrue(r.headers["Location"].endswith("/teams/1"))

    def test_moving_to_a_lineage_already_in_that_season_is_refused(self):
        """Used to be a bare error page."""
        before = tuple(self._entry(5))
        r = self.client.post("/race-control/entries/5/edit", data=dict(self._own_values(5), franchise_id="1"))
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/race-control/entries/5/edit"))
        self.assertEqual(tuple(self._entry(5)), before)

    def test_moving_an_entry_recounts_both_lineages(self):
        ifma_app.recompute_constructor_stats(franchise_ids=(1, 3))
        self.db.commit()
        self.assertEqual(self.db.execute("SELECT stat_total_wins FROM franchise WHERE id = 1").fetchone()[0], 1)
        self.client.post("/race-control/entries/1/edit", data=dict(self._own_values(1), franchise_id="3"))
        wins = dict(self.db.execute("SELECT id, stat_total_wins FROM franchise").fetchall())
        self.assertEqual((wins[1], wins[3]), (0, 1))

    def test_changing_the_engine_supplier_recounts_both_makers(self):
        ifma_app.recompute_constructor_stats(manufacturer_ids=(1, 2))
        self.db.commit()
        wins = lambda: dict(self.db.execute("SELECT id, stat_total_wins FROM manufacturer").fetchall())
        self.assertEqual((wins()[1], wins()[2]), (1, 0), "Alpha's win was on Power engines")
        self.client.post("/race-control/entries/1/edit", data=dict(self._own_values(1), manufacturer_id="2"))
        self.assertEqual((wins()[1], wins()[2]), (0, 1))

    def test_the_budget_cannot_be_blanked_on_an_existing_entry(self):
        import re
        edit_form = self._html("/race-control/entries/1/edit")
        new_form = self._html("/race-control/entries/new?franchise_id=3")
        budget = lambda html: re.search(r'<input[^>]*name="current_budget"[^>]*>', html, re.S).group(0)
        # With the money rules off the field travels unseen, holding what is stored.
        self.assertIn('type="hidden"', budget(edit_form))
        self.assertNotIn('value=""', budget(edit_form))
        self.assertIn('value=""', budget(new_form), "a new entry may leave it blank")
        self.db.execute("INSERT OR REPLACE INTO app_setting (key, value) VALUES ('money_on', '1')")
        self.db.commit()
        self.assertIn("required", budget(self._html("/race-control/entries/1/edit")))
        self.assertNotIn("required", budget(self._html("/race-control/entries/new?franchise_id=3")))

    def test_an_entry_with_a_line_up_says_why_it_cannot_go(self):
        html = self._html("/race-control/entries/1/edit")
        self.assertIn("It cannot be deleted while it still has 2 contracts, 1 result.", html)
        self.assertNotIn('action="/race-control/entries/1/delete"', html)
        r = self.client.post("/race-control/entries/1/delete")
        self.assertTrue(r.headers["Location"].endswith("/race-control/entries/1/edit"), "refused: stay on the form")
        self.assertIsNotNone(self._entry(1))

    def test_an_empty_entry_is_deleted_and_lands_on_its_lineage(self):
        self.assertIn('action="/race-control/entries/5/delete"', self._html("/race-control/entries/5/edit"))
        r = self.client.post("/race-control/entries/5/delete", follow_redirects=False)
        self.assertTrue(r.headers["Location"].endswith("/franchises/2"), r.headers["Location"])
        self.assertIsNone(self._entry(5))
        html = self._html("/franchises/2")
        self.assertIn("Season entry &#39;Beta Racing&#39; deleted.", html)
        self.assertNotIn("team_entry", html)


class TestTheLedgerGrantsItsOwnLoans(SeasonEntryWorld):

    def test_the_form_offers_running_seasons_only(self):
        html = self._html("/race-control/loans")
        self.assertNotIn("Grant via Teams", html)
        self.assertIn('action="/race-control/loans/grant"', html)
        self.assertIn('<option value="3">Alpha, Formula X season 5', html)
        self.assertIn('<option value="4">Alpha Junior, Formula S season 1', html)
        self.assertNotIn('<option value="1">', html)

    def test_with_nothing_running_it_says_so(self):
        self.db.execute("UPDATE season SET is_completed = 1")
        self.db.commit()
        html = self._html("/race-control/loans")
        self.assertIn("No season is running, so nobody can borrow", html)
        self.assertNotIn('action="/race-control/loans/grant"', html)

    def test_granting_returns_to_the_ledger_and_names_the_season(self):
        r = self.client.post("/race-control/loans/grant", data={"team_entry_id": "3", "amount": "2500"})
        self.assertTrue(r.headers["Location"].endswith("/race-control/loans"))
        self.assertEqual(self._entry(3)["current_budget"], 2500)
        html = self._html("/race-control/loans")
        row = html.split('id="h-list"', 1)[1]
        self.assertIn(">Alpha</a>", row)
        self.assertIn("Formula X season 5", row)

    def test_a_finished_season_is_refused_here_as_on_its_own_page(self):
        self.client.post("/race-control/loans/grant", data={"team_entry_id": "1", "amount": "2500"})
        self.assertEqual(self._count("loan"), 0)

    def test_nobody_chosen_is_not_an_error(self):
        r = self.client.post("/race-control/loans/grant", data={"amount": "2500"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self._count("loan"), 0)


class TestCarryingTheGrid(SeasonEntryWorld):
    """A new season is mostly last season's grid again, so one form enters
    it whole: every ticked constructor, every ticked driver, one save.

    On top of SeasonEntryWorld: Formula X season 6 (id 5), new and empty.
    The season before it is S5 (id 3), where Alpha (entry 3, team entry
    'Alpha Works', 5,000,000 and one strike, livery #aa0000) ran Ada and
    Bo, and Beta (entry 6) ran Cy.
    """

    def setUp(self):
        super().setUp()
        db = self.db
        db.execute("INSERT INTO season (id, era_id, year_id, season_number, is_completed) "
                   "VALUES (5, 1, 1, 6, 0)")
        db.execute("UPDATE team_entry SET entry_name = 'Alpha Works', current_budget = 5000000, "
                   "strikes = 1, color_primary = '#aa0000', car_model = 'A5', engine_model = 'P5', "
                   "logo_image = 'team_only_s5.png' WHERE id = 3")
        db.execute("UPDATE contract SET role = 'Lead', race_number = 7, salary = 1000, "
                   "duration_years = 3 WHERE team_entry_id = 3 AND driver_id = 1")
        db.execute("UPDATE contract SET role = 'Second', race_number = 8 "
                   "WHERE team_entry_id = 3 AND driver_id = 2")
        db.execute("INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, team_name) "
                   "VALUES (6, 2, 3, 2, 'Beta Racing')")
        db.execute("INSERT INTO driver (id, full_name) VALUES (3, 'Cy')")
        db.execute("INSERT INTO contract (driver_id, team_entry_id, priority_order, role) "
                   "VALUES (3, 6, 1, 'Lead')")
        db.commit()
        ifma_app.invalidate_standings()
        self.cid = {r["driver_id"]: r["id"] for r in db.execute(
            "SELECT c.id, c.driver_id FROM contract c JOIN team_entry te ON te.id = c.team_entry_id "
            "WHERE te.season_id = 3")}

    URL = "/race-control/seasons/formula-x/6/carry"

    def _form(self, **over):
        """What the form posts if nothing on it is touched."""
        data = MultiDict([("enter", "1"), ("enter", "2"),
                          ("name_1", "Alpha"), ("manufacturer_1", "1"), ("budget_1", "5000000.0"),
                          ("name_2", "Beta Racing"), ("manufacturer_2", "2"), ("budget_2", "0.0")]
                         + [("sign", str(c)) for c in self.cid.values()])
        for k, v in over.items():
            data.poplist(k)
            for item in (v if isinstance(v, (list, tuple)) else [v]):
                data.add(k, item)
        return data

    def _new(self, fid):
        return self.db.execute("SELECT * FROM team_entry WHERE season_id = 5 AND franchise_id = ?",
                               (fid,)).fetchone()

    def _signed(self):
        return {r["driver_id"]: r for r in self.db.execute(
            "SELECT c.* FROM contract c JOIN team_entry te ON te.id = c.team_entry_id "
            "WHERE te.season_id = 5")}

    # -- the form -------------------------------------------------------

    def test_the_form_opens_on_last_seasons_grid(self):
        import re
        html = self._html(self.URL)
        self.assertIn('name="name_1" value="Alpha"', html)
        self.assertIn('name="name_2" value="Beta Racing"', html)
        self.assertIn('name="budget_1" value="5000000"', html)
        self.assertIn("Season 5 is still running", html, "said, because the figures are not final")
        self.assertIn("1 strike carried", html)
        self.assertIn('placeholder="Last: A5"', html)
        self.assertRegex(html, r'name="manufacturer_2".*?<option value="2" selected>Thrust</option>'.replace(".*?", r"[\s\S]*?"))
        ticked = re.findall(r'<input type="checkbox" name="sign" value="(\d+)" checked\s*>', html)
        self.assertEqual(sorted(map(int, ticked)), sorted(self.cid.values()))
        self.assertEqual(len(re.findall(r'name="enter" value="\d+" checked', html)), 2)

    def test_it_carries_the_seat_names_and_not_a_substitution(self):
        """Sam, on stage 7: a team that names its seats #1 and #2 keeps them
        next season; a substitution was for its rounds, so the carried
        contract takes its seat's name again."""
        self.db.execute("UPDATE team_entry SET numbered_seats = 1 WHERE id = 3")
        self.db.execute("UPDATE contract SET role = 'Substitution' WHERE id = ?", (self.cid[2],))
        self.db.commit()
        self.client.post("/race-control/seasons/5/carry", data=self._form())
        self.assertEqual(self._new(1)["numbered_seats"], 1)
        self.assertIsNone(self._new(2)["numbered_seats"])
        self.assertEqual(self._signed()[2]["role"], "Second")
        self.assertEqual(self._signed()[1]["role"], "Lead")

    def test_untouched_it_carries_every_constructor_and_driver(self):
        r = self.client.post("/race-control/seasons/5/carry", data=self._form())
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/formula-x/season6"), r.headers["Location"])
        self.assertIsNotNone(self._new(1))
        self.assertIsNotNone(self._new(2))
        self.assertEqual(sorted(self._signed()), [1, 2, 3])
        html = self._html("/formula-x/season6")
        self.assertIn("Grid carried into Formula X season 6: 2 constructors entered, 3 drivers signed.", html)

    def test_what_runs_on_is_carried_and_what_is_new_is_not(self):
        self.client.post("/race-control/seasons/5/carry", data=self._form(car_1="A6", engine_1=""))
        e = self._new(1)
        # Runs on from season to season: the team entry, the money, the
        # strikes, the livery.
        self.assertEqual((e["entry_name"], e["current_budget"], e["strikes"], e["color_primary"]),
                         ("Alpha Works", 5000000, 1, "#aa0000"))
        # Named afresh each season - never last year's by default.
        self.assertEqual((e["car_model"], e["engine_model"]), ("A6", None))
        # A season's own logo is a file; it is not shared between two rows.
        self.assertIsNone(e["logo_image"])
        self.assertIsNone(e["wcc_position"])

    def test_a_contract_is_carried_as_the_same_deal(self):
        self.client.post("/race-control/seasons/5/carry", data=self._form())
        ada = self._signed()[1]
        self.assertEqual((ada["role"], ada["priority_order"], ada["race_number"],
                          ada["salary"], ada["duration_years"]), ("Lead", 1, 7, 1000, 3))
        self.assertEqual(ada["team_entry_id"], self._new(1)["id"])
        self.assertEqual(self._signed()[3]["team_entry_id"], self._new(2)["id"])

    def test_an_unticked_constructor_stays_out_with_its_line_up(self):
        self.client.post("/race-control/seasons/5/carry", data=self._form(enter="1"))
        self.assertIsNotNone(self._new(1))
        self.assertIsNone(self._new(2))
        self.assertEqual(sorted(self._signed()), [1, 2], "Cy is ticked, but his constructor is not")

    def test_an_unticked_driver_is_not_signed(self):
        self.client.post("/race-control/seasons/5/carry", data=self._form(sign=[str(self.cid[1]), str(self.cid[3])]))
        self.assertEqual(sorted(self._signed()), [1, 3])

    def test_a_new_name_starts_a_new_team_entry(self):
        self.client.post("/race-control/seasons/5/carry", data=self._form(name_1="Alpha Reborn"))
        e = self._new(1)
        self.assertEqual((e["team_name"], e["entry_name"]), ("Alpha Reborn", None))

    def test_the_budget_can_be_changed_on_the_way(self):
        self.client.post("/race-control/seasons/5/carry", data=self._form(budget_1="750", budget_2=""))
        self.assertEqual((self._new(1)["current_budget"], self._new(2)["current_budget"]), (750, 0))

    # -- who is ticked to begin with ------------------------------------

    def test_a_retired_driver_starts_unticked_and_says_why(self):
        self.db.execute("UPDATE driver SET status = 'retired' WHERE id = 2")
        self.db.commit()
        html = self._html(self.URL)
        self.assertIn('name="sign" value="%d">' % self.cid[2], html)
        self.assertIn(". retired</span>", html)
        # It is a default, not a rule: ticked again, he is signed.
        self.client.post("/race-control/seasons/5/carry", data=self._form())
        self.assertIn(2, self._signed())

    def test_a_banned_driver_starts_unticked_and_says_why(self):
        set_rule(self.db, 3, "penalty_points", "Yes")
        set_rule(self.db, 3, "penalty_threshold", "5")
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, finish_position, "
                        "status, penalty_pts) VALUES (3, 1, 3, 1, 'classified', 6)")
        self.db.commit()
        ifma_app.invalidate_standings()
        html = self._html(self.URL)
        self.assertRegex(html, r'name="sign" value="%d"( disabled)?>' % self.cid[1])
        self.assertIn("banned from this season", html)
        self.assertRegex(html, r'name="sign" value="%d" checked' % self.cid[2])

    def test_a_driver_already_signed_this_season_is_not_signed_twice(self):
        # Beta is entered by hand first, and takes Ada with it.
        self.db.execute("INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, team_name) "
                        "VALUES (7, 2, 5, 2, 'Beta Racing')")
        self.db.execute("INSERT INTO contract (driver_id, team_entry_id, priority_order) VALUES (1, 7, 1)")
        self.db.commit()
        html = self._html(self.URL)
        self.assertIn("already signed for Beta Racing", html)
        self.assertIn('name="sign" value="%d" disabled>' % self.cid[1], html)
        self.assertNotIn('name="name_2"', html, "Beta is in the season already, so it is not offered")
        self.assertIn("so not offered again: Beta", html)
        # Sent anyway, he still holds one contract.
        self.client.post("/race-control/seasons/5/carry", data=self._form())
        n = self.db.execute("SELECT COUNT(*) FROM contract c JOIN team_entry te ON te.id = c.team_entry_id "
                            "WHERE te.season_id = 5 AND c.driver_id = 1").fetchone()[0]
        self.assertEqual(n, 1)
        self.assertEqual(self.db.execute(
            "SELECT COUNT(*) FROM team_entry WHERE season_id = 5 AND franchise_id = 2").fetchone()[0], 1)

    # -- refusals -------------------------------------------------------

    def test_nothing_ticked_carries_nothing(self):
        r = self.client.post("/race-control/seasons/5/carry", data=self._form(enter=[]))
        self.assertTrue(r.headers["Location"].endswith(self.URL))
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM team_entry WHERE season_id = 5").fetchone()[0], 0)

    def test_a_missing_name_carries_nothing_and_keeps_what_was_typed(self):
        r = self.client.post("/race-control/seasons/5/carry", data=self._form(name_2="  ", car_1="A6", enter=["1", "2"],
                                                               sign=[str(self.cid[1])]))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM team_entry WHERE season_id = 5").fetchone()[0], 0,
                         "all or nothing")
        html = r.get_data(as_text=True)
        self.assertIn("Beta still needs a name and a manufacturer", html)
        self.assertIn('name="car_1" value="A6"', html)
        self.assertIn('name="sign" value="%d">' % self.cid[2], html, "an unticked driver stays unticked")

    def test_one_bad_row_carries_nothing(self):
        r = self.client.post("/race-control/seasons/5/carry", data=self._form(manufacturer_2="999"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM team_entry WHERE season_id = 5").fetchone()[0], 0)
        self.assertEqual(self._signed(), {})

    def test_only_last_seasons_constructors_can_be_carried(self):
        # Dormant never raced; its id in the form is not a way in.
        data = self._form(enter="3")
        data.add("name_3", "Dormant"); data.add("manufacturer_3", "1")
        self.client.post("/race-control/seasons/5/carry", data=data)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM team_entry WHERE season_id = 5").fetchone()[0], 0)

    def test_carrying_twice_does_not_double_the_grid(self):
        self.client.post("/race-control/seasons/5/carry", data=self._form())
        self.client.post("/race-control/seasons/5/carry", data=self._form())
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM team_entry WHERE season_id = 5").fetchone()[0], 2)
        self.assertEqual(len(self._signed()), 3)

    def test_a_first_season_has_nothing_to_carry(self):
        html = self._html("/race-control/seasons/formula-x/1/carry")
        self.assertIn("no grid before it to carry", html)
        self.assertNotIn('name="enter"', html)
        r = self.client.post("/race-control/seasons/1/carry", data=self._form())
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM team_entry WHERE season_id = 1").fetchone()[0], 2)

    def test_an_address_with_no_season_is_not_found(self):
        self.assertEqual(self.client.get("/race-control/seasons/formula-x/99/carry").status_code, 404)

    # -- the ways in ----------------------------------------------------

    # -- the single form carries the same things ------------------------

    def test_entering_one_constructor_carries_its_money_too(self):
        html = self._html("/race-control/entries/new?franchise_id=1&season_id=5")
        self.assertIn('name="current_budget" value="5000000.0"', html)
        self.assertIn('name="strikes" value="1"', html)

    def test_money_is_not_carried_across_series_or_backwards(self):
        # Beta into Formula S: its only entries are in Formula X.
        other = self._html("/race-control/entries/new?franchise_id=2&season_id=4")
        self.assertIn('name="current_budget" value=""', other)
        self.assertNotIn("are carried from", other)
        # Beta into FX S2, a gap: nearest EARLIER is S1 - carried forwards.
        self.db.execute("UPDATE team_entry SET current_budget = 42 WHERE id = 5")
        self.db.commit()
        self.assertRegex(self._html("/race-control/entries/new?franchise_id=2&season_id=2"), r'name="current_budget" value="42.0"')
        # Dormant has nothing before anything.
        self.assertIn('name="current_budget" value=""', self._html("/race-control/entries/new?franchise_id=3&season_id=5"))

    # -- the season desk, where the offer and the tools of a season are ----

    def test_the_desk_offers_the_grid_until_it_is_in(self):
        """An empty season with a season before it offers that grid whole;
        once it is carried, or where there is no season before, it does not."""
        desk = self._html("/race-control/seasons/formula-x/6")
        self.assertIn('href="/race-control/seasons/formula-x/6/carry">Carry the grid from season 5</a>', desk)
        self.assertIn("The 2 that raced season 5 can be carried in at once", desk)
        self.assertNotIn("/carry", self._html("/race-control/seasons/formula-x/1"),
                         "the first season has no grid before it")
        self.client.post("/race-control/seasons/5/carry", data=self._form())
        after = self._html("/race-control/seasons/formula-x/6")
        self.assertNotIn("/race-control/seasons/formula-x/6/carry", after)
        for tid in self.db.execute("SELECT id FROM team_entry WHERE season_id = 5"):
            self.assertIn('href="/race-control/entries/%d/edit?back=/race-control/seasons/formula-x/6"' % tid["id"], after)

    def test_the_offer_ends_with_the_first_result_and_a_finished_season_has_none(self):
        db = self.db
        db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) VALUES (60, 5, 1, 1)")
        db.commit()
        self.assertIn(">Carry the grid from season 5</a>", self._html("/race-control/seasons/formula-x/6"))
        db.execute("INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, team_name) "
                   "VALUES (60, 2, 5, 2, 'Beta Racing')")
        db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, finish_position, status) "
                   "VALUES (60, 1, 60, 1, 'classified')")
        db.commit()
        ifma_app.invalidate_standings()
        self.assertTrue(ifma_app.season_has_raced(5))
        self.assertNotIn("Carry the grid from", self._html("/race-control/seasons/formula-x/6"))
        self.assertNotIn("Carry the grid from", self._html("/race-control/seasons/formula-x/2"),
                         "a finished season is a record")

    def test_the_desk_has_every_tool_of_the_season(self):
        desk = self._html("/race-control/seasons/formula-x/6")
        for href in ('href="/race-control/seasons/formula-x/6/results"', 'href="/race-control/seasons/5/edit"',
                     'href="/race-control/entries/new?season_id=5&amp;back=/race-control/seasons/formula-x/6"',
                     'href="/race-control/seasons/formula-x/6/end"'):
            self.assertIn(href, desk, href)
        self.assertIn('action="/race-control/seasons/5/calendar/save"', desk)
        self.assertIn('name="circuit_1"', desk, "an empty row, to add the first round on")
        self.assertIn('action="/race-control/seasons/5/delete"', desk, "empty, so it can be deleted")
        done = self._html("/race-control/seasons/formula-x/2")
        self.assertIn('action="/race-control/seasons/2/reopen"', done)
        self.assertNotIn("/race-control/seasons/formula-x/2/end", done, "a finished season is re-opened, not ended")


class TestPenaltyPointsLastAYear(IsolatedDBTestCase):
    """An era can make penalty points last a year instead of a season.

    The user's rule, 2026-10-05, in their own examples:
      - earned in S19 round 7, it expires in S20 before round 8;
      - earned in S16 round 24 when S17 has only 20 rounds, it expires
        after S17's final round;
      - so a driver can go past the threshold sooner.

    Here: Formula X seasons 16 (24 rounds, done), 17 (20 rounds, done) and
    18 (20 rounds, running), all in one era, banning at 5. Formula S season
    1 (10 rounds) is the other series. Reckless and Clean drive for Alpha.
    """

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        db = self.db
        db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 1', 1)")
        db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        db.execute("INSERT INTO championship (id, name, tier) VALUES (2, 'Formula S', 3)")
        db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'GEN 4')")
        db.execute("INSERT INTO era (id, championship_id, name) VALUES (2, 2, 'Junior')")
        db.execute("INSERT INTO era (id, championship_id, name) VALUES (3, 1, 'GEN 5')")
        for sid, era, num, done in ((1, 1, 16, 1), (2, 1, 17, 1), (3, 1, 18, 0), (4, 2, 1, 1)):
            db.execute("INSERT INTO season (id, era_id, year_id, season_number, is_completed) "
                       "VALUES (?, ?, 1, ?, ?)", (sid, era, num, done))
            set_rule(db, sid, "penalty_points", "Yes")
            set_rule(db, sid, "penalty_threshold", "5")
        db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        db.execute("INSERT INTO circuit (id, name) VALUES (1, 'Track')")
        self.race = {}
        for sid, rounds in ((1, 24), (2, 20), (3, 20), (4, 10)):
            for rnd in range(1, rounds + 1):
                cur = db.execute("INSERT INTO race (season_id, circuit_id, round_number) "
                                 "VALUES (?, 1, ?)", (sid, rnd))
                self.race[(sid, rnd)] = cur.lastrowid
        db.execute("INSERT INTO franchise (id, original_name) VALUES (1, 'Alpha')")
        for sid in (1, 2, 3, 4):
            db.execute("INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
                       "team_name) VALUES (?, 1, ?, 1, 'Alpha')", (sid, sid))
        for did, nm in ((1, "Reckless"), (2, "Clean")):
            db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (did, nm))
            for sid in (1, 2, 3, 4):
                db.execute("INSERT INTO contract (driver_id, team_entry_id, priority_order) "
                           "VALUES (?, ?, ?)", (did, sid, did))
        db.commit()
        self.last_a_year(1)

    # -- helpers ---------------------------------------------------------

    def last_a_year(self, era_id, on=True):
        self.db.execute("UPDATE era SET penalty_rolling = ? WHERE id = ?", (1 if on else 0, era_id))
        self.db.commit()
        ifma_app.invalidate_standings()

    def pen(self, sid, rnd, pts, driver=1):
        """Reckless (or `driver`) is given `pts` in a round. pts=0 is a
        clean finish, which is how a round comes to have been run."""
        self.db.execute(
            "INSERT INTO race_result (race_id, driver_id, team_entry_id, finish_position, "
            "status, penalty_pts) VALUES (?, ?, ?, ?, 'classified', ?)",
            (self.race[(sid, rnd)], driver, sid, driver, pts))
        self.db.commit()
        ifma_app.invalidate_standings()

    def entry(self, sid, driver=1):
        ifma_app.invalidate_standings()
        return ifma_app.penalty_ledger(sid)["drivers"].get(driver)

    def banned(self, sid):
        ifma_app.invalidate_standings()
        return [b["id"] for b in ifma_app.season_bans(sid)]

    def _html(self, url):
        r = self.client.get(url, follow_redirects=True)
        self.assertEqual(r.status_code, 200, url)
        return r.get_data(as_text=True)

    # -- off is how it always worked ------------------------------------

    def test_an_era_without_it_wipes_them_each_season(self):
        self.last_a_year(1, on=False)
        self.pen(2, 7, 4)
        self.pen(3, 7, 1)
        ledger = ifma_app.penalty_ledger(3)
        self.assertFalse(ledger["rolling"])
        self.assertEqual(ledger["drivers"][1]["carried"], [])
        self.assertEqual(ledger["drivers"][1]["live"], 1)
        self.assertEqual(self.banned(3), [], "four last season and one this is not five")

    def test_without_it_a_ban_is_still_the_seasons_own_total(self):
        self.last_a_year(1, on=False)
        self.pen(3, 2, 3)
        self.pen(3, 9, 2)
        bans = ifma_app.season_bans(3)
        self.assertEqual([(b["id"], b["points"]) for b in bans], [(1, 5)])

    # -- the user's two examples ----------------------------------------

    def test_earned_in_round_7_it_still_counts_in_round_7_a_year_on(self):
        self.pen(2, 7, 4)                      # season 17, round 7
        self.pen(3, 7, 1)                      # season 18, round 7
        e = self.entry(3)
        self.assertEqual(e["carried"][0]["until"], 7)
        self.assertEqual(e["reached"], {"round": 7, "points": 5, "carried": 4})
        self.assertEqual(self.banned(3), [1], "past the threshold sooner than the season alone would put him")

    def test_and_is_gone_before_round_8(self):
        self.pen(2, 7, 4)
        self.pen(3, 8, 1)
        self.assertIsNone(self.entry(3)["reached"])
        self.assertEqual(self.banned(3), [])

    def test_a_shorter_next_season_holds_it_to_its_final_round(self):
        self.pen(1, 24, 4)                     # season 16, round 24
        e = self.entry(2)                      # season 17 has 20 rounds
        self.assertEqual(e["carried"][0]["until"], 20, "it expires after the final round, which is 20")
        self.pen(2, 20, 1)
        self.assertEqual(self.banned(2), [1], "still standing in that final round")

    def test_it_never_outlives_the_season_after_its_own(self):
        self.pen(1, 24, 4)
        self.assertIsNone(self.entry(3), "season 16's points are nothing to season 18")
        self.pen(3, 1, 1)
        self.assertEqual(self.entry(3)["carried"], [])
        self.assertEqual(self.banned(3), [])

    def test_a_longer_next_season_does_not_stretch_it(self):
        self.pen(4, 10, 2)                     # Formula S is another series...
        self.pen(2, 20, 4)                     # ...season 17's last round is 20
        self.assertEqual(self.entry(3)["carried"][0]["until"], 20)

    # -- what stands now ------------------------------------------------

    def test_what_stands_follows_the_rounds_as_they_are_run(self):
        self.pen(2, 7, 4)
        self.assertEqual(self.entry(3)["live"], 4, "before a wheel has turned, all of it stands")
        for rnd in range(1, 7):
            self.pen(3, rnd, 0, driver=2)      # rounds 1-6 are run
        e = self.entry(3)
        self.assertTrue(e["carried"][0]["live"])
        self.assertEqual((e["carried_now"], e["live"]), (4, 4), "going into round 7 it still counts")
        self.pen(3, 7, 0, driver=2)            # round 7 is run
        e = self.entry(3)
        self.assertFalse(e["carried"][0]["live"])
        self.assertEqual(e["live"], 0, "going into round 8 it is gone")

    def test_nothing_carried_stands_in_a_finished_season(self):
        self.pen(1, 24, 4)
        e = self.entry(2)                      # season 17 is completed
        self.assertEqual((e["carried_now"], e["live"]), (0, 0))

    def test_a_season_with_no_calendar_yet_does_not_cut_them_short(self):
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number, is_completed) "
                        "VALUES (5, 1, 1, 19, 0)")
        set_rule(self.db, 5, "penalty_points", "Yes")
        self.db.commit()
        self.pen(3, 12, 3)
        e = self.entry(5)
        self.assertEqual((e["carried"][0]["until"], e["live"]), (12, 3))

    # -- a ban is earned, not inherited ----------------------------------

    def test_points_carried_in_ban_nobody_by_themselves(self):
        """A ban is earned at a round where points are GIVEN. It takes a
        lower threshold this season for carried points alone to be at it,
        and even then they wait for an offence."""
        self.pen(2, 9, 4)                      # under season 17's five
        set_rule(self.db, 3, "penalty_threshold", "3")
        self.db.commit()
        self.assertEqual(self.entry(3)["live"], 4)
        self.assertEqual(self.banned(3), [], "four standing, a threshold of three, and no ban")
        self.pen(3, 2, 1)
        self.assertEqual(self.banned(3), [1], "the offence is what bans")

    def test_a_penalty_with_no_points_bans_nobody(self):
        self.pen(2, 9, 4)
        set_rule(self.db, 3, "penalty_threshold", "3")
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, status, penalty) "
                        "VALUES (?, 1, 3, 'classified', 'a warning')", (self.race[(3, 2)],))
        self.db.commit()
        self.assertEqual(self.banned(3), [])

    # -- reaching the threshold wipes the points, when the season ends --

    def test_reaching_it_wipes_the_points_when_that_season_ends(self):
        """The user's rule, 2026-10-05: as in F1 reaching the threshold
        resets the points - "but only after the season in which the
        threshold was reached ends"."""
        self.pen(2, 3, 5)                      # season 17: at the threshold
        self.assertEqual(self.banned(2), [1])
        self.assertIsNone(self.entry(3), "none of them is carried into season 18")
        self.pen(3, 2, 4)
        e = self.entry(3)
        self.assertEqual((e["carried"], e["live"]), ([], 4), "he starts season 18 on nothing")
        self.assertEqual(self.banned(3), [], "so four more is not a ban")

    def test_a_driver_who_stayed_under_it_keeps_his(self):
        self.pen(2, 3, 5)                      # Reckless: wiped
        self.pen(2, 9, 4, driver=2)            # Clean: one short, kept
        self.assertIsNone(self.entry(3, driver=1))
        self.assertEqual(self.entry(3, driver=2)["live"], 4)

    def test_a_wipe_is_not_missed_down_a_run_of_seasons(self):
        """Season 17's ban came from points carried out of season 16. It
        still wipes what he earned in 17."""
        self.pen(1, 24, 4)
        self.pen(2, 20, 1)                     # five standing in 17's last round
        self.assertEqual(self.banned(2), [1])
        self.assertIsNone(self.entry(3))

    # -- each threshold reached is a season out -------------------------

    def test_each_threshold_reached_is_a_season_out(self):
        """"He'll get banned for the exact amount of seasons as the amount
        of reached thresholds." Nothing is wiped mid-season, so the second
        threshold is at twice the first."""
        self.pen(1, 3, 5)
        self.pen(1, 9, 5)                      # ten standing in season 16
        e = self.entry(1)
        self.assertEqual(e["bans"], 2)
        self.assertEqual(e["reached"]["round"], 3)
        self.assertEqual(e["last_reach"], {"round": 9, "points": 10, "carried": 0})
        ban = ifma_app.season_bans(1)[0]
        self.assertEqual((ban["seasons"], ban["misses"]["season_number"]), (2, 17))
        self.assertEqual([s["season_number"] for s in ban["misses_all"]], [17, 18])

    def test_short_of_the_second_threshold_is_one_season(self):
        self.pen(1, 3, 5)
        self.pen(1, 9, 4)                      # nine
        self.assertEqual(self.entry(1)["bans"], 1)
        ifma_app.invalidate_standings()
        self.assertEqual(ifma_app.season_ban_list(3), [], "out of 17, back for 18")

    def test_thresholds_count_what_stands_last_seasons_included(self):
        self.pen(2, 15, 4)                     # carried in, under the threshold
        self.pen(3, 2, 6)                      # ten standing at round 2
        e = self.entry(3)
        self.assertEqual(e["bans"], 2)
        self.assertEqual(e["last_reach"], {"round": 2, "points": 10, "carried": 4})

    def test_expired_points_do_not_count_toward_a_second(self):
        self.pen(2, 7, 4)
        self.pen(3, 3, 1)                      # five standing: one
        self.pen(3, 10, 4)                     # the four have expired: five again, not ten
        e = self.entry(3)
        self.assertEqual((e["points"], e["bans"]), (5, 1))

    def test_a_driver_banned_twice_over_is_listed_once_by_the_nearer_season(self):
        self.pen(1, 3, 10)                     # season 16: out of 17 and 18
        self.pen(2, 3, 5)                      # raced 17 anyway: out of 18 again
        ifma_app.invalidate_standings()
        lst = ifma_app.season_ban_list(3)
        self.assertEqual([(b["id"], b["from_season"]["season_number"], b["serving"]) for b in lst],
                         [(1, 17, 1)])

    def test_without_the_option_a_ban_is_as_long_too(self):
        """A season's ban per threshold is the ban rule, not part of the
        option: an era that wipes points every season counts the same."""
        self.last_a_year(1, on=False)
        self.pen(1, 3, 10)
        ifma_app.invalidate_standings()
        ban = ifma_app.season_bans(1)[0]
        self.assertEqual((ban["seasons"], ban["points"]), (2, 10))
        self.assertEqual([b["id"] for b in ifma_app.season_ban_list(3)], [1])

    def test_the_ban_reports_how_it_was_reached(self):
        self.pen(2, 7, 4)
        self.pen(3, 7, 1)
        ifma_app.invalidate_standings()
        ban = ifma_app.season_bans(3)[0]
        self.assertEqual((ban["points"], ban["at_round"], ban["carried_in"]), (5, 7, 4))
        self.assertEqual(ban["carried_from"]["season_number"], 17)

    # -- what feeds a season --------------------------------------------

    def test_another_championship_never_feeds_it(self):
        self.last_a_year(2)
        self.pen(4, 2, 4)                      # Formula S
        self.assertIsNone(self.entry(3))

    def test_a_season_that_did_not_count_them_hands_nothing_on(self):
        self.pen(2, 7, 4)
        set_rule(self.db, 2, "penalty_points", "No")
        self.db.commit()
        self.assertIsNone(self.entry(3))

    def test_it_only_applies_while_penalty_points_are_counted(self):
        self.pen(2, 7, 4)
        set_rule(self.db, 3, "penalty_points", "No")
        self.db.commit()
        ifma_app.invalidate_standings()
        self.assertFalse(ifma_app.penalty_ledger(3)["rolling"])
        self.assertIsNone(self.entry(3))

    def test_the_season_being_tallied_decides(self):
        """Across an era boundary it is the inheriting season's era that
        says whether last season's points still stand."""
        self.pen(2, 7, 4)
        self.db.execute("UPDATE season SET era_id = 3 WHERE id = 3")
        self.db.commit()
        self.assertIsNone(self.entry(3), "GEN 5 wipes them, whatever GEN 4 did")
        self.last_a_year(1, on=False)
        self.last_a_year(3)
        self.assertEqual(self.entry(3)["live"], 4, "GEN 5 keeps them, whatever GEN 4 did")

    # -- the era's switch ------------------------------------------------

    def test_the_era_form_sets_and_clears_it(self):
        self.last_a_year(1, on=False)
        base = {"name": "GEN 4", "championship_id": "1"}
        self.assertIn('name="penalty_rolling" value="1">', self._html("/race-control/eras/1/edit"))
        self.client.post("/race-control/eras/1/edit", data=dict(base, penalty_rolling="1"))
        self.assertEqual(self.db.execute("SELECT penalty_rolling FROM era WHERE id = 1").fetchone()[0], 1)
        self.assertIn('name="penalty_rolling" value="1" checked>', self._html("/race-control/eras/1/edit"))
        self.client.post("/race-control/eras/1/edit", data=base)
        self.assertEqual(self.db.execute("SELECT penalty_rolling FROM era WHERE id = 1").fetchone()[0], 0)

    def test_it_is_the_eras_alone(self):
        """Not in the rule catalogue, so no season can depart from it; the
        season form says how its era stands and where to change it."""
        self.assertIsNone(self.db.execute(
            "SELECT 1 FROM season_rule WHERE name LIKE '%last a year%'").fetchone())
        html = self._html("/race-control/seasons/3/edit")
        self.assertIn("Penalty points last a year in this era", html)
        self.assertIn('href="/race-control/eras/1/edit">Set it on the era</a>', html)
        self.assertNotIn('name="penalty_rolling"', html)
        self.last_a_year(1, on=False)
        self.assertIn("Penalty points are wiped at the end of each season in this era",
                      self._html("/race-control/seasons/3/edit"))

    # -- the season page ------------------------------------------------

    def test_the_next_seasons_carry_form_sees_the_ban(self):
        """Carrying the grid reads the same ban list, so a driver banned
        by points that lasted a year starts unticked there too."""
        self.pen(2, 7, 4)
        self.pen(3, 7, 1)
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number, is_completed) "
                        "VALUES (5, 1, 1, 19, 0)")
        self.db.commit()
        ifma_app.invalidate_standings()
        self.assertEqual([b["id"] for b in ifma_app.season_ban_list(5)], [1])
        self.assertIn("banned from this season", self._html("/race-control/seasons/formula-x/19/carry"))


# ======================================================================
#  The checks every commit has to pass (check.py runs them with the rest)
#
#  Not tests of one feature: tests of the whole app from the outside, the
#  way the review of 2026-11-15 found what the feature tests had missed.
#  A Settings page that crashed on every save lived for two months beside
#  468 passing tests, because no test opened it and pressed Save.
# ======================================================================
from checks import pages as page_checks          # noqa: E402 - beside the tests it serves


class TestSeasonsAndTime(SeasonEntryWorld):
    """Stage 3 of 3.0 (PLAN.md 4.4, 4.5 and 4.8): a season, a round and the
    Timeline. Each page names the parts the plan lists for it with a
    data-part mark, and these tests hold every part to its page, whatever
    the season has recorded: one with results, one running with nothing
    run, the first of a championship, a cancelled round."""

    SEASON = ("head", "figures", "results", "fight", "constructors", "grid", "arrivals",
              "awards", "stewards", "rules", "calendar", "news")
    ROUND = ("head", "classification", "fastest-lap", "penalties", "after")
    TIMELINE = ("head", "figures", "lanes", "zooms", "now", "champions", "legend", "overviews")
    _missing = staticmethod(TestTheFront._missing)

    def _second_round(self):
        """FX season 1 gets a round 2: Bo wins it, Ada second."""
        db = self.db
        db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) VALUES (10, 1, 1, 2)")
        db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, finish_position, "
                   "status) VALUES (10, 2, 1, 1, 'classified')")
        db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, finish_position, "
                   "status) VALUES (10, 1, 1, 2, 'classified')")
        db.commit()
        ifma_app.invalidate_standings()

    @staticmethod
    def _part(html, part):
        return html.split('data-part="%s"' % part, 1)[1].split("</section>", 1)[0]

    # -- a season (PLAN.md 4.4) --------------------------------------------

    def test_a_season_has_every_planned_part(self):
        for url in ("/championships/formula-x/season/1",   # finished, with a result
                    "/championships/formula-x/season/5",   # running, nothing run
                    "/championships/formula-s/season/1"):  # the first of its championship
            self.assertEqual(self._missing(self._html(url), self.SEASON), [], url)

    def test_the_title_fight_has_a_handle_and_a_table_for_every_round(self):
        self._second_round()
        fight = self._part(self._html("/championships/formula-x/season/1"), "fight")
        self.assertIn('class="fight-handle" type="range" min="0" max="1" step="1" value="1"', fight)
        # Drivers and constructors, after each of the two rounds: the
        # final tables show, the earlier ones wait for the handle.
        self.assertEqual(len(re.findall(r'<tbody data-step="0" hidden>', fight)), 2)
        self.assertEqual(len(re.findall(r'<tbody data-step="1">', fight)), 2)
        self.assertIn("After round 1 of 2", html_unescape(fight))
        self.assertIn("The final table, after round 2", html_unescape(fight))
        # The constructors' table comes first, then the drivers'. After
        # round 1 Ada leads on 25; after round 2 on 43, Bo second on 25.
        first = re.findall(r'<tbody data-step="0" hidden>(.*?)</tbody>', fight, re.S)[1]
        last = re.findall(r'<tbody data-step="1">(.*?)</tbody>', fight, re.S)[1]
        self.assertIn(">25<", first)
        self.assertNotIn(">Bo<", first)
        self.assertLess(last.index(">Ada<"), last.index(">Bo<"))
        self.assertIn(">43<", last)

    def test_a_season_with_nothing_run_says_why_each_piece_is_empty(self):
        html = self._html("/championships/formula-x/season/5")
        self.assertIn("No round of season 5 has a result yet", self._part(html, "fight"))
        self.assertIn("No penalty is recorded in season 5", self._part(html, "stewards"))
        self.assertIn("Running", self._part(html, "head"))

    def test_the_grid_lists_arrivals_and_departures_since_the_season_before(self):
        html = self._html("/championships/formula-x/season/5")
        grid = html.split('data-part="grid"', 1)[1].split('data-part="awards"', 1)[0]
        self.assertIn("Alpha", grid)
        moves = grid.split('data-part="arrivals"', 1)[1]
        self.assertIn("Since season 2", moves)
        # The first season of a championship has nothing to compare with,
        # and says so in the same place.
        first = self._html("/championships/formula-s/season/1")
        first = first.split('data-part="arrivals"', 1)[1].split('data-part="awards"', 1)[0]
        self.assertIn("is the first of Formula S", first)

    def test_a_season_links_to_its_rounds_and_its_neighbours(self):
        self._second_round()
        html = self._html("/championships/formula-x/season/2")
        self.assertIn('rel="prev" href="/championships/formula-x/season/1"', html)
        self.assertIn('rel="next" href="/championships/formula-x/season/5"', html)
        cal = self._part(self._html("/championships/formula-x/season/1"), "calendar")
        self.assertIn('href="/championships/formula-x/season/1/round/2"', cal)

    def test_a_season_and_a_round_not_recorded_are_not_found(self):
        self.assertEqual(self.client.get("/championships/formula-x/season/99").status_code, 404)
        self.assertEqual(self.client.get("/championships/formula-x/season/1/round/9").status_code, 404)
        self.assertEqual(self.client.get("/championships/no-such/season/1").status_code, 404)

    # -- a round (PLAN.md 4.5) -----------------------------------------------

    def test_a_round_has_every_planned_part(self):
        self._second_round()
        self.db.execute("UPDATE race SET is_cancelled = 1 WHERE season_id = 4")
        self.db.commit()
        for url in ("/championships/formula-x/season/1/round/1",   # run, the first
                    "/championships/formula-x/season/1/round/2",   # run, the last
                    "/championships/formula-x/season/5/round/1",   # not run yet
                    "/championships/formula-s/season/1/round/1"):  # cancelled
            self.assertEqual(self._missing(self._html(url), self.ROUND), [], url)

    def test_a_round_shows_the_tables_as_they_stood_after_it(self):
        self._second_round()
        html = self._html("/championships/formula-x/season/1/round/2")
        self.assertIn('rel="prev" href="/championships/formula-x/season/1/round/1"', html)
        after = self._part(html, "after")
        self.assertIn('data-part="after-drivers"', after)
        self.assertIn('data-part="after-constructors"', after)
        self.assertLess(after.index("Ada"), after.index(">Bo<"))
        # Bo was not in the table after round 1, so has no place to move
        # from; nobody moves after the first round.
        self.assertIn("The first round: no place has moved yet",
                      self._html("/championships/formula-x/season/1/round/1"))

    def test_a_round_not_run_or_cancelled_says_so_in_every_panel(self):
        html = self._html("/championships/formula-x/season/5/round/1")
        self.assertIn("has not been run yet", self._part(html, "classification"))
        self.assertIn("No table yet", self._part(html, "after"))
        self.db.execute("UPDATE race SET is_cancelled = 1 WHERE season_id = 4")
        self.db.commit()
        html = self._html("/championships/formula-s/season/1/round/1")
        self.assertIn("was cancelled", self._part(html, "classification"))
        self.assertIn("the round was cancelled", self._part(html, "fastest-lap"))
        self.assertIn("the round was cancelled", self._part(html, "penalties"))

    def test_2_0_addresses_of_a_season_and_a_round_forward(self):
        for old, new in (("/formula-x/season/1", "/championships/formula-x/season/1"),
                         ("/formula-x/season/1/round/1", "/championships/formula-x/season/1/round/1")):
            r = self.client.get(old)
            self.assertEqual(r.status_code, 302, old)
            self.assertTrue(r.headers["Location"].endswith(new), r.headers["Location"])

    # -- the Timeline (PLAN.md 4.8) ------------------------------------------

    def test_the_timeline_has_every_planned_part_in_both_zooms(self):
        for zoom in ("overview", "seasons"):
            html = self._html("/timeline?zoom=" + zoom)
            self.assertEqual(self._missing(html, self.TIMELINE), [], zoom)
            self.assertIn('class="panel tl-panel z-%s"' % zoom, html)
            self.assertIn('<a class="on" href="/timeline?zoom=%s" data-zoom="%s" aria-current="page">'
                          % (zoom, zoom), html)
        # An address with no zoom, or one the page does not have, opens the overview.
        for url in ("/timeline", "/timeline?zoom=sideways"):
            self.assertIn('class="panel tl-panel z-overview"', self._html(url), url)

    def test_a_season_block_opens_its_overview(self):
        html = self._html("/timeline")
        ovs = html.split('data-part="overviews"', 1)[1]
        for sid, slug, n in ((1, "formula-x", 1), (2, "formula-x", 2), (3, "formula-x", 5),
                             (4, "formula-s", 1)):
            self.assertIn('href="/championships/%s/season/%d" data-ov="ov-%d"' % (slug, n, sid), html)
            self.assertIn('<div class="ov" id="ov-%d" hidden>' % sid, ovs)
        one = ovs.split('id="ov-1"', 1)[1].split('<div class="ov"', 1)[0]
        for piece in ("Drivers' champion", "Top three drivers", "Top three constructors",
                      "In the news", "1 of 1 round run", "Open season 1"):
            self.assertIn(piece, html_unescape(one), piece)

    def test_the_seasons_zoom_shows_both_champions_under_each_season(self):
        champs = self._html("/timeline?zoom=seasons").split('data-part="champions"', 1)[1]
        champs = champs.split('data-part="legend"', 1)[0]
        self.assertIn('href="/paddock/drivers/1"', champs, "Ada, drivers' champion of FX S1")
        self.assertIn('href="/paddock/constructors/2"', champs, "Beta, constructors' champion")
        self.assertIn(">Running<", champs, "FX S5 is still running")

    def test_the_switch_narrows_the_timeline_to_one_championship(self):
        html = self._html("/timeline?series=formula-s")
        lanes = html.split('data-part="lanes"', 1)[1].split('data-part="legend"', 1)[0]
        self.assertIn("Formula S", lanes)
        self.assertNotIn('href="/championships/formula-x"', lanes)
        self.client.get("/timeline?series=all")


class TestSeasonsAndTimeEmpty(IsolatedDBTestCase):
    """The same three pages of an empty world: the Timeline keeps every
    piece and says it has nothing to place."""

    def test_an_empty_timeline_keeps_its_pieces(self):
        client = ifma_app.app.test_client()
        r = client.get("/timeline?zoom=seasons")
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        self.assertEqual(TestTheFront._missing(html, ("head", "figures", "lanes", "zooms",
                                                      "legend", "overviews")), [])
        self.assertIn("No season is placed on the years yet", html)
        self.assertIn("No championship is recorded yet", html)


class TestTheHallOfFame(SeasonEntryWorld):
    """Stage 4 of 3.0 (PLAN.md 4.9): the Hall of fame. The one dark room of
    the app; the wall of champions; the records as plaques in four groups,
    drivers and constructors, each with its holder large, the next four
    and the way to its full table; 2.0's champions and leaders tables at
    full size. Every part is marked data-part and named here, with the
    series switch on All and on each championship."""

    HALL = ("head", "wall", "records", "tables", "champions", "leaders")
    GROUPS = ("all-time", "season", "margins", "podiums")
    TABLE = ("head", "index", "table")
    _missing = staticmethod(TestTheFront._missing)

    def _crown(self):
        """Ada wins Formula X season 2 for Alpha GP: both titles to one
        team, a Crown Championship. Season 1 is no crown: Ada won it for
        Alpha, and Beta is recorded first among the constructors."""
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (2, 1, 2, 1, 'classified')")
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (2, 2, 2, 2, 'classified')")
        self.db.commit()
        ifma_app.invalidate_standings()

    @staticmethod
    def _part(html, part):
        return html.split('data-part="%s"' % part, 1)[1].split("</section>", 1)[0]

    @staticmethod
    def _plaque(html, key):
        return html.split('data-record="%s"' % key, 1)[1].split("</article>", 1)[0]

    def test_the_hall_has_every_planned_part(self):
        for url in ("/hall-of-fame?series=all", "/hall-of-fame?series=formula-x",
                    "/hall-of-fame?series=formula-s"):
            html = self._html(url)
            self.assertEqual(self._missing(html, self.HALL), [], url)
            for g in self.GROUPS:
                self.assertIn('data-group="%s"' % g, html, url)

    def test_it_is_the_dark_room_in_day_and_in_night(self):
        for theme in ("day", "night"):
            self.client.set_cookie("fw_theme", theme)
            html = self._html("/hall-of-fame")
            self.assertIn('<html lang="en" data-theme="%s" class="room">' % theme, html)
            self.assertIn('class="room">', self._html("/hall-of-fame/driver-wins"))
        self.assertNotIn('class="room"', self._html("/"), "only the hall is dark")
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "static", "fw", "fw.css"), encoding="utf-8") as f:
            self.assertIn(":root.room, :root.room[data-theme] {", f.read())

    def test_the_door_opens_the_hall_and_2_0_s_records_forward_to_it(self):
        self.assertIn('class="door" href="/hall-of-fame">Hall of fame', self._html("/"))
        r = self.client.get("/formula-x/records")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/hall-of-fame?series=formula-x"))
        html = self._html("/hall-of-fame")
        self.assertIn('class="door on" href="/hall-of-fame" aria-current="true">Hall of fame', html)
        self.assertIn('href="/hall-of-fame/compare">Compare two</a>', html, "Compare beside it")

    # -- the wall of champions (item 2) --------------------------------------

    def test_the_wall_has_a_plaque_for_every_season_and_marks_a_crown(self):
        self._crown()
        wall = self._part(self._html("/hall-of-fame"), "wall")
        for s in ("formula-x", "formula-s"):
            self.assertIn('id="h-wall-%s"' % s, wall)
        self.assertEqual(wall.count('<li class="pq'), 4, "FX 1, 2 and 5, FS 1")
        fx = wall.split('id="h-wall-formula-x"', 1)[1].split('id="h-wall-formula-s"', 1)[0]
        plaques = re.findall(r'<li class="(pq[^"]*)".*?</li>', fx, re.S)
        self.assertEqual(plaques, ["pq", "pq crown", "pq open"])
        s2 = re.findall(r'<li class="pq crown".*?</li>', fx, re.S)[0]
        self.assertIn(">Ada</a>", s2)
        self.assertIn("<span>Alpha GP</span>", s2, "the constructors' champion in its livery")
        self.assertIn(">Crown Championship</a>", s2)
        s1 = re.findall(r'<li class="pq".*?</li>', fx, re.S)[0]
        self.assertIn("<span>Beta Racing</span>", s1)
        self.assertNotIn("Crown Championship", s1)
        self.assertIn("1 Crown Championship", fx)
        self.assertIn("Running. No round run yet.", fx, "season 5 keeps its place, open")

    def test_the_switch_narrows_the_wall_to_one_championship(self):
        wall = self._part(self._html("/hall-of-fame?series=formula-s"), "wall")
        self.assertIn('id="h-wall-formula-s"', wall)
        self.assertNotIn('id="h-wall-formula-x"', wall)

    # -- the records (items 3 to 5 and 7) ------------------------------------

    def test_records_come_in_four_groups_for_drivers_and_constructors(self):
        import fw_data
        html = self._html("/hall-of-fame")
        for key, group, kind, title, _unit, _scope in fw_data.HALL_RECORDS:
            g = html.split('data-group="%s"' % group, 1)[1].split('class="rec-group"', 1)[0]
            self.assertIn('data-record="%s"' % key, g, key)
            self.assertIn(">%s</h4>" % html_escape(title, quote=False).replace("'", "&#39;"),
                          self._plaque(html, key))
        kinds = {kind for _k, _g, kind, *_r in fw_data.HALL_RECORDS}
        self.assertEqual(kinds, {"driver", "constructor"})
        self.assertIn("driver-starts", fw_data.HALL_KEYS, "starts are a record")
        podiums = [k for k, g, *_r in fw_data.HALL_RECORDS if g == "podiums"]
        self.assertEqual(podiums, ["constructor-one-twos", "constructor-doubles",
                                   "constructor-season-one-twos", "constructor-season-doubles"])

    def test_a_plaque_shows_the_holder_large_and_the_way_to_the_full_table(self):
        self._crown()
        self.db.execute("UPDATE driver SET nationality = 'GB' WHERE id = 1")
        self.db.execute("UPDATE contract SET race_number = 7 WHERE driver_id = 1")
        self.db.commit()
        wins = self._plaque(self._html("/hall-of-fame?series=formula-x"), "driver-wins")
        top = wins.split('class="rec-top"', 1)[1].split('class="rec-rest"', 1)[0]
        self.assertIn('class="plate plate-mid"', top, "the number plate")
        self.assertIn("<b>7</b>", top)
        self.assertIn("flag-svg", top, "the flag")
        self.assertIn('<p class="rec-fig"><b>2</b>', top, "the figure: two wins")
        self.assertIn('href="/paddock/drivers/1">Ada</a>', top, "the name")
        self.assertIn('href="/hall-of-fame/driver-wins"', wins)
        self.assertIn("Nobody else yet.", wins, "Bo has no win, so is not on the table")
        teams = self._plaque(self._html("/hall-of-fame?series=formula-x"), "constructor-titles")
        self.assertIn('class="badge badge-drawn badge-mid"', teams, "a constructor holds with its badge")

    def test_the_next_four_follow_the_holder_and_a_level_figure_shares_the_place(self):
        import fw_data
        self._crown()
        with ifma_app.app.test_request_context("/"):
            rows = fw_data.hall_records(None)["driver-starts"]["rows"]
        self.assertEqual([(r["driver"]["full_name"], r["value"], r["place"]) for r in rows],
                         [("Ada", 2, 1), ("Bo", 1, 2)])
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (1, 2, 1, 2, 'classified')")
        self.db.commit()
        ifma_app.invalidate_standings()
        html = self._html("/hall-of-fame")
        starts = self._plaque(html, "driver-starts")
        self.assertIn('class="rec-shared">Shared by 2</span>', starts)
        self.assertIn('<span class="medal g">1</span>', starts.split('class="rec-rest"', 1)[1])

    def test_a_closest_title_is_the_smallest_lead_first(self):
        import fw_data
        self._crown()
        # Bo fifth in season 1: Ada leads him by 25 to 10 there, by 25 to 18 in season 2.
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (1, 2, 1, 5, 'classified')")
        self.db.commit()
        ifma_app.invalidate_standings()
        with ifma_app.app.test_request_context("/"):
            recs = fw_data.hall_records(fw_data.series_by_slug("formula-x"))
        biggest = [(r["season"]["n"], r["value"]) for r in recs["driver-margin"]["rows"]]
        closest = [(r["season"]["n"], r["value"]) for r in recs["driver-closest"]["rows"]]
        self.assertEqual(biggest, [(1, 15), (2, 7)])
        self.assertEqual(closest, [(2, 7), (1, 15)])
        self.assertEqual(recs["driver-closest"]["rows"][0]["second"]["full_name"], "Bo")

    def test_a_figure_that_differs_from_your_own_record_keeps_its_mark(self):
        self.db.execute("INSERT INTO recorded_figure (subject, subject_id, through_season_id, "
                        "figure, value, source) VALUES ('driver', 1, 2, 'wins', 5, 'drivers')")
        self.db.commit()
        ifma_app.invalidate_standings()
        wins = self._plaque(self._html("/hall-of-fame?series=formula-x"), "driver-wins")
        self.assertIn('class="differs"', wins.split('class="rec-rest"', 1)[0])
        self.assertIn("gives 5 wins", html_unescape(wins))
        fs = self._plaque(self._html("/hall-of-fame?series=formula-s"), "driver-wins")
        self.assertNotIn('class="differs"', fs, "the record covers Formula X only")

    def test_an_empty_record_says_why(self):
        html = self._html("/hall-of-fame?series=formula-s")
        self.assertIn("Nobody yet: no wins on record.", self._plaque(html, "driver-wins"))
        self.assertIn("Nobody yet: no points on record in a finished season.",
                      self._plaque(html, "driver-season-points"))

    # -- fastest laps and super wins (Sam, 2026-12-05) ------------------------
    # "It should not leave out fastest laps and superwins - this is data I
    # have, just not in the database yet." The records read sensibly while
    # few seasons record their laps, and fill in as they are entered.

    LAPS = ("driver-fastest-laps", "driver-super-wins", "constructor-super-wins",
            "driver-season-fastest-laps", "driver-season-super-wins",
            "constructor-season-super-wins")

    def _recs(self, slug="formula-x"):
        """The records as a fresh request reads them: its own app context, so
        nothing a request before it read is held over."""
        import fw_data
        with ifma_app.app.app_context(), ifma_app.app.test_request_context("/"):
            return fw_data.hall_records(fw_data.series_by_slug(slug) if slug else None)

    def _lap(self, race, driver, on=1):
        self.db.execute("UPDATE race_result SET fastest_lap = ? WHERE race_id = ? AND driver_id = ?",
                        (on, race, driver))
        self.db.commit()
        ifma_app.invalidate_standings()

    def test_fastest_laps_and_super_wins_are_records(self):
        import fw_data
        laps = [k for k in fw_data.HALL_KEYS if "fastest-laps" in k or "super-wins" in k]
        self.assertEqual(laps, list(self.LAPS))
        groups = {k: g for k, g, *_r in fw_data.HALL_RECORDS}
        self.assertEqual([groups[k] for k in self.LAPS], ["all-time"] * 3 + ["season"] * 3)
        html = self._html("/hall-of-fame")
        for key in self.LAPS:
            self.assertIn('data-record="%s"' % key, html, key)

    def test_with_no_lap_recorded_they_say_why_they_are_empty(self):
        self._crown()                              # seasons 1 and 2 raced, no lap ticked
        html = self._html("/hall-of-fame?series=formula-x")
        laps = self._plaque(html, "driver-fastest-laps")
        self.assertIn("Nobody yet: no fastest laps on record.", laps)
        self.assertIn('<p class="rec-cover">Not counted in full yet: none of the 2 seasons shown '
                      'records every fastest lap.</p>', laps)
        self.assertIn("Not counted yet: none of the 2 finished seasons shown records every fastest "
                      "lap, and a super win needs one.", self._plaque(html, "driver-season-super-wins"))
        self.assertNotIn("rec-cover", self._plaque(html, "driver-wins"), "only the lap records")
        self.assertEqual(self._recs()["driver-super-wins"]["rows"], [],
                         "no lap, no super win: not a count of nought")
        table = self._html("/hall-of-fame/constructor-super-wins?series=formula-x")
        self.assertIn("Not counted in full yet: none of the 2 seasons shown", table)
        self.assertIn("Nobody yet: no super wins on record in Formula X.", table)

    def test_they_fill_in_as_the_laps_are_entered(self):
        self._crown()
        # Season 1: its one round records the lap. Ada won it: a super win.
        self._lap(1, 1)
        recs = self._recs()
        self.assertEqual([(r["driver"]["full_name"], r["value"], r["unsure"])
                          for r in recs["driver-fastest-laps"]["rows"]], [("Ada", 1, 1)],
                         "Ada raced season 2 too, whose lap is not on record")
        self.assertEqual(recs["driver-fastest-laps"]["cover"],
                         "Counted in full in 1 of 2 seasons. The other one does not record every "
                         "fastest lap yet.")
        self.assertEqual([(r["driver"]["full_name"], r["value"]) for r in recs["driver-super-wins"]["rows"]],
                         [("Ada", 1)])
        self.assertEqual([(r["name"], r["value"]) for r in recs["constructor-super-wins"]["rows"]],
                         [("Alpha", 1)])
        season = recs["driver-season-super-wins"]["rows"]
        self.assertEqual([(r["driver"]["full_name"], r["season"]["n"], r["value"], r["of"]) for r in season],
                         [("Ada", 1, 1, 1)])
        self.assertEqual([(r["name"], r["season"]["n"]) for r in recs["constructor-season-super-wins"]["rows"]],
                         [("Alpha GP", 1)], "under the name it raced as that season")
        table = self._html("/hall-of-fame/driver-fastest-laps?series=formula-x")
        self.assertIn('title="Not counted in full in 1 season: not every round there records its '
                      'fastest lap"', table)
        # Season 2 from the codex's totals: Bo set its one fastest lap.
        self.db.execute("INSERT INTO recorded_figure (subject, subject_id, season_id, figure, value, "
                        "source) VALUES ('driver', 2, 2, 'fl_points', 1, 'codex')")
        self.db.commit()
        ifma_app.invalidate_standings()
        recs = self._recs()
        for key in self.LAPS:
            if "fastest-laps" in key:
                self.assertEqual(recs[key]["cover"], "", "every season's laps counted: %s" % key)
            else:
                self.assertIn("in 1 of 2", recs[key]["cover"],
                              "a season total does not say which round: %s" % key)
        self.assertEqual([(r["driver"]["full_name"], r["value"], r["unsure"])
                          for r in recs["driver-fastest-laps"]["rows"]], [("Ada", 1, 0), ("Bo", 1, 0)])
        self.assertEqual([r["place"] for r in recs["driver-fastest-laps"]["rows"]], [1, 1])
        self.assertEqual([(r["driver"]["full_name"], r["season"]["n"])
                          for r in recs["driver-season-fastest-laps"]["rows"]],
                         [("Ada", 1), ("Bo", 2)])
        html = self._html("/hall-of-fame?series=formula-x")
        self.assertNotIn("rec-cover", self._plaque(html, "driver-fastest-laps"))
        self.assertNotIn('class="unsure"', self._html("/hall-of-fame/driver-fastest-laps?series=formula-x"))
        # Season 2's round records its lap too: Bo's. Every record is whole.
        self._lap(2, 2)
        recs = self._recs()
        for key in self.LAPS:
            self.assertEqual(recs[key]["cover"], "", "every season counted: %s" % key)
        self.assertEqual([(r["driver"]["full_name"], r["value"]) for r in recs["driver-super-wins"]["rows"]],
                         [("Ada", 1)], "Ada won season 2 without the lap")

    def test_a_season_that_records_some_of_its_laps_counts_them_in_a_career(self):
        # Sam's Formula S lists leave rounds out, to be ticked later.
        self._crown()
        self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) VALUES (5, 2, 1, 2)")
        for did, pos in ((2, 1), (1, 2)):
            self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                            "finish_position, status) VALUES (5, ?, 2, ?, 'classified')", (did, pos))
        self.db.commit()
        self._lap(5, 2)                            # Bo wins round 2 with the lap; round 1 has none
        recs = self._recs()
        self.assertEqual([(r["driver"]["full_name"], r["value"], r["unsure"])
                          for r in recs["driver-fastest-laps"]["rows"]], [("Bo", 1, 1)],
                         "the lap counts, marked as not the whole of season 2")
        self.assertEqual(recs["driver-fastest-laps"]["cover"],
                         "Not counted in full yet: none of the 2 seasons shown records every fastest lap.")
        self.assertEqual(recs["driver-season-fastest-laps"]["rows"], [], "season 2 is not whole")
        self.assertEqual([(r["driver"]["full_name"], r["value"], r["unsure"])
                          for r in recs["driver-super-wins"]["rows"]], [("Bo", 1, 1)],
                         "a career counts the super win the lap makes, marked")
        self.assertEqual(recs["driver-super-wins"]["cover"],
                         "Not counted in full yet: none of the 2 seasons shown records every fastest "
                         "lap, and a super win needs one.")
        self.assertEqual(recs["driver-season-super-wins"]["rows"], [], "season 2 is not whole")
        self._lap(1, 1)                            # season 1 whole
        recs = self._recs()
        self.assertEqual(recs["driver-fastest-laps"]["cover"],
                         "Counted in full in 1 of 2 seasons. The other one does not record every "
                         "fastest lap yet.")
        self.assertEqual(recs["driver-season-fastest-laps"]["cover"],
                         "Counted in 1 of 2 finished seasons. The other one does not record every "
                         "fastest lap yet.")
        self._lap(2, 1)                            # Ada's lap in round 1: season 2 whole
        recs = self._recs()
        for key in self.LAPS:
            self.assertEqual(recs[key]["cover"], "", "every season counted: %s" % key)
        self.assertEqual([(r["driver"]["full_name"], r["value"]) for r in recs["driver-super-wins"]["rows"]],
                         [("Ada", 2), ("Bo", 1)])

    def test_the_roster_counts_a_career_s_super_wins_and_not_a_season_s(self):
        self._crown()
        self._lap(1, 1)
        # The drivers' history: Ada, three super wins in Formula X up to season 2.
        self.db.execute("INSERT INTO recorded_figure (subject, subject_id, through_season_id, figure, "
                        "value, source) VALUES ('driver', 1, 2, 'super_wins', 3, 'drivers')")
        self.db.commit()
        ifma_app.invalidate_standings()
        recs = self._recs()
        self.assertEqual([(r["driver"]["full_name"], r["value"]) for r in recs["driver-super-wins"]["rows"]],
                         [("Ada", 3)], "the roster's figure, not the round counted again")
        self.assertEqual(recs["driver-super-wins"]["cover"], "", "the roster covers both seasons")
        self.assertEqual(recs["constructor-super-wins"]["cover"],
                         "Counted in full in 1 of 2 seasons. The other one does not record every "
                         "fastest lap yet, and a super win needs one.", "a constructor has no roster")
        self.assertEqual([(r["season"]["n"], r["value"]) for r in recs["driver-season-super-wins"]["rows"]],
                         [(1, 1)], "season 1 by its round")

    def test_a_season_s_laps_that_differ_from_the_codex_keep_their_mark(self):
        self._crown()
        set_era_rule(self.db, 1, "fl_points", "Yes")
        self._lap(1, 1)
        self.db.execute("INSERT INTO recorded_figure (subject, subject_id, season_id, figure, value, "
                        "source) VALUES ('driver', 1, 1, 'fl_points', 2, 'codex')")
        self.db.commit()
        ifma_app.invalidate_standings()
        rows = self._recs()["driver-season-fastest-laps"]["rows"]
        self.assertEqual([(r["season"]["n"], r["value"]) for r in rows], [(1, 1)], "the rounds decide")
        self.assertIn("The codex gives Ada 2 fastest-lap points this season", rows[0]["flag"])
        plaque = self._plaque(self._html("/hall-of-fame?series=formula-x"), "driver-season-fastest-laps")
        self.assertIn('class="differs"', plaque)

    # -- 2.0's tables, full size (item 6) ------------------------------------

    def test_the_champions_and_leaders_tables_are_full_size(self):
        html = self._html("/hall-of-fame")
        champs = html.split('data-part="champions"', 1)[1].split('data-part="leaders"', 1)[0]
        self.assertIn(">Champions of Formula X</h2>", champs)
        self.assertIn(">Champions of Formula S</h2>", champs)
        self.assertIn(">Won by</th>", champs)
        rows = re.findall(r'<td class="pos"><a href="/championships/formula-x/season/(\d+)">', champs)
        self.assertEqual(rows, ["5", "2", "1"], "every season, newest first")
        leaders = html.split('data-part="leaders"', 1)[1]
        for title in ("Most wins", "Most successful constructors"):
            self.assertIn(">%s</h2>" % title, leaders)
        self.assertIn('href="/paddock/drivers/1">', leaders)

    # -- the full table of one record ----------------------------------------

    def test_a_full_table_lists_every_holder_and_every_other_record(self):
        import fw_data
        self._crown()
        html = self._html("/hall-of-fame/driver-season-points")
        self.assertEqual(self._missing(html, self.TABLE), [])
        index = html.split('data-part="index"', 1)[1].split("</nav>", 1)[0]
        for key in fw_data.HALL_KEYS:
            self.assertIn('href="/hall-of-fame/%s"' % key, index)
        self.assertIn('aria-current="page">Most points in a season</a>', index)
        table = html.split('data-part="table"', 1)[1]
        self.assertEqual(len(re.findall(r'<td class="pos">', table)), 3,
                         "Ada in seasons 1 and 2, Bo in season 2")
        self.assertIn(">Team</th>", table)
        self.assertEqual(self.client.get("/hall-of-fame/nothing-like-it").status_code, 404)

    def test_every_full_table_answers_in_every_championship(self):
        import fw_data
        for key in fw_data.HALL_KEYS:
            for pick in ("all", "formula-x", "formula-s"):
                self._html("/hall-of-fame/%s?series=%s" % (key, pick))


class TestTheHallOfFameEmpty(IsolatedDBTestCase):
    """The hall of an empty world keeps every part and says it is empty."""

    def test_an_empty_hall_keeps_its_parts(self):
        client = ifma_app.app.test_client()
        html = client.get("/hall-of-fame").get_data(as_text=True)
        self.assertEqual(TestTheFront._missing(html, TestTheHallOfFame.HALL), [])
        self.assertIn("No championship is recorded yet.", html)
        self.assertIn("Nobody yet: no titles on record.", html)
        r = client.get("/hall-of-fame/driver-wins")
        self.assertEqual(r.status_code, 200)
        self.assertIn("Nobody yet: no wins on record.", r.get_data(as_text=True))


class TestTheNewsroom(SeasonEntryWorld):
    """Stage 5 of 3.0 (PLAN.md 4.10): the Newsroom. The feed, newest year
    first, each post with its paper's badge and name, the year, the
    championship and season, the words, and the drivers and teams it names
    as links; the papers down the side as accounts; each paper's latest
    cover; the names most mentioned in the year shown; a paper's page; the
    filters (paper, series switch, year, name); and the post on the pages
    of drivers, teams and seasons. Every part is marked data-part and named
    here."""

    NEWSROOM = ("head", "covers", "papers", "years", "filters", "feed", "mentioned")
    PAPER = ("banner", "remit", "figures", "issues", "posts")
    _missing = staticmethod(TestTheFront._missing)

    @staticmethod
    def _part(html, part):
        """One part of a page: from its mark to the next part's, or to the
        end of the page. A part may hold sections of its own (a year)."""
        rest = html.split('data-part="%s"' % part, 1)[1]
        return re.split(r'data-part="|</main>', rest, maxsplit=1)[0]

    def setUp(self):
        """Two years and three papers. Year 1 is shown as Year 0, Year 2 as
        Year 1 (years are stored from 1 and shown from 0).

            1  Helios      Year 0  Formula X season 1  Ada, Alpha GP
            2  MotorArena  Year 0  Formula S season 1  Alpha Junior (Bo: two letters, no name)
            3  Helios      Year 1  Formula X           Beta Racing, Ada
            4  Helios      Year 1  Formula X season 5  no name ("adagio" is not Ada)
            5  MotorArena  Year 0  Formula X           "374", not a headline
        The Paddock Post has run nothing."""
        super().setUp()
        db = self.db
        db.execute("INSERT INTO year (id, name, year_number) VALUES (2, 'Year 2', 2)")
        db.execute("INSERT INTO news_channel (id, name, tagline, remit, color, sort_order) "
                   "VALUES (1, 'Helios', 'The record', 'Careers and numbers', '#e0b657', 1)")
        db.execute("INSERT INTO news_channel (id, name, color, sort_order) VALUES (2, 'MotorArena', '#ff7a29', 2)")
        db.execute("INSERT INTO news_channel (id, name, sort_order) VALUES (3, 'The Paddock Post', 3)")
        for nid, year, champ, season, paper, text in (
                (1, 1, 1, 1, 1, "Ada wins at Track for Alpha GP"),
                (2, 1, 2, 4, 2, "Alpha Junior signs Bo"),
                (3, 2, 1, None, 1, "Beta Racing and ADA lead the year"),
                (4, 2, 1, 3, 1, "An adagio for the paddock"),
                (5, 1, 1, None, 2, "374")):
            db.execute("INSERT INTO news_log (id, year_id, championship_id, season_id, channel_id, "
                       "description, category_tag) VALUES (?, ?, ?, ?, ?, ?, 'info')",
                       (nid, year, champ, season, paper, text))
        db.commit()

    @staticmethod
    def _ids(html):
        """The posts on a page, in order, by their words."""
        texts = {"Ada wins at Track": 1, "signs Bo": 2, "lead the year": 3, "An adagio": 4,
                 "wind tunnel": 6}
        found = []
        for m in re.finditer(r'<p class="post-text">(.*?)</p>', html):
            words = re.sub(r"<[^>]+>", "", m.group(1))
            found += [5] if words == "374" else [nid for key, nid in texts.items() if key in words]
        return found

    def _feed(self, url):
        return self._part(self._html(url), "feed")

    # -- the parts -----------------------------------------------------------
    def test_the_newsroom_has_every_planned_part(self):
        for url in ("/newsroom", "/newsroom?series=all", "/newsroom?series=formula-x",
                    "/newsroom?series=formula-s", "/newsroom?paper=helios", "/newsroom?year=1",
                    "/newsroom?name=Ada", "/newsroom?name=nothing+like+it"):
            self.assertEqual(self._missing(self._html(url), self.NEWSROOM), [], url)

    def test_a_paper_s_page_has_every_planned_part(self):
        for url in ("/newsroom/helios", "/newsroom/motorarena", "/newsroom/the-paddock-post",
                    "/newsroom/helios?series=formula-s"):
            self.assertEqual(self._missing(self._html(url), self.PAPER), [], url)

    def test_the_parts_check_sees_a_newsroom_part_go_missing(self):
        """The check the two tests above rest on, failing on purpose."""
        html = self._html("/newsroom").replace('data-part="mentioned"', 'data-part="gone"')
        self.assertEqual(self._missing(html, self.NEWSROOM), ["mentioned"])

    # -- the frame and the old addresses --------------------------------------
    def test_the_door_opens_the_newsroom_with_the_feed_and_each_paper(self):
        html = self._html("/")
        self.assertIn('class="door" href="/newsroom">Newsroom</a>', html)
        room = self._html("/newsroom")
        self.assertIn('class="door on" href="/newsroom" aria-current="true">Newsroom', room)
        lane = room.split('<nav class="lane"', 1)[1].split("</nav>", 1)[0]
        self.assertIn('href="/newsroom" aria-current="page">The feed</a>', lane)
        for slug, name in (("helios", "Helios"), ("motorarena", "MotorArena"),
                           ("the-paddock-post", "The Paddock Post")):
            self.assertIn('href="/newsroom/%s"><i class="dotc" aria-hidden="true"></i>%s</a>' % (slug, name), lane)
        self.assertIn('aria-current="page"><i class="dotc" aria-hidden="true"></i>Helios</a>',
                      self._html("/newsroom/helios"))
        self.assertIn('class="switch seg"', lane, "the series switch")

    def test_2_0_s_news_of_a_championship_forwards_to_the_newsroom(self):
        r = self.client.get("/formula-x/news")
        self.assertEqual((r.status_code, r.headers["Location"]), (302, "/newsroom?series=formula-x"))
        r = self.client.get("/formula-s/news?paper=1")
        self.assertEqual(r.headers["Location"], "/newsroom?series=formula-s&paper=helios")
        self.assertEqual(self.client.get("/newsroom/nowhere").status_code, 404)

    def test_search_finds_a_paper_s_page(self):
        rows = json.loads(self._html("/search.json"))
        found = {(r["k"], r["n"]): r["u"] for r in rows}
        self.assertEqual(found[("Paper", "Helios")], "/newsroom/helios")
        self.assertEqual(found[("Paper", "The Paddock Post")], "/newsroom/the-paddock-post")

    # -- the post ----------------------------------------------------------------
    def test_a_post_shows_its_paper_year_championship_and_season(self):
        feed = self._feed("/newsroom")
        post = feed.split("Ada wins at Track", 1)[0].rsplit('<li class="post', 1)[1]
        self.assertIn('<span class="pbadge st-helios"', post, "the paper's badge")
        self.assertIn('<a href="/newsroom/helios">Helios</a>', post)
        self.assertIn("<span>Year 0</span>", post, "stored 1, shown 0")
        self.assertIn('<a href="/championships/formula-x/season/1">Season 1</a>', post)
        self.assertIn('class="posts posts-feed"', feed, "set large in the feed")

    def test_a_post_links_the_drivers_and_teams_it_names(self):
        feed = self._feed("/newsroom")
        self.assertIn('<a class="mention" href="/paddock/drivers/1">Ada</a> wins at Track for '
                      '<a class="mention" href="/paddock/constructors/1">Alpha GP</a>', feed)
        self.assertIn('<a class="mention" href="/paddock/constructors/1">Alpha Junior</a> signs Bo', feed,
                      "the longest name, once; two letters are no name")
        self.assertIn('<a class="mention" href="/paddock/constructors/2">Beta Racing</a> and '
                      '<a class="mention" href="/paddock/drivers/1">ADA</a> lead the year', feed, "any case")
        self.assertIn("An adagio for the paddock", feed, "a whole word only")

    def test_a_name_inside_a_longer_one_belongs_to_the_longer(self):
        """"Beta Racing Works" is another constructor's name: its post is not
        Beta Racing's, on the feed or on Beta's page."""
        db = self.db
        db.execute("INSERT INTO franchise (id, original_name) VALUES (4, 'Beta Racing Works')")
        db.execute("INSERT INTO news_log (id, year_id, championship_id, channel_id, description) "
                   "VALUES (6, 2, 1, 1, 'Beta Racing Works buys a wind tunnel')")
        db.commit()
        self.assertIn('<a class="mention" href="/paddock/constructors/4">Beta Racing Works</a> buys',
                      self._feed("/newsroom"))
        beta = self._part(self._html("/paddock/constructors/2"), "news")
        self.assertNotIn("wind tunnel", beta)
        self.assertIn("lead the year", beta)
        self.assertIn("wind tunnel", self._part(self._html("/paddock/constructors/4"), "news"))

    # -- the feed -----------------------------------------------------------------
    def test_the_feed_runs_newest_year_first(self):
        feed = self._feed("/newsroom")
        self.assertEqual(self._ids(feed), [4, 3, 5, 2, 1])
        self.assertLess(feed.index('id="y1"'), feed.index('id="y0"'))
        self.assertIn("5 posts", feed)

    def test_a_paper_narrows_the_feed(self):
        html = self._html("/newsroom?paper=helios")
        self.assertEqual(self._ids(self._part(html, "feed")), [4, 3, 1])
        papers = self._part(html, "papers")
        self.assertIn('<a class="acct on" style="--p: #e0b657" href="/newsroom?paper=helios" aria-current="true">', papers)
        self.assertIn('<span class="acct-n">3</span>', papers)
        self.assertIn('<a class="acct" href="/newsroom">', papers, "every paper again")
        self.assertIn('The page of Helios', self._part(html, "feed"))
        # An address that names no paper is the whole feed.
        self.assertEqual(self._ids(self._feed("/newsroom?paper=nowhere")), [4, 3, 5, 2, 1])

    def test_the_series_switch_narrows_everything(self):
        html = self._html("/newsroom?series=formula-s")
        self.assertEqual(self._ids(self._part(html, "feed")), [2])
        self.assertIn("Formula S: 1 post from 3 papers", html)
        papers = self._part(html, "papers")
        self.assertIn('MotorArena</b><small>No line under the name yet</small></span><span class="acct-n">1</span>', papers)
        covers = self._part(html, "covers")
        self.assertIn("Alpha Junior signs Bo", covers)
        self.assertNotIn("Ada wins at Track", covers)
        self.assertEqual(self._ids(self._feed("/newsroom?series=formula-x")), [4, 3, 5, 1])

    def test_a_year_narrows_the_feed(self):
        self.assertEqual(self._ids(self._feed("/newsroom?year=1")), [4, 3])
        self.assertEqual(self._ids(self._feed("/newsroom?year=0")), [5, 2, 1])
        years = self._part(self._html("/newsroom?year=0"), "years")
        self.assertIn('<a class="on" href="/newsroom?year=0" aria-current="true"', years)
        # A year the world does not have is no filter.
        self.assertEqual(self._ids(self._feed("/newsroom?year=40")), [4, 3, 5, 2, 1])

    def test_a_name_narrows_the_feed(self):
        self.assertEqual(self._ids(self._feed("/newsroom?name=ada")), [3, 1], "a driver, in any case")
        feed = self._feed("/newsroom?name=Alpha")
        self.assertEqual(self._ids(feed), [2, 1], "a constructor under every name it raced under")
        self.assertIn("2 posts naming Alpha", feed)
        self.assertIn("every name its constructor raced under", feed)
        feed = self._feed("/newsroom?name=adagio")
        self.assertEqual(self._ids(feed), [4], "words that name nobody are looked for in the posts")
        self.assertIn('with the words "adagio"', feed)
        feed = self._feed("/newsroom?name=Zed")
        self.assertEqual(self._ids(feed), [])
        self.assertIn('No post holds the words "Zed"', feed)
        form = self._part(self._html("/newsroom?paper=helios&year=1"), "filters")
        self.assertIn('<input type="hidden" name="paper" value="helios">', form, "the find keeps the paper")
        self.assertIn('<input type="hidden" name="year" value="1">', form, "and the year")
        self.assertIn('<option value="Alpha GP">', form, "the names to pick from")

    def test_filters_combine_and_each_lets_go_on_its_own(self):
        html = self._html("/newsroom?paper=helios&year=0&name=Ada")
        self.assertEqual(self._ids(self._part(html, "feed")), [1])
        feed = self._part(html, "feed")
        for gone in ("/newsroom?year=0&amp;name=Ada", "/newsroom?paper=helios&amp;name=Ada",
                     "/newsroom?paper=helios&amp;year=0"):
            self.assertIn('class="nr-chip" href="%s"' % gone, feed)

    # -- most mentioned ------------------------------------------------------------
    def test_most_mentioned_counts_each_year_the_feed_shows(self):
        html = self._html("/newsroom")
        named = self._part(html, "mentioned")
        y1, y0 = named.split('data-year="2"', 1)[1], named.split('data-year="1"', 1)[1]
        self.assertTrue(named.index('data-year="2"') < named.index('data-year="1"'), "newest first")
        self.assertIn('data-year="1" hidden', named, "only the first shows until the feed scrolls")
        # Year 1: Ada and Beta Racing, one post each, sharing first place.
        first = y1.split("</ol>", 1)[0]
        self.assertEqual(re.findall(r'<span class="named-r">(\d+)</span>', first), ["1", "1"])
        self.assertIn('<span class="named-n">Ada</span><b>1</b>', first)
        # Year 0: Alpha twice (under two names), Ada once.
        first = y0.split("</ol>", 1)[0]
        self.assertEqual(re.findall(r'<span class="named-n">([^<]+)</span><b>(\d+)</b>', first),
                         [("Alpha GP", "2"), ("Ada", "1")])
        self.assertIn('href="/newsroom?name=Alpha+GP"', first, "a name narrows the feed")
        self.assertIn('href="/paddock/constructors/1"', first, "the arrow opens its page")
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "fw", "fw.js"),
                  encoding="utf-8") as f:
            self.assertIn('querySelectorAll(".nr-names .mm[data-year]")', f.read())

    def test_most_mentioned_leaves_the_name_looked_for_aside(self):
        named = self._part(self._html("/newsroom?name=adagio"), "mentioned")
        self.assertIn("In Year 1", named)
        self.assertIn('<span class="named-n">Beta Racing</span>', named)

    # -- covers ---------------------------------------------------------------------
    def test_each_paper_has_a_cover_of_its_latest_issue(self):
        covers = self._part(self._html("/newsroom"), "covers")
        helios = covers.split('class="cover st-helios"', 1)[1].split("</a>", 1)[0]
        self.assertIn('class="cv-name"><span class="cv-word"><span class="cv-part">Helios</span>', helios)
        self.assertIn("An adagio for the paddock", helios, "the newest headline leads")
        self.assertIn("<span>Year 1</span><span>2 posts</span>", helios)
        arena = covers.split('class="cover st-arena"', 1)[1].split("</a>", 1)[0]
        self.assertIn("Alpha Junior signs Bo", arena, "a bare number never leads")
        self.assertIn('<span class="cv-part">Motor</span><span class="cv-part">Arena</span>', arena)
        post = covers.split('class="cover st-plain"', 1)[1].split("</a>", 1)[0]
        self.assertIn('<span class="cv-kick">The</span>', post)
        self.assertIn("Nothing filed here yet.", post)
        self.assertIn("No issue yet", post)
        self.assertIn('href="/newsroom/the-paddock-post"', covers)

    def test_a_paper_is_drawn_in_its_style_and_a_new_one_plainly(self):
        import fw_data
        self.assertEqual(fw_data.PAPER_STYLES, {"the-driver": "driver", "subverge-magazine": "subverge",
                                                "helios": "helios", "4th-dimension": "fourth",
                                                "motorarena": "arena"})
        with ifma_app.app.test_request_context("/"):
            styles = {p["name"]: (p["style"], p["mark"]) for p in fw_data.news_papers()}
        self.assertEqual(styles, {"Helios": ("helios", "H"), "MotorArena": ("arena", "MA"),
                                  "The Paddock Post": ("plain", "PP")})
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "static", "fw", "fw.css"), encoding="utf-8") as f:
            css = f.read()
        for style in ("driver", "subverge", "helios", "fourth", "arena", "plain"):
            self.assertIn(".cover.st-%s {" % style, css)

    def test_home_s_newsstand_is_the_newsroom_s_covers(self):
        stand = self._part(self._html("/"), "newsstand")
        for style, slug in (("helios", "helios"), ("arena", "motorarena"), ("plain", "the-paddock-post")):
            self.assertIn('<a class="cover st-%s" style="--p: ' % style, stand)
            self.assertIn('href="/newsroom/%s"' % slug, stand)
        self.assertIn("Beta Racing and ADA lead the year", stand, "the headline after the lead")
        self.assertIn('href="/newsroom">Into the Newsroom</a>', stand)

    # -- a paper's page -----------------------------------------------------------------
    def test_a_paper_s_page_shows_its_figures_issues_and_posts(self):
        html = self._html("/newsroom/helios")
        self.assertIn('class="cover st-helios cover-banner"', self._part(html, "banner"))
        self.assertIn("Careers and numbers", self._part(html, "remit"))
        self.assertIn('href="/newsroom?paper=helios">Read it in the feed', html)
        figs = self._part(html, "figures")
        for label, value in (("Posts", "3"), ("Issues", "2"), ("First issue", "Year 0"),
                             ("Latest issue", "Year 1"), ("Drivers named", "1"), ("Teams named", "2")):
            self.assertIn("<dt>%s</dt><dd>%s</dd>" % (label, value), figs, label)
        self.assertIn("Formula X <span class=\"dim\">3</span>", figs)
        issues = self._part(html, "issues")
        self.assertEqual(re.findall(r'href="#y(\d+)"', issues), ["1", "0"])
        self.assertIn('class="cover st-helios cover-issue"', issues)
        posts = self._part(html, "posts")
        self.assertIn('id="y1"', posts)
        self.assertEqual(self._ids(html.split('data-part="posts"', 1)[1]), [4, 3, 1])
        self.assertIn('class="edit-pill" href="/race-control/newsdesk/papers/1/edit"', html)

    def test_a_paper_that_has_run_nothing_keeps_its_page(self):
        html = self._html("/newsroom/the-paddock-post")
        self.assertIn("What The Paddock Post covers is not written yet.", html)
        self.assertIn("No issue of The Paddock Post yet.", html)
        self.assertIn("The Paddock Post has run nothing yet.", html)
        self.assertIn("<dt>First issue</dt><dd>None</dd>", html)

    def test_the_switch_narrows_a_paper_s_page(self):
        html = self._html("/newsroom/helios?series=formula-s")
        self.assertIn("No issue of Helios on Formula S yet.", html)
        self.assertIn("<dt>Posts</dt><dd>0</dd>", html)

    # -- the post on the pages of drivers, teams and seasons --------------------------
    def test_a_driver_s_page_shows_the_posts_that_name_them(self):
        news = self._part(self._html("/paddock/drivers/1"), "news")
        self.assertEqual(self._ids(news), [3, 1])
        self.assertIn('<b class="mention-own">Ada</b> wins at Track for '
                      '<a class="mention" href="/paddock/constructors/1">Alpha GP</a>', news,
                      "their own name is set bold; the team is a link")
        self.assertIn('<span class="pbadge st-helios"', news)
        self.assertIn('href="/newsroom?name=Ada">Every post naming Ada in the Newsroom', news)

    def test_a_constructor_s_page_shows_the_posts_under_every_name(self):
        news = self._part(self._html("/paddock/constructors/1"), "news")
        self.assertEqual(self._ids(news), [2, 1])
        self.assertIn('<b class="mention-own">Alpha Junior</b> signs Bo', news)
        self.assertIn('href="/newsroom?name=Alpha">Every post naming Alpha in the Newsroom', news)
        self.assertNotIn("Every post naming Dormant", self._html("/paddock/constructors/3"),
                         "no way into a newsroom with nothing in it")

    def test_a_season_s_page_shows_the_posts_filed_under_it(self):
        news = self._part(self._html("/championships/formula-x/season/1"), "news")
        self.assertEqual(self._ids(news), [1])
        self.assertIn('<a class="mention" href="/paddock/drivers/1">Ada</a>', news)
        self.assertIn('href="/newsroom?series=formula-x&amp;year=0">The Newsroom in Year 0, on Formula X', news)


    # -- stage 6: the names a post links beyond drivers and teams ---------
    def test_a_post_links_people_and_manufacturers_and_a_shared_name_the_team(self):
        """Sam, 2026-12-05: a post also links the CEOs, Technical Directors
        and manufacturers it names; a name a manufacturer shares with a team
        links the team."""
        db = self.db
        db.execute("INSERT INTO staff (id, full_name, role) VALUES (1, 'Cara Boss', 'CEO')")
        db.execute("INSERT INTO manufacturer (id, name) VALUES (3, 'Alpha GP')")
        db.execute("INSERT INTO news_log (id, year_id, championship_id, channel_id, description) "
                   "VALUES (9, 2, 1, 1, 'Cara Boss picks Thrust over Power for Alpha GP')")
        db.commit()
        html = self._html("/newsroom")
        post = next(li for li in re.findall(r'<li class="post.*?</li>', html, re.S) if "picks" in li)
        self.assertIn('href="/paddock/ceos/1"', post, "a CEO")
        self.assertIn('href="/paddock/manufacturers/2"', post, "a manufacturer")
        self.assertIn('href="/paddock/manufacturers/1"', post)
        self.assertIn('href="/paddock/constructors/1"', post, "the name both carry links the team")
        self.assertNotIn('href="/paddock/manufacturers/3"', post)
        mentioned = self._part(html, "mentioned")
        self.assertNotIn("Cara Boss", mentioned, "Most mentioned counts drivers and teams")
        self.assertIn("Cara Boss</b> picks", self._html("/paddock/ceos/1"), "her own page sets her bold")

    # -- stage 6: the Newsdesk (PLAN.md 4.11) -----------------------------
    NEWSDESK = ("head", "compose", "papers", "posts", "paper-filter", "kinds")

    def _lead(self, nid):
        return self.db.execute("SELECT is_lead FROM news_log WHERE id = ?", (nid,)).fetchone()[0]

    @staticmethod
    def _desk_row(html, words):
        """The row of the Newsdesk's posts that carries `words`."""
        return html.split('<tbody id="rows">', 1)[1].split(words, 1)[1].split("</tr>", 1)[0]

    def test_the_newsdesk_has_every_planned_part(self):
        html = self._html("/race-control/newsdesk")
        self.assertEqual(self._missing(html, self.NEWSDESK), [])
        compose = self._part(html, "compose")
        self.assertIn('action="/race-control/newsdesk/posts/add"', compose)
        for field in ("channel_id", "description", "year_id", "championship_id", "season_id"):
            self.assertIn('name="%s"' % field, compose, "write a post: " + field)
        self.assertIn('<option value="">Choose a year</option>', compose, "no year is chosen for you")
        papers = self._part(html, "papers")
        for name in ("Helios", "MotorArena", "The Paddock Post"):
            self.assertIn(name, papers)
        self.assertIn('href="/race-control/newsdesk/papers/1/edit"', papers)
        self.assertIn('action="/race-control/newsdesk/papers/add"', papers)
        self.assertIn('name="color"', papers, "a new paper's colour")
        self.assertEqual(self._missing(html.replace('data-part="kinds"', ""), self.NEWSDESK), ["kinds"],
                         "the parts check sees a Newsdesk part go missing")

    def test_the_newsdesk_marks_each_issue_s_lead_and_pins_another(self):
        html = self._html("/race-control/newsdesk")
        self.assertIn("Leads, as the newest headline", self._desk_row(html, "An adagio for the paddock"))
        self.assertIn("Pin as the lead", self._desk_row(html, "Beta Racing and ADA lead the year"))
        r = self.client.post("/race-control/newsdesk/posts/3/lead", data={"back": "/race-control/newsdesk?paper=helios#posts"})
        self.assertTrue(r.headers["Location"].endswith("/race-control/newsdesk?paper=helios#posts"), r.headers["Location"])
        self.assertEqual((self._lead(3), self._lead(4)), (1, 0))
        self.assertIn("Beta Racing", self._part(self._html("/newsroom"), "covers").split("MotorArena")[0],
                      "the pin leads Helios' cover")
        self.assertIn("Unpin", self._desk_row(self._html("/race-control/newsdesk"), "Beta Racing and ADA lead the year"))
        # One pin to an issue: pinning another takes it from the first.
        self.client.post("/race-control/newsdesk/posts/4/lead")
        self.assertEqual((self._lead(3), self._lead(4)), (0, 1))
        # Pinned again, it comes off.
        self.client.post("/race-control/newsdesk/posts/4/lead")
        self.assertEqual(self._lead(4), 0)

    def test_a_post_under_no_paper_or_not_a_headline_cannot_lead(self):
        self.client.post("/race-control/newsdesk/posts/5/lead")
        self.assertEqual(self._lead(5), 0, "374 is not a headline")
        self.db.execute("UPDATE news_log SET channel_id = NULL WHERE id = 2")
        self.db.commit()
        self.client.post("/race-control/newsdesk/posts/2/lead")
        self.assertEqual(self._lead(2), 0, "no paper, no issue")
        html = self._html("/race-control/newsdesk?year=all")
        self.assertIn("Not a headline", self._desk_row(html, ">374<"))
        self.assertIn("No paper, no issue", self._desk_row(html, "Alpha Junior signs Bo"))

    def test_a_pinned_post_filed_in_another_year_leaves_its_pin(self):
        self.client.post("/race-control/newsdesk/posts/3/lead")
        form = {"description": "Beta Racing and ADA lead the year", "year_id": "2", "championship_id": "1",
                "season_id": "", "channel_id": "1", "category_tag": "info"}
        self.client.post("/race-control/newsdesk/posts/3/edit", data=form)
        self.assertEqual(self._lead(3), 1, "saved where it was, it keeps the pin")
        self.client.post("/race-control/newsdesk/posts/3/edit", data=dict(form, year_id="1"))
        self.assertEqual(self._lead(3), 0, "in another issue, it leads nothing")

    def test_the_newsdesk_narrows_to_one_paper_or_to_none(self):
        html = self._html("/race-control/newsdesk?paper=motorarena").split('<tbody id="rows">', 1)[1]
        self.assertIn("Alpha Junior signs Bo", html)
        self.assertNotIn("Ada wins at Track", html)
        self.assertIn("Nothing filed under no paper.", self._html("/race-control/newsdesk?paper=none"))
        self.assertIn("Ada wins at Track", self._html("/race-control/newsdesk?paper=nowhere&year=all"), "an unknown paper shows all")

    def test_a_paper_takes_a_cover_picture_and_lets_it_go(self):
        import io as _io
        html = self._html("/race-control/newsdesk/papers/1/edit")
        self.assertIn('enctype="multipart/form-data"', html)
        self.assertIn('data-part="cover"', html)
        self.assertIn('name="artwork"', html)
        form = {"name": "Helios", "tagline": "The record", "remit": "Careers and numbers",
                "color": "#e0b657", "sort_order": "1"}
        self.client.post("/race-control/newsdesk/papers/1/edit",
                         data=dict(form, artwork=(_io.BytesIO(TestGalleries.PNG), "c.png")),
                         content_type="multipart/form-data")
        art = self.db.execute("SELECT artwork FROM news_channel WHERE id = 1").fetchone()[0]
        self.assertTrue(art and art.startswith("channel"), art)
        self.assertIn('<img class="cv-art" src="/uploads/%s"' % art, self._html("/newsroom"))
        self.client.post("/race-control/newsdesk/papers/1/edit", data=form)
        self.assertEqual(self.db.execute("SELECT artwork FROM news_channel WHERE id = 1").fetchone()[0], art,
                         "a save with no new picture keeps it")
        self.client.post("/race-control/newsdesk/papers/1/edit", data=dict(form, remove_artwork="1"))
        self.assertIsNone(self.db.execute("SELECT artwork FROM news_channel WHERE id = 1").fetchone()[0])

    def test_the_papers_and_2_0_s_news_list_are_the_newsdesk(self):
        r = self.client.get("/race-control/newsdesk/papers")
        self.assertTrue(r.headers["Location"].endswith("/race-control/newsdesk#papers"), r.headers["Location"])
        r = self.client.get("/news")
        self.assertTrue(r.headers["Location"].endswith("/race-control/newsdesk"), r.headers["Location"])
        r = self.client.post("/race-control/newsdesk/posts/add", data={
            "description": "Bo signs for Beta Racing", "year_id": "2", "channel_id": "2"})
        self.assertTrue(r.headers["Location"].endswith("/race-control/newsdesk#posts"), r.headers["Location"])
        self.assertEqual(self._count("news_log"), 6)


class TestTheNewsroomEmpty(IsolatedDBTestCase):
    """The Newsroom of an empty world keeps every part and says why it is empty."""

    def test_an_empty_newsroom_keeps_its_parts(self):
        client = ifma_app.app.test_client()
        html = client.get("/newsroom").get_data(as_text=True)
        self.assertEqual(TestTheFront._missing(html, TestTheNewsroom.NEWSROOM), [])
        self.assertIn("No paper yet. A paper is started in Race control.", html)
        self.assertIn("No post yet. Posts are written in Race control.", html)
        self.assertIn("No post names anyone yet.", html)
        self.assertEqual(client.get("/newsroom/helios").status_code, 404)

    def test_a_paper_with_no_world_around_it_keeps_its_page(self):
        db = sqlite3.connect(ifma_app.DATABASE_PATH)
        db.execute("INSERT INTO news_channel (id, name) VALUES (1, 'Helios')")
        db.commit()
        db.close()
        client = ifma_app.app.test_client()
        html = client.get("/newsroom/helios").get_data(as_text=True)
        self.assertEqual(TestTheFront._missing(html, TestTheNewsroom.PAPER), [])
        self.assertEqual(TestTheFront._missing(client.get("/newsroom").get_data(as_text=True),
                                               TestTheNewsroom.NEWSROOM), [])


class FullWorld(SeasonEntryWorld):
    """SeasonEntryWorld with one of everything else, so that every edit
    form in the app has a row to open - and every one of them a field
    nobody has filled, since that is where a form writes its own idea of
    a default."""

    def setUp(self):
        super().setUp()
        db = self.db
        db.execute("INSERT INTO staff (id, full_name, role) VALUES (1, 'Pat Boss', 'ceo')")
        db.execute("INSERT INTO appointment (id, staff_id, franchise_id, start_year_id, "
                   "start_quarter) VALUES (1, 1, 1, 1, 1)")
        db.execute("INSERT INTO news_channel (id, name) VALUES (1, 'The Paddock Post')")
        db.execute("INSERT INTO news_log (id, year_id, championship_id, description, "
                   "category_tag, season_id) VALUES (1, 1, 1, 'Ada wins for Alpha', 'info', 1)")
        db.execute("INSERT INTO loan (id, team_entry_id, principal_amount, interest_rate) "
                   "VALUES (1, 3, 1000000, 0.1)")
        db.execute("INSERT INTO sponsor (id, team_entry_id, name) VALUES (1, 3, 'Acme')")
        db.execute("INSERT INTO penalty_kind (id, name, points) VALUES (1, 'Track limits', 1)")
        # A fastest lap that was invented, and is logged as invented.
        db.execute("UPDATE race_result SET fastest_lap = 1 WHERE id = 1")
        db.execute("INSERT INTO data_note (table_name, row_id, column_name, kind, note, stamped) "
                   "VALUES ('race_result', 1, 'fastest_lap', 'arbitrary', 'for the test', '2026-01-01')")
        db.commit()
        # Rules in every state a form has to give back as it found them:
        # set by the era, a season departing from its era, and a season
        # saying "No" where its era says nothing at all.
        set_era_rule(db, 1, "penalty_points", "Yes")
        set_era_rule(db, 1, "penalty_threshold", "12")
        set_rule(db, 1, "penalty_points", "No")
        set_rule(db, 2, "penalty_threshold", "5")
        set_rule(db, 2, "fl_points", "No")
        set_rule(db, 3, "fl_points", "Yes")
        # Weather as it was typed by hand, and a time of day that only
        # exists inside the weather: a form must give both back unchanged.
        db.execute("UPDATE race SET weather_tag = 'L. Rain' WHERE id = 2")
        db.execute("UPDATE race SET weather_tag = 'Clear - Dawn' WHERE id = 4")
        db.commit()
        # The world is consistent, as the app now keeps it: every cached
        # total agrees with the results it is derived from.
        ifma_app.recompute_totals()
        db.commit()
        ifma_app.invalidate_standings()


def _report(problems):
    return "\n" + "\n".join("  %s\n      %s\n      (reached from %s)" % p for p in problems)


class TestEveryPageAnswers(FullWorld):

    def test_every_page_of_a_small_world_answers(self):
        pages, problems = page_checks.walk(ifma_app.app, self.client)
        self.assertEqual(problems, [], _report(problems))
        # It did walk: the dashboard, a season, a lineage, a season entry.
        opened = {page_checks.page_key(u) for u in pages}
        for url in ("/", "/championships/formula-x/season/1", "/championships/formula-x/season/1/round/1",
                    "/timeline", "/paddock/constructors/1", "/paddock/drivers/1",
                    "/race-control", "/race-control/constructors/1/edit", "/race-control/entries/1/edit", "/race-control/seasons/formula-x/1"):
            self.assertTrue(url in opened, url + " was never opened")
        self.assertGreater(len(pages), 60)

    def test_the_walk_opens_a_lists_settings_one_at_a_time(self):
        """Every mix of a list's order, flags and tiles is more pages than the
        walk's limit on the real data; each setting is opened on its own."""
        pages, _problems = page_checks.walk(ifma_app.app, self.client)
        lists = [u for u in pages if u.startswith("/paddock/")]
        for setting in ("sort=", "only=", "view="):     # the small world has no flags
            self.assertTrue(any(setting in u for u in lists), setting + " never opened")
        # The Newsroom's paper, year and name are settings of its feed (stage 5).
        room = [u for u in pages if u.startswith("/newsroom")]
        for setting in ("paper=", "year=", "name="):
            self.assertTrue(any(setting in u for u in room), setting + " never opened")
        self.assertIn("/newsroom/the-paddock-post", room)
        self.assertEqual([u for u in pages if page_checks.mixed(u)], [])
        # Seen failing on purpose: without the rule, the walk follows the mixes.
        keep = page_checks.VIEWS
        page_checks.VIEWS = ()
        try:
            pages, _problems = page_checks.walk(ifma_app.app, self.client)
        finally:
            page_checks.VIEWS = keep
        self.assertTrue([u for u in pages if page_checks.mixed(u)])

    def test_the_walk_reports_a_page_that_crashes(self):
        """A guard that has not been seen working is not a guard."""
        def _boom():
            raise RuntimeError("on purpose")
        real = ifma_app.app.view_functions["fw.glossary"]
        ifma_app.app.view_functions["fw.glossary"] = _boom
        try:
            _pages, problems = page_checks.walk(ifma_app.app, self.client)
        finally:
            ifma_app.app.view_functions["fw.glossary"] = real
        self.assertEqual([page_checks.page_key(p[0]) for p in problems], ["/glossary"])
        self.assertIn("on purpose", problems[0][1])

    def test_the_form_check_reports_a_form_that_writes(self):
        """The same, for the other half: a save that changes a row it was
        not asked to change has to come back as a failure."""
        real = ifma_app.app.view_functions["edit_driver"]

        def _meddle(did):
            from flask import request
            answer = real(did)
            if request.method == "POST":       # after the real save, or it is overwritten
                db = ifma_app.get_flask_db()
                db.execute("UPDATE driver SET full_name = full_name || '!' WHERE id = ?", (did,))
                db.commit()
            return answer

        ifma_app.app.view_functions["edit_driver"] = _meddle
        try:
            pages, _problems = page_checks.walk(ifma_app.app, self.client)
            failures = page_checks.untouched_forms(
                ifma_app.app, self.client,
                {u: v for u, v in pages.items()
                 if page_checks.page_key(u) == "/race-control/drivers/1/edit"},
                self.db_path)
        finally:
            ifma_app.app.view_functions["edit_driver"] = real
        self.assertEqual(len(failures), 1, failures)
        self.assertIn("full_name: 'Ada' -> 'Ada!'", failures[0][2])


class TestAnEmptyWorldWorks(IsolatedDBTestCase):
    """The clean copy of a release starts here: a database with nothing in
    it. Every page has to open on it, or the first thing a new world
    shows is an error."""

    def test_every_page_of_an_empty_world_answers(self):
        client = ifma_app.app.test_client()
        pages, problems = page_checks.walk(ifma_app.app, client)
        self.assertEqual(problems, [], _report(problems))
        self.assertGreater(len(pages), 20)


class TestDrawnBadges(unittest.TestCase):

    def test_a_badge_id_follows_what_it_draws(self):
        """The gradient id was salted by hash() per start, and two marks on
        one page could share it while drawing different colours."""
        import re
        ids = lambda **kw: re.findall(r'id="(wm\w+)"', str(ifma_app.wordmark_svg("Formula X", **kw)))
        self.assertRegex(ids()[0], r"^wm[0-9a-f]{8}$")
        self.assertEqual(ids(), ids())
        self.assertNotEqual(ids(), ids(color="#069d78"))


class TestASecondCopy(unittest.TestCase):

    def test_it_sees_a_port_already_answered(self):
        import socket
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        s.listen(1)
        try:
            self.assertTrue(ifma_app.already_running(s.getsockname()[1]))
        finally:
            port = s.getsockname()[1]
            s.close()
        self.assertFalse(ifma_app.already_running(port))


class TestUntouchedFormsChangeNothing(FullWorld):

    def test_a_form_saved_as_it_opened_changes_nothing(self):
        """Open every edit form, press Save without touching it, and the
        database is exactly as it was. Three screens failed this on
        2026-11-15 - the circuit sliders stored their resting position,
        the bulk liveries page its placeholder colours, the bulk fastest
        laps page un-marked every invented lap - and Settings crashed."""
        pages, problems = page_checks.walk(ifma_app.app, self.client)
        self.assertEqual(problems, [], _report(problems))
        forms = page_checks.save_forms(ifma_app.app, pages)
        failures = page_checks.untouched_forms(
            ifma_app.app, self.client, pages, self.db_path)
        self.assertEqual(failures, [], "\n" + "\n".join(
            "  %s -> %s\n      %s" % f for f in failures))
        # And it did find the forms: one per kind of thing that can be edited.
        actions = " ".join(a for _p, a, _f in forms)
        for needle in ("/race-control/settings", "/race-control/circuits/1/edit", "/race-control/drivers/1/edit", "/race-control/entries/1/edit",
                       "/race-control/constructors/1/edit", "/race-control/seasons/1/edit", "/race-control/eras/1/edit",
                       "/race-control/championships/1/edit", "/race-control/rounds/1/edit", "/race-control/contracts/1/edit",
                       "/race-control/staff/1/edit", "/race-control/appointments/1/edit", "/race-control/newsdesk/posts/1/edit",
                       "/race-control/newsdesk/papers/1/edit", "/race-control/loans/1/edit", "/race-control/manufacturers/1/edit",
                       "/race-control/bulk/liveries", "/race-control/bulk/fastestlaps", "/race-control/bulk/laps", "/race-control/bulk/circuits",
                       "/results/save"):
            self.assertIn(needle, actions, "no save form found for " + needle)


class TestSavesWriteOnlyWhatWasChanged(FullWorld):
    """Each screen the form check caught, pinned by what it must still do
    when somebody DOES change something."""

    def _flashes(self, resp):
        with self.client.session_transaction() as s:
            return " | ".join(m for _c, m in s.get("_flashes", []))

    # -- Settings -------------------------------------------------------

    def test_settings_saves_again_and_keeps_whole_euros_whole(self):
        ifma_app.set_setting("money_on", "1")      # the prizes show while money is on
        self.db.commit()
        html = self._html("/race-control/settings")
        _links, forms = page_checks.read_page(html)
        form = next(f for f in forms if f["method"] == "post" and f["action"] == "/race-control/settings")
        fields = [(k, "7500000" if k == "tier1_prize" else v) for k, v in form["fields"]]
        r = self.client.post("/race-control/settings", data=MultiDict(fields))
        self.assertEqual(r.status_code, 302)
        self.assertEqual(ifma_app.get_setting("tier1_prize"), "7500000")
        self.assertEqual(ifma_app.get_setting("tier2_prize"), "5000000")

    def test_a_setting_put_where_it_stands_stores_nothing(self):
        count = lambda: self.db.execute("SELECT COUNT(*) FROM app_setting").fetchone()[0]
        before = count()
        ifma_app.set_setting("dash_motion", "drift")            # the default
        self.assertEqual(count(), before)
        ifma_app.set_setting("dash_motion", "rain")
        self.assertEqual(count(), before + 1)
        ifma_app.set_setting("dash_motion", "drift")            # back: the row follows
        self.assertEqual(ifma_app.get_setting("dash_motion"), "drift")

    # -- circuit sliders ------------------------------------------------

    def test_an_unrated_circuit_opens_not_set_and_stays_unrated(self):
        html = self._html("/race-control/circuits/1/edit")
        pick = html.split('name="complexity_score"', 1)[1].split("</select>", 1)[0]
        self.assertIn('<option value="">Not set</option>', pick)
        self.assertNotIn("selected", pick, "nothing chosen: the browser sends the empty first choice")

    def test_a_rating_somebody_chose_is_stored(self):
        self.client.post("/race-control/circuits/1/edit", data={
            "name": "Track", "gp_tag": "TRK", "complexity_score": "4", "difficulty_score": ""})
        row = self.db.execute("SELECT * FROM circuit WHERE id = 1").fetchone()
        self.assertEqual((row["complexity_score"], row["difficulty_score"]), (4, None))
        pick = self._html("/race-control/circuits/1/edit").split('name="complexity_score"', 1)[1].split("</select>", 1)[0]
        self.assertIn('<option value="4" selected>', pick)

    def test_a_new_circuit_starts_unrated_too(self):
        html = self._html("/race-control/circuits")
        self.assertNotIn('name="complexity_score" value="3"', html)
        self.assertNotIn('name="difficulty_score" value="3"', html)

    # -- bulk liveries --------------------------------------------------

    def test_the_liveries_page_shows_only_stored_colours(self):
        html = self._html("/race-control/bulk/liveries")
        self.assertIn('name="cp_2|Beta Racing" value="#112233"', html)
        self.assertIn('name="cs_2|Beta Racing" value=""', html)
        # The picker has no name, so its resting grey is never posted.
        self.assertNotRegex(html, r'<input type="color"[^>]*name=')

    def test_a_typed_livery_goes_to_every_season_of_the_entry(self):
        r = self.client.post("/race-control/bulk/liveries", data={
            "cp_1|Alpha GP": "#aa0000", "cs_1|Alpha GP": "", "ca_1|Alpha GP": "",
            "cp_2|Beta Racing": "#112233", "cs_2|Beta Racing": "", "ca_2|Beta Racing": ""})
        self.assertIn("2 season entries updated", self._flashes(r))
        self.assertEqual([self._entry(i)["color_primary"] for i in (1, 2, 3, 5)],
                         ["#aa0000", "#aa0000", None, "#112233"])
        self.assertIsNone(self._entry(1)["color_secondary"])

    def test_an_untouched_row_does_not_level_an_entrys_seasons(self):
        """Two seasons of one entry in different liveries. The page shows
        the later one; saving it untouched must not paint the earlier."""
        self.db.execute("UPDATE team_entry SET color_primary = '#111111' WHERE id = 1")
        self.db.execute("UPDATE team_entry SET color_primary = '#222222' WHERE id = 2")
        self.db.commit()
        self.client.post("/race-control/bulk/liveries", data={
            "cp_1|Alpha GP": "#222222", "cs_1|Alpha GP": "", "ca_1|Alpha GP": ""})
        self.assertEqual([self._entry(i)["color_primary"] for i in (1, 2)],
                         ["#111111", "#222222"])

    def test_text_that_is_not_a_colour_is_refused_by_name(self):
        r = self.client.post("/race-control/bulk/liveries", data={
            "cp_1|Alpha GP": "red", "cs_1|Alpha GP": "", "ca_1|Alpha GP": ""})
        said = self._flashes(r)
        self.assertIn("not a colour", said)
        self.assertIn("red", said)
        self.assertIsNone(self._entry(1)["color_primary"])

    # -- bulk fastest laps ----------------------------------------------

    def test_only_the_round_that_changed_leaves_the_ledger(self):
        """Two rounds with an invented lap each; one is changed."""
        self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                        "VALUES (9, 1, 1, 2)")
        self.db.execute("INSERT INTO race_result (id, race_id, driver_id, team_entry_id, "
                        "finish_position, status, fastest_lap) VALUES (9, 9, 1, 1, 1, 'classified', 1)")
        self.db.execute("INSERT INTO race_result (id, race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (10, 9, 2, 1, 2, 'classified')")
        self.db.execute("INSERT INTO data_note (table_name, row_id, column_name, kind, note, stamped) "
                        "VALUES ('race_result', 9, 'fastest_lap', 'arbitrary', 't', '2026-01-01')")
        self.db.commit()
        self.client.post("/race-control/bulk/fastestlaps", data={"season_id": 1, "fl_1": 1, "fl_9": 2})
        notes = [r["row_id"] for r in self.db.execute(
            "SELECT row_id FROM data_note WHERE column_name = 'fastest_lap' ORDER BY row_id")]
        self.assertEqual(notes, [1], "round 1 was not touched and stays marked invented")
        self.assertEqual(self.db.execute(
            "SELECT driver_id FROM race_result WHERE race_id = 9 AND fastest_lap = 1").fetchone()[0], 2)

    # -- the season page's two switches ---------------------------------

    def _own(self, sid, key):
        rid = self.db.execute("SELECT id FROM season_rule WHERE rule_key = ?", (key,)).fetchone()[0]
        row = self.db.execute("SELECT value FROM season_rule_value WHERE season_id = ? "
                              "AND rule_id = ?", (sid, rid)).fetchone()
        return row["value"] if row else None

    def test_a_switch_nobody_moved_is_not_written(self):
        # Season 4: nothing set anywhere. Both boxes unticked, as they open.
        self.client.post("/race-control/seasons/4/scoring", data={"penalty_threshold": ""})
        self.assertIsNone(self._own(4, "fl_points"))
        self.assertIsNone(self._own(4, "penalty_points"))

    def test_a_switch_that_was_moved_is_written_and_put_back_follows_the_era(self):
        self.client.post("/race-control/seasons/4/scoring", data={"fl_points": "1"})
        self.assertEqual(self._own(4, "fl_points"), "Yes")
        # Season 2 is in the era that counts penalty points: off is a departure...
        self.client.post("/race-control/seasons/2/scoring", data={"penalty_threshold": "5"})
        self.assertEqual(self._own(2, "penalty_points"), "No")
        # ...and back on is the era's own setting again, so nothing is stored.
        self.client.post("/race-control/seasons/2/scoring", data={"penalty_points": "1",
                                                     "penalty_threshold": "5"})
        self.assertIsNone(self._own(2, "penalty_points"))

    # -- contracts ------------------------------------------------------

    def test_a_contract_with_no_role_keeps_none(self):
        html = self._html("/race-control/contracts/1/edit")
        self.assertIn('<option value="" selected>Not set</option>', html)
        self.db.execute("UPDATE contract SET role = 'Second' WHERE id = 2")
        self.db.commit()
        self.assertNotIn(">Not set</option>", self._html("/race-control/contracts/2/edit"))

    # -- colours --------------------------------------------------------

    def test_a_colour_is_hex_or_it_is_not_a_colour(self):
        for good in ("#abc", "#A1B2C3", " #112233 "):
            self.assertEqual(ifma_app.clean_colour(good), good.strip())
        for bad in ("", None, "red", "#12", "#12345", "#1234567", "112233",
                    '"><script>alert(1)</script>', "#fff; color:red", "hsl(1 2% 3%)"):
            self.assertIsNone(ifma_app.clean_colour(bad), bad)

    def test_a_championships_colour_cannot_carry_markup(self):
        payload = '"><script>alert(1)</script>'
        self.db.execute("UPDATE championship SET accent_color = '#123456' WHERE id = 1")
        self.db.commit()
        r = self.client.post("/race-control/championships/1/edit", data={
            "name": "Formula X", "tier": "1", "accent_color": payload})
        self.assertIn("not a colour", self._flashes(r))
        self.assertEqual(self.db.execute(
            "SELECT accent_color FROM championship WHERE id = 1").fetchone()[0], "#123456")
        self.assertNotIn("<script>alert(1)", self._html("/championships"))

    def test_the_drawn_badge_escapes_whatever_colour_it_is_given(self):
        svg = str(ifma_app.wordmark_svg("Alpha", 28, '"><script>x</script>'))
        self.assertNotIn("<script>", svg)

    def test_a_season_entry_refuses_a_colour_that_is_not_one(self):
        before = self._count()
        r = self.client.post("/race-control/entries/add", data={
            "franchise_id": "2", "season_id": "2", "team_name": "Beta Racing",
            "manufacturer_id": "2", "color_primary": "blue"})
        self.assertEqual(r.status_code, 200)
        page = r.get_data(as_text=True)
        self.assertIn("not a colour", page)
        self.assertIn('value="blue"', page, "what was typed is still in the form")
        self.assertEqual(self._count(), before)
        r = self.client.post("/race-control/entries/5/edit", data={
            "team_name": "Beta Racing", "manufacturer_id": "2", "color_primary": "blue"})
        self.assertIn("not a colour", self._flashes(r))
        self.assertEqual(self._entry(5)["color_primary"], "#112233")


class TestSmallRepairs(SeasonEntryWorld):
    """The visible slips of the 2026-11-15 review, each held where it was put."""


    # -- messages carry their kind (B19) ---------------------------------

    def test_every_message_says_what_kind_it_is(self):
        """flash(text) with no kind is how a refusal came out dressed as a
        success: the page guessed from the words. Nothing new may rely on
        a guess."""
        import ast
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "app.py"),
                  encoding="utf-8") as f:
            tree = ast.parse(f.read())
        bare = [n.lineno for n in ast.walk(tree)
                if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "flash"
                and len(n.args) + len(n.keywords) < 2
                and not any(isinstance(a, ast.Starred) for a in n.args)]
        self.assertEqual(bare, [], "flash() without a kind on these lines of app.py")

    def test_a_refusal_arrives_as_a_refusal(self):
        r = self.client.post("/race-control/settings/remove-test-data", data={"confirm": "no"},
                             follow_redirects=True)
        html = r.get_data(as_text=True)
        self.assertIn("Nothing was deleted", html)
        self.assertRegex(html, r'<p class="note-line note-warn">Type REMOVE')
        self.assertNotIn('class="note-line note-ok"', html)

    def test_a_success_arrives_as_a_success(self):
        r = self.client.post("/race-control/drivers/add", data={"full_name": "Cy"}, follow_redirects=True)
        self.assertRegex(r.get_data(as_text=True),
                         r'<p class="note-line note-ok">Driver &#39;Cy&#39; added')

    # -- a start writes nothing (B23) ------------------------------------

    def test_a_second_start_leaves_the_file_as_it_was(self):
        def state():
            con = sqlite3.connect(self.db_path)
            try:
                return {t: con.execute('SELECT * FROM "%s"' % t).fetchall()
                        for (t,) in con.execute(
                            "SELECT name FROM sqlite_master WHERE type = 'table'")}
            finally:
                con.close()
        init_db()          # the fixture names its year by hand; a start derives it
        before = state()
        init_db()
        after = state()
        self.assertEqual([t for t in before if before[t] != after.get(t)], [],
                         "a start changed these tables, the id counters included")

    def test_a_missing_default_category_comes_back_and_only_that(self):
        self.db.execute("DELETE FROM news_category WHERE name = 'tech'")
        self.db.commit()
        n = self.db.execute("SELECT COUNT(*) FROM news_category").fetchone()[0]
        init_db()
        self.assertEqual(self.db.execute(
            "SELECT COUNT(*) FROM news_category").fetchone()[0], n + 1)

    # -- places before a result (B16) ------------------------------------

    # -- carrying a grid is for a season that has not raced (B18) --------

    # -- a wrong address (U05) -------------------------------------------

    def test_a_wrong_address_answers_in_the_apps_own_frame(self):
        r = self.client.get("/formula-x/season99")
        self.assertEqual(r.status_code, 404)
        html = r.get_data(as_text=True)
        self.assertIn("That page is not here", html)
        self.assertIn('href="/"', html)
        self.assertIn('class="mast"', html, "the app's frame, not a bare page")

    def test_a_form_address_opened_as_a_page_says_so(self):
        r = self.client.get("/race-control/seasons/1/end")
        self.assertEqual(r.status_code, 405)
        self.assertIn("only takes a form", r.get_data(as_text=True))

    # -- a form from another website (F04) -------------------------------

    def test_a_post_from_another_site_is_refused_and_changes_nothing(self):
        before = self._count("driver")
        for origin in ("http://evil.example", "null", "http://localhost.evil.example",
                       "http://127.0.0.1:9999"):
            r = self.client.post("/race-control/drivers/1/delete", headers={"Origin": origin})
            self.assertEqual(r.status_code, 403, origin)
            self.assertIn("did not come from this app", r.get_data(as_text=True))
            r = self.client.post("/race-control/drivers/add", data={"full_name": "Mallory"},
                                 headers={"Origin": origin})
            self.assertEqual(r.status_code, 403, origin)
        self.assertEqual(self._count("driver"), before)

    def test_the_apps_own_forms_still_post(self):
        before = self._count("driver")
        # A browser on this app names the app; the test client and a local
        # script name nothing.
        r = self.client.post("/race-control/drivers/add", data={"full_name": "Own"},
                             headers={"Origin": "http://localhost"})
        self.assertEqual(r.status_code, 302)
        r = self.client.post("/race-control/drivers/add", data={"full_name": "Plain"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self._count("driver"), before + 2)

    def test_reading_is_never_refused(self):
        r = self.client.get("/race-control/drivers", headers={"Origin": "http://evil.example"})
        self.assertEqual(r.status_code, 200)

    # -- the stylesheet's part -------------------------------------------

    def test_the_page_carries_its_own_tab_icon(self):
        self.assertIn('<link rel="icon" type="image/svg+xml" href="/static/fw/icon.svg"', self._html("/"))

    # -- flags -----------------------------------------------------------

    def test_canada_has_its_leaf_and_bulgaria_its_three_bands(self):
        ca = str(ifma_app.flag_svg("ca", 30))
        self.assertIn('<path d="M15.00 4.90', ca)                 # the leaf's tip
        self.assertIn('<rect width="7.5" height="21" fill="#d52b1e"/>', ca)
        self.assertIn('<rect x="22.5" width="7.5" height="21" fill="#d52b1e"/>', ca)
        bg = str(ifma_app.flag_svg("bg", 30))
        for colour in ("#ffffff", "#00966e", "#d62612"):
            self.assertIn('fill="%s"' % colour, bg)


class TestPlacesLevelOnPoints(IsolatedDBTestCase):
    """The user's rule, recorded 2026-11-15: level on points, a countback
    of finishing places decides - most wins, then most seconds, and so on -
    never the driver's name. Level on everything, the place is shared."""

    SCHEME = "25,18,15,12,10,8,6,4,2,1"

    def setUp(self):
        super().setUp()
        db = self.db
        db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 0', 1)")
        db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        db.execute("INSERT INTO era (id, championship_id, name, points_scheme) "
                   "VALUES (1, 1, 'E', ?)", (self.SCHEME,))
        db.execute("INSERT INTO season (id, era_id, year_id, season_number, is_completed) "
                   "VALUES (1, 1, 1, 1, 1)")
        db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'M')")
        db.execute("INSERT INTO circuit (id, name) VALUES (1, 'C')")
        db.execute("INSERT INTO franchise (id, original_name) VALUES (1, 'T1'), (2, 'T2')")
        db.execute("INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
                   "team_name) VALUES (1, 1, 1, 1, 'T1'), (2, 2, 1, 1, 'T2')")
        for n in (1, 2, 3):
            db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                       "VALUES (?, 1, 1, ?)", (n, n))
        db.commit()

    def _drive(self, did, name, *finishes, te=1):
        """`finishes` is one place per round, None for a round not started."""
        if not self.db.execute("SELECT 1 FROM driver WHERE id = ?", (did,)).fetchone():
            self.db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (did, name))
        for rnd, pos in enumerate(finishes, 1):
            if pos is not None:
                self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                                "finish_position, status) VALUES (?, ?, ?, ?, 'classified')",
                                (rnd, did, te, pos))
        self.db.commit()
        ifma_app.invalidate_standings()

    def _order(self):
        drivers, _t, _u, _n = ifma_app.compute_standings(1)
        return [(d["name"], d["rank"]) for d in drivers]

    def test_more_second_places_beats_more_podiums(self):
        # Both on 55 with one win. Zed has a second; Abe has two thirds -
        # one podium more, which used to put him ahead.
        self._drive(1, "Abe", 1, 3, 3)          # 25 + 15 + 15
        self._drive(2, "Zed", 1, 2, 4)          # 25 + 18 + 12
        self.assertEqual(self._order(), [("Zed", 1), ("Abe", 2)])

    def test_the_name_decides_nothing(self):
        # 24 points each and no win. Zed has a second place, so the
        # countback gives it to him; the alphabet used to give it to Abe.
        self._drive(1, "Abe", 4, 4, None)       # 12 + 12
        self._drive(2, "Zed", 2, 7, None)       # 18 + 6
        self.assertEqual(self._order(), [("Zed", 1), ("Abe", 2)])

    def test_level_on_everything_shares_the_place(self):
        self._drive(1, "Abe", 1, 2, None)
        self._drive(2, "Zed", 2, 1, None)
        self._drive(3, "Cy", 3, 3, None)
        self.assertEqual(self._order(), [("Abe", 1), ("Zed", 1), ("Cy", 3)])
        drivers, _t, _u, _n = ifma_app.compute_standings(1)
        self.assertEqual([d["level"] for d in drivers], [True, True, False])

    def test_a_shared_place_is_paid_as_the_place_it_is(self):
        self._drive(1, "Abe", 1, 2, None)
        self._drive(2, "Zed", 2, 1, None)
        self._drive(3, "Cy", 3, 3, None)
        self._drive(4, "Di", 4, 4, None)
        with ifma_app.app.test_request_context():
            rows = {d: engine.driver_slp_rows(d)[0] for d in (1, 2, 3)}
        self.assertEqual(rows[1]["rank"], rows[2]["rank"])
        self.assertEqual(rows[1]["bonus"], rows[2]["bonus"])
        self.assertGreater(rows[1]["bonus"], 0)
        self.assertEqual(rows[3]["rank"], 3)

    def test_the_season_page_prints_the_shared_place_once_for_each(self):
        for did, name, te in ((1, "Abe", 1), (2, "Zed", 2)):
            self.db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (did, name))
            self.db.execute("INSERT INTO contract (driver_id, team_entry_id, priority_order) "
                            "VALUES (?, ?, 1)", (did, te))
        self._drive(1, "Abe", 1, 2, None, te=1)
        self._drive(2, "Zed", 2, 1, None, te=2)
        board = ifma_app.season_board(1)
        self.assertEqual([(d["name"], d["rank"], d["level"]) for d in board["drivers"]],
                         [("Abe", 1, True), ("Zed", 1, True)])
        # And the last leaderboard IS the standings.
        last = board["splits"][-1]["rows"] if board["splits"] else []
        self.assertEqual([(r["name"], r["rank"]) for r in last], [("Abe", 1), ("Zed", 1)])

    def test_a_drivers_team_is_the_one_they_last_raced_for(self):
        self._drive(1, "Abe", 1, None, None, te=1)
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (3, 1, 2, 2, 'classified')")
        self.db.commit()
        ifma_app.invalidate_standings()
        drivers, _t, _u, _n = ifma_app.compute_standings(1)
        self.assertEqual(drivers[0]["team"], "T2")
        self.assertEqual(drivers[0]["points"], 25 + 18)

    def test_constructors_level_on_points_go_by_countback_too(self):
        self._drive(1, "Abe", 1, 3, 3, te=1)    # T1: 55, one win, no second
        self._drive(2, "Zed", 1, 2, 4, te=2)    # T2: 55, one win, one second
        _d, teams, _u, _n = ifma_app.compute_standings(1)
        self.assertEqual([t["name"] for t in teams], ["T2", "T1"])
        ranks, order = ifma_app.constructor_ranks(1)
        self.assertEqual(order, [2, 1])


class TestEndingASeason(SeasonEntryWorld):
    """Ending a season is plan, preview, apply, record, undo. Until
    2026-11-16 no page could end one, and the address behind it closed a
    season with no rounds in it, charged teams, wrote its own headlines
    and could not be reversed (review of 2026-11-15, B02 and E04)."""

    S5 = 3          # Formula X season 5: running, one round, no result

    def _flashes(self):
        with self.client.session_transaction() as s:
            return " | ".join(m for _c, m in s.pop("_flashes", []))

    def _race_it(self):
        """Ada wins the one round of season 5 for Alpha, Bo is second."""
        for did, pos in ((1, 1), (2, 2)):
            self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                            "finish_position, status) VALUES (3, ?, 3, ?, 'classified')",
                            (did, pos))
        self.db.commit()
        ifma_app.invalidate_standings()

    def _done(self, sid=3):
        return self.db.execute("SELECT is_completed FROM season WHERE id = ?",
                               (sid,)).fetchone()[0]

    def _money_setup(self):
        self.db.execute("UPDATE team_entry SET current_budget = 10000000 WHERE id = 3")
        self.db.execute("UPDATE contract SET salary = 1000000 "
                        "WHERE driver_id = 1 AND team_entry_id = 3")
        self.db.execute("UPDATE driver SET base_value = 400000 WHERE id = 1")
        self.db.commit()

    # -- the preview ----------------------------------------------------

    def test_looking_changes_nothing(self):
        """The preview runs the ending for real and takes it back."""
        self._race_it()
        self._money_setup()
        ifma_app.set_setting("money_on", "1")
        self.db.commit()
        before = page_checks.dump(self.db_path)
        html = self._html("/race-control/seasons/formula-x/5/end")
        self.assertEqual(page_checks.differences(before, page_checks.dump(self.db_path)), [])
        self.assertEqual(self._done(), 0)
        # ...and it shows what the ending WOULD do, value by value.
        self.assertIn("Ada", html)
        self.assertIn("10,000,000 to 17,900,000", html)
        self.assertIn("400,000 to 1,500,000", html)
        self.assertIn("Nothing is filed in the newsroom", html)

    def test_the_preview_names_the_champions(self):
        self._race_it()
        html = self._html("/race-control/seasons/formula-x/5/end")
        self.assertIn('<dt>Drivers\' champion</dt><dd class="who">Ada</dd>', html)
        self.assertIn('<dt>Constructors\' champion</dt><dd class="who">Alpha', html)
        self.assertIn("A Crown Championship: both titles in one season", html)

    def test_with_money_parked_the_preview_says_no_money_moves(self):
        self._race_it()
        self._money_setup()
        html = self._html("/race-control/seasons/formula-x/5/end")
        self.assertIn("No money moves", html)
        self.assertNotIn("17,900,000", html)

    # -- refusals -------------------------------------------------------

    def test_a_season_nobody_raced_is_refused_without_the_word(self):
        r = self.client.post("/race-control/seasons/3/end")
        self.assertEqual(r.status_code, 302)
        self.assertIn("/race-control/seasons/formula-x/5/end", r.headers["Location"])
        self.assertIn("Type END", self._flashes())
        self.assertEqual(self._done(), 0)
        self.assertEqual(self._count("season_close"), 0)
        # In words, it goes through.
        self.client.post("/race-control/seasons/3/end", data={"confirm": "END"})
        self.assertEqual(self._done(), 1)

    def test_a_finished_season_cannot_be_ended_again(self):
        self.client.post("/race-control/seasons/1/end")
        self.assertIn("already finished", self._flashes())
        self.assertEqual(self._count("season_close"), 0)

    def test_what_is_missing_is_named(self):
        missing = ifma_app.season_end_missing(self.db, 3)
        self.assertEqual([m["level"] for m in missing], ["stop"])
        self.assertIn("No round has a result", missing[0]["text"])
        self._race_it()
        self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                        "VALUES (30, 3, 1, 2)")
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (3, 2, 3, 1, 'classified')")
        self.db.commit()
        texts = " ".join(m["text"] for m in ifma_app.season_end_missing(self.db, 3))
        self.assertIn("1 round with no result: round 2 (Track)", texts)
        self.assertIn("A finishing place is shared in round 1 (place 1)", texts)
        self.assertNotIn("stop", [m["level"] for m in ifma_app.season_end_missing(self.db, 3)])

    # -- the ending -----------------------------------------------------

    def test_ending_marks_it_finished_takes_a_snapshot_and_keeps_a_record(self):
        self._race_it()
        stories = self._count("news_log")
        r = self.client.post("/race-control/seasons/3/end")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self._done(), 1)
        close = self.db.execute("SELECT * FROM season_close").fetchone()
        self.assertEqual((close["season_id"], close["money_on"], close["reopened_at"]),
                         (3, 0, None))
        self.assertRegex(close["snapshot"],
                         r"^ifma-\d{8}-\d{6}-before-ending-formula-x-season-5\.db$")
        self.assertTrue(os.path.exists(os.path.join(ifma_app.backup_dir(), close["snapshot"])))
        # It says nothing to the newsroom.
        self.assertEqual(self._count("news_log"), stories)

    def test_the_snapshot_holds_the_season_still_running(self):
        self._race_it()
        self.client.post("/race-control/seasons/3/end")
        name = self.db.execute("SELECT snapshot FROM season_close").fetchone()[0]
        copy = sqlite3.connect(os.path.join(ifma_app.backup_dir(), name))
        self.assertEqual(copy.execute(
            "SELECT is_completed FROM season WHERE id = 3").fetchone()[0], 0)
        copy.close()

    def test_money_parked_no_budget_and_no_value_is_touched(self):
        self._race_it()
        self._money_setup()
        self.client.post("/race-control/seasons/3/end")
        self.assertEqual(self._entry(3)["current_budget"], 10000000)
        self.assertEqual(self.db.execute(
            "SELECT base_value FROM driver WHERE id = 1").fetchone()[0], 400000)
        self.assertEqual(self._count("loan"), 0)

    def test_money_on_the_rules_run_and_reopening_puts_every_value_back(self):
        self._race_it()
        self._money_setup()
        ifma_app.set_setting("money_on", "1")
        self.db.commit()
        self.client.post("/race-control/seasons/3/end")
        # 10 M - 1 M salary - 1.1 M to lift Ada to the floor + the 10 M prize.
        self.assertEqual(self._entry(3)["current_budget"], 17900000)
        self.assertEqual(self.db.execute(
            "SELECT base_value FROM driver WHERE id = 1").fetchone()[0], 1500000)
        self.client.post("/race-control/seasons/3/reopen")
        self.assertEqual(self._done(), 0)
        self.assertEqual(self._entry(3)["current_budget"], 10000000)
        self.assertEqual(self.db.execute(
            "SELECT base_value FROM driver WHERE id = 1").fetchone()[0], 400000)
        self.assertIsNotNone(self.db.execute(
            "SELECT reopened_at FROM season_close").fetchone()[0])
        # And it can be ended again, which keeps a second record.
        self.client.post("/race-control/seasons/3/end")
        self.assertEqual(self._entry(3)["current_budget"], 17900000)
        self.assertEqual(self._count("season_close"), 2)

    def test_the_title_and_the_licence_bonus_come_and_go_with_the_ending(self):
        self._race_it()
        slp = lambda: self.db.execute("SELECT total_slp FROM driver WHERE id = 1").fetchone()[0]
        titles = lambda: self.db.execute(
            "SELECT stat_championships FROM franchise WHERE id = 1").fetchone()[0]
        with ifma_app.app.test_request_context():
            ifma_app.recompute_slp()
            ifma_app.get_flask_db().commit()
        running = slp()
        self.assertEqual(titles(), 0)
        self.client.post("/race-control/seasons/3/end")
        self.assertGreater(slp(), running, "the champion's bonus is paid once it is over")
        self.assertEqual(titles(), 1)
        self.client.post("/race-control/seasons/3/reopen")
        self.assertEqual(slp(), running)
        self.assertEqual(titles(), 0)

    def test_a_season_the_import_finished_reopens_by_clearing_the_mark(self):
        r = self.client.post("/race-control/seasons/1/reopen")
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self._done(1), 0)
        self.assertIn("marked finished by the import", self._flashes())
        self.assertEqual(self._count("season_close"), 0)

    def test_the_bare_routine_still_answers_as_it_did(self):
        self._race_it()
        out = ifma_app.process_season_end(3)
        self.assertEqual(out["season_id"], 3)
        self.assertEqual(out["events"][-1], "[OK] Season end processing complete.")
        self.assertEqual(ifma_app.process_season_end(3), {"error": "Season is already completed."})
        self.assertEqual(ifma_app.process_season_end(999), {"error": "Season not found."})

    # -- the page that holds the tools ----------------------------------

    def test_manage_says_where_the_season_stands_and_what_it_lacks(self):
        html = self._html("/race-control/seasons/formula-x/5")
        self.assertIn("End the season", html)
        self.assertIn("No round has a result", html)
        self.assertIn('href="/race-control/seasons/formula-x/5/end"', html)
        self.assertNotIn("Re-open season", html)
        done = self._html("/race-control/seasons/formula-x/1")
        self.assertIn("Re-open season 1", done)
        self.assertIn("marked finished by the import", done)
        self.assertNotIn("End the season", done)

    def test_delete_says_what_is_in_the_way(self):
        html = self._html("/race-control/seasons/formula-x/1")
        self.assertIn("This one still has 1 round, 1 result, 2 season entries.", html)
        self.client.post("/race-control/seasons/1/delete")
        self.assertIn("1 round, 1 result, 2 season entries", self._flashes())
        self.assertEqual(self._count("season"), 4)

    def test_an_empty_season_is_deleted_from_manage(self):
        self.db.execute("INSERT INTO season (id, era_id, year_id, season_number) "
                        "VALUES (9, 1, 1, 9)")
        self.db.commit()
        self.assertIn("It is empty", self._html("/race-control/seasons/formula-x/9"))
        r = self.client.post("/race-control/seasons/9/delete")
        self.assertTrue(r.headers["Location"].endswith("/championships/1"))
        self.assertEqual(self._count("season"), 4)

    # -- the calendar ---------------------------------------------------

    def _cal(self, **rows):
        data = {"span": "4"}
        data.update(rows)
        return self.client.post("/race-control/seasons/3/calendar/save", data=data)

    def _rounds(self, sid=3):
        return [(r["round_number"], r["circuit_id"], r["is_cancelled"]) for r in self.db.execute(
            "SELECT * FROM race WHERE season_id = ? ORDER BY round_number", (sid,))]

    def test_the_calendar_adds_moves_and_removes_rounds(self):
        self.db.execute("INSERT INTO circuit (id, name) VALUES (2, 'Ring')")
        self.db.commit()
        self._cal(circuit_1="1", circuit_2="2", circuit_3="2", circuit_4="")
        self.assertEqual(self._rounds(), [(1, 1, 0), (2, 2, 0), (3, 2, 0)])
        self.assertIn("2 added", self._flashes())
        self._cal(circuit_1="2", circuit_2="2", circuit_3="", circuit_4="")
        self.assertEqual(self._rounds(), [(1, 2, 0), (2, 2, 0)])
        self.assertIn("1 moved to another circuit, 1 removed", self._flashes())

    def test_the_calendar_stays_once_rounds_exist(self):
        """The old builder vanished after the first six rounds."""
        html = self._html("/race-control/seasons/formula-x/5")
        self.assertEqual(html.count('name="circuit_'), 7)       # round 1 and six free rows
        self.assertEqual(self._html("/race-control/seasons/formula-x/5?rounds=24").count('name="circuit_'), 24)

    def test_a_round_with_results_is_not_removed_or_cancelled(self):
        self._race_it()
        self._cal(circuit_1="", cancel_1="1")
        self.assertEqual(self._rounds(), [(1, 1, 0)])
        self.assertIn("a round with results is a record", self._flashes())

    def test_a_cancelled_round_is_not_a_round_to_fill(self):
        def empty_rounds():
            for _n, _i, _b, checks in ifma_app.health_checks():
                for c in checks:
                    if c[0] == "Rounds with no result":
                        return c[1]
        with ifma_app.app.test_request_context():
            before = empty_rounds()
        self._cal(circuit_1="1", cancel_1="1")
        self.assertEqual(self._rounds(), [(1, 1, 1)])
        with ifma_app.app.test_request_context():
            self.assertEqual(empty_rounds(), before - 1)
        self.assertEqual(ifma_app.compute_standings(3)[3], 0, "no round left to score")
        board = ifma_app.season_board(3)
        self.assertEqual([r["cancelled"] for r in board["rounds"]], [True])
        self.assertIn("Cancelled", self._html("/formula-x/season5"))

    def test_the_cancelled_weather_note_is_carried_once(self):
        self.db.execute("UPDATE race SET weather_tag = 'Canceled' WHERE id = 3")
        self.db.execute("DELETE FROM app_setting WHERE key = 'cancelled_carried'")
        self.db.commit()
        init_db()
        self.assertEqual(self._rounds(), [(1, 1, 1)])
        # Restored by hand, it is not cancelled again by the next start.
        self.db.execute("UPDATE race SET is_cancelled = 0 WHERE id = 3")
        self.db.commit()
        init_db()
        self.assertEqual(self._rounds(), [(1, 1, 0)])

    # -- the Races list -------------------------------------------------

    def test_the_races_list_opens_on_one_season(self):
        r = self.client.get("/race-control/rounds")
        self.assertEqual(r.status_code, 302)
        self.assertRegex(r.headers["Location"], r"/race-control/rounds\?season_id=[34]$")
        html = self._html("/race-control/rounds?season_id=3")
        self.assertIn('id="pick-season" name="season_id"', html)
        self.assertNotIn("Show every season", html)

    # -- snapshots and the switch ---------------------------------------

    def test_a_labelled_snapshot_is_never_pruned(self):
        path = ifma_app.snapshot_database(stamp="20260101-000000",
                                          label="Before ending Formula X, season 5!")
        self.assertTrue(path.endswith("ifma-20260101-000000-before-ending-formula-x-season-5.db"))
        for i in range(1, 6):
            ifma_app.snapshot_database(stamp="20260101-0000%02d" % i, keep=2)
        self.assertIn(os.path.basename(path), os.listdir(ifma_app.backup_dir()))

    def test_money_is_parked_until_settings_says_otherwise(self):
        self.assertFalse(ifma_app.money_on())
        html = self._html("/race-control/settings")
        _links, forms = page_checks.read_page(html)
        form = next(f for f in forms if f["method"] == "post" and f["action"] == "/race-control/settings")
        self.assertNotIn("money_on", dict(form["fields"]))        # unticked
        self.client.post("/race-control/settings", data=MultiDict(form["fields"] + [("money_on", "1")]))
        with ifma_app.app.test_request_context():
            self.assertTrue(ifma_app.money_on())
        self.assertIn('name="money_on" value="1" checked', self._html("/race-control/settings"))


class TestTheResultsScreen(SeasonEntryWorld):
    """Where a round goes in. Season 5 of Formula X (id 3) has one round
    (race 3) and Alpha's two drivers: contract 5 is Ada, contract 6 is Bo."""

    URL = "/race-control/seasons/formula-x/5/results"

    def _flashes(self):
        with self.client.session_transaction() as s:
            return " | ".join(m for _c, m in s.pop("_flashes", []))

    def _save(self, **fields):
        data = {"race_id": "3", "circuit_id": "1", "fastest_lap": "0"}
        data.update(fields)
        return self.client.post("/race-control/seasons/3/results/save", data=data)

    def _results(self, race=3):
        return [(r["driver_id"], r["team_entry_id"], r["finish_position"], r["status"],
                 r["fastest_lap"]) for r in self.db.execute(
                     "SELECT * FROM race_result WHERE race_id = ? ORDER BY driver_id, "
                     "team_entry_id", (race,))]

    def _second_seat(self):
        """Ada also signs for Beta in the same season."""
        self.db.execute("INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
                        "team_name) VALUES (6, 2, 3, 2, 'Beta Racing')")
        self.db.execute("INSERT INTO contract (id, driver_id, team_entry_id, priority_order) "
                        "VALUES (9, 1, 6, 1)")
        self.db.commit()

    # -- what is on the page --------------------------------------------

    def test_the_page_has_quick_entry_and_asks_for_no_licence_points(self):
        html = self._html(self.URL)
        for box in ('id="qe-order"', 'id="qe-dnf"', 'id="qe-fl"', 'id="qe-fill"'):
            self.assertIn(box, html)
        self.assertNotIn('name="slp_', html, "licence points are worked out, not typed")
        self.assertNotRegex(html, r'id="qe-(order|dnf|fl)"[^>]*\bname=',
                            "quick entry fills the grid; it is not posted itself")
        self.assertIn('data-cid="5"', html)
        self.assertRegex(html, r'data-cid="5"[^>]* data-i="\d+"\s+data-number="[^"]*" data-name="ada"')

    def test_leaving_with_typed_work_asks_first(self):
        self.assertRegex(self._html(self.URL), r'<form class="form" id="results" method="post"[^>]* data-guard>')
        here = os.path.dirname(os.path.abspath(__file__))
        with open(os.path.join(here, "static", "fw", "fw.js"), encoding="utf-8") as f:
            js = f.read()
        self.assertIn('form[data-guard]', js)
        self.assertIn('window.addEventListener("beforeunload"', js)
        for name in ("bulk_circuits", "bulk_fl", "bulk_laps", "bulk_liveries"):
            with open(os.path.join(here, "templates", "fw_ws_" + name + ".html"), encoding="utf-8") as f:
                self.assertRegex(f.read(), r'<form class="form" method="post"[^>]* data-guard>', name)

    def test_done_saves(self):
        """"Done" sat beside Save and threw the round away."""
        html = self._html(self.URL)
        self.assertIn('name="go" value="done">Save and close</button>', html)
        self.assertNotRegex(html, r'<a class="btn btn-ghost"[^>]*>Done</a>')
        r = self._save(pos_5="1", go="done")
        self.assertTrue(r.headers["Location"].endswith("/formula-x/season5"))
        self.assertEqual(self._results(), [(1, 3, 1, "classified", 0)])

    # -- a row is a contract --------------------------------------------

    def test_a_driver_with_two_seats_has_a_row_and_a_result_for_each(self):
        self._second_seat()
        self._save(pos_5="1")                                  # Ada wins it for Alpha
        html = self._html(self.URL)
        self.assertRegex(html, r'name="pos_5"[^>]* value="1"')
        self.assertRegex(html, r'name="pos_9"[^>]* value=""', "her Beta row is empty")
        # Saved untouched, the win stays where it was driven.
        _links, forms = page_checks.read_page(html)
        form = next(f for f in forms if f["action"].endswith("/results/save"))
        page_checks.post_back(self.client, form["action"], form)
        self.assertEqual(self._results(), [(1, 3, 1, "classified", 0)])

    def test_one_result_a_round_for_a_driver(self):
        self._second_seat()
        self._save(pos_5="1", pos_9="2")
        self.assertEqual(self._results(), [(1, 3, 1, "classified", 0)])
        self.assertIn("already a result in this round under another team", self._flashes())

    def test_signing_a_second_seat_says_so(self):
        self.db.execute("INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
                        "team_name) VALUES (6, 2, 3, 2, 'Beta Racing')")
        self.db.commit()
        self.client.post("/race-control/contracts/add", data={
            "driver_id": "1", "team_entry_id": "6", "role_select": "Lead", "priority_order": "1"})
        self.assertIn("already has a seat this season, with Alpha", self._flashes())
        self.assertEqual(self._count("contract"), 9)

    # -- emptying a row --------------------------------------------------

    def test_an_emptied_row_is_gone_not_a_ghost(self):
        self._save(pos_5="1", pos_6="2")
        self._save(pos_5="", status_5="-", pos_6="2")
        self.assertEqual(self._results(), [(2, 3, 2, "classified", 0)])

    def test_a_fastest_lap_can_be_taken_off_again(self):
        self._save(pos_5="1", pos_6="2", fastest_lap="5")
        self.assertEqual(self._results()[0][4], 1)
        self.assertIn('name="fastest_lap" value="0"', self._html(self.URL))
        self._save(pos_5="1", pos_6="2", fastest_lap="0")
        self.assertEqual([r[4] for r in self._results()], [0, 0])

    # -- what looks wrong ------------------------------------------------

    def test_a_shared_place_is_saved_and_said(self):
        self._save(pos_5="1", pos_6="1")
        self.assertEqual(len(self._results()), 2, "nothing typed is thrown away")
        said = self._flashes()
        self.assertIn("place 1 is shared by Ada and Bo", said)
        self.assertIn("tick Dead heat", said)
        self.assertIn("Look at this round again: place 1 is shared by Ada and Bo", self._html(self.URL))

    def test_a_dead_heat_is_confirmed_and_then_left_alone(self):
        self._save(pos_5="1", pos_6="1", dead_heat="1")
        self.assertNotIn("is shared by", self._flashes())
        self.assertEqual(self.db.execute(
            "SELECT dead_heat FROM race WHERE id = 3").fetchone()[0], 1)
        self.assertEqual(ifma_app.round_problems(self.db, 3), [])
        self.assertNotIn("shared", " ".join(
            m["text"] for m in ifma_app.season_end_missing(self.db, 3)))
        self.assertRegex(self._html(self.URL), r'name="dead_heat" value="1" checked')

    def test_no_winner_and_a_gap_are_said(self):
        self._save(pos_5="2", pos_6="4")
        said = self._flashes()
        self.assertIn("nobody is first", said)
        self.assertIn("no driver in place 3", said)

    # -- totals are rebuilt at once --------------------------------------

    def test_career_totals_and_licences_follow_the_save(self):
        stat = lambda col, did=1: self.db.execute(
            "SELECT %s FROM driver WHERE id = ?" % col, (did,)).fetchone()[0]
        with ifma_app.app.test_request_context():
            ifma_app.recompute_totals()
            ifma_app.get_flask_db().commit()
        wins, slp = stat("stat_wins"), stat("total_slp")
        lineage = self.db.execute("SELECT stat_total_wins FROM franchise WHERE id = 1").fetchone()[0]
        self._save(pos_5="1", pos_6="2")
        self.assertEqual(stat("stat_wins"), wins + 1)
        self.assertGreater(stat("total_slp"), slp)
        self.assertEqual(self.db.execute(
            "SELECT stat_total_wins FROM franchise WHERE id = 1").fetchone()[0], lineage + 1)
        # And back again when the win is corrected to a second place.
        self._save(pos_5="2", pos_6="1")
        self.assertEqual(stat("stat_wins"), wins)
        self.assertEqual(stat("stat_wins", 2), 1)
        self.assertRegex(self._html(self.URL), r'<td class="num sub">\d')

    # -- the round's own conditions --------------------------------------

    def test_weather_as_it_was_typed_is_not_rewritten_by_a_save(self):
        self.db.execute("UPDATE race SET weather_tag = 'L. Rain - Dawn' WHERE id = 3")
        self.db.commit()
        html = self._html(self.URL)
        _links, forms = page_checks.read_page(html)
        form = next(f for f in forms if f["action"].endswith("/results/save"))
        page_checks.post_back(self.client, form["action"], form)
        row = self.db.execute("SELECT weather_tag, time_of_day FROM race WHERE id = 3").fetchone()
        self.assertEqual((row["weather_tag"], row["time_of_day"]), ("L. Rain - Dawn", None))
        # Choosing another one is a change, and is written.
        self._save(weather_tag="Clear", time_of_day="Night")
        row = self.db.execute("SELECT weather_tag, time_of_day FROM race WHERE id = 3").fetchone()
        self.assertEqual((row["weather_tag"], row["time_of_day"]), ("Clear", "Night"))

    def test_the_page_does_not_open_on_a_cancelled_round(self):
        self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                        "VALUES (31, 3, 1, 2)")
        self.db.execute("UPDATE race SET is_cancelled = 1 WHERE id = 3")
        self.db.commit()
        html = self._html(self.URL)
        self.assertIn('name="race_id" value="31"', html)
        self.assertRegex(html, r'class="rd off"')

    # -- where a driver started -----------------------------------------

    def test_an_era_that_tracks_nothing_asks_for_no_start(self):
        html = self._html(self.URL)
        self.assertNotIn('name="start_', html)
        self.assertNotIn('name="pole"', html)
        # ...and a save leaves a stored start where it is.
        self._save(pos_5="1")
        self.db.execute("UPDATE race_result SET start_position = 4 WHERE race_id = 3")
        self.db.commit()
        self._save(pos_5="1")
        self.assertEqual(self.db.execute(
            "SELECT start_position FROM race_result WHERE race_id = 3").fetchone()[0], 4)

    def test_an_era_that_tracks_qualifying_asks_where_each_driver_started(self):
        self.db.execute("UPDATE era SET track_qualifying = 1 WHERE id = 1")
        self.db.commit()
        html = self._html(self.URL)
        self.assertIn('name="start_5"', html)
        self.assertIn('id="qe-grid"', html)
        self._save(pos_5="1", start_5="3", start_6="1")
        rows = {r["driver_id"]: r["start_position"] for r in self.db.execute(
            "SELECT * FROM race_result WHERE race_id = 3")}
        self.assertEqual(rows, {1: 3}, "Bo has no finish and no status, so no row to keep a start on")

    def test_an_era_that_tracks_poles_asks_for_the_pole_sitter_alone(self):
        self.db.execute("UPDATE era SET track_poles = 1 WHERE id = 1")
        self.db.commit()
        html = self._html(self.URL)
        self.assertIn('name="pole" value="6"', html)
        self.assertIn('id="qe-pole"', html)
        self.assertNotIn('name="start_', html)
        self._save(pos_5="1", pos_6="2", pole="6")
        rows = {r["driver_id"]: r["start_position"] for r in self.db.execute(
            "SELECT * FROM race_result WHERE race_id = 3")}
        self.assertEqual(rows, {1: None, 2: 1})
        self.assertIn('name="pole" value="6" checked', self._html(self.URL))


class TestTheSuperWinRule(SeasonEntryWorld):
    """What makes a super win is a rule per era and season (the user's
    ruling, 2026-11-15): a win with the fastest lap (the default and his
    own), a win from pole, or a win from pole with the fastest lap.

    The world: Ada's win in Formula X season 1 (result 1, Alpha entry 1).
    Each test sets the lap and the start it needs."""

    def _win(self, fastest, start):
        # A lap Ada does not set goes to Bo, second. A finished season
        # with no lap recorded at all has super wins nobody can count -
        # TestRecordedFigures holds that case.
        self.db.execute("DELETE FROM race_result WHERE race_id = 1 AND id <> 1")
        self.db.execute("UPDATE race_result SET fastest_lap = ?, start_position = ? "
                        "WHERE id = 1", (fastest, start))
        if not fastest:
            self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                            "finish_position, status, fastest_lap) "
                            "VALUES (1, 2, 1, 2, 'classified', 1)")
        self.db.commit()
        ifma_app.invalidate_standings()

    def _supers(self):
        """The count from every place that counts one."""
        stats = ifma_app.team_entry_stats(1)["super_wins"]
        entries, _t = ifma_app.franchise_entries(1)
        lineage = sum(e["supers"] for e in entries)
        compared = ifma_app._compare_drivers([1])[0]["supers"]
        return stats, lineage, compared

    def _licence(self):
        ifma_app.recompute_slp()
        self.db.commit()
        return self.db.execute("SELECT slp_gained FROM race_result WHERE id = 1").fetchone()[0]

    def test_the_rule_is_in_the_catalogue_beside_the_fastest_lap_point(self):
        rule = ifma_app.rule_by_key("super_win")
        self.assertEqual((rule["kind"], rule["is_system"]), ("choice", 1))
        self.assertEqual(ifma_app.rule_options(rule),
                         ["Win and fastest lap", "Pole and win", "Pole and win and fastest lap"])
        order = [r["rule_key"] for r in ifma_app.rule_catalogue()]
        self.assertEqual(order.index("super_win"), order.index("fl_points") + 1)

    def test_by_default_a_super_win_is_a_win_with_the_fastest_lap(self):
        self.assertEqual(ifma_app.super_win_rule(1), (True, False))
        self._win(1, None)
        self.assertEqual(self._supers(), (1, 1, 1))
        self.assertEqual(self._licence(), 8)              # class X pays 8 for a super win
        self._win(0, 1)
        self.assertEqual(self._supers(), (0, 0, 0), "pole alone is not the default")
        self.assertEqual(self._licence(), 5)

    def test_pole_and_win(self):
        set_rule(self.db, 1, "super_win", "Pole and win")
        self._win(1, 3)
        self.assertEqual(self._supers(), (0, 0, 0), "the fastest lap from third is not enough")
        self._win(0, 1)
        self.assertEqual(self._supers(), (1, 1, 1))
        self.assertEqual(self._licence(), 8)

    def test_pole_win_and_fastest_lap(self):
        set_rule(self.db, 1, "super_win", "Pole and win and fastest lap")
        self._win(0, 1)
        self.assertEqual(self._supers(), (0, 0, 0))
        self._win(1, 1)
        self.assertEqual(self._supers(), (1, 1, 1))

    def test_a_season_with_no_starts_recorded_has_no_pole(self):
        set_rule(self.db, 1, "super_win", "Pole and win")
        self._win(1, None)
        self.assertEqual(self._supers(), (0, 0, 0))

    def test_the_era_sets_it_and_a_season_can_depart(self):
        set_era_rule(self.db, 1, "super_win", "Pole and win")
        ifma_app.invalidate_standings()
        self.assertEqual(ifma_app.super_win_rule(1), (False, True))
        set_rule(self.db, 1, "super_win", "Win and fastest lap")
        self.assertEqual(ifma_app.super_win_rule(1), (True, False))
        self.assertEqual(ifma_app.super_win_rule(2), (False, True), "season 2 follows its era")

    def test_the_forms_offer_it(self):
        for url in ("/race-control/eras/1/edit", "/race-control/seasons/1/edit"):
            html = self._html(url)
            self.assertIn(">Super win<", html, url)
            self.assertIn('<option value="Pole and win"', html, url)

    def test_settings_can_reword_it_but_not_change_its_shape(self):
        rid = ifma_app.rule_by_key("super_win")["id"]
        self.client.post("/race-control/settings/rules/%d/edit" % rid, data={
            "name": "Super win", "options": "Win + FL / Pole + win / Pole + win + FL"})
        self.assertEqual(ifma_app.rule_options(self.db.execute(
            "SELECT * FROM season_rule WHERE id = ?", (rid,)).fetchone()),
            ["Win + FL", "Pole + win", "Pole + win + FL"])
        for options in ("Win + FL / Pole + win", "A / B / C / D"):
            self.client.post("/race-control/settings/rules/%d/edit" % rid, data={"name": "Super win", "options": options})
            with self.client.session_transaction() as s:
                said = " ".join(m for _c, m in s.pop("_flashes", []))
            self.assertIn("a choice of 3 options", said, options)
        self.assertEqual(len(ifma_app.rule_options(self.db.execute(
            "SELECT * FROM season_rule WHERE id = ?", (rid,)).fetchone())), 3)
        self.client.post("/race-control/settings/rules/%d/delete" % rid)
        self.assertIsNotNone(ifma_app.rule_by_key("super_win"), "a system rule cannot be deleted")

    def test_its_settings_card_saved_as_it_opens_is_accepted(self):
        """Settings splits options on "/", "|" and ",". An option with a
        comma in it came back as two, and the guard refused the card."""
        rid = ifma_app.rule_by_key("super_win")["id"]
        _links, forms = page_checks.read_page(self._html("/race-control/settings"))
        card = next(f for f in forms if f["action"] == "/race-control/settings/rules/%d/edit" % rid)
        page_checks.post_back(self.client, card["action"], card)
        with self.client.session_transaction() as s:
            kinds = [c for c, _m in s.pop("_flashes", [])]
        self.assertEqual(kinds, ["ok"])
        for o in ifma_app.rule_options(ifma_app.rule_by_key("super_win")):
            self.assertNotRegex(o, r"[,/|]")

    def test_a_reworded_rule_still_reads_by_position(self):
        rid = ifma_app.rule_by_key("super_win")["id"]
        self.db.execute("UPDATE season_rule SET options = 'Classic|Pole|Both' WHERE id = ?", (rid,))
        self.db.commit()
        ifma_app.invalidate_standings()
        set_rule(self.db, 1, "super_win", "Pole")
        self.assertEqual(ifma_app.super_win_rule(1), (False, True))

    def test_an_existing_database_gains_the_rule_where_it_belongs(self):
        self.db.execute("DELETE FROM season_rule WHERE rule_key = 'super_win'")
        self.db.commit()
        init_db()
        row = self.db.execute("SELECT * FROM season_rule WHERE rule_key = 'super_win'").fetchone()
        self.assertEqual((row["sort_order"], row["is_system"]), (15, 1))


class RecordedWorld(IsolatedDBTestCase):
    """The world: Formula X season 1 (finished, six rounds) and season 2
    (running, one round), both scoring a point for the fastest lap. Alpha
    (Ann, Ben) and Beta (Cy, Di). Ann wins rounds 1 to 5, Cy round 6. No
    fastest lap is recorded anywhere until a test records one.
    """

    def setUp(self):
        super().setUp()
        self.client = ifma_app.app.test_client()
        db = self.db
        db.execute("INSERT INTO year (id, name, year_number) VALUES (1, 'Year 1', 1)")
        db.execute("INSERT INTO year (id, name, year_number) VALUES (2, 'Year 2', 2)")
        db.execute("INSERT INTO championship (id, name, tier) VALUES (1, 'Formula X', 1)")
        db.execute("INSERT INTO era (id, championship_id, name) VALUES (1, 1, 'GEN 1')")
        db.execute("INSERT INTO season (id, era_id, year_id, season_number, is_completed) "
                   "VALUES (1, 1, 1, 1, 1)")
        db.execute("INSERT INTO season (id, era_id, year_id, season_number, is_completed) "
                   "VALUES (2, 1, 2, 2, 0)")
        db.execute("INSERT INTO manufacturer (id, name) VALUES (1, 'Power')")
        db.execute("INSERT INTO circuit (id, name, gp_tag) VALUES (1, 'Track', 'TRK')")
        for rid in range(1, 7):
            db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) "
                       "VALUES (?, 1, 1, ?)", (rid, rid))
        db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) VALUES (7, 2, 1, 1)")
        # Names no team in the user's histories starts with, so the import
        # test finds nothing to place here.
        for fid, nm in ((1, "Qx Alpha"), (2, "Qx Beta")):
            db.execute("INSERT INTO franchise (id, original_name) VALUES (?, ?)", (fid, nm))
        for teid, fid, sid, nm in ((1, 1, 1, "Qx Alpha"), (2, 2, 1, "Qx Beta"),
                                   (3, 1, 2, "Qx Alpha"), (4, 2, 2, "Qx Beta")):
            db.execute("INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
                       "team_name) VALUES (?, ?, ?, 1, ?)", (teid, fid, sid, nm))
        for did, nm, fid in ((1, "Ann", 1), (2, "Ben", 1), (3, "Cy", 2), (4, "Di", 2)):
            db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (did, nm))
            for teid in ((1, 3) if fid == 1 else (2, 4)):
                db.execute("INSERT INTO contract (driver_id, team_entry_id, priority_order) "
                           "VALUES (?, ?, ?)", (did, teid, 1 if did % 2 else 2))
        te = {1: 1, 2: 1, 3: 2, 4: 2}
        for rid in range(1, 7):
            order = (1, 3, 2, 4) if rid < 6 else (3, 1, 4, 2)
            for pos, did in enumerate(order, 1):
                db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                           "finish_position, status) VALUES (?, ?, ?, ?, 'classified')",
                           (rid, did, te[did], pos))
        db.commit()
        set_rule(db, 1, "fl_points", "Yes")
        set_rule(db, 2, "fl_points", "Yes")


class TestRecordedFigures(RecordedWorld):
    """The user's own records beside the results (the rulings of 2026-11-16).

    Fastest-lap points on record as season totals ARE the season's
    fastest-lap points; career super wins on record replace the race-by-race
    count in their span; everywhere else the app's figure wins, and a record
    that disagrees is listed on Data health and marked where it is shown.
    The world is RecordedWorld's.
    """

    # -- helpers ---------------------------------------------------------

    def _record(self, subject, subject_id, figure, value, source,
                season_id=None, through=None):
        self.db.execute(
            "INSERT INTO recorded_figure (subject, subject_id, season_id, through_season_id, "
            "figure, value, source) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (subject, subject_id, season_id, through, figure, value, source))
        self.db.commit()
        self._fresh()

    def _fresh(self):
        ifma_app.invalidate_standings()
        for key in ("season_titles", "_scoring_cache"):
            ifma_app.g.pop(key, None)

    def _lap(self, race, driver):
        self.db.execute("UPDATE race_result SET fastest_lap = 1 WHERE race_id = ? "
                        "AND driver_id = ?", (race, driver))
        self.db.commit()
        self._fresh()

    def _laps_everywhere(self, ann_in_round_1=False):
        """A fastest lap on every round of season 1: Di's, who never wins,
        except round 1's, which can be Ann's winning one."""
        for rid in range(1, 7):
            self.db.execute("UPDATE race_result SET fastest_lap = 0 WHERE race_id = ?", (rid,))
            who = 1 if (ann_in_round_1 and rid == 1) else 4
            self.db.execute("UPDATE race_result SET fastest_lap = 1 WHERE race_id = ? "
                            "AND driver_id = ?", (rid, who))
        self.db.commit()
        self._fresh()

    def _points(self, sid=1, **kw):
        d, t, _u, _n = ifma_app.compute_standings(sid, **kw)
        return {r["id"]: r["points"] for r in d}, {r["id"]: r["points"] for r in t}

    def _html(self, url):
        r = self.client.get(url, follow_redirects=True)
        self.assertEqual(r.status_code, 200, url)
        return r.get_data(as_text=True)

    # The mark itself: "rec-flag" alone is also in the stylesheet.
    MARK = 'class="differs"'

    def _health(self):
        """Every check by its label, whichever group it sits in."""
        return dict((c[0], c[1]) for g in ifma_app.health_checks() for c in g[3])

    # -- fastest-lap points: one source per season -------------------------

    def test_season_totals_replace_the_rounds(self):
        self._lap(1, 4)                                   # Di's lap in round 1
        drivers, _t = self._points()
        self.assertEqual(drivers[4], 75 + 1, "a lap on a round scores while nothing is on record")
        self._record("driver", 2, "fl_points", 3, "codex", season_id=1)
        drivers, teams = self._points()
        self.assertEqual(drivers[2], 87 + 3, "Ben's totals on record are his points")
        self.assertEqual(drivers[4], 75, "the round's lap scores nothing beside totals")
        self.assertEqual(teams[1], 143 + 87 + 3, "and they go to his team")
        self.assertEqual(ifma_app.fl_points_on_record(1), {2: 3})
        self.assertIsInstance(ifma_app.fl_points_on_record(1)[2], int, "printed as 3, not 3.0")

    def test_season_totals_belong_to_the_full_distance_only(self):
        self._record("driver", 2, "fl_points", 3, "codex", season_id=1)
        half, _t = self._points(upto=3)
        self.assertEqual(half[2], 15 * 3)
        board = ifma_app.season_board(1)
        self.assertEqual(board["fl_source"], "totals")
        ben = next(d for d in board["drivers"] if d["id"] == 2)
        self.assertEqual((ben["fl_pts"], ben["pts"]), (3, 90))
        first, last = board["splits"][0], board["splits"][-1]
        self.assertEqual(next(r for r in first["rows"] if r["id"] == 2)["pts"], 45)
        self.assertEqual(next(r for r in last["rows"] if r["id"] == 2)["pts"], 90,
                         "the last leaderboard is the standings")
        self.assertIn("on record as season totals", self._html("/seasons/1"))

    def test_a_season_with_no_laps_says_so(self):
        self.assertEqual(ifma_app.season_board(1)["fl_source"], "none")
        self._lap(2, 1)
        self.assertEqual(ifma_app.season_board(1)["fl_source"], "rounds")

    # -- super wins -------------------------------------------------------

    def test_a_total_over_seasons_nobody_can_count_says_so(self):
        """The hub, Compare and the lineage page add super wins up over
        seasons; where one cannot be counted, the total carries a "?"."""
        self.assertFalse(ifma_app.super_wins_known(1))
        self.assertTrue(ifma_app.super_wins_known(2), "a running season is counted")
        self.assertIn("Not counted in 1 season", self._html("/drivers/1"))
        self.assertEqual(ifma_app._compare_drivers([1])[0]["supers_unknown"], 1)
        self.assertIn("Not counted in 1 season", self._html("/franchises/1"))
        self._record("driver", 1, "super_wins", 4, "drivers", through=1)
        self.assertEqual(ifma_app._compare_drivers([1])[0]["supers_unknown"], 0,
                         "a season the roster covers is counted, in the roster")
        self._laps_everywhere()
        self.assertTrue(ifma_app.super_wins_known(1))
        self.assertEqual(ifma_app._compare_drivers([2])[0]["supers_unknown"], 0)

    def test_super_wins_are_not_known_where_no_lap_is_recorded(self):
        self.assertIsNone(ifma_app.team_entry_stats(1)["super_wins"])
        self.assertIn("Not counted in 1 season", self._html("/teams/1"))
        self.assertEqual(ifma_app.team_entry_stats(3)["super_wins"], 0,
                         "a running season's rounds are entered from now on")
        set_rule(self.db, 1, "super_win", "Pole and win")
        self.assertEqual(ifma_app.team_entry_stats(1)["super_wins"], 0,
                         "a pole-and-win season does not need the lap")
        set_rule(self.db, 1, "super_win", None)
        self._laps_everywhere(ann_in_round_1=True)
        self.assertEqual(ifma_app.team_entry_stats(1)["super_wins"], 1)

    def test_one_lap_does_not_make_a_finished_season_known(self):
        """The audit's case: Data health sends the user to fill in the laps
        of seasons that have none. The first one typed must not turn the
        season's "not known" into a count that reads as complete."""
        self._lap(1, 1)                                   # Ann's win, round 1 of 6
        self.assertFalse(engine.fl_known_by_round(1))
        self.assertIsNone(ifma_app.team_entry_stats(1)["super_wins"])
        self.assertIn("their rounds record no fastest lap", self._html("/teams/1"))
        self._laps_everywhere(ann_in_round_1=True)
        self.assertTrue(engine.fl_known_by_round(1))
        self.assertEqual(ifma_app.team_entry_stats(1)["super_wins"], 1)

    def test_rounds_that_all_record_their_lap_decide_and_the_codex_is_checked(self):
        """Formula X season 19's case: every round records its lap, and the
        codex has totals too. The rounds are the app's own record and decide;
        where the codex differs it is a contradiction, marked and listed."""
        self._laps_everywhere()                            # Di, six laps
        self._record("driver", 4, "fl_points", 5, "codex", season_id=1)
        self.assertEqual(ifma_app.fl_points_on_record(1), {}, "the rounds decide")
        self.assertEqual(engine.fl_codex_totals(1), {4: 5})
        drivers, _t = self._points()
        self.assertEqual(drivers[4], 75 + 6)
        found = ifma_app.contradictions()
        self.assertEqual([(f["kind"], f["app"], f["record"]) for f in found],
                         [("season", 6, 5)])
        self.assertIn("The codex gives Di 5 fastest-lap points this season; its rounds give 6",
                      found[0]["text"])
        self.assertEqual(ifma_app.season_board(1)["fl_source"], "rounds")
        self.assertIn(self.MARK, self._html("/seasons/1"))
        # Agreeing, nothing is listed.
        self.db.execute("UPDATE recorded_figure SET value = 6")
        self.db.commit()
        self._fresh()
        self.assertEqual(ifma_app.contradictions(), [])

    def test_a_typed_place_says_it_is_the_one_shown(self):
        """For a typed constructors' place the page shows the place as typed
        (constructor_ranks lets a record win), so its mark must not claim
        that the figure shown is the app's count."""
        self.db.execute("UPDATE team_entry SET wcc_position = 1 WHERE id = 2")
        self.db.execute("UPDATE team_entry SET wcc_position = 2 WHERE id = 1")
        self.db.commit()
        self._fresh()
        found = ifma_app.contradictions()
        self.assertEqual([(f["kind"], f["subject_id"]) for f in found], [("place", 2)])
        self.assertIn("The place shown is the recorded one.", found[0]["text"])
        self.assertNotIn("app's own count", found[0]["text"])

    def test_career_super_wins_on_record_replace_the_count_in_their_span(self):
        self._lap(1, 1)                                   # a super win, round 1
        before = ifma_app.recompute_slp()[1]
        self.assertEqual(ifma_app._compare_drivers([1])[0]["supers"], 1)
        self._record("driver", 1, "super_wins", 4, "drivers", through=1)
        self.assertTrue(ifma_app.super_wins_on_record(1, 1))
        self.assertFalse(ifma_app.super_wins_on_record(1, 2), "season 2 is past the span")
        bonus = engine.super_win_bonus("X")
        self.assertGreater(bonus, 0)
        after = ifma_app.recompute_slp()[1]
        self.assertEqual(after, before - bonus + 4 * bonus,
                         "the recorded four are paid, the counted one is not paid twice")
        self.assertEqual(ifma_app._compare_drivers([1])[0]["supers"], 4)

    # -- disagreements: listed, marked, explained ------------------------

    def test_a_team_record_that_disagrees_is_listed_and_marked(self):
        self._record("team_entry", 1, "wins", 9, "teams", season_id=1)
        found = ifma_app.contradictions()
        self.assertEqual([(f["key"], f["app"], f["record"]) for f in found],
                         [(("team_entry", 1, "wins"), 5, 9)])
        text = ifma_app.record_flag("team_entry", 1, "wins")
        self.assertIn("9 wins", text)
        self.assertIn("give 5", text)
        page = self._html("/teams/1")
        self.assertIn(self.MARK, page)
        self.assertIn("The teams&#39; history gives 9 wins", page)
        self.assertIn("Qx Alpha", self._html("/race-control/health/records"))
        self.assertEqual(self._health()["Records that disagree with the results"], 1)
        # Agreeing, it is no longer a contradiction, and the mark goes.
        self.db.execute("UPDATE recorded_figure SET value = 5")
        self.db.commit()
        self._fresh()
        self.assertEqual(ifma_app.contradictions(), [])
        self.assertNotIn(self.MARK, self._html("/teams/1"))

    def test_a_driver_record_that_disagrees_is_marked_on_the_profile_and_list(self):
        self._record("driver", 1, "wins", 2, "drivers", through=1)
        text = ifma_app.record_flag("driver", 1, "wins")
        self.assertIn("Formula X up to season 1", text)
        self.assertIn("the app's results for those seasons give 5", text)
        self.assertIn(self.MARK, self._html("/drivers/1"))
        self.assertNotIn(self.MARK, self._html("/drivers/2"))

    def test_more_fastest_lap_points_than_rounds_is_a_contradiction(self):
        self._record("driver", 1, "fl_points", 4, "codex", season_id=1)
        self.assertEqual(ifma_app.contradictions(), [])
        self._record("driver", 2, "fl_points", 3, "codex", season_id=1)
        kinds = [f["kind"] for f in ifma_app.contradictions()]
        self.assertEqual(kinds, ["season"])
        self.assertIn(self.MARK, self._html("/seasons/1"))

    def test_rulings_are_counted_apart_from_bugs(self):
        groups = ifma_app.health_checks()
        self.assertEqual(groups[0][0], "Contradictions")
        self.assertEqual(groups[1][0], "For you to rule on")
        self.assertIn("Records that disagree with the results", [c[0] for c in groups[1][3]])
        self.assertIn("Title counts vs the standings", [c[0] for c in groups[0][3]])
        ifma_app.recompute_totals()          # the stored totals agree with the results
        self.db.commit()
        self._record("team_entry", 1, "wins", 9, "teams", season_id=1)
        page = self._html("/race-control/health")
        self.assertIn("1 for you to rule on", page)
        self.assertIn("Nothing contradicts itself", page, "a ruling is not a bug")

    def test_a_typed_place_countback_agrees_with_is_no_contradiction(self):
        """Level on points, the team with more wins is ahead: a typed place
        that says so is right (Alpine over Lotus, Formula X S9). Typed the
        other way round, it is a contradiction."""
        # A seventh round that brings Qx Beta level with Qx Alpha on 230:
        # Cy wins (25), Di third (15). Alpha keeps more wins, five to two.
        self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) VALUES (8, 1, 1, 7)")
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, finish_position, status) "
                        "VALUES (8, 3, 2, 1, 'classified'), (8, 4, 2, 3, 'classified')")
        self.db.commit()
        self._fresh()
        _d, teams, _u, _n = ifma_app.compute_standings(1)
        self.assertEqual({t["id"]: t["points"] for t in teams}, {1: 230, 2: 230})
        self.assertEqual({t["id"]: t["rank"] for t in teams}, {1: 1, 2: 2})
        self.db.execute("UPDATE team_entry SET wcc_position = id WHERE id IN (1, 2)")
        self.db.commit()
        self._fresh()
        self.assertEqual(ifma_app.contradictions(), [], "typed as countback has it")
        self.db.execute("UPDATE team_entry SET wcc_position = 3 - id WHERE id IN (1, 2)")
        self.db.commit()
        self._fresh()
        found = ifma_app.contradictions()
        self.assertEqual([(f["kind"], f["subject_id"]) for f in found], [("place", 2)])
        self.assertIn("on the same points (230) and behind on countback", found[0]["text"])

    def test_the_licence_total_is_not_compared(self):
        """The user's ruling, 2026-11-16: the app's licence count stands.
        The roster's total was worked out on another ladder, so it stays
        stored and is never a contradiction, and no page marks it."""
        self._record("driver", 1, "licence", 1, "drivers", through=1)
        self.assertEqual(ifma_app.contradictions(), [])
        self.assertNotIn(self.MARK, self._html("/drivers/1"))

    def test_impossible_codex_totals_say_which_figure_is_shown(self):
        self._record("driver", 1, "fl_points", 4, "codex", season_id=1)
        self._record("driver", 2, "fl_points", 3, "codex", season_id=1)
        text = ifma_app.contradictions()[0]["text"]
        self.assertIn("The figure shown is the codex's, which decides this season's points.", text)

    def test_years_order_by_their_number_not_their_id(self):
        """A year added later for an earlier season (GP-Sprint's year 0)
        has the higher id; the name history and the eras follow its number."""
        db = self.db
        db.execute("INSERT INTO year (id, name, year_number) VALUES (9, 'Year 0', 0)")
        db.execute("INSERT INTO season (id, era_id, year_id, season_number, is_completed) "
                   "VALUES (3, 1, 9, 0, 1)")
        db.execute("INSERT INTO team_entry (id, franchise_id, season_id, manufacturer_id, "
                   "team_name) VALUES (9, 1, 3, 1, 'Qx Alpha Prima')")
        db.execute("UPDATE era SET start_year_id = 1 WHERE id = 1")
        db.execute("INSERT INTO era (id, championship_id, name, start_year_id) "
                   "VALUES (2, 1, 'GEN 0', 9)")
        db.commit()
        names = [s["name"] for s in ifma_app.franchise_name_history(1)]
        self.assertEqual(names, ["Qx Alpha Prima", "Qx Alpha"])
        hub = self._html("/formula-x/eras")
        self.assertLess(-1, hub.find("GEN 0"))
        self.assertLess(hub.find("GEN 0"), hub.find("GEN 1"))

    def test_the_records_page_answers_on_an_empty_record(self):
        self.assertIn("Nothing is on record yet", self._html("/race-control/health/records"))

    # -- Data health: the five checks it could not see --------------------

    def test_health_sees_a_shared_place_unless_it_is_a_dead_heat(self):
        self.assertEqual(self._health()["Places shared in one round"], 0)
        self.db.execute("UPDATE race_result SET finish_position = 2 WHERE race_id = 1 "
                        "AND driver_id = 2")
        self.db.commit()
        self.assertEqual(self._health()["Places shared in one round"], 1)
        self.db.execute("UPDATE race SET dead_heat = 1 WHERE id = 1")
        self.db.commit()
        self.assertEqual(self._health()["Places shared in one round"], 0)

    def test_health_sees_a_round_with_no_winner(self):
        self.assertEqual(self._health()["Rounds with results and no winner"], 0)
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (7, 1, 3, 2, 'classified')")
        self.db.commit()
        self.assertEqual(self._health()["Rounds with results and no winner"], 1)

    def test_health_sees_a_title_count_that_the_rebuild_corrects(self):
        ifma_app.recompute_totals()
        self.db.commit()
        self._fresh()
        self.assertEqual(self._health()["Title counts vs the standings"], 0)
        self.db.execute("UPDATE franchise SET stat_championships = 7 WHERE id = 1")
        self.db.commit()
        self.assertEqual(self._health()["Title counts vs the standings"], 1)
        ifma_app.recompute_totals()
        self.db.commit()
        self.assertEqual(self._health()["Title counts vs the standings"], 0)

    def test_health_sees_a_story_dated_before_its_season(self):
        self.db.execute("INSERT INTO news_log (year_id, description, season_id) "
                        "VALUES (2, 'In season', 2)")
        self.db.commit()
        self.assertEqual(self._health()["Stories dated before their season"], 0)
        self.db.execute("INSERT INTO news_log (year_id, description, season_id) "
                        "VALUES (1, 'Too early', 2)")
        self.db.commit()
        self.assertEqual(self._health()["Stories dated before their season"], 1)

    def test_health_sees_overlapping_posts(self):
        self.db.execute("INSERT INTO staff (id, full_name) VALUES (1, 'Charles')")
        self.db.execute("INSERT INTO appointment (staff_id, franchise_id, role, start_year_id, "
                        "start_quarter, end_year_id, end_quarter) VALUES (1, 1, 'CEO', 1, 1, 1, 2)")
        self.db.execute("INSERT INTO appointment (staff_id, franchise_id, role, start_year_id, "
                        "start_quarter) VALUES (1, 1, 'CEO', 1, 3)")
        self.db.commit()
        self.assertEqual(self._health()["Overlapping posts"], 0, "one after the other")
        self.db.execute("INSERT INTO appointment (staff_id, franchise_id, role, start_year_id, "
                        "start_quarter, end_year_id, end_quarter) VALUES (1, 1, 'CEO', 1, 2, 2, 1)")
        self.db.commit()
        self.assertEqual(self._health()["Overlapping posts"], 2,
                         "the third overlaps both: one line per pair")
        self.db.execute("INSERT INTO appointment (staff_id, franchise_id, role, start_year_id, "
                        "start_quarter) VALUES (1, 1, 'engineer', 1, 1)")
        self.db.commit()
        self.assertEqual(self._health()["Overlapping posts"], 2,
                         "CEO and Technical Director at once is allowed")

    def test_the_fastest_lap_gap_leaves_out_seasons_known_by_their_totals(self):
        self.assertEqual(self._health()["Rounds with no fastest lap recorded"], 7)
        self._record("driver", 2, "fl_points", 3, "codex", season_id=1)
        self.assertEqual(self._health()["Rounds with no fastest lap recorded"], 1)

    # -- the import -------------------------------------------------------

    def test_the_importer_reads_the_roster_as_written(self):
        import import_recorded as ir
        self.assertEqual(ir.wins_of("1st x44"), 44)
        self.assertEqual(ir.wins_of("1st"), 1)
        self.assertEqual(ir.wins_of("3rd x 3"), 0)
        self.assertEqual(ir.wins_of("none"), 0)
        self.assertIsNone(ir.wins_of(""))
        self.assertEqual(ir.num("none"), 0)
        self.assertEqual(ir.num("72"), 72)
        self.assertIsNone(ir.num("0 -15"), "a broken row is reported, not guessed")

    def test_the_corrected_roster_has_its_keys_the_right_way_round(self):
        """R15: checked against the retirement story - John Macak, 12 super
        wins, 44 wins, 99 podiums, 32 fastest laps."""
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "docs_data", "drivers.json")
        with open(path, encoding="utf-8") as f:
            roster = {r["name"]: r for r in json.load(f)["roster"]}
        mac = roster["John Macak"]
        self.assertEqual((mac["superwins"], mac["best_race"], mac["podiums"],
                          mac["fastest_laps"], mac["slp_total"]),
                         ("12", "1st x44", "99", "32", "571"))
        self.assertEqual((roster["Samuel Dan"]["superwins"], roster["Samuel Dan"]["fastest_laps"]),
                         ("15", "72"))
        self.assertEqual(roster["Eric Villenueve"]["dnf"], "0")

    def test_the_import_takes_out_the_invented_laps_and_only_them(self):
        import codex
        import verify_codex
        import import_recorded as ir
        self._lap(1, 1)
        self._lap(2, 3)
        rr = self.db.execute("SELECT id FROM race_result WHERE race_id = 1 AND driver_id = 1"
                             ).fetchone()[0]
        self.db.execute("INSERT INTO data_note (table_name, row_id, column_name, kind, stamped) "
                        "VALUES ('race_result', ?, 'fastest_lap', 'arbitrary', 'x')", (rr,))
        self.db.execute("INSERT INTO data_note (table_name, row_id, column_name, kind, stamped) "
                        "VALUES ('season', 1, 'summary', 'arbitrary', 'x')")
        self.db.commit()
        with contextlib.redirect_stdout(io.StringIO()):
            report = ir.run(self.db_path, ifma_app, database, codex, verify_codex)
        self.assertEqual(os.path.abspath(ifma_app.DATABASE_PATH), os.path.abspath(self.db_path))
        self.assertIn("invented fastest laps taken out: 1", report)
        laps = self.db.execute("SELECT race_id, driver_id FROM race_result "
                               "WHERE fastest_lap = 1").fetchall()
        self.assertEqual([tuple(r) for r in laps], [(2, 3)], "the lap typed by hand stays")
        notes = self.db.execute("SELECT column_name FROM data_note").fetchall()
        self.assertEqual([r[0] for r in notes], ["summary"], "the invented summaries stay")
        # Nothing in this world matches the documents: reported, not guessed.
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM recorded_figure").fetchone()[0], 0)
        self.assertTrue(any("could not be placed" in ln for ln in report))
        with contextlib.redirect_stdout(io.StringIO()):
            again = ir.run(self.db_path, ifma_app, database, codex, verify_codex)
        self.assertIn("invented fastest laps taken out: 0", again)
        self.assertIn("seasons whose tables changed: 0", again)

    def test_a_dry_run_leaves_the_database_file_as_it_was(self):
        """Without --apply the import runs on a temporary copy. The guard,
        seen working: the file it was pointed at is byte for byte the same,
        and the invented lap it would take out is still there."""
        import hashlib
        import import_recorded as ir
        self._lap(1, 1)
        rr = self.db.execute("SELECT id FROM race_result WHERE race_id = 1 AND driver_id = 1"
                             ).fetchone()[0]
        self.db.execute("INSERT INTO data_note (table_name, row_id, column_name, kind, stamped) "
                        "VALUES ('race_result', ?, 'fastest_lap', 'arbitrary', 'x')", (rr,))
        self.db.commit()
        target = os.path.join(self._tmpdir, "dry-run-target.db")
        shutil.copy2(self.db_path, target)
        with open(target, "rb") as f:
            before = hashlib.sha256(f.read()).hexdigest()
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                ir.main(["--db", target])
        finally:
            database.DATABASE_PATH = self.db_path
            ifma_app.DATABASE_PATH = self.db_path
        self.assertIn("DRY RUN", out.getvalue())
        self.assertIn("invented fastest laps taken out: 1", out.getvalue())
        with open(target, "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), before)
        self.assertFalse(os.path.exists(os.path.join(self._tmpdir, "backups")),
                         "a dry run takes no snapshot either")


class TestImportLaps(RecordedWorld):
    """import_laps.py (Sam, 2026-12-05): his lists of who set each round's
    fastest lap, entered round by round. Plan, preview, apply, record, undo:
    a dry run on a copy, a snapshot before writing, an undo file after, and
    a name or a round it cannot place left out, never guessed."""

    HEAD = "championship,season,round,fastest lap,note\n"

    def _list(self, lines, name="laps.csv"):
        path = os.path.join(self._tmpdir, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(self.HEAD + "".join(ln + "\n" for ln in lines))
        return path

    def _season1(self):
        return ["Formula X,1,%d,%s," % (n, "Cy" if n == 6 else "Ann") for n in range(1, 7)]

    def _laps(self, path=None):
        con = sqlite3.connect(path or self.db_path)
        try:
            return {r[0]: r[1] for r in con.execute(
                "SELECT race_id, driver_id FROM race_result WHERE fastest_lap = 1 ORDER BY race_id")}
        finally:
            con.close()

    def _run(self, lines):
        import import_laps as il
        rows, problems = il.read_list(self._list(lines))
        with contextlib.redirect_stdout(io.StringIO()):
            report, undo = il.run(self.db_path, ifma_app, database, rows, problems)
        self.assertEqual(os.path.abspath(ifma_app.DATABASE_PATH), os.path.abspath(self.db_path))
        return report, undo

    def test_a_list_marks_each_round_and_says_what_moved(self):
        report, undo = self._run(self._season1())
        self.assertEqual(self._laps(), {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 3})
        self.assertIn("rounds entered: 6", report)
        self.assertIn("  Formula X season 1: Ann, 143 -> 148 points, 1st -> 1st", report,
                      "a point for each lap: the season scores them")
        self.assertIn("  Formula X season 1: Qx Beta, 190 -> 191 points, 2nd -> 2nd", report)
        self.assertIn("  Formula X season 1: super wins counted round by round now, 6 (Ann 5, Cy 1)",
                      report)
        self.assertIn("left out, not guessed: 0", report)
        self.assertEqual(len(undo), 6)
        again, undo2 = self._run(self._season1())
        self.assertIn("rounds already as listed: 6", again)
        self.assertIn("rounds entered: 0", again)
        self.assertIn("points or places that change: 0", again)
        self.assertEqual(undo2, [])

    def test_a_lap_held_by_someone_else_is_taken_over_and_said(self):
        self.db.execute("UPDATE race_result SET fastest_lap = 1 WHERE race_id = 1 AND driver_id = 2")
        self.db.commit()
        report, _u = self._run(["Formula X,1,1,Ann,"])
        self.assertIn("  Formula X season 1, round 1 (line 2): Ann, in place of Ben", report)
        self.assertEqual(self._laps(), {1: 1}, "one fastest lap to a round")

    def test_what_it_cannot_place_it_leaves_out(self):
        self.db.execute("UPDATE race SET is_cancelled = 1 WHERE id = 6")
        self.db.commit()
        report, _u = self._run([
            "Formula Q,1,1,Ann,",            # no such championship
            "Formula X,1,9,Ann,",            # no such round
            "Formula X,1,6,Cy,",             # cancelled
            "Formula X,1,2,Zed,",            # nobody of that name raced it
            "Formula X,1,3,An,",             # not the whole name
            "Formula X,1,4,Ann,",
            "Formula X,1,4,Ben,",            # the same round, another driver
            "Formula X,one,5,Ann,",          # not a number
        ])
        self.assertIn("left out, not guessed: 7", report)
        text = "\n".join(report)
        for why in ("Formula Q season 1, round 1 (line 2): no such round",
                    "Formula X season 1, round 9 (line 3): no such round",
                    "round 6 (line 4): the round was cancelled",
                    "round 2 (line 5): Zed has no result in this round",
                    "round 3 (line 6): An has no result in this round",
                    "round 4 (line 8): listed twice, with two drivers; the first is kept",
                    "line 9: the season and the round must be numbers"):
            self.assertIn(why, text)
        self.assertEqual(self._laps(), {4: 1}, "only the round it could place")

    def test_a_dry_run_then_apply_then_undo(self):
        """The guard, seen working: a dry run leaves the file byte for byte
        and takes no snapshot; --apply snapshots and writes an undo file;
        --undo --apply puts back exactly what it changed, a note calling a
        lap invented included, and leaves a round changed since alone."""
        import hashlib
        import import_laps as il
        self.db.execute("UPDATE race_result SET fastest_lap = 1 WHERE race_id = 1 AND driver_id = 4")
        rr = self.db.execute("SELECT id FROM race_result WHERE race_id = 1 AND driver_id = 4").fetchone()[0]
        self.db.execute("INSERT INTO data_note (table_name, row_id, column_name, kind, stamped) "
                        "VALUES ('race_result', ?, 'fastest_lap', 'arbitrary', 'x')", (rr,))
        self.db.commit()
        here = os.path.join(self._tmpdir, "laps-apply")
        os.makedirs(here, exist_ok=True)
        target = os.path.join(here, "target.db")
        shutil.copy2(self.db_path, target)
        lst = self._list(self._season1())
        def digest():
            with open(target, "rb") as f:
                return hashlib.sha256(f.read()).hexdigest()
        was = digest()
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                il.main(["--db", target, "--csv", lst])
            self.assertIn("DRY RUN", out.getvalue())
            self.assertIn("rounds entered: 6", out.getvalue())
            self.assertEqual(digest(), was)
            self.assertFalse(os.path.exists(os.path.join(here, "backups")), "no snapshot either")

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                il.main(["--db", target, "--csv", lst, "--apply"])
            self.assertEqual(self._laps(target), {1: 1, 2: 1, 3: 1, 4: 1, 5: 1, 6: 3})
            backups = os.listdir(os.path.join(here, "backups"))
            self.assertTrue(any(b.endswith("before-import-laps.db") for b in backups), backups)
            undo = [b for b in backups if b.endswith("undo-import-laps.json")]
            self.assertEqual(len(undo), 1)
            con = sqlite3.connect(target)
            self.assertEqual(con.execute("SELECT COUNT(*) FROM data_note").fetchone()[0], 0)
            con.execute("UPDATE race_result SET fastest_lap = 0 WHERE race_id = 2")
            con.execute("UPDATE race_result SET fastest_lap = 1 WHERE race_id = 2 AND driver_id = 2")
            con.commit()
            con.close()

            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                il.main(["--db", target, "--undo", os.path.join(here, "backups", undo[0]), "--apply"])
            self.assertIn("rounds put back: 5", out.getvalue())
            self.assertIn("round 2 (line 3): changed since the import, left as it is", out.getvalue())
            self.assertEqual(self._laps(target), {1: 4, 2: 2}, "Di's lap back; Ben's, typed since, stays")
            con = sqlite3.connect(target)
            self.assertEqual(con.execute("SELECT row_id, kind FROM data_note").fetchall(),
                             [(rr, "arbitrary")], "the note came back with the lap")
            con.close()
        finally:
            database.DATABASE_PATH = self.db_path
            ifma_app.DATABASE_PATH = self.db_path
        self.assertEqual(self._laps(), {1: 4}, "the test's own database was never touched")


class TestTemplatesCompile(unittest.TestCase):

    def test_every_template_compiles(self):
        tdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")
        for name in sorted(os.listdir(tdir)):
            if name.endswith(".html"):
                ifma_app.app.jinja_env.get_template(name)      # raises on a syntax error


class TestLineageProfileListsItsSeasons(SeasonEntryWorld):

    def _panel(self, html, wid):
        import re
        m = re.search(r'<div class="widget[^"]*" data-id="%s".*?(?=<div class="widget|\Z)' % wid,
                      html, re.S)
        self.assertIsNotNone(m, wid)
        return m.group(0)

    def test_the_two_panels_count_podiums_the_same_way(self):
        """A top-three finish that was not classified is not a podium on
        either panel; they used to disagree."""
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (1, 2, 1, 2, 'DSQ')")
        self.db.commit()
        ifma_app.invalidate_standings()
        entries, totals = ifma_app.franchise_entries(1)
        seasons = ifma_app.lineage_seasons(1)
        self.assertEqual(sum(e["podiums"] for e in entries), sum(s["podiums"] for s in seasons))
        self.assertEqual(sum(s["podiums"] for s in seasons), 1)


class TestConstructorColours(SeasonEntryWorld):
    """Plan 4B: the constructor page in the new look, behind the developer
    switch (the user, 2026-11-19)."""

    def test_a_lineage_takes_its_colours_from_a_combination_its_seasons_wore(self):
        html = self._html("/race-control/constructors/2/edit")
        self.assertIn("data-fill='{", html)
        self.assertIn('"color_primary": "#112233"', html)
        self.client.post("/race-control/constructors/2/edit", data={
            "original_name": "Beta", "status": "active", "color_primary": "#112233"})
        row = self.db.execute("SELECT color_primary, color_secondary FROM franchise WHERE id = 2").fetchone()
        self.assertEqual(tuple(row), ("#112233", None))


class TestSeasonEntryPage(SeasonEntryWorld):

    def test_lineage_neighbours_skips_gaps_and_other_series(self):
        seasons = ifma_app.lineage_seasons(1)
        before, after = ifma_app.lineage_neighbours(seasons, 2)
        self.assertEqual((before["id"], after["id"]), (1, 3))
        self.assertEqual(ifma_app.lineage_neighbours(seasons, 4), (None, None))
        self.assertEqual(ifma_app.lineage_neighbours(seasons, 999), (None, None))

    def test_a_loan_returns_to_the_entry_it_was_asked_on(self):
        r = self.client.post("/race-control/entries/3/loan", data={"amount": "1000"})
        self.assertTrue(r.headers["Location"].endswith("/teams/3"), r.headers["Location"])
        self.assertEqual(self._count("loan"), 1)
        self.assertEqual(self._entry(3)["current_budget"], 1000)

    def test_a_finished_season_is_refused_a_loan(self):
        r = self.client.post("/race-control/entries/1/loan", data={"amount": "1000"})
        self.assertTrue(r.headers["Location"].endswith("/teams/1"))
        self.assertEqual(self._count("loan"), 0)
        self.assertEqual(self._entry(1)["current_budget"], 0)

    def test_a_contract_signed_from_an_entry_returns_to_it(self):
        self.db.execute("INSERT INTO driver (id, full_name) VALUES (3, 'Cy')")
        self.db.commit()
        r = self.client.post("/race-control/contracts/add", data={
            "driver_id": "3", "team_entry_id": "5", "role_select": "Reserve", "back": "/teams/5"})
        self.assertTrue(r.headers["Location"].endswith("/teams/5"), r.headers["Location"])
        self.assertEqual(self.db.execute(
            "SELECT COUNT(*) FROM contract WHERE team_entry_id = 5").fetchone()[0], 1)

    def test_the_contracts_list_is_now_the_market_of_the_running_season(self):
        r = self.client.get("/race-control/contracts")
        self.assertEqual(r.status_code, 302)
        self.assertTrue(r.headers["Location"].endswith("/race-control/market"), r.headers["Location"])
        r = self.client.get("/race-control/market")
        self.assertTrue(r.headers["Location"].endswith("/race-control/market/formula-x/5"), r.headers["Location"])
        r = self.client.get("/race-control/contracts?team_entry_id=1")
        self.assertTrue(r.headers["Location"].endswith("/race-control/market/formula-x/1#te-1"), r.headers["Location"])



class TestRaceControl(SeasonEntryWorld):
    """Stage 6 of 3.0 (PLAN.md 4.11): Race control. The Overview, the
    Driver market, the Settings jump list, the season desk's staff check,
    and every Workshop address moved under /race-control with the old ones
    forwarding. Every planned part is marked data-part and named here; the
    Newsdesk is tested with the Newsroom's posts (TestTheNewsroom)."""

    OVERVIEW = ("head", "shortcuts", "running", "no-calendar", "checks")
    MARKET = ("head", "seasons", "figures", "tabs", "board", "free", "comings", "arrivals")
    TABLE = ("head", "seasons", "figures", "tabs", "table")
    SETTINGS = ("jump", "cards")
    _missing = staticmethod(TestTheFront._missing)

    @staticmethod
    def _part(html, part):
        """One part of a page. The board holds marks of its own (a seat's
        rounds, a substitution, the seat names), so it runs to the end of its
        section; any other part to the next part's mark."""
        if part == "board":
            return html.split('data-part="board"', 1)[1].split("</section>", 1)[0]
        return TestTheNewsroom._part(html, part)

    def _flashes(self):
        with self.client.session_transaction() as s:
            return [(c, m) for c, m in s.get("_flashes", [])]

    def _seat(self, cid):
        return self.db.execute("SELECT driver_id, team_entry_id, priority_order, role, race_number "
                               "FROM contract WHERE id = ?", (cid,)).fetchone()

    def _sign_cy(self):
        self.db.execute("INSERT INTO driver (id, full_name, status) VALUES (3, 'Cy', 'active')")
        self.db.commit()

    # -- the Overview ---------------------------------------------------------
    def test_the_overview_has_every_planned_part(self):
        html = self._html("/race-control")
        self.assertEqual(self._missing(html, self.OVERVIEW), [])
        short = self._part(html, "shortcuts")
        self.assertIn('href="/race-control/seasons/formula-x/5/results?race_id=3"', short, "enter results")
        self.assertIn('href="/race-control/market"', short, "sign a driver")
        self.assertIn('href="/race-control/newsdesk#compose"', short, "write a post")
        self.assertIn('href="/race-control/championships/1/edit#add-season"', short, "add a season")
        running = self._part(html, "running")
        for words in ("Formula X, season 5", "Formula S, season 1", "Round 1"):
            self.assertIn(words, running)
        self.assertEqual(self._missing(html.replace('data-part="checks"', ""), self.OVERVIEW), ["checks"],
                         "the parts check sees an Overview part go missing")

    def test_a_running_season_with_no_calendar_is_named(self):
        self.assertIn("Every running season has a calendar.", self._part(self._html("/race-control"), "no-calendar"))
        self.db.execute("DELETE FROM race WHERE season_id = 4")
        self.db.commit()
        html = self._html("/race-control")
        self.assertIn('href="/race-control/seasons/formula-s/1#calendar"', self._part(html, "no-calendar"))
        self.assertIn("Make its calendar", self._part(html, "running"))

    def test_the_overview_lists_only_the_checks_with_something_to_do(self):
        checks = self._part(self._html("/race-control"), "checks")
        self.assertIn("Contract salaries", checks)
        self.assertNotIn("Places shared in one round", checks, "a check that finds nothing stays on Data health")

    # -- the Driver market ------------------------------------------------------
    def test_the_market_has_every_planned_part(self):
        html = self._html("/race-control/market/formula-x/5")
        self.assertEqual(self._missing(html, self.MARKET), [])
        board = self._part(html, "board")
        self.assertIn('id="te-3"', board, "a card for each team")
        self.assertIn("Lead", board)
        self.assertIn("Second", board)
        self.assertIn("Add a reserve", board)
        tabs = self._part(html, "tabs")
        self.assertIn('href="/race-control/market/formula-x/5?view=table"', tabs)
        self.assertIn('href="/race-control/loans"', tabs, "Loans as a second tab")
        table = self._html("/race-control/market/formula-x/5?view=table")
        self.assertEqual(self._missing(table, self.TABLE), [])
        self.assertIn('action="/race-control/market/table"', table)
        self.assertIn('href="/race-control/market"', self._part(self._html("/race-control/loans"), "tabs"))
        self.assertEqual(self._missing(html.replace('data-part="free"', ""), self.MARKET), ["free"],
                         "the parts check sees a market part go missing")

    def test_the_market_opens_one_season_and_says_when_it_is_finished(self):
        self.assertEqual(self.client.get("/race-control/market/formula-x/9").status_code, 404)
        self.assertIn("Season 1 is finished.", self._html("/race-control/market/formula-x/1"))
        self.assertNotIn("is finished.", self._html("/race-control/market/formula-x/5"))
        self.assertIn('href="/race-control/market/formula-s/1"', self._part(self._html("/race-control/market/formula-x/5"), "seasons"))

    def test_a_free_agent_is_signed_in_place(self):
        self._sign_cy()
        free = self._part(self._html("/race-control/market/formula-x/5"), "free")
        self.assertIn("Cy", free)
        self.assertIn('<option value="3:r">', free)
        r = self.client.post("/race-control/market/sign", data={"driver_id": "3", "seat": "3:r"})
        self.assertTrue(r.headers["Location"].endswith("/race-control/market/formula-x/5#te-3"), r.headers["Location"])
        row = self.db.execute("SELECT * FROM contract WHERE driver_id = 3").fetchone()
        self.assertEqual((row["team_entry_id"], row["priority_order"], row["role"]), (3, None, "Reserve"))
        self.assertNotIn("Cy", self._part(self._html("/race-control/market/formula-x/5"), "free"))

    def test_a_taken_seat_is_refused(self):
        self._sign_cy()
        self.client.post("/race-control/market/sign", data={"driver_id": "3", "seat": "3:1"})
        self.assertEqual(self._count("contract"), 8)
        self.assertIn(("warn", "That seat is taken: Ada holds it the whole season. Move or release its driver first, "
                               "sign from a later round, or sign a reserve."), self._flashes())

    def test_a_move_to_a_taken_seat_swaps_the_two(self):
        self.client.post("/race-control/market/move", data={"contract_id": "5", "seat": "3:2"})
        self.assertEqual(tuple(self._seat(5))[:4], (1, 3, 2, "Second"))
        self.assertEqual(tuple(self._seat(6))[:4], (2, 3, 1, "Lead"))
        self.client.post("/race-control/market/move", data={"contract_id": "5", "seat": "3:r"})
        self.assertEqual(tuple(self._seat(5))[:4], (1, 3, None, "Reserve"), "an empty seat swaps nobody")
        self.assertEqual(tuple(self._seat(6))[:4], (2, 3, 1, "Lead"))

    def test_a_move_stays_within_its_season(self):
        self.client.post("/race-control/market/move", data={"contract_id": "5", "seat": "4:r"})
        self.assertEqual(tuple(self._seat(5))[:3], (1, 3, 1))
        self.assertIn(("warn", "A driver moves within one season: that seat is in another."), self._flashes())

    def test_a_driver_who_raced_for_the_team_is_not_released(self):
        """Sam, 2026-12-05: contracts change in mid-season. Until that is
        built, a contract with rounds raced under it stays with its team:
        the results screen lists a team's drivers by their contracts, and
        deleting one would take those rounds off it."""
        self.client.post("/race-control/market/1/release")
        self.assertIsNotNone(self._seat(1), "Ada raced round 1 for Alpha GP")
        self.assertEqual(self._flashes()[0][0], "warn")
        self.assertIn("Ada raced 1 round for Alpha GP this season, so the contract stays", self._flashes()[0][1])
        self.client.post("/race-control/contracts/1/delete")
        self.assertIsNotNone(self._seat(1), "nor deleted from the contract's own form")
        board = self._part(self._html("/race-control/market/formula-x/1"), "board")
        self.assertNotIn('action="/race-control/market/1/release"', board)
        self.assertIn("Raced 1 round for Alpha GP", board)
        self.assertIn('action="/race-control/market/2/release"', board, "Bo never raced, and can go")
        self.client.post("/race-control/market/2/release")
        self.assertIsNone(self._seat(2))
        self.assertIn(("ok", "Released Bo from Alpha GP."), self._flashes())

    def test_a_driver_who_raced_moves_within_the_team_only(self):
        self.client.post("/race-control/market/move", data={"contract_id": "1", "seat": "5:r"})
        self.assertEqual(tuple(self._seat(1))[:3], (1, 1, 1), "not to Beta Racing")
        self.assertEqual(self._flashes()[0][0], "warn")
        # Nor is a driver who raced swapped out of the team by another's move.
        self._sign_cy()
        self.db.execute("INSERT INTO contract (id, driver_id, team_entry_id, priority_order) VALUES (20, 3, 5, 1)")
        self.db.commit()
        self.client.post("/race-control/market/move", data={"contract_id": "20", "seat": "1:1"})
        self.assertEqual(tuple(self._seat(20))[:3], (3, 5, 1))
        self.assertEqual(tuple(self._seat(1))[:3], (1, 1, 1))
        self.assertIn("Ada raced 1 round for Alpha GP", " ".join(m for _k, m in self._flashes()))
        self.client.post("/race-control/market/move", data={"contract_id": "1", "seat": "1:r"})
        self.assertEqual(tuple(self._seat(1))[:3], (1, 1, None), "a reserve of the same team")

    def test_the_table_keeps_a_driver_who_raced(self):
        table = self._html("/race-control/market/formula-x/1?view=table")
        row = table.split('name="c1_driver"', 1)[1].split("</td>", 1)[0]
        self.assertNotIn('<option value="">Empty</option>', row, "no Empty for a driver who raced")
        self.assertIn("Raced 1 round: stays", row)
        self.client.post("/race-control/market/table", data={
            "season_id": "1", "c1_driver": "", "c1_no": "4", "c1_years": "1"})
        self.assertEqual(tuple(self._seat(1))[:3], (1, 1, 1))
        self.assertIsNone(self._seat(1)["race_number"], "nothing at all was saved")
        self.assertTrue(self._flashes()[0][1].startswith("Nothing was saved. Ada raced 1 round"))

    def test_the_table_saves_only_what_was_changed(self):
        self._sign_cy()
        base = {"season_id": "3", "c5_driver": "1", "c5_no": "", "c5_years": "1",
                "c6_driver": "2", "c6_no": "", "c6_years": "1", "s3_r_driver": "", "s3_r_no": ""}
        r = self.client.post("/race-control/market/table", data=base)
        self.assertTrue(r.headers["Location"].endswith("/race-control/market/formula-x/5?view=table"), r.headers["Location"])
        self.assertIn(("info", "Nothing changed: no seat was edited."), self._flashes())
        self.assertEqual(self._count("contract"), 8)
        self.client.post("/race-control/market/table", data=dict(base, c5_no="7"))
        self.assertEqual(self._seat(5)["race_number"], 7)
        # Two drivers in one seat: nothing at all is saved.
        self.client.post("/race-control/market/table", data=dict(base, c5_no="9", s3_1_driver="3"))
        self.assertEqual(self._seat(5)["race_number"], 7)
        self.assertEqual(self._count("contract"), 8)
        # Empty releases; a driver on an empty seat is signed to it.
        self.client.post("/race-control/market/table", data=dict(base, c5_no="7", c6_driver="", s3_2_driver="3"))
        self.assertIsNone(self._seat(6))
        row = self.db.execute("SELECT * FROM contract WHERE driver_id = 3").fetchone()
        self.assertEqual((row["team_entry_id"], row["priority_order"]), (3, 2))

    def test_the_contracts_list_forwards_to_its_season_s_market(self):
        r = self.client.get("/contracts?team_entry_id=4")
        self.assertTrue(r.headers["Location"].endswith("/race-control/contracts?team_entry_id=4"), r.headers["Location"])
        r = self.client.get("/race-control/contracts?team_entry_id=4")
        self.assertTrue(r.headers["Location"].endswith("/race-control/market/formula-s/1#te-4"), r.headers["Location"])

    # -- Settings ----------------------------------------------------------------
    def test_settings_is_one_column_of_cards_with_a_jump_list(self):
        html = self._html("/race-control/settings")
        self.assertEqual(self._missing(html, self.SETTINGS), [])
        jump = self._part(html, "jump")
        for anchor in ("names", "money", "rules", "penalties", "record"):
            self.assertIn('href="#%s"' % anchor, jump)
            self.assertIn('id="%s"' % anchor, html)

    # -- the season desk's staff check ------------------------------------------
    def test_the_desk_shows_who_is_in_post_and_ends_a_post_here(self):
        db = self.db
        db.execute("INSERT INTO staff (id, full_name, role) VALUES (1, 'Cara Boss', 'CEO')")
        db.execute("INSERT INTO appointment (id, staff_id, franchise_id, role, start_year_id) VALUES (1, 1, 1, 'CEO', 1)")
        db.commit()
        html = self._html("/race-control/seasons/formula-x/5")
        check = self._part(html, "staff-check")
        self.assertIn("Cara Boss", check)
        self.assertIn("No Technical Director", check)
        self.assertIn('action="/race-control/appointments/1/end"', check)
        self.assertIn("Nobody in post", self._part(self._html("/race-control/seasons/formula-x/1"), "staff-check"),
                      "Beta Racing had nobody")
        r = self.client.post("/race-control/appointments/1/end", data={
            "end_year_id": "1", "end_quarter": "4", "back": "/race-control/seasons/formula-x/5#staff"})
        self.assertTrue(r.headers["Location"].endswith("/race-control/seasons/formula-x/5#staff"), r.headers["Location"])
        a = db.execute("SELECT end_year_id, end_quarter FROM appointment WHERE id = 1").fetchone()
        self.assertEqual(tuple(a), (1, 4))
        self.assertNotIn('action="/race-control/appointments/1/end"',
                         self._part(self._html("/race-control/seasons/formula-x/5"), "staff-check"),
                         "an ended post is not offered again")

    # -- the addresses (PLAN.md section 3) ---------------------------------------
    def test_an_old_address_forwards_on_get_and_saves_on_post(self):
        for old, new in (("/drivers?sort=name", "/race-control/drivers?sort=name"),
                         ("/formula-x/season5/manage", "/race-control/seasons/formula-x/5"),
                         ("/workshop", "/race-control"),
                         ("/settings", "/race-control/settings")):
            r = self.client.get(old)
            self.assertIn(r.status_code, (301, 302, 308), old)
            self.assertTrue(r.headers["Location"].endswith(new), (old, r.headers["Location"]))
        r = self.client.post("/news/categories/add", data={"name": "scandal"})
        self.assertTrue(r.headers["Location"].endswith("/race-control/newsdesk"), r.headers["Location"])
        self.assertEqual(self._count("news_category WHERE name = 'scandal'"), 1, "a form posted to an old address still saves")
        self.assertTrue(self.client.get("/drivers/1").headers["Location"].endswith("/paddock/drivers/1"),
                        "a reading address is not Race control's")

    def test_every_form_in_race_control_posts_to_race_control(self):
        self._sign_cy()
        for page in ("/race-control", "/race-control/market/formula-x/5", "/race-control/market/formula-x/5?view=table",
                     "/race-control/newsdesk", "/race-control/settings", "/race-control/seasons/formula-x/5",
                     "/race-control/drivers/1/edit", "/race-control/record"):
            html = self._html(page)
            for action in re.findall(r'(?:action|formaction)="([^"]*)"', html):
                if action.startswith("/search"):
                    continue
                self.assertTrue(action.startswith("/race-control"), (page, action))


if __name__ == "__main__":
    unittest.main()


class TestContractsAndCorrections(SeasonEntryWorld):
    """Stage 7 of 3.0 (PLAN.md 4.13): a contract's rounds, cars per team,
    replacing a driver entered by mistake, a driver's posts held, the
    league-move question and the Newsdesk by year. Formula X season 5 (id 3)
    gets rounds 2 and 3 here (races 5 and 6); Alpha (entry 3) holds Ada in
    seat 1 (contract 5) and Bo in seat 2 (contract 6); Cy is driver 3."""

    REPLACE = ("head", "choose", "preview", "results", "contract", "laps", "figures",
               "totals", "posts", "apply", "made")
    IDENTITIES = ("head", "pairs", "linked")
    _missing = staticmethod(TestTheFront._missing)
    _flashes = TestRaceControl._flashes

    @staticmethod
    def _part(html, part, end="</section>"):
        """From a part's mark to the end of its section (a part may hold
        parts of its own), or to `end`."""
        return html.split('data-part="%s"' % part, 1)[1].split(end, 1)[0]

    def setUp(self):
        super().setUp()
        for rid, rnd in ((5, 2), (6, 3)):
            self.db.execute("INSERT INTO race (id, season_id, circuit_id, round_number) VALUES (?, 3, 1, ?)", (rid, rnd))
        self.db.execute("INSERT INTO driver (id, full_name, status) VALUES (3, 'Cy', 'active')")
        self.db.commit()

    def _result(self, race, driver, pos, te=3):
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, finish_position, status) "
                        "VALUES (?, ?, ?, ?, 'classified')", (race, driver, te, pos))
        self.db.commit()
        ifma_app.invalidate_standings()

    def _contract(self, cid):
        return tuple(self.db.execute("SELECT driver_id, team_entry_id, priority_order, first_round, last_round "
                                     "FROM contract WHERE id = ?", (cid,)).fetchone() or ())

    # -- the migration ---------------------------------------------------------
    def test_the_migration_drops_the_seat_constraint_and_keeps_every_contract(self):
        sql = self.db.execute("SELECT sql FROM sqlite_master WHERE name = 'contract'").fetchone()[0]
        old = sql.rstrip().rstrip(")") + ", UNIQUE (team_entry_id, priority_order))"
        rows = lambda: [dict(r) for r in self.db.execute("SELECT * FROM contract ORDER BY id")]
        before = rows()
        self.db.executescript("""
            PRAGMA foreign_keys = OFF;
            CREATE TABLE contract_keep AS SELECT * FROM contract;
            DROP TABLE contract;
            %s;
            INSERT INTO contract SELECT * FROM contract_keep;
            DROP TABLE contract_keep;""" % old)
        self.db.commit()
        self.assertIn("UNIQUE", self.db.execute("SELECT sql FROM sqlite_master WHERE name = 'contract'").fetchone()[0],
                      "the old table is in place before the start")
        database.init_db()
        sql = self.db.execute("SELECT sql FROM sqlite_master WHERE name = 'contract'").fetchone()[0]
        self.assertNotIn("UNIQUE", sql)
        self.assertEqual(rows(), before, "every contract kept, column by column")
        for table, column in (("contract", "first_round"), ("contract", "last_round"),
                              ("staff", "driver_id"), ("season", "slp_class")):
            self.assertIn(column, [r[1] for r in self.db.execute("PRAGMA table_info(%s)" % table)])
        self.assertTrue(self.db.execute("SELECT 1 FROM driver_replacement LIMIT 1").fetchall() == [])
        self.assertIsNotNone(ifma_app.rule_by_key("cars_per_team"))
        self.db.commit()
        with open(self.db_path, "rb") as f:
            first = hashlib.sha256(f.read()).hexdigest()
        database.init_db()
        with open(self.db_path, "rb") as f:
            self.assertEqual(hashlib.sha256(f.read()).hexdigest(), first, "a second start changes nothing")

    # -- a contract's rounds ---------------------------------------------------
    def test_release_after_a_round_opens_the_seat_from_the_next(self):
        self._result(3, 1, 1)
        board = self._part(self._html("/race-control/market/formula-x/5"), "board")
        self.assertIn('data-part="release-after"', board)
        r = self.client.post("/race-control/market/5/release", data={"after": "1"})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(self._contract(5), (1, 3, 1, None, 1))
        html = self._html("/race-control/market/formula-x/5")
        board = self._part(html, "board")
        self.assertIn("until round 1", self._part(board, "rounds"))
        self.assertIn('value="3:1:2:"', html, "seat 1 is open from round 2")
        self.client.post("/race-control/market/sign", data={"driver_id": "3", "seat": "3:1:2:"})
        cy = self.db.execute("SELECT id FROM contract WHERE driver_id = 3").fetchone()[0]
        self.assertEqual(self._contract(cy), (3, 3, 1, 2, None), "Cy holds seat 1 from round 2")
        self.assertIn("from round 2", self._part(self._part(self._html("/race-control/market/formula-x/5"), "board"), "rounds"))

    def test_a_release_before_a_raced_round_is_refused(self):
        self._result(5, 1, 1)                                  # Ada races round 2
        self.client.post("/race-control/market/5/release", data={"after": "1"})
        self.assertEqual(self._contract(5), (1, 3, 1, None, None))
        self.assertTrue(any("raced round 2" in m for _k, m in self._flashes()))

    def test_a_reserve_is_signed_from_a_chosen_round(self):
        self.client.post("/race-control/market/sign", data={"driver_id": "3", "seat": "3:r", "first_round": "2"})
        cy = self.db.execute("SELECT id FROM contract WHERE driver_id = 3").fetchone()[0]
        self.assertEqual(self._contract(cy), (3, 3, None, 2, None))

    def test_a_seat_two_drivers_share_by_rounds_is_allowed_and_an_overlap_is_not(self):
        self.db.execute("UPDATE contract SET last_round = 1 WHERE id = 5")
        self.db.commit()
        self.client.post("/race-control/market/sign", data={"driver_id": "3", "seat": "3:1:1:"})
        self.assertIsNone(self.db.execute("SELECT id FROM contract WHERE driver_id = 3").fetchone(),
                          "round 1 is Ada's: refused")
        self.client.post("/race-control/market/sign", data={"driver_id": "3", "seat": "3:1:2:"})
        self.assertIsNotNone(self.db.execute("SELECT id FROM contract WHERE driver_id = 3").fetchone())

    def test_the_contract_form_has_its_rounds_and_keeps_raced_ones_covered(self):
        html = self._html("/race-control/contracts/5/edit")
        part = self._part(html, "rounds")
        self.assertIn('name="first_round"', part)
        self.assertIn('name="last_round"', part)
        self._result(5, 1, 1)                                  # Ada races round 2
        form = {"driver_id": "1", "team_entry_id": "3", "priority_order": "1", "role": "Lead",
                "first_round": "", "last_round": "1"}
        self.client.post("/race-control/contracts/5/edit", data=form)
        self.assertEqual(self._contract(5)[3:], (None, None))
        self.assertTrue(any("raced round 2" in m for _k, m in self._flashes()))
        self.client.post("/race-control/contracts/5/edit", data=dict(form, first_round="3", last_round="2"))
        self.assertEqual(self._contract(5)[3:], (None, None), "the first round after the last is refused")
        self.client.post("/race-control/contracts/5/edit", data=dict(form, last_round="2"))
        self.assertEqual(self._contract(5)[3:], (None, 2))

    def test_the_grid_and_the_driver_page_say_the_rounds(self):
        self.db.execute("UPDATE contract SET last_round = 2 WHERE id = 6")
        self.db.commit()
        self.assertIn("until round 2", self._part(self._part(self._html("/championships/formula-x/season/5"), "grid"),
                                                    "rounds", "</li>"))
        self.assertIn("until round 2", self._part(self._part(self._html("/paddock/drivers/2"), "numbers"),
                                                    "rounds", "</td>"))

    # -- cars per team -----------------------------------------------------------
    def test_the_results_screen_lists_only_the_contracts_of_the_round(self):
        self.db.execute("UPDATE contract SET last_round = 1 WHERE id = 6")
        self.db.commit()
        url = "/race-control/seasons/formula-x/5/results?race_id=%d"
        self.assertIn('data-cid="6"', self._html(url % 3))
        self.assertNotIn('data-cid="6"', self._html(url % 5), "Bo's contract ends after round 1")
        self._result(5, 2, 4)
        self.assertIn('data-cid="6"', self._html(url % 5), "a result keeps its row")

    def test_a_team_over_its_cars_is_refused_whole(self):
        self.client.post("/race-control/market/sign", data={"driver_id": "3", "seat": "3:r"})
        cy = self.db.execute("SELECT id FROM contract WHERE driver_id = 3").fetchone()[0]
        html = self._html("/race-control/seasons/formula-x/5/results?race_id=3")
        self.assertIn("2 cars per team", self._part(html, "cars"))
        save = {"race_id": "3", "circuit_id": "1", "fastest_lap": "0",
                "pos_5": "1", "pos_6": "2", "pos_%d" % cy: "3"}
        self.client.post("/race-control/seasons/3/results/save", data=save)
        self.assertEqual(self._count("race_result"), 1, "nothing of the round was saved")
        self.assertTrue(any("Nothing was saved: Alpha has 3 drivers in round 1" in m for _k, m in self._flashes()))
        set_rule(self.db, 3, "cars_per_team", "3")
        self.db.commit()
        self.client.post("/race-control/seasons/3/results/save", data=save)
        self.assertEqual(self._count("race_result"), 4, "with three cars a team, the round saves")
        js = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "fw", "results.js"),
                  encoding="utf-8").read()
        self.assertIn("tooMany", js, "the screen warns before it posts")

    # -- replacing a driver --------------------------------------------------------
    def _post_naming(self, text, season=3):
        cur = self.db.execute("INSERT INTO news_log (year_id, championship_id, season_id, description) "
                              "VALUES (1, 1, ?, ?)", (season, text))
        self.db.commit()
        return cur.lastrowid

    def test_the_replace_page_has_every_planned_part(self):
        html = self._html("/race-control/replace/3")
        self.assertIn('data-part="choose"', html)
        self.assertIn('data-part="preview"', html, "an empty preview says why")
        self._result(3, 1, 1)
        nid = self._post_naming("Ada wins at Track")
        html = self._html("/race-control/replace/3?wrong=1&right=3&scope=season")
        self.assertEqual(self._missing(html, self.REPLACE), [])
        posts = self._part(html, "posts")
        self.assertIn('name="post" value="%d" checked' % nid, posts)
        self.assertIn('<mark class="rp-out">Ada</mark>', posts)
        self.assertIn('<mark class="rp-in">Cy</mark>', posts)
        market = self._html("/race-control/market/formula-x/5")
        self.assertIn('href="/race-control/replace/3?wrong=1"', market)

    def test_a_replacement_is_applied_and_undone_exactly(self):
        self._result(3, 1, 1)
        nid = self._post_naming("Ada wins at Track")
        keep = self._post_naming("Ada leads the season")
        ifma_app.recompute_totals()            # the derived figures as a start would leave them
        self.db.commit()
        tables = ("race_result", "contract", "news_log", "recorded_figure", "circuit")
        dump = lambda: {t: [tuple(r) for r in self.db.execute("SELECT * FROM %s ORDER BY id" % t)] for t in tables}
        before = dump()
        r = self.client.post("/race-control/replace/3", data={"wrong": "1", "right": "3", "scope": "season",
                                                              "post": str(nid)})
        self.assertTrue(r.headers["Location"].endswith("#made"))
        self.assertEqual(self.db.execute("SELECT driver_id FROM race_result WHERE race_id = 3").fetchone()[0], 3)
        self.assertEqual(self._contract(5)[0], 3, "the contract moved whole")
        self.assertEqual(self.db.execute("SELECT description FROM news_log WHERE id = ?", (nid,)).fetchone()[0],
                         "Cy wins at Track")
        self.assertEqual(self.db.execute("SELECT description FROM news_log WHERE id = ?", (keep,)).fetchone()[0],
                         "Ada leads the season", "a post left out is not touched")
        rid = self.db.execute("SELECT id FROM driver_replacement").fetchone()[0]
        self.assertIn("Undo", self._part(self._html("/race-control/replace/3"), "made"))
        self.client.post("/race-control/replace/%d/undo" % rid)
        self.assertEqual(dump(), before, "undo puts back every value")
        self.assertIsNotNone(self.db.execute("SELECT undone_at FROM driver_replacement").fetchone()[0])

    def test_chosen_rounds_split_the_contract(self):
        self._result(3, 1, 1)
        self._result(5, 1, 2)
        self._result(6, 1, 3)
        self.client.post("/race-control/replace/3", data={"wrong": "1", "right": "3", "scope": "rounds",
                                                          "first": "2", "last": "2"})
        rows = sorted((tuple(r) for r in self.db.execute(
            "SELECT driver_id, priority_order, first_round, last_round FROM contract WHERE team_entry_id = 3")),
            key=lambda r: tuple(-1 if x is None else x for x in r))
        self.assertEqual(rows, [(1, 1, None, 1), (1, 1, 3, None), (2, 2, None, None), (3, 1, 2, 2)])
        self.assertEqual([tuple(r) for r in self.db.execute(
            "SELECT race_id, driver_id FROM race_result WHERE team_entry_id = 3 ORDER BY race_id")],
            [(3, 1), (5, 3), (6, 1)])

    # -- Sam's answers on stage 7: the number, the possessive -----------------------
    def _seat_cy_on_seven(self):
        """Cy's own number is 7, which Bo carries all season."""
        self.db.execute("UPDATE driver SET preferred_number = 7 WHERE id = 3")
        self.db.execute("UPDATE contract SET race_number = 7 WHERE id = 6")
        self.db.execute("UPDATE contract SET race_number = 4 WHERE id = 5")
        self.db.commit()
        for race, rnd in ((3, 1), (5, 2), (6, 3)):
            self._result(race, 1, 1)

    REPLACE_ROUND_2 = {"wrong": "1", "right": "3", "scope": "rounds", "first": "2", "last": "2"}

    def test_a_replacement_asks_for_a_number_when_its_own_is_taken(self):
        """Sam, 2026-12-06: "if said driver's preferred number clashes with
        another one already on the grid, use fallback number. If driver
        doesn't have a fallback number, ask the user to give one." """
        self._seat_cy_on_seven()
        html = unescape(self._html("/race-control/replace/3?wrong=1&right=3&scope=rounds&first=2&last=2"))
        ask = self._part(html, "number", "</div>")
        self.assertIn("Cy's fallback number", ask)
        self.assertIn("Cy's own number, 7, is carried by Bo in those rounds", ask)
        self.assertIn('name="fallback"', ask)
        self.assertIn("Cy takes round 2, with the number you give below", self._part(html, "contract", "</div>"))
        self.client.post("/race-control/replace/3", data=self.REPLACE_ROUND_2)
        self.assertEqual(self._flashes()[-1][0], "warn")
        self.assertIsNone(self.db.execute("SELECT id FROM contract WHERE driver_id = 3").fetchone(), "nothing changed")
        self.client.post("/race-control/replace/3", data=dict(self.REPLACE_ROUND_2, fallback="7"))
        self.assertIn("Number 7 is carried by Bo in those rounds too: give another.", self._flashes()[-1][1])
        self.assertIsNone(self.db.execute("SELECT id FROM contract WHERE driver_id = 3").fetchone())
        self.client.post("/race-control/replace/3", data=dict(self.REPLACE_ROUND_2, fallback="9"))
        self.assertEqual(self.db.execute("SELECT race_number FROM contract WHERE driver_id = 3").fetchone()[0], 9)
        self.assertEqual(self.db.execute("SELECT fallback_number FROM driver WHERE id = 3").fetchone()[0], 9)
        rid = self.db.execute("SELECT MAX(id) FROM driver_replacement").fetchone()[0]
        self.client.post("/race-control/replace/%d/undo" % rid)
        self.assertIsNone(self.db.execute("SELECT fallback_number FROM driver WHERE id = 3").fetchone()[0],
                          "the undo takes the fallback off again")

    def test_a_replacement_carries_the_fallback_when_the_own_number_is_taken(self):
        self._seat_cy_on_seven()
        self.db.execute("UPDATE driver SET fallback_number = 8 WHERE id = 3")
        self.db.commit()
        html = unescape(self._html("/race-control/replace/3?wrong=1&right=3&scope=rounds&first=2&last=2"))
        self.assertNotIn('data-part="number"', html)
        self.assertIn("Cy takes round 2, with Cy's fallback number, 8", self._part(html, "contract", "</div>"))
        self.assertIn("so Cy carries their fallback number, 8.", html)
        self.client.post("/race-control/replace/3", data=self.REPLACE_ROUND_2)
        self.assertEqual(self.db.execute("SELECT race_number FROM contract WHERE driver_id = 3").fetchone()[0], 8)

    def test_a_free_own_number_is_carried_as_before(self):
        self.db.execute("UPDATE driver SET preferred_number = 30, fallback_number = 8 WHERE id = 3")
        self.db.commit()
        self._result(5, 1, 1)
        self.client.post("/race-control/replace/3", data=self.REPLACE_ROUND_2)
        self.assertEqual(self.db.execute("SELECT race_number FROM contract WHERE driver_id = 3").fetchone()[0], 30)

    def test_the_driver_form_keeps_a_fallback_number(self):
        form = self._html("/race-control/drivers/3/edit")
        self.assertIn('name="fallback_number"', form)
        self.client.post("/race-control/drivers/3/edit", data={"full_name": "Cy", "status": "active",
                                                                "fallback_number": "31"})
        self.assertEqual(self.db.execute("SELECT fallback_number FROM driver WHERE id = 3").fetchone()[0], 31)
        self.client.post("/race-control/drivers/3/edit", data={"full_name": "Cy", "status": "active"})
        self.assertEqual(self.db.execute("SELECT fallback_number FROM driver WHERE id = 3").fetchone()[0], 31,
                         "a form without the field leaves it")

    def test_a_replaced_name_keeps_its_possessive(self):
        """Sam, 2026-12-06: "it should correctly apply the ' and 's"."""
        def swap(text, wrong_name, right_name):
            parts, at = [], 0
            for m in re.finditer(re.escape(wrong_name), text):
                if m.start() > at:
                    parts.append({"t": text[at:m.start()]})
                parts.append({"t": m.group(0), "k": "driver", "id": 1})
                at = m.end()
            if at < len(text):
                parts.append({"t": text[at:]})
            return "".join(p["t"] for p in ifma_app.swap_name(parts, 1, right_name))
        for text, wrong, right, after in (
                ("Jodie Higgins' achievement", "Jodie Higgins", "Yuwan Thayakaran", "Yuwan Thayakaran's achievement"),
                ("Kimi Antonelli's win", "Kimi Antonelli", "Jodie Higgins", "Jodie Higgins' win"),
                ("Kimi Antonelli\u2019s win", "Kimi Antonelli", "Jodie Higgins", "Jodie Higgins\u2019 win"),
                ("Kimi Antonelli's win", "Kimi Antonelli", "Charles Csuz", "Charles Csuz's win"),
                ("Jodie Higgins's pole", "Jodie Higgins", "Liam Lawson", "Liam Lawson's pole"),
                ("Kimi Antonelli's and Kimi Antonelli's", "Kimi Antonelli", "Liam Lawson",
                 "Liam Lawson's and Liam Lawson's"),
                ("'Jodie Higgins' was the word", "Jodie Higgins", "Liam Lawson", "'Liam Lawson' was the word"),
                ("Kimi Antonelli won. Kimi Antonelli", "Kimi Antonelli", "Liam Lawson", "Liam Lawson won. Liam Lawson"),
                ("Kimi Antonelli'sx", "Kimi Antonelli", "Liam Lawson", "Liam Lawson'sx"),
                ("Kimi Antonelli, 's Hertogenbosch", "Kimi Antonelli", "Liam Lawson", "Liam Lawson, 's Hertogenbosch")):
            self.assertEqual(swap(text, wrong, right), after, text)

    def test_the_preview_shows_the_possessive_it_writes(self):
        self.db.execute("INSERT INTO driver (id, full_name, status) VALUES (4, 'Jo Rees', 'active')")
        self.db.execute("INSERT INTO news_log (season_id, year_id, description) "
                        "VALUES (3, (SELECT year_id FROM season WHERE id = 3), 'Ada''s first pole.')")
        self.db.commit()
        self._result(3, 1, 1)
        html = self._html("/race-control/replace/3?wrong=1&right=4&scope=season")
        posts = unescape(self._part(html, "posts"))
        self.assertIn('<mark class="rp-in">Jo Rees\'</mark> first pole.', posts)
        self.client.post("/race-control/replace/3", data={"wrong": "1", "right": "4", "scope": "season",
                                                          "post": self.db.execute("SELECT id FROM news_log").fetchone()[0]})
        self.assertEqual(self.db.execute("SELECT description FROM news_log").fetchone()[0], "Jo Rees' first pole.")

    def test_a_replacement_that_would_clash_is_blocked(self):
        self._result(3, 1, 1)
        self._result(3, 2, 2)
        html = self._html("/race-control/replace/3?wrong=1&right=2&scope=season")
        self.assertIn('data-part="blocked"', html)
        self.assertRegex(html, r'<button class="btn" type="submit" disabled>')
        self.client.post("/race-control/replace/3", data={"wrong": "1", "right": "2", "scope": "season"})
        self.assertEqual(self.db.execute("SELECT driver_id FROM race_result WHERE race_id = 3 ORDER BY finish_position")
                         .fetchone()[0], 1, "nothing was changed")
        self.assertTrue(any(m.startswith("Nothing was changed") for _k, m in self._flashes()))

    def test_a_start_links_the_pairs_sam_confirmed_once(self):
        """Sam, 2026-12-06: "you can also link all of those names". A start
        links each confirmed pair that is there under its name, once."""
        from database import CONFIRMED_IDENTITIES
        sid, did, name = CONFIRMED_IDENTITIES[0]
        self.db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (did, name))
        self.db.execute("INSERT INTO staff (id, full_name) VALUES (?, ?)", (sid, name))
        sid2, did2, name2 = CONFIRMED_IDENTITIES[1]
        self.db.execute("INSERT INTO driver (id, full_name) VALUES (?, ?)", (did2, name2))
        self.db.execute("INSERT INTO staff (id, full_name) VALUES (?, ?)", (sid2, "Somebody Else"))
        self.db.execute("DELETE FROM app_setting WHERE key = 'identities_linked'")
        self.db.commit()
        init_db()
        link = lambda i: self.db.execute("SELECT driver_id FROM staff WHERE id = ?", (i,)).fetchone()[0]
        self.assertEqual(link(sid), did)
        self.assertIsNone(link(sid2), "a person under another name is left for the identities page")
        self.client.post("/race-control/identities/link", data={"staff_id": str(sid), "unlink": "1"})
        self.assertIsNone(link(sid))
        init_db()
        self.assertIsNone(link(sid), "unlinked by hand, it is not linked again by the next start")

    # -- a driver's posts held -----------------------------------------------------
    def test_a_person_who_is_a_driver_is_linked_only_when_confirmed(self):
        self.db.execute("INSERT INTO staff (id, full_name, role) VALUES (1, 'Ada', 'ceo')")
        self.db.execute("INSERT INTO appointment (staff_id, franchise_id, role, start_year_id) VALUES (1, 2, 'ceo', 1)")
        self.db.commit()
        html = self._html("/race-control/identities")
        self.assertEqual(self._missing(html, self.IDENTITIES), [])
        self.assertIn("CEO at Beta", self._part(html, "gains", "</td>"))
        self.assertIsNone(self.db.execute("SELECT driver_id FROM staff WHERE id = 1").fetchone()[0],
                          "the app links none on its own")
        drv = self._html("/paddock/drivers/1")
        self.assertIn("is not linked to a CEO or Technical Director", self._part(drv, "posts-held"))
        self.client.post("/race-control/identities/link", data={"staff_id": "1", "driver_id": "1"})
        self.assertEqual(self.db.execute("SELECT driver_id FROM staff WHERE id = 1").fetchone()[0], 1)
        held = self._part(self._html("/paddock/drivers/1"), "posts-held")
        self.assertIn('href="/paddock/ceos/1"', held)
        self.assertIn('data-part="posts-strip"', held)
        self.assertIn("Beta", held)
        self.assertIn('href="/paddock/drivers/1"', self._part(self._html("/paddock/ceos/1"), "driver", "</div>"))
        self.assertIn('data-part="identities"', self._html("/race-control/staff"))
        self.client.post("/race-control/identities/link", data={"staff_id": "1", "unlink": "1"})
        self.assertIsNone(self.db.execute("SELECT driver_id FROM staff WHERE id = 1").fetchone()[0])

    def test_the_person_form_keeps_the_link_when_saved_without_the_field(self):
        self.db.execute("INSERT INTO staff (id, full_name, role, driver_id) VALUES (1, 'Ada', 'ceo', 1)")
        self.db.commit()
        self.assertIn('name="driver_id"', self._html("/race-control/staff/1/edit"))
        self.client.post("/race-control/staff/1/edit", data={"full_name": "Ada", "role_select": "ceo", "status": "active"})
        self.assertEqual(self.db.execute("SELECT driver_id FROM staff WHERE id = 1").fetchone()[0], 1)
        self.client.post("/race-control/staff/1/edit", data={"full_name": "Ada", "role_select": "ceo",
                                                             "status": "active", "driver_id": ""})
        self.assertIsNone(self.db.execute("SELECT driver_id FROM staff WHERE id = 1").fetchone()[0])

    # -- a league move asks ----------------------------------------------------------
    def _licence(self, did=1):
        return self.db.execute("SELECT total_slp FROM driver WHERE id = ?", (did,)).fetchone()[0]

    def test_a_move_on_the_form_asks_and_keep_holds_the_finished_seasons(self):
        ifma_app.recompute_slp()
        self.db.commit()
        was = self._licence()
        self.assertGreater(was, 0, "Ada's win in Formula X season 1 pays a licence")
        html = self._html("/race-control/championships/1/edit")
        self.assertIn('data-part="league-move"', html)
        form = {"name": "Formula X", "tier": "2", "slp_rules_preset": "", "accent_color": "", "flavour_text": ""}
        r = self.client.post("/race-control/championships/1/edit", data=form)
        self.assertIn("#league-move", r.headers["Location"])
        self.assertEqual(self.db.execute("SELECT tier FROM championship WHERE id = 1").fetchone()[0], 1, "nothing saved")
        self.client.post("/race-control/championships/1/edit", data=dict(form, licence="keep"))
        self.assertEqual(self.db.execute("SELECT tier FROM championship WHERE id = 1").fetchone()[0], 2)
        self.assertEqual([tuple(r) for r in self.db.execute(
            "SELECT id, slp_class FROM season WHERE era_id = 1 ORDER BY id")], [(1, "X"), (2, "X"), (3, None)],
            "the finished seasons keep X; the running one takes S2")
        self.assertEqual(self._licence(), was)
        self.client.post("/race-control/championships/1/edit", data=dict(form, tier="3", licence="recount"))
        self.assertEqual([tuple(r) for r in self.db.execute(
            "SELECT id, slp_class FROM season WHERE era_id = 1 ORDER BY id")], [(1, None), (2, None), (3, None)])
        self.assertLess(self._licence(), was, "recounted at S1")

    def test_a_drag_asks_only_when_the_class_changes(self):
        self.db.execute("UPDATE championship SET slp_rules_preset = 'X' WHERE id = 1")
        self.db.commit()
        r = self.client.post("/race-control/championships/tiers", json={"columns": {"2": [1]}})
        self.assertEqual(r.status_code, 200, "a class of its own decides it: no question")
        r = self.client.post("/race-control/championships/tiers", json={"columns": {"1": [2]}})
        self.assertEqual(r.status_code, 409)
        ask = r.get_json()["ask"][0]
        self.assertEqual((ask["from"], ask["to"]), ("S1", "X"))
        self.assertEqual(set(ask["effect"]), {"recount", "keep"})
        r = self.client.post("/race-control/championships/tiers", json={"columns": {"1": [2]}, "licence": {"2": "nonsense"}})
        self.assertEqual(r.status_code, 409, "an answer that is not one of the two is no answer")
        self.assertIn('data-part="league-move"', self._html("/championships"))

    # -- the Newsdesk by year --------------------------------------------------------
    def test_the_newsdesk_shows_one_year_at_a_time_and_all_years(self):
        self.db.execute("INSERT INTO year (id, name, year_number) VALUES (2, 'Year 2', 2)")
        self.db.execute("INSERT INTO news_log (year_id, description) VALUES (1, 'An old story')")
        self.db.execute("INSERT INTO news_log (year_id, description) VALUES (2, 'A new story')")
        self.db.commit()
        html = self._html("/race-control/newsdesk")
        bar = self._part(html, "year-bar", '<p class="f-h">')
        self.assertLess(bar.index("?year=2"), bar.index("?year=1"), "newest first")
        self.assertIn('data-part="all-years"', bar)
        rows = html.split('<tbody id="rows">', 1)[1]
        self.assertIn("A new story", rows)
        self.assertNotIn("An old story", rows, "the newest year shows")
        rows = self._html("/race-control/newsdesk?year=1").split('<tbody id="rows">', 1)[1]
        self.assertIn("An old story", rows)
        self.assertNotIn("A new story", rows)
        rows = self._html("/race-control/newsdesk?year=all").split('<tbody id="rows">', 1)[1]
        self.assertIn("An old story", rows)
        self.assertIn("A new story", rows)

    # -- a substitution, and seats named #1 and #2 (Sam, on stage 7) ---------------
    def test_a_substitution_stands_in_and_is_named_so(self):
        self._result(3, 1, 1)
        self.client.post("/race-control/market/5/release", data={"after": "1"})
        html = self._html("/race-control/market/formula-x/5")
        self.assertIn('data-part="substitute"', self._part(html, "board"))
        self.client.post("/race-control/market/sign", data={"driver_id": "3", "seat": "3:1:2:2", "substitute": "1"})
        self.assertIn(("ok", "Signed Cy to Alpha as a substitution in the lead seat, round 2."), self._flashes())
        row = self.db.execute("SELECT role, priority_order, first_round, last_round FROM contract "
                              "WHERE driver_id = 3").fetchone()
        self.assertEqual(tuple(row), ("Substitution", 1, 2, 2))
        card = self._part(self._html("/race-control/market/formula-x/5"), "board")
        self.assertIn('<span class="gc-role">Substitution</span>', card)
        self.assertIn('<span class="gc-role">Substitution</span>',
                      self._part(self._html("/championships/formula-x/season/5"), "grid"))
        self.assertIn("Substitution", self._part(self._html("/paddock/drivers/3"), "numbers"))
        self.assertIn('<option value="Substitution" selected>',
                      self._html("/race-control/contracts/%d/edit" % self.db.execute(
                          "SELECT id FROM contract WHERE driver_id = 3").fetchone()[0]))

    def _role(self, cid):
        return self.db.execute("SELECT role FROM contract WHERE id = ?", (cid,)).fetchone()[0]

    def test_the_app_marks_a_stand_in_and_says_so(self):
        """Sam, on stage 7: "App could do it, but notify that it did so with
        the option to not do it." Cy signed between two contracts of Ada's
        in the lead seat is marked, said, and the mark can be taken off."""
        self._result(3, 1, 1)
        self.client.post("/race-control/market/5/release", data={"after": "1"})
        self.client.post("/race-control/market/sign", data={"driver_id": "3", "seat": "3:1:2:"})
        cy = self.db.execute("SELECT id FROM contract WHERE driver_id = 3").fetchone()[0]
        self.client.post("/race-control/market/%d/release" % cy, data={"after": "2"})
        self.assertEqual(self._role(cy), "Lead", "nobody to stand in for yet")
        self._flashes()
        r = self.client.post("/race-control/market/sign", data={"driver_id": "1", "seat": "3:1:3:"})
        self.assertEqual(self._role(cy), "Substitution")
        self.assertIn(("info", 'Cy stands in for Ada, round 2, so the app marked the seat Substitution. If it is '
                               'not one, press "Not a substitution" on the seat in the Driver market.'), self._flashes())
        self.assertIn("marked=%d" % cy, r.headers["Location"])
        card = self._part(self._html(r.headers["Location"]), "board")
        self.assertIn('data-part="marked"', card)
        self.assertIn("The app marked Cy a substitution, standing in for Ada.", card)
        self.assertIn('<span class="gc-role">Substitution</span>', card)
        # taken off, and it stays off when the seat changes again
        self.client.post("/race-control/market/%d/substitution" % cy)
        self.assertEqual(self._role(cy), "Lead")
        self.assertIn(("ok", "Cy's seat at Alpha reads Lead."), self._flashes())
        self.assertNotIn('data-part="marked"', self._part(self._html(r.headers["Location"]), "board"))
        ada = self.db.execute("SELECT id FROM contract WHERE driver_id = 1 AND first_round = 3").fetchone()[0]
        self.client.post("/race-control/market/%d/release" % ada)
        self.client.post("/race-control/market/sign", data={"driver_id": "1", "seat": "3:1:3:"})
        self.assertEqual(self._role(cy), "Lead", "not marked again: it stood in already")
        # and put back from the seat's own panel
        self.assertIn('data-part="sub-toggle"', self._part(self._html("/race-control/market/formula-x/5"), "board"))
        self.client.post("/race-control/market/%d/substitution" % cy, data={"on": "1"})
        self.assertEqual(self._role(cy), "Substitution")

    def test_a_reserve_has_no_seat_to_stand_in(self):
        self.client.post("/race-control/market/sign", data={"driver_id": "3", "seat": "3:r"})
        cy = self.db.execute("SELECT id FROM contract WHERE driver_id = 3").fetchone()[0]
        self.client.post("/race-control/market/%d/substitution" % cy, data={"on": "1"})
        self.assertEqual(self._role(cy), "Reserve")
        self.assertEqual(self._flashes()[-1], ("warn", "A reserve has no seat to stand in for."))

    def test_a_replacement_for_chosen_rounds_says_it_marks_a_stand_in(self):
        self._result(3, 1, 1)
        self._result(5, 1, 2)
        self._result(6, 1, 3)
        html = self._html("/race-control/replace/3?wrong=1&right=3&scope=rounds&first=2&last=2")
        self.assertIn("Cy then stands in for Ada, round 2: the app marks the seat Substitution",
                      self._part(html, "stands-in", "</ul>"))
        self.client.post("/race-control/replace/3", data={"wrong": "1", "right": "3", "scope": "rounds",
                                                          "first": "2", "last": "2"})
        self.assertEqual(self.db.execute("SELECT role FROM contract WHERE driver_id = 3").fetchone()[0], "Substitution")
        self.assertEqual(self._flashes()[-1][0], "info")
        rid = self.db.execute("SELECT MAX(id) FROM driver_replacement").fetchone()[0]
        self.client.post("/race-control/replace/%d/undo" % rid)
        self.assertEqual([tuple(r) for r in self.db.execute(
            "SELECT driver_id, first_round, last_round, role FROM contract WHERE team_entry_id = 3 ORDER BY id")],
            [(1, None, None, None), (2, None, None, None)], "as it was, the mark gone with the contract")

    def test_a_reserve_is_never_a_substitution(self):
        self.client.post("/race-control/market/sign", data={"driver_id": "3", "seat": "3:r", "substitute": "1"})
        self.assertEqual(self.db.execute("SELECT role FROM contract WHERE driver_id = 3").fetchone()[0], "Reserve")

    def test_a_team_names_its_seats_one_and_two(self):
        card = self._part(self._html("/race-control/market/formula-x/5"), "board")
        self.assertIn('<span class="gc-role">Lead</span>', card)
        self.assertIn('data-part="seat-names"', card)
        self.client.post("/race-control/market/seats/3", data={"numbered": "1"})
        self.assertEqual(self._entry(3)["numbered_seats"], 1)
        card = self._part(self._html("/race-control/market/formula-x/5"), "board")
        self.assertIn('<span class="gc-role">#1</span>', card)
        self.assertIn('<span class="gc-role">#2</span>', card)
        self.assertNotIn('<span class="gc-role">Lead</span>', card.split('id="te-4"')[0])
        grid = self._part(self._html("/championships/formula-x/season/5"), "grid")
        self.assertIn('<span class="gc-role">#1</span>', grid)
        self.assertIn("#2", self._part(self._html("/paddock/drivers/2"), "numbers"))
        form = self._html("/race-control/entries/3/edit")
        self.assertIn('data-part="seat-names"', form)
        self.assertIn('<option value="1" selected>', self._part(form, "seat-names", "</label>"))
        self.client.post("/race-control/market/5/release")
        self.client.post("/race-control/market/sign", data={"driver_id": "3", "seat": "3:1::"})
        self.assertIn(("ok", "Signed Cy to Alpha in seat #1."), self._flashes())
        self.client.post("/race-control/market/seats/3", data={"numbered": ""})
        self.assertIsNone(self._entry(3)["numbered_seats"])


class TestTheFinish(SeasonEntryWorld):
    """Stage 8 of 3.0 (PLAN.md section 8): what was left of 2.0's pages.
    Compare (PLAN.md 4.12) leaves 2.0's address and its one series for 3.0's
    frame: beside the hall, narrowed by the series switch, every championship
    with All. And nothing is left behind: every template is used, every
    macro of the shared pieces is called."""

    COMPARE = ("head", "pickers", "figures", "shared")

    def setUp(self):
        super().setUp()
        # Bo second to Ada in Formula X season 1; both race Formula S season 1.
        self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                        "finish_position, status) VALUES (1, 2, 1, 2, 'classified')")
        for did, pos in ((1, 2), (2, 1)):
            self.db.execute("INSERT INTO race_result (race_id, driver_id, team_entry_id, "
                            "finish_position, status) VALUES (4, ?, 4, ?, 'classified')", (did, pos))
        self.db.commit()
        ifma_app.invalidate_standings()

    # -- Compare -------------------------------------------------------------
    def test_compare_names_its_parts_across_every_championship(self):
        html = self._html("/hall-of-fame/compare?series=all&kind=drivers&a=1&b=2")
        self.assertEqual(TestTheFront._missing(html, self.COMPARE), [])
        self.assertIn("<h1>Compare</h1>", html)
        self.assertNotIn("<h1>Records</h1>", html, "2.0's head is gone")
        self.assertIn("Across every championship", html)
        shared = html.split('data-part="shared"', 1)[1].split("</section>", 1)[0]
        self.assertIn('href="/championships/formula-x/season/1"', shared)
        self.assertIn('href="/championships/formula-s/season/1"', shared)
        self.assertIn("2 seasons", shared)
        figures = html.split('data-part="figures"', 1)[1].split("</section>", 1)[0]
        self.assertIn("Finished ahead, in the 2 rounds both raced", figures)
        self.assertIn('href="/paddock/drivers/1"', figures)

    def test_the_switch_narrows_compare_to_one_championship(self):
        html = self._html("/hall-of-fame/compare?series=formula-x&kind=drivers&a=1&b=2")
        self.assertEqual(TestTheFront._missing(html, self.COMPARE), [])
        self.assertIn("In Formula X", html)
        shared = html.split('data-part="shared"', 1)[1].split("</section>", 1)[0]
        self.assertIn('href="/championships/formula-x/season/1"', shared)
        self.assertNotIn("formula-s", shared)
        lane = html.split('<nav class="lane"', 1)[1].split("</nav>", 1)[0]
        self.assertIn(">All</a>", lane, "the switch offers All")
        self.assertIn('href="/hall-of-fame/compare" aria-current="page">Compare two</a>', lane)

    def test_compare_sets_two_constructors_side_by_side(self):
        html = self._html("/hall-of-fame/compare?series=all&kind=constructors&a=1&b=2")
        self.assertEqual(TestTheFront._missing(html, self.COMPARE), [])
        self.assertIn('href="/glossary#crown-championship">Crown Championships</a>', html)
        self.assertIn('href="/paddock/constructors/2"', html)

    def test_compare_with_nothing_picked_says_what_to_do(self):
        html = self._html("/hall-of-fame/compare?series=all")
        self.assertIn('data-part="choose"', html)
        self.assertIn("Choose two drivers of every championship", html)
        html = self._html("/hall-of-fame/compare?series=formula-x&kind=drivers&a=1&b=1")
        self.assertIn('data-part="choose"', html, "one driver twice is not a pair")

    def test_2_0_s_and_1_6_s_compare_forward_with_their_picks(self):
        r = self.client.get("/formula-x/compare?kind=drivers&a=1&b=2")
        self.assertEqual(r.status_code, 302)
        loc = urllib.parse.urlsplit(r.headers["Location"])
        self.assertEqual(loc.path, "/hall-of-fame/compare")
        self.assertEqual(urllib.parse.parse_qs(loc.query),
                         {"series": ["formula-x"], "kind": ["drivers"], "a": ["1"], "b": ["2"]})
        r = self.client.get("/compare?kind=constructors&id=2&id=1&id=7")
        loc = urllib.parse.urlsplit(r.headers["Location"])
        self.assertEqual(loc.path, "/hall-of-fame/compare")
        self.assertEqual(urllib.parse.parse_qs(loc.query),
                         {"series": ["all"], "kind": ["constructors"], "a": ["2"], "b": ["1"]})

    def test_the_way_from_a_page_keeps_the_switch_where_it_holds_them(self):
        """Beta raced Formula X only: with the switch on Formula S its page
        opens Compare on All, so it is never missing from the picks."""
        self.client.set_cookie("fw_series", "formula-x")
        self.assertIn('href="/hall-of-fame/compare?kind=constructors&amp;a=2"', self._html("/paddock/constructors/2"))
        self.client.set_cookie("fw_series", "formula-s")
        self.assertIn('href="/hall-of-fame/compare?kind=constructors&amp;a=2&amp;series=all"',
                      self._html("/paddock/constructors/2"))
        self.assertIn('href="/hall-of-fame/compare?kind=drivers&amp;a=1"', self._html("/paddock/drivers/1"))

    # -- the glossary (PLAN.md 4.12) ------------------------------------------
    def test_the_glossary_speaks_3_0_s_words(self):
        import fw_data
        terms = {t: m for _sec, items in fw_data.GLOSSARY for t, m in items}
        for term in ("League", "Manufacturer", "CEO", "Technical Director", "Lead and Second",
                     "#1 and #2", "Cars per team", "Substitution", "Driver contract", "Penalty points"):
            self.assertIn(term, terms)
        self.assertNotIn("Engine maker", terms, "the Paddock says Manufacturers")
        every = " ".join(terms.values())
        self.assertNotIn("constructors' grid", every, "2.0's grid is the Constructors list now")
        self.assertIn("they gate nothing", terms["Licence points (SLP)"])
        html = self._html("/glossary")
        self.assertIn('id="substitution"', html)

    # -- nothing left behind -------------------------------------------------
    @staticmethod
    def _sources():
        here = os.path.dirname(os.path.abspath(__file__))
        tpl = {}
        for name in sorted(os.listdir(os.path.join(here, "templates"))):
            with open(os.path.join(here, "templates", name), encoding="utf-8") as f:
                tpl[name] = f.read()
        code = {}
        for name in ("app.py", "fw_views.py", "fw_work.py", "fw_data.py"):
            with open(os.path.join(here, name), encoding="utf-8") as f:
                code[name] = f.read()
        return tpl, code

    @staticmethod
    def _unused_templates(tpl, code):
        """Templates no handler renders and no other template extends,
        includes or imports."""
        texts = list(code.values())
        return [n for n in tpl if not any(n in t for t in texts)
                and not any(n in t for k, t in tpl.items() if k != n)]

    @staticmethod
    def _unused_macros(lib, tpl):
        """Macros of one shared library no template calls."""
        text = tpl[lib]
        others = [t for k, t in tpl.items() if k != lib]
        return [n for n in re.findall(r"{%-?\s*macro\s+(\w+)", text)
                if not any(re.search(r"\.%s\(" % n, t) for t in others)
                and len(re.findall(r"(?<![\w.])%s\(" % n, text)) < 2]

    def test_the_checks_for_leftovers_find_one(self):
        """The two checks below, shown failing on purpose."""
        tpl = {"a.html": "{% extends 'b.html' %}", "b.html": "", "old.html": "",
               "m.html": "{% macro used() %}{% endmacro %}{% macro gone() %}{% endmacro %}",
               "c.html": "{{ m.used() }}"}
        self.assertEqual(self._unused_templates(tpl, {"x.py": 'render_template("a.html") "m.html" "c.html"'}),
                         ["old.html"])
        self.assertEqual(self._unused_macros("m.html", tpl), ["gone"])

    def test_every_template_is_used(self):
        tpl, code = self._sources()
        self.assertEqual(self._unused_templates(tpl, code), [])

    def test_every_shared_piece_is_called(self):
        tpl, _code = self._sources()
        for lib in ("fw_m.html", "fw_f.html"):
            self.assertEqual(self._unused_macros(lib, tpl), [], lib)


class TestTheFinishEmpty(IsolatedDBTestCase):
    """Compare in an empty world keeps its head and says why it is empty."""

    def test_an_empty_compare_says_so(self):
        client = ifma_app.app.test_client()
        r = client.get("/hall-of-fame/compare")
        self.assertEqual(r.status_code, 200)
        html = r.get_data(as_text=True)
        self.assertEqual(TestTheFront._missing(html, ("head", "pickers", "choose")), [])
        self.assertIn("No driver has finished a season of every championship yet.", html)


class TestTheRelease(unittest.TestCase):
    """release.py: what a release folder may go out with (docs/build.md)."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="ifma-release-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_a_release_carries_the_version_the_app_says_it_is(self):
        self.assertEqual(release.app_version(), ifma_app.APP_VERSION)
        release.check_tag("release-" + ifma_app.APP_VERSION, ifma_app.APP_VERSION)
        # Shown failing on purpose: a tag for another version is refused.
        with self.assertRaises(release.ReleaseError):
            release.check_tag("release-2.9", ifma_app.APP_VERSION)
        with self.assertRaises(release.ReleaseError):
            release.check_tag("v" + ifma_app.APP_VERSION, ifma_app.APP_VERSION)

    def test_the_empty_database_holds_no_world_and_overwrites_nothing(self):
        before = database.DATABASE_PATH
        path = release.make_empty_database(os.path.join(self.tmp, "ifma.db"))
        self.assertEqual(database.DATABASE_PATH, before)        # the redirect is undone
        self.assertEqual(release.world_rows(path), {})
        con = sqlite3.connect(path)
        try:
            self.assertGreater(con.execute("SELECT COUNT(*) FROM season_rule").fetchone()[0], 0)
        finally:
            con.close()
        # Shown failing on purpose: a file already there is never written over.
        with open(path, "rb") as fh:
            kept = fh.read()
        with self.assertRaises(release.ReleaseError):
            release.make_empty_database(path)
        with open(path, "rb") as fh:
            self.assertEqual(fh.read(), kept)
        self.assertEqual(database.DATABASE_PATH, before)

    def test_trying_a_copy_finds_what_does_not_answer(self):
        """The page check, shown failing on purpose with a made-up server."""
        answers = {"/": (200, b"<html><body>Home</body></html>"),
                   "/gone": (404, b""),
                   "/half": (200, b"<html><body>cut short"),
                   "/blank": (200, b""),
                   "/static/fw/fw.css": (200, b"body{}")}

        def fetch(url):
            path = url[len("http://x"):]
            if path == "/down":
                raise OSError("refused")
            return answers[path]

        found = release.check_pages("http://x", ("/", "/gone", "/half", "/blank", "/down",
                                                 "/static/fw/fw.css"), fetch)
        self.assertEqual(found, ["/gone answered 404", "/half is not a whole page",
                                 "/blank answered with nothing", "/down: refused"])
        self.assertEqual(release.check_pages("http://x", ("/", "/static/fw/fw.css"), fetch), [])

    @staticmethod
    def _missing_pictures(text, root):
        """Pictures a README names that are not in the repository."""
        refs = re.findall(r'!\[[^\]]*\]\(([^)\s]+)\)|<img[^>]*\ssrc="([^"]+)"', text)
        return [r for pair in refs for r in pair
                if r and not r.startswith(("http://", "https://"))
                and not os.path.isfile(os.path.join(root, r))]

    def test_the_readme_s_pictures_are_in_the_repository(self):
        here = os.path.dirname(os.path.abspath(__file__))
        # Shown failing on purpose first.
        self.assertEqual(self._missing_pictures(
            '![a](docs/screenshots/home-day.webp) <img src="docs/screenshots/nowhere.webp">', here),
            ["docs/screenshots/nowhere.webp"])
        with open(os.path.join(here, "README.md"), encoding="utf-8") as fh:
            text = fh.read()
        self.assertEqual(self._missing_pictures(text, here), [])
        self.assertIn("docs/screenshots/", text)

