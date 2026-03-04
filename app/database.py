"""
SQLite database setup and seeding for ID-Networkers Combined Lab 1.

Tables
------
staff        — public staff directory (visible to the search feature)
ldap_config  — *hidden* internal LDAP configuration (the SQLi target)
"""

import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "lab.db")


def get_db() -> sqlite3.Connection:
    """Return a new connection with Row factory enabled."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create tables and seed data (idempotent)."""
    conn = get_db()
    cur = conn.cursor()

    # ------------------------------------------------------------------
    # Public table: staff directory
    # ------------------------------------------------------------------
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS staff (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            department  TEXT NOT NULL,
            email       TEXT NOT NULL,
            phone       TEXT NOT NULL
        )
        """
    )

    # ------------------------------------------------------------------
    # Hidden table: LDAP configuration  (the data students must exfil)
    # ------------------------------------------------------------------
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS ldap_config (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            setting_key     TEXT NOT NULL,
            setting_value   TEXT NOT NULL
        )
        """
    )

    # Seed staff -------------------------------------------------------
    cur.execute("SELECT COUNT(*) FROM staff")
    if cur.fetchone()[0] == 0:
        staff_rows = [
            ("John Doe",        "Engineering",      "john.doe@idnetworkers.lab",        "+1-555-0101"),
            ("Jane Smith",      "Marketing",        "jane.smith@idnetworkers.lab",      "+1-555-0102"),
            ("Bob Wilson",      "Sales",            "bob.wilson@idnetworkers.lab",      "+1-555-0103"),
            ("Alice Chen",      "Engineering",      "alice.chen@idnetworkers.lab",      "+1-555-0104"),
            ("Carlos Rivera",   "Human Resources",  "carlos.rivera@idnetworkers.lab",   "+1-555-0105"),
            ("Diana Patel",     "Finance",          "diana.patel@idnetworkers.lab",     "+1-555-0106"),
            ("Erik Johansson",  "IT Support",       "erik.johansson@idnetworkers.lab",  "+1-555-0107"),
        ]
        cur.executemany(
            "INSERT INTO staff (name, department, email, phone) VALUES (?, ?, ?, ?)",
            staff_rows,
        )

    # Seed LDAP config -------------------------------------------------
    cur.execute("SELECT COUNT(*) FROM ldap_config")
    if cur.fetchone()[0] == 0:
        config_rows = [
            ("ldap_host",       "openldap"),
            ("ldap_port",       "389"),
            ("bind_dn",         "cn=admin,dc=idnetworkers,dc=lab"),
            ("base_dn",         "ou=people,dc=idnetworkers,dc=lab"),
            ("admin_uid",       "svc_admin"),
            ("auth_filter",     "(&(uid=%s)(roomNumber=%s))"),
        ]
        cur.executemany(
            "INSERT INTO ldap_config (setting_key, setting_value) VALUES (?, ?)",
            config_rows,
        )

    conn.commit()
    conn.close()
