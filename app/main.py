import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from app.database import engine, Base
from app.routes import main_routes, herbs, compounds, reactions, formulas, targets, admin, api

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="TCM Decoction Chemistry Database", version="1.0.0")

# Mount static files
static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# Shared templates (accessed as request.app.extra["templates"])
templates_dir = os.path.join(os.path.dirname(__file__), "templates")
templates = Jinja2Templates(directory=templates_dir)
templates.env.globals["app_name"] = "TCM Decoction Chemistry Database"
templates.env.globals["app_version"] = "1.0.0"
templates.env.globals["getattr"] = getattr
templates.env.globals["str"] = str
app.extra["templates"] = templates

# Register routers
app.include_router(main_routes.router)
app.include_router(herbs.router)
app.include_router(compounds.router)
app.include_router(reactions.router)
app.include_router(formulas.router)
app.include_router(targets.router)
app.include_router(admin.router)
app.include_router(api.router)
