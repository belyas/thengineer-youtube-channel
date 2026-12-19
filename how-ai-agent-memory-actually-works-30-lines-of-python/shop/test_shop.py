import sqlite3

from config import DATABASE


def test_order_total():
    db = sqlite3.connect(DATABASE)
    db.execute("create table items (price integer, qty integer)")
    db.executemany("insert into items values (?, ?)", [(500, 2), (250, 4)])
    total = db.execute("select sum(price * qty) from items").fetchone()[0]
    assert total == 2000


def test_database_is_in_memory():
    assert DATABASE == ":memory:"


test_order_total()
test_database_is_in_memory()
print("2 tests passed")
