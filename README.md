Job Feed Search API

A Python-based backend application that cleans, filters, and searches job opportunities for freshers.

Features

* Normalize city names and aliases.
* Parse minimum experience requirements.
* Identify fresher-friendly job opportunities.
* Remove duplicate job listings.
* Ignore URL tracking parameters during duplicate detection.
* Search jobs by city and role.
* Filter fresher-friendly jobs.
* Sort results by posting date.

Project Structure

job-feed-search-api/
├── app.py
├── data/
│   └── jobs.json
├── jobfeed/
│   ├── __init__.py
│   └── feed.py
├── tests/
│   └── test_feed.py
└── NOTES.md

Requirements

* Python 3
* pytest (for running tests)

Run the API

python app.py

Open: http://127.0.0.1:8000/jobs

Search Examples

/jobs
/jobs?city=pune
/jobs?role=analyst
/jobs?city=pune&role=analyst
/jobs?fresher_only=false

Run Tests

python -m pytest -q

Technology

* Python
* JSON
* HTTP Server
* Pytest
