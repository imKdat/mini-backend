from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.endpoint.user_router import router as user_router



app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # frontend
    allow_credentials=True,  # 🔥 BẮT BUỘC khi dùng cookie
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(user_router, prefix="/api", tags=["Users"])
@app.get("/")
def read_root():
    return {"Hello": "World"}

