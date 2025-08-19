from .model_providers import router as model_provider_router
from .db_connections import router as db_connections_router
from .datasets import router as datasets_router
from .dataset_models import router as dataset_models_router
from .glossary import router as glossary_router
from .fewshots import router as fewshots_router
from .assistants import router as assistants_router
from .prompts import router as prompts_router


all_routers = [
    model_provider_router,
    db_connections_router,
    datasets_router,
    dataset_models_router,
    glossary_router,
    fewshots_router,
    assistants_router,
    prompts_router,
]