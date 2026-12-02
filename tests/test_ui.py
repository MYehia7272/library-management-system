def test_ui_page(client):
    r = client.get("/ui")
    assert r.status_code == 200
    assert "Library Management System" in r.text
