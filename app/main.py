from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.api.routes import tasks, auth
from app.db.session import Base, engine
from app.models import user, task  # import all models so tables are registered


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup
    Base.metadata.create_all(bind=engine)
    yield
    # Cleanup can be added here if needed


app = FastAPI(title="Task Manager API", lifespan=lifespan)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(tasks.router, prefix="/tasks", tags=["tasks"])

# Root endpoint
@app.get("/")
def root():
    return {"message": "Task Manager API running"}
