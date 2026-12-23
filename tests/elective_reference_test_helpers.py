"""Private oracle inspection for solution-content tests; student API must fail closed."""
def reference_material(client, question, ids, stored):
    response=client.post("/check_answer", json={**ids(question),"answer":"","reference_only":True})
    row=stored(question)
    if row.get("graded") is False:
        assert response.status_code==200 and response.get_json()["graded"] is False
        return response.get_json()
    assert response.status_code==403,response.get_json()
    assert response.get_json()["error_code"]=="ELECTIVE_GRADED_REFERENCE_UNAVAILABLE"
    assert "reference_solution" not in response.get_json() and "reference_image" not in response.get_json()
    # Continue validating the exact generated solution text/images, but only
    # through the private test oracle rather than the student-facing route.
    reference=row.get("reference_solution") or row.get("chapter_reference_solution") or ""
    steps=list(reference) if isinstance(reference,list) else [line for line in str(reference).splitlines() if line.strip()]
    return {"reference_solution":steps,"reference_image":row.get("reference_image")}
