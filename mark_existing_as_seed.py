"""One-off: flag everything currently in ifma.db as test data.

Run once, at the point the is_seed column is introduced, when the whole
database is the invented test fill. It sets is_seed = 1 on every row in
every seedable table.

This deliberately does NOT live in _migrate. A migration runs on every
launch against whatever database it finds; a migration that marks rows as
fake would eventually meet a database holding real data and mislabel it.

Refuses to run if anything is already flagged, which is the signal that it
has run before and that newer, unflagged rows may be real.

    python mark_existing_as_seed.py
"""
import sys

from database import DATABASE_PATH, SEEDABLE_TABLES, get_db, init_db


def main():
    init_db()  # make sure the is_seed column exists before touching it
    conn = get_db()
    cur = conn.cursor()

    already = {}
    for table in SEEDABLE_TABLES:
        n = cur.execute(
            f"SELECT COUNT(*) FROM {table} WHERE is_seed = 1").fetchone()[0]
        if n:
            already[table] = n

    if already:
        print("REFUSING TO RUN: rows are already flagged as seed data.")
        for table, n in already.items():
            print(f"    {table}: {n}")
        print()
        print("This script flags EVERY row it finds. Running it now would")
        print("mark anything added since the first run as test data too.")
        print("Nothing was changed.")
        conn.close()
        return 1

    print("Database:", DATABASE_PATH)
    total = 0
    for table in SEEDABLE_TABLES:
        n = cur.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        if n:
            cur.execute(f"UPDATE {table} SET is_seed = 1")
            print(f"    {table:<14} {n:>4} rows flagged")
            total += n
    conn.commit()
    conn.close()
    print()
    print(f"{total} rows flagged as test data.")
    print("They can now be removed from Settings > Test Data.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
