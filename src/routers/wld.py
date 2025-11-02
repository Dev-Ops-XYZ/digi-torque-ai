import uuid
import logging

from typing import Annotated
from fastapi import APIRouter
from pydantic import BaseModel
from fastapi import Form, UploadFile
from pydantic_settings import BaseSettings
from werkzeug.utils import secure_filename

from ..service.ImageUploadService import *
from ..service.DetectDashboardService import *

class Settings(BaseSettings):
  CORS_HEADER: str = 'application/json'
  MAX_CONTENT_LENGTH: float = 500 * 1000 * 1000  # 500 MB

ALLOWED_EXTENSIONS = {
  'png', 
  'jpeg', 
  'jpg'
  }

settings = Settings()
logger = logging.getLogger('uvicorn.error')
logger.setLevel(logging.DEBUG)

router = APIRouter(
  prefix="/ai/alpha",
)

class Upload(BaseModel):
  user_id: str
  uuid: str

@router.delete('/delete/detection')
async def delete_upload(upload: Upload):
  try:
    deleted = await ImageUploadService.delete_uploaded_detection({
      'image_id': upload.uuid,
      'user_id': upload.user_id
    })

    if(deleted):
      return {
        'success': True, 'content': None, 'message': {
          'app': 'Successfully deleted detection.', 
          'dev': 'Successfully deleted detection.'
        }
      }
    else:
      return {
        'success': False, 'content': None, 'message': {
          'app': 'Detection has already been deleted.', 
          'dev': 'Detection not deleted.'
        }
      }
  except Exception as e:
    logger.exception(e)

    return {
      'success': False, 'content': None, 'message': {
        'app': 'Could not delete detection, please contact support.',
        'dev': 'Threw an exception error deleting detection.'
      }
    }


async def allowed_image(image_name):
  return '.' in image_name and image_name.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@router.post('/detect/dashboard')
async def detect_upload(file: UploadFile, user_id: Annotated[str, Form()]):
  try:
    logger.info(f'user id: {user_id}')

    image_id = str(uuid.uuid4())
    image_name = secure_filename(file.filename)
    
    logger.info(f'image id: {image_id}')
    logger.info(f'image name: {image_name}')

    if await allowed_image(image_name):
      extension = image_name.rsplit('.', 1)[1]
      
      original_image_url = await ImageUploadService.upload_original(
        await file.read(), 
        {
          'image_id': image_id, 
          'user_id': user_id
        }
      )
      
      detection, image_details = await DetectDashboardService.detect_dashboard({
        'image_id': image_id,
        'original_image_url': original_image_url,
        'extension': extension,
        'user_id': user_id
      })

      interpretation = await DetectDashboardService.interpret_detection(detection, image_details)

      await DetectDashboardService.save_detection(interpretation)

      return {
      'success': True, 'content': interpretation, 'message': {
        'app': 'Successfully detected the image.', 
        'dev': 'Successfully detected the image.'
        }
      }

    else:
      return {
        'success': False, 'content': None, 'message': {
          'app': 'Could not upload detection, please contact support.', 
          'dev': 'Image type not allowed.'
          }
        }, 400
    
  except Exception as e:
    logger.error(e)
    return {
      'success': False, 'content': None, 'message': {
        'app': 'Could not upload detection, please contact support.',
        'dev': 'Threw an exception error uploading detection.'
      }
    }

