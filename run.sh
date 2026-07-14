#!/bin/bash
cd /Users/macbookair/tcm-database
export DATABASE_URL="sqlite:////Users/macbookair/tcm-database/tcm.db"
export SECRET_KEY="tcm-production-secret-key-2024"
export UVICORN_LOOP=asyncio
exec /usr/bin/python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --loop asyncio
