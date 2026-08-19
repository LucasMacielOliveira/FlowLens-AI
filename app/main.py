from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Request, UploadFile, status
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.models import AnalysisResponse, HealthResponse
from app.services.analyzer import analyze_executions
from app.services.errors import DataValidationError
from app.services.file_reader import read_execution_file

BASE_DIR = Path(__file__).resolve().parent.parent
MAX_FILE_SIZE = 5 * 1024 * 1024

app = FastAPI(
    title="FlowLens AI",
    description="Pipeline para análise de execuções de automações.",
    version="0.1.0",
)

app.mount("/static", StaticFiles(directory=BASE_DIR / "app" / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "app" / "templates")


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request=request, name="index.html")


@app.get("/health", response_model=HealthResponse, tags=["system"])
async def health() -> HealthResponse:
    return HealthResponse(status="ok", service="flowlens-api", version="0.1.0")


@app.get("/sample-data", response_class=FileResponse, include_in_schema=False)
async def sample_data() -> FileResponse:
    return FileResponse(
        path=BASE_DIR / "sample_data" / "executions.csv",
        media_type="text/csv",
        filename="flowlens-sample.csv",
    )


@app.post(
    "/api/v1/analyses",
    response_model=AnalysisResponse,
    status_code=status.HTTP_200_OK,
    tags=["analysis"],
)
async def create_analysis(file: UploadFile = File(...)) -> AnalysisResponse:
    filename = file.filename or "arquivo-sem-nome"
    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail={
                "message": "O arquivo excede o limite de 5 MB.",
                "details": [],
            },
        )

    try:
        dataframe = read_execution_file(filename, content)
        return analyze_executions(dataframe, filename)
    except DataValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={"message": exc.message, "details": exc.details},
        ) from exc
