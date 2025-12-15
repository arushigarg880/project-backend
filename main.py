from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi

from api import auth, polypharmacy, repurpose, history, feedback

app = FastAPI(
    title="CureNova-2.0 Backend",
    version="1.0.0",
    description="CureNova Backend API"
)

# Routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(polypharmacy.router, prefix="/polypharmacy", tags=["Polypharmacy"])
app.include_router(repurpose.router, prefix="/repurpose", tags=["Drug Repurposing"])
app.include_router(history.router, prefix="/history", tags=["History"])
app.include_router(feedback.router, prefix="/feedback", tags=["Feedback"])


# -------------------------
# FIX: OpenAPI Security Scheme MUST match OAuth2PasswordBearer
# -------------------------
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    # Security scheme MUST be named "OAuth2PasswordBearer"
    openapi_schema["components"]["securitySchemes"] = {
        "OAuth2PasswordBearer": {
            "type": "oauth2",
            "flows": {
                "password": {
                    "tokenUrl": "/auth/login",
                    "scopes": {}
                }
            }
        }
    }

    # Apply globally
    openapi_schema["security"] = [{"OAuth2PasswordBearer": []}]

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


@app.get("/")
async def root():
    return {"status": "ok", "msg": "JWT Auth Working"}
