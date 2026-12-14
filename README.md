# Raw landing practice: rides and station status

Needs Docker Desktop (with Compose), Python 3.12 (the course pins 3.12; see `.python-version`) and Git. Everything runs on your laptop.

```bash
docker compose up -d --wait          # PostgreSQL 16 on localhost:5432, raw schema created
python3.12 -m venv .venv          # Windows: py -3.12 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Look at the raw schema:

```bash
docker compose exec db psql -U de -d bikes -c "\dt raw.*"
```

Run the loader, then query what landed:

```bash
python load_raw.py
docker compose exec db psql -U de -d bikes -f /sql/peek.sql
docker compose exec db psql -U de -d bikes -f /sql/trace.sql
```

**Run the loader once per fresh database.** This loader does not yet stop a second run, so running it twice adds every row again (you will fix that in a later lesson). If you ran it twice, or a run crashed half-way, start again from an empty database: `docker compose down -v`, then `docker compose up -d --wait`.
