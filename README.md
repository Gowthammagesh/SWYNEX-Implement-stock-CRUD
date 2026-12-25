# SWYNEX – Implement Stock CRUD

## Project
A simulated Inventory API built with Python, FastAPI and SQLite for SWYNEX Backend Developer Internship Task 2.

## Features
- Create, read, update and delete stock records.
- SQLite persistence in `inventory.db`.
- Rejects negative `quantity` and `reorder_level` values.
- Lists all records or filters by SKU.
- Imports the supplied synthetic practice CSV once when the application starts and the database is empty.
- Interactive API documentation at `/docs`.

## Input files
- `data/practice-data.csv`: original 24-row supplied practice input.
- `data/data-dictionary.csv`: supplied field definitions.
- `data/mock-input.json`: supplied mock JSON input.
- `validation-results.csv`: completed test evidence.

Fields are preserved as supplied: `sku`, `name`, `quantity`, `reorder_level`, `role`. The dataset uses fictional sample values.

## Important assumptions and decisions
1. `id` is an auto-generated primary key used to identify an individual stock record.
2. `sku` is **not unique**. The supplied practice data repeats SKU values with different names, quantities and roles. Using SKU as the database primary key would lose or overwrite supplied records, so each row is retained with its own `id`.
3. `quantity` and `reorder_level` are non-negative integers. Negative values are rejected by API validation and SQLite constraints.
4. Empty input is represented by an empty list response; no missing fields are silently filled.
5. `role` is stored as supplied. Role-based authorization is outside Task 2 and is planned for the next task.
6. The project is local/simulated only. It does not connect to production systems or real accounts.

## Setup
Requires Python 3.10 or newer.

```bash
python -m venv .venv
```

Activate the environment:
- Windows: `.venv\\Scripts\\activate`
- macOS/Linux: `source .venv/bin/activate`

Install and run:
```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

Open `http://127.0.0.1:8000/docs` to try the API. The database is created locally and seeded from the CSV only if it is empty.

## API endpoints
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Health/info |
| GET | `/stock` | List all records |
| GET | `/stock?sku=SKU-001` | Filter by SKU |
| GET | `/stock/{stock_id}` | Read one record |
| POST | `/stock` | Create record |
| PUT | `/stock/{stock_id}` | Replace record |
| PATCH | `/stock/{stock_id}/quantity?quantity=12` | Update quantity |
| DELETE | `/stock/{stock_id}` | Delete record |

Example POST body:
```json
{
  "sku": "SKU-NEW",
  "name": "Synthetic Item",
  "quantity": 12,
  "reorder_level": 5,
  "role": "owner"
}
```

## Validation
Run:
```bash
python -m unittest -v
```
The automated tests cover a complete CRUD lifecycle, negative quantity rejection, empty-list behavior and missing required fields. See `validation-results.csv` for expected and observed outcomes. Test logs are saved in `evidence/`.

## Limitations
- This is a local learning project, not a production-ready inventory system.
- No authentication or authorization is implemented in Task 2.
- No pagination, audit history, concurrency controls or deployment configuration.
- Duplicate SKU values are permitted to preserve the supplied sample records; use the generated `id` for individual record operations.
