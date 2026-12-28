def test_health_and_dashboard(tmp_path, monkeypatch):
    monkeypatch.delenv("POSTGRES_HOST", raising=False)
    monkeypatch.setenv("CODELENS_DB_PATH", str(tmp_path / "demo.db"))
    from src.dashboard.app import server, update_dashboard
    client = server.test_client()
    assert client.get("/health").json == {"status":"ok","database":"sqlite"}
    assert client.get("/").status_code == 200
    result = update_dashboard("2025-01-01","2025-03-31","Books")
    assert len(result) == 7
    assert result[1].data
    assert "Books" in result[-1]
    daily = result[5].data[0]
    assert len(daily.x) == 90  # All days from January through March, including zeroes.
    assert 0 in daily.y
    assert result[-1] == f"Books · {sum(daily.y):,} matching orders"

    empty_day = next(day for day, count in zip(daily.x, daily.y) if count == 0)
    single = update_dashboard(empty_day, empty_day, "Books")[5].data[0]
    assert list(single.x) == [empty_day]
    assert list(single.y) == [0]
    assert "markers" in single.mode
