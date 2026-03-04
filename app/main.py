"""
ID-Networkers Combined Lab 1  —  FastAPI application
=====================================================
Phase 1: SQL Injection   (SQLite staff directory)
Phase 2: LDAP Injection  (OpenLDAP authentication portal)
"""

import os

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from ldap3 import ALL, SUBTREE, Connection, Server

from app.database import get_db, init_db

# ---------------------------------------------------------------------------
# App bootstrap
# ---------------------------------------------------------------------------
app = FastAPI(title="ID-Networkers Combined Lab 1")

templates = Jinja2Templates(
    directory=os.path.join(os.path.dirname(__file__), "templates")
)


@app.on_event("startup")
async def startup_event():
    init_db()


# ---------------------------------------------------------------------------
# Landing page
# ---------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
async def landing(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


# ---------------------------------------------------------------------------
# Phase 1  –  SQL Injection  (Staff Directory Search)
# ---------------------------------------------------------------------------
@app.get("/phase1", response_class=HTMLResponse)
async def phase1_page(request: Request):
    return templates.TemplateResponse(
        "phase1.html",
        {"request": request, "results": None, "query": "", "error": None},
    )


@app.post("/phase1/search", response_class=HTMLResponse)
async def phase1_search(request: Request, query: str = Form("")):
    results: list[dict] = []
    error: str | None = None

    if query:
        try:
            conn = get_db()
            # =============================================================
            # ⚠  VULNERABLE — raw string interpolation  →  SQL Injection
            # =============================================================
            sql = (
                "SELECT id, name, department, email, phone "
                "FROM staff "
                f"WHERE name LIKE '%{query}%' OR department LIKE '%{query}%'"
            )
            cursor = conn.execute(sql)
            results = [dict(row) for row in cursor.fetchall()]
            conn.close()
        except Exception as exc:
            error = str(exc)

    return templates.TemplateResponse(
        "phase1.html",
        {"request": request, "results": results, "query": query, "error": error},
    )


# ---------------------------------------------------------------------------
# Phase 2  –  LDAP Injection  (Secure Internal Login)
# ---------------------------------------------------------------------------
@app.get("/phase2", response_class=HTMLResponse)
async def phase2_page(request: Request):
    return templates.TemplateResponse(
        "phase2.html",
        {"request": request, "error": None, "success": False, "user_data": None},
    )


@app.post("/phase2/login", response_class=HTMLResponse)
async def phase2_login(
    request: Request,
    username: str = Form(""),
    accesscode: str = Form(""),
):
    error: str | None = None
    success: bool = False
    user_data: dict | None = None

    if not username or not accesscode:
        error = "Both fields are required."
        return templates.TemplateResponse(
            "phase2.html",
            {"request": request, "error": error, "success": False, "user_data": None},
        )

    try:
        ldap_host = os.getenv("LDAP_HOST", "openldap")
        ldap_port = int(os.getenv("LDAP_PORT", "389"))
        bind_dn = os.getenv("LDAP_BIND_DN", "cn=admin,dc=idnetworkers,dc=lab")
        bind_pw = os.getenv("LDAP_BIND_PASSWORD", "adminpassword")
        base_dn = "ou=people,dc=idnetworkers,dc=lab"

        server = Server(f"ldap://{ldap_host}:{ldap_port}", get_info=ALL)
        conn = Connection(server, bind_dn, bind_pw, auto_bind=True)

        # =============================================================
        # ⚠  VULNERABLE — raw string interpolation  →  LDAP Injection
        # =============================================================
        ldap_filter = f"(&(uid={username})(roomNumber={accesscode}))"

        conn.search(
            base_dn,
            ldap_filter,
            search_scope=SUBTREE,
            attributes=["uid", "cn", "mail", "title", "description"],
        )

        if conn.entries:
            entry = conn.entries[0]
            attrs = entry.entry_attributes_as_dict
            user_data = {
                "uid":         attrs.get("uid", ["N/A"])[0],
                "cn":          attrs.get("cn", ["N/A"])[0],
                "mail":        attrs.get("mail", ["N/A"])[0],
                "title":       attrs.get("title", ["N/A"])[0],
                "description": attrs.get("description", ["N/A"])[0],
            }
            success = True
        else:
            error = "Authentication failed. Invalid credentials."

        conn.unbind()

    except Exception as exc:
        error = f"LDAP Error: {exc}"

    return templates.TemplateResponse(
        "phase2.html",
        {
            "request": request,
            "error": error,
            "success": success,
            "user_data": user_data,
        },
    )
