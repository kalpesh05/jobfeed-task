import json
import threading
import urllib.error
import urllib.request

from jobfeed.feed import load, search
from jobfeed.server import create_server


SAMPLE_JOBS = [
    {
        "id": "1",
        "title": "Data Analyst",
        "company": "Acme",
        "city": "pune",
        "experience": "0-2 yrs",
        "posted_on": "2026-11-10",
        "url": "https://x/1",
    },
    {
        "id": "2",
        "title": "Senior Data Analyst",
        "company": "Beta",
        "city": "Pune",
        "experience": "3-5 years",
        "posted_on": "2026-11-25",
        "url": "https://x/2",
    },
    {
        "id": "3",
        "title": "Business Analyst",
        "company": "Gamma",
        "city": "bangalore",
        "experience": "Fresher",
        "posted_on": "2026-11-20",
        "url": "https://x/3",
    },
    {
        "id": "4",
        "title": "Junior Analyst",
        "company": "Delta",
        "city": "PUNE",
        "experience": "1-3 years",
        "posted_on": "2026-11-22",
        "url": "https://x/4",
    },
]


def test_search_filters_and_sorts_newest_first():
    results = search(SAMPLE_JOBS, city="Pune", role_contains="analyst", fresher_only=True)
    assert [j["id"] for j in results] == ["4", "1"]
    assert all(j["city"] == "Pune" for j in results)


def test_search_city_alias_and_non_fresher():
    results = search(SAMPLE_JOBS, city="Bangalore", fresher_only=True)
    assert [j["id"] for j in results] == ["3"]
    assert results[0]["city"] == "Bengaluru"

    all_pune = search(SAMPLE_JOBS, city="pune", fresher_only=False)
    assert [j["id"] for j in all_pune] == ["2", "4", "1"]


def test_search_on_dataset():
    jobs = load("data/jobs.json")
    results = search(jobs, city="Pune", role_contains="analyst")
    dates = [j["posted_on"] for j in results]
    assert dates == sorted(dates, reverse=True)
    assert len(results) > 0


def test_http_get_jobs_endpoint():
    server = create_server(host="127.0.0.1", port=0)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/jobs?city=Pune&q=analyst") as resp:
            assert resp.status == 200
            data = json.loads(resp.read().decode("utf-8"))
        assert len(data) > 0
        assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in data)
        dates = [j["posted_on"] for j in data]
        assert dates == sorted(dates, reverse=True)

        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/unknown")
            assert False, "Expected 404 for unknown route"
        except urllib.error.HTTPError as err:
            assert err.code == 404
    finally:
        server.shutdown()
        server.server_close()
