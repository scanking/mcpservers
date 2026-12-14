"""无网络单元测试：验证只读白名单与二次确认。运行：pytest -q"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import store  # noqa: E402


def db():
    return store.build_demo_db()


def test_readonly_select_ok():
    r = store.query_readonly("SELECT id,name FROM customers WHERE region='CN'", db())
    assert r["count"] == 1
    assert r["rows"][0]["name"] == "Acme"


def test_reject_write():
    r = store.query_readonly("DELETE FROM orders", db())
    assert "error" in r
    assert "SELECT" in r["error"]


def test_reject_cte():
    # CTE（WITH ... SELECT）不支持，一律拒绝，不走白名单校验
    for sql in (
        "WITH x AS (SELECT * FROM secrets) SELECT * FROM x",
        "WITH x AS (SELECT * FROM orders) SELECT * FROM x",
    ):
        assert "SELECT" in store.query_readonly(sql, db())["error"]


def test_reject_non_whitelist_table():
    r = store.query_readonly("SELECT * FROM secrets", db())
    assert "error" in r
    assert "白名单" in r["error"]


def test_reject_join_non_whitelist():
    r = store.query_readonly("SELECT * FROM orders JOIN secrets ON 1=1", db())
    assert "error" in r


def test_whitelist_join_ok():
    r = store.query_readonly("SELECT o.id,c.name FROM orders o JOIN customers c ON o.customer=c.name", db())
    assert r["count"] == 2  # Acme、Globex 在 customers 表中；Initech 不在


def test_reject_whitelist_bypass():
    # 逗号连接与引号包裹的表名都不得绕过白名单
    for sql in ("SELECT s.token FROM orders, secrets s", 'SELECT * FROM "secrets"'):
        assert "error" in store.query_readonly(sql, db())


def test_limit_applied():
    r = store.query_readonly("SELECT * FROM orders", db(), limit=2)
    assert r["count"] == 2


def test_write_requires_confirmation():
    cmd = store.prepare_write("UPDATE orders SET amount=0 WHERE id=1")
    token = cmd["token"]
    db_conn = db()
    before = store.query_readonly("SELECT amount FROM orders WHERE id=1", db_conn)["rows"][0]["amount"]
    not_confirmed = store.execute_write(token, db_conn, False)
    assert "error" in not_confirmed
    after = store.query_readonly("SELECT amount FROM orders WHERE id=1", db_conn)["rows"][0]["amount"]
    assert before == after
    confirmed = store.execute_write(token, db_conn, True)
    assert confirmed["ok"] is True
    assert confirmed["rowcount"] == 1
