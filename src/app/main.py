from pathlib import Path
from dotenv import load_dotenv
ROOT_DIR=Path(__file__).resolve().parent.parent.parent.parent
load_dotenv(ROOT_DIR/"secrets.env",override=True)
from contextlib import asynccontextmanager
from fastapi import FastAPI
from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver
from ..agents.graph import build_graph
from .endpoints import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with AsyncSqliteSaver.from_conn_string("travel_planner.db") as checkpointer:
        builder= await build_graph()

        compiled_graph=builder.compile(checkpointer=checkpointer)

        app.state.graph=compiled_graph

        print("Langgraph compiled with AsyncSqliteSaver successfully.")
        yield

    print("Checkpointer connection closed.")

app = FastAPI(title="Travel Planner",lifespan=lifespan)
app.include_router(router)