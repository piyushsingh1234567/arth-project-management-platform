from conftest import register, login, auth


def setup_users(client):
    register(client, "Owner User", "owner@example.com")
    register(client, "Member User", "member@example.com")
    register(client, "Other User", "other@example.com")
    return (auth(login(client, "owner@example.com")),
            auth(login(client, "member@example.com")),
            auth(login(client, "other@example.com")))


def create_project(client, owner_headers):
    response = client.post("/api/projects", headers=owner_headers,
                           json={"name": "Website Revamp", "description": "Redesign the company website"})
    assert response.status_code == 201, response.text
    return response.json()["data"]["id"]


def add_member(client, project_id, owner_headers, email="member@example.com"):
    response = client.post(f"/api/projects/{project_id}/members", headers=owner_headers, json={"email": email})
    assert response.status_code == 201, response.text
    return response.json()["data"]


def create_task(client, project_id, headers, **overrides):
    payload = {"title": "Build landing page", "description": "Create the responsive landing page", "priority": "High"}
    payload.update(overrides)
    response = client.post(f"/api/projects/{project_id}/tasks", headers=headers, json=payload)
    assert response.status_code == 201, response.text
    return response.json()["data"]["id"]


def test_authentication_and_protected_routes(client):
    register(client, "Owner User", "owner@example.com")
    assert client.post("/api/auth/register", json={"name": "Dup User", "email": "owner@example.com", "password": "StrongPass123!"}).status_code == 409
    assert client.post("/api/auth/login", json={"email": "owner@example.com", "password": "WrongPass123!"}).status_code == 401
    assert client.get("/api/projects").status_code == 401
    token = login(client, "owner@example.com")
    assert client.get("/api/auth/me", headers=auth(token)).status_code == 200
    assert client.post("/api/auth/logout", headers=auth(token)).status_code == 200
    assert client.get("/api/projects", headers=auth("not-a-jwt")).status_code == 401


def test_project_visibility_update_membership_and_delete(client):
    owner, member, other = setup_users(client)
    project_id = create_project(client, owner)
    assert client.get(f"/api/projects/{project_id}", headers=owner).status_code == 200
    assert client.get(f"/api/projects/{project_id}", headers=other).status_code == 403
    add_member(client, project_id, owner)
    assert client.get(f"/api/projects/{project_id}", headers=member).status_code == 200
    assert client.post(f"/api/projects/{project_id}/members", headers=owner, json={"email": "member@example.com"}).status_code == 409
    assert client.put(f"/api/projects/{project_id}", headers=member, json={"name": "Nope"}).status_code == 403
    assert client.put(f"/api/projects/{project_id}", headers=owner, json={"name": "Updated Project"}).status_code == 200
    assert client.delete(f"/api/projects/{project_id}/members/1", headers=owner).status_code in (400, 403)
    assert client.delete(f"/api/projects/{project_id}", headers=member).status_code == 403
    assert client.delete(f"/api/projects/{project_id}", headers=owner).status_code == 204
    assert client.get(f"/api/projects/{project_id}", headers=owner).status_code == 404


def test_task_create_update_assignment_completion_and_access(client):
    owner, member, other = setup_users(client)
    project_id = create_project(client, owner)
    assert client.post(f"/api/projects/{project_id}/tasks", headers=other,
                       json={"title": "No", "description": "No"}).status_code == 403
    add_member(client, project_id, owner)
    add_member(client, project_id, owner, "other@example.com")
    task_id = create_task(client, project_id, member, assignee_id=3)
    assert client.get(f"/api/tasks/{task_id}", headers=other).status_code == 200
    assert client.patch(f"/api/tasks/{task_id}", headers=owner, json={"title": "Blocked"}).status_code == 403
    assert client.patch(f"/api/tasks/{task_id}", headers=member, json={"title": "Updated title"}).status_code == 200
    assert client.patch(f"/api/tasks/{task_id}", headers=other, json={"description": "Assignee can update"}).status_code == 200
    # Completion is allowed only when the resulting task has an assignee, title and description.
    completed = client.patch(f"/api/tasks/{task_id}", headers=other, json={"status": "Completed"})
    assert completed.status_code == 200, completed.text
    assert completed.json()["data"]["status"] == "Completed"
    # A task with no assignee cannot be completed.
    no_assignee = create_task(client, project_id, member)
    invalid = client.patch(f"/api/tasks/{no_assignee}", headers=member, json={"status": "Completed"})
    assert invalid.status_code == 422


def test_task_delete_policy_requires_owner_and_todo(client):
    owner, member, other = setup_users(client)
    project_id = create_project(client, owner)
    add_member(client, project_id, owner)
    todo_id = create_task(client, project_id, member)
    assert client.delete(f"/api/tasks/{todo_id}", headers=member).status_code == 403
    assert client.delete(f"/api/tasks/{todo_id}", headers=owner).status_code == 204
    in_progress_id = create_task(client, project_id, member)
    assert client.patch(f"/api/tasks/{in_progress_id}", headers=member, json={"status": "In Progress"}).status_code == 200
    assert client.delete(f"/api/tasks/{in_progress_id}", headers=owner).status_code == 403


def test_search_filters_combination_and_pagination_are_scoped(client):
    owner, member, other = setup_users(client)
    project_id = create_project(client, owner)
    add_member(client, project_id, owner)
    create_task(client, project_id, member, title="Alpha report", priority="High")
    create_task(client, project_id, member, title="Beta report", priority="Low")
    create_task(client, project_id, member, title="Alpha dashboard", priority="High")
    response = client.get("/api/tasks", headers=member,
                          params={"search": "Alpha", "priority": "High", "status": "Todo", "project_id": project_id, "page": 1, "limit": 1})
    assert response.status_code == 200
    body = response.json()["data"]
    assert body["total"] == 2
    assert body["page"] == 1 and body["limit"] == 1 and body["total_pages"] == 2
    assert len(body["items"]) == 1
    assert client.get("/api/tasks", headers=other).json()["data"]["total"] == 0
    assert client.get("/api/tasks", headers=member, params={"page": 0}).status_code == 422


def test_dashboard_is_user_scoped(client):
    owner, member, other = setup_users(client)
    project_id = create_project(client, owner)
    add_member(client, project_id, owner)
    create_task(client, project_id, member)
    assert client.get("/api/dashboard/stats", headers=owner).json()["data"]["total_tasks"] == 1
    assert client.get("/api/dashboard/stats", headers=other).json()["data"]["total_projects"] == 0


def test_removing_member_clears_their_task_assignments(client):
    owner, member, other = setup_users(client)
    project_id = create_project(client, owner)
    add_member(client, project_id, owner)
    task_id = create_task(client, project_id, member, assignee_id=2)
    removed = client.delete(f"/api/projects/{project_id}/members/2", headers=owner)
    assert removed.status_code == 204
    # The member can no longer see the project; the owner can still inspect the task.
    assert client.get(f"/api/projects/{project_id}", headers=member).status_code == 403
    task = client.get(f"/api/tasks/{task_id}", headers=owner).json()["data"]
    assert task["assignee_id"] is None


def test_success_and_error_response_envelopes_and_swagger(client):
    created = client.post("/api/auth/register", json={"name": "Envelope User", "email": "envelope@example.com", "password": "StrongPass123!"})
    assert created.status_code == 201
    assert created.json()["success"] is True
    assert "data" in created.json() and "message" in created.json()
    denied = client.get("/api/projects")
    assert denied.status_code == 401
    assert denied.json()["success"] is False
    assert denied.json()["data"] is None
    openapi = client.get("/openapi.json").json()
    response_schema = openapi["paths"]["/api/projects"]["post"]["responses"]["201"]["content"]["application/json"]["schema"]
    assert "success" in response_schema["properties"] and "data" in response_schema["properties"]
