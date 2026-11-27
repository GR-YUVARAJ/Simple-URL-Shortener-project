<<<<<<< HEAD
# CodeAlpha_URLShortener

Backend Task 1 for the CodeAlpha Backend Development internship: a URL shortener built with Flask and SQLite.

## Features
- `POST /api/shorten` – accepts a long URL, returns a unique 6-character short code
- Stores code ↔ URL mappings in SQLite (`urls.db`, created automatically)
- `GET /<code>` – redirects (302) to the original URL and counts the click
- `GET /api/stats/<code>` – click count and creation time
- Basic frontend at `/`

## Run
```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## API examples
```bash
curl -X POST http://127.0.0.1:5000/api/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.codealpha.tech"}'
# -> {"original_url": "...", "short_code": "aB3xYz", "short_url": "http://127.0.0.1:5000/aB3xYz"}

curl -i http://127.0.0.1:5000/aB3xYz        # 302 redirect
curl http://127.0.0.1:5000/api/stats/aB3xYz
```
=======
# Event-Registration-System
A web-based Event Registration System built using Django/Express.js that allows users to explore events, view event details, register for events, and manage their registrations. Includes backend APIs, database integration, and optional authentication and admin management for event organizers.
>>>>>>> b2727eca578298936da84724fd1048a5fdcd4fc4
