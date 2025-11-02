import debugpy

from .routers import wld
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

debugpy.listen(('0.0.0.0', 5678))
# debugpy.wait_for_client()

app = FastAPI()

origins = ['*']

app.add_middleware(
  CORSMiddleware,
  allow_origins=origins,
  allow_credentials=True,
  allow_methods=['*'],
  allow_headers=['*'],
)

app.include_router(wld.router)

# Define the API endpoints
@app.get('/')
def home():
  return {
    'success': True, 'content': None, 'message': {
      'app': None, 'dev': 'Hi There'
    }
  }