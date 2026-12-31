from typing import Literal, Annotated
import re
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, field_validator, model_validator
from .config import Settings
from . import analytics, prediction
from backend.rag import assistant


class Filters(BaseModel):
    genre: str | None = Field(default=None, max_length=120)
    platform: str | None = Field(default=None, max_length=120)
    publisher: str | None = Field(default=None, max_length=200)
    year_from: int | None = Field(default=None, ge=1980, le=2016)
    year_to: int | None = Field(default=None, ge=1980, le=2016)

    @model_validator(mode='after')
    def validate_range(self):
        if self.year_from is not None and self.year_to is not None and self.year_from > self.year_to:
            raise ValueError('Starting year must not exceed ending year')
        return self


def filter_params(genre: str | None = Query(None,max_length=120), platform: str | None = Query(None,max_length=120),
                  publisher: str | None = Query(None,max_length=200), year_from: int | None = Query(None,ge=1980,le=2016),
                  year_to: int | None = Query(None,ge=1980,le=2016)):
    if year_from is not None and year_to is not None and year_from > year_to:
        raise HTTPException(422,'Starting year must not exceed ending year')
    return Filters(genre=genre,platform=platform,publisher=publisher,year_from=year_from,year_to=year_to)


class PredictionRequest(BaseModel):
    platform: str = Field(min_length=1,max_length=120)
    genre: str = Field(min_length=1,max_length=120)
    publisher: str = Field(min_length=1,max_length=200)
    year: int = Field(ge=1980,le=2100)

    @field_validator('platform','genre','publisher')
    @classmethod
    def strip_text(cls,value):
        val = value.strip()
        if not val:
            raise ValueError('Value must not be blank')
        return val


class AssistantRequest(BaseModel):
    question: str = Field(min_length=4,max_length=800)
    filters: Filters = Field(default_factory=Filters)

    @field_validator('question')
    @classmethod
    def strip_question(cls,value):
        val = value.strip()
        if len(val) < 4:
            raise ValueError('Question is too short')
        return val


def infer_scope(question, selected, available):
    """Infer one exact named category only when the user has not chosen a filter."""
    result = selected.copy()
    q = question.lower()
    for field,key in [('genre','genres'),('platform','platforms'),('publisher','publishers')]:
        if result.get(field):
            continue
        matches = [v for v in available[key] if str(v).lower() != 'unknown' and re.search(r'(?<!\w)'+re.escape(str(v).lower())+r'(?!\w)',q)]
        # Avoid shorter platform names nested in a more specific match, e.g. Wii and Wii U.
        matches = [v for v in matches if not any(v != w and str(v).lower() in str(w).lower() for w in matches)]
        if len(matches) == 1:
            result[field] = matches[0]
    years = [int(y) for y in re.findall(r'\b(?:19[89]\d|200\d|201[0-6])\b',q)]
    if years and result.get('year_from') is None and result.get('year_to') is None:
        result['year_from'],result['year_to'] = min(years),max(years)
    return result


def create_app(settings=None):
    settings = settings or Settings.from_env()
    app = FastAPI(title='GameScope API',version='1.0.0',description='Historical gaming market analytics, a saved sales model, and a grounded assistant.')
    app.add_middleware(CORSMiddleware,allow_origins=list(settings.cors_origins),allow_methods=['GET','POST'],allow_headers=['Content-Type'])

    @app.exception_handler(analytics.ResourceUnavailable)
    async def unavailable(request,exc):
        return JSONResponse(status_code=503,content={'detail':str(exc)})

    @app.get('/api/health')
    def health():
        return {'status':'ok','data_file_present':settings.data_path.is_file(),'model_file_present':settings.model_path.is_file(),
                'rag_configured':settings.rag_enabled,'rag_provider':settings.rag_provider if settings.rag_enabled else 'disabled',
                'rag_note':'Configuration only. Test /api/assistant for a generated answer with sources.'}

    @app.get('/api/ready')
    def ready():
        data = analytics.load_data(settings.data_path)
        if data.empty:
            raise analytics.ResourceUnavailable('The cleaned dataset is empty.')
        bundle = prediction.load_bundle(settings.model_path)
        prediction.predict(bundle, platform='PS4', genre='Action', publisher='Ubisoft', year=2015)
        return {'status':'ready', 'records':len(data), 'model_loaded':True}

    @app.get('/api/options')
    def options():
        return analytics.options(analytics.load_data(settings.data_path))

    @app.get('/api/overview')
    def overview(filters: Annotated[Filters,Depends(filter_params)]):
        data = analytics.load_data(settings.data_path)
        return analytics.overview(analytics.apply_filters(data,**filters.model_dump()))

    from . import insights

    @app.get('/api/insights')
    def explore(filters: Annotated[Filters,Depends(filter_params)]):
        data = analytics.load_data(settings.data_path)
        return insights.explore(analytics.apply_filters(data, **filters.model_dump()))

    @app.get('/api/diagnostics')
    def diagnostics():
        return insights.diagnostics(settings.data_path, settings.model_path)

    @app.get('/api/games')
    def games(filters: Annotated[Filters,Depends(filter_params)], search: str=Query('',max_length=200),
              sort: Literal['Critic_Score','User_Score','Name','Platform','Genre','Publisher','Year_of_Release','NA_Sales','EU_Sales','JP_Sales','Other_Sales','Global_Sales']='Global_Sales',
              order: Literal['asc','desc']='desc', page: int=Query(1,ge=1), page_size: int=Query(20,ge=1,le=100)):
        data = analytics.apply_filters(analytics.load_data(settings.data_path),**filters.model_dump())
        return analytics.games_page(data,search,sort,order,page,page_size)

    @app.get('/api/prediction/options')
    def model_options():
        return prediction.get_model_options(prediction.load_bundle(settings.model_path))

    @app.post('/api/predict')
    def predict(payload:PredictionRequest):
        return prediction.predict(prediction.load_bundle(settings.model_path),**payload.model_dump())

    @app.post('/api/assistant')
    def answer(payload:AssistantRequest):
        context = None
        if assistant.words(payload.question) & assistant.DOMAIN and assistant.is_analytics_question(payload.question):
            data = analytics.load_data(settings.data_path)
            filters = infer_scope(payload.question,payload.filters.model_dump(),analytics.options(data))
            context = analytics.analytical_context(data,filters)
        return assistant.ask(payload.question,settings,context)

    return app

app = create_app()
