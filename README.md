## Deployment (JRServer / LAN)
## remember to edit sudo nano /etc/hosts
1. Copy this repo to the server (e.g. `/data/sites/joycerobins`).
2. Ensure the SQLite DB exists and is preserved:
   - `backend/data/app.db`
3. Create/update [.env.prod](cci:7://file:///Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/.env.prod:0:0-0:0) in the repo root (see [.env.example](cci:7://file:///Users/aaronjpeters/myprojects/SiteBox2.0/joycerobins/.env.example:0:0-0:0) or docs).
   - Must include:
     - `DATABASE_URL=sqlite:////app/data/app.db`
     - `CORS_ORIGINS=http://jrserver.local:3000,http://10.0.0.253:3000`
4. Start:
   - `docker compose up --build -d`
5. Verify:
   - Frontend: `http://jrserver.local:3000` (or `http://10.0.0.253:3000`)
   - Backend health: `http://jrserver.local:4000/health`

## Development (Mac)

- `docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build`
- Frontend: `http://localhost:3000`
- Backend: `http://localhost:4000`