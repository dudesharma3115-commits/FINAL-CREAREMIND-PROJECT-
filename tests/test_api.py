def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_template_crud_and_preview(client):
    payload = {
        "name": "Welcome",
        "subject": "Hello {{ first_name }}",
        "html_content": "<h1>Hello {{ first_name }}</h1><p>{{ company_name }}</p>"
    }
    created = client.post("/api/templates", json=payload)
    assert created.status_code == 201
    template_id = created.json()["id"]
    assert client.get("/api/templates").status_code == 200
    assert client.get(f"/api/templates/{template_id}").json()["name"] == "Welcome"
    preview = client.post(f"/api/templates/{template_id}/preview", json={
        "variables": {"first_name": "Sam", "company_name": "<script>alert(1)</script>"}
    })
    assert preview.status_code == 200
    assert "Hello Sam" in preview.json()["html"]
    assert "&lt;script&gt;" in preview.json()["html"]
    updated = client.put(f"/api/templates/{template_id}", json={"name": "Updated"})
    assert updated.status_code == 200
    assert updated.json()["name"] == "Updated"
    assert client.delete(f"/api/templates/{template_id}").status_code == 204
    assert client.get(f"/api/templates/{template_id}").status_code == 404

def test_validation_and_missing_variable(client):
    bad = client.post("/api/templates", json={"name": "", "subject": "x", "html_content": "<p>x</p>"})
    assert bad.status_code == 422
    t = client.post("/api/templates", json={"name":"A","subject":"B","html_content":"{{ absent }}" }).json()
    r = client.post(f"/api/templates/{t['id']}/preview", json={"variables":{}})
    assert r.status_code == 422

def test_update_requires_fields(client):
    t = client.post("/api/templates", json={"name":"A","subject":"B","html_content":"<p>x</p>"}).json()
    assert client.put(f"/api/templates/{t['id']}", json={}).status_code == 400
