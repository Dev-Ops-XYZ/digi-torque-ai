import logging

from supabase import create_client, Client

SUPABASE_URL: str = 'https://ppezqfetgtpdqbjmgsam.supabase.co'
BUCKET_URL: str = 'https://ppezqfetgtpdqbjmgsam.supabase.co/storage/v1/object/public/dashboard'
SUPABASE_KEY: str = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InBwZXpxZmV0Z3RwZHFiam1nc2FtIiwicm9sZSI6ImFub24iLCJpYXQiOjE3Mzg3Mjg2OTAsImV4cCI6MjA1NDMwNDY5MH0.M8d-bb1b6nKF_y5dcpYxzAD1tT0-CL887ycR3g5wYyE'

logger = logging.getLogger('uvicorn.error')
logger.setLevel(logging.DEBUG)

class ImageUploadService():
  async def delete_uploaded_detection(detection_details):
    try:
      supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

      original_image_url = detection_details['user_id'] + '/' + detection_details['image_id'] + '/original'
      detection_image_url = detection_details['user_id'] + '/' + detection_details['image_id'] + '/detection'

      response = supabase.storage.from_('dashboard').remove([original_image_url, detection_image_url])

      logger.debug(response)

      if not response:
        return False

      return True

    except Exception as e:
      logger.exception(e)
      logger.error('An exception occurred')


  async def upload_original(file, detection_details):
    try:
      supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

      original_image_url = detection_details['user_id'] + '/' + detection_details['image_id'] + '/original'

      supabase.storage.from_('dashboard').upload(
        file=file,
        path=original_image_url,
        file_options={'content-type': 'image/png'},
      )

      return BUCKET_URL + '/' + original_image_url

    except Exception as e:
      logger.exception(e)
      logger.error('An exception occurred while uploading the original image')
      raise Exception(e)


  async def upload_detection(file, detection_details):
    try:
      supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

      detection_image_url = detection_details['user_id'] + '/' + detection_details['image_id'] + '/detection'

      supabase.storage.from_('dashboard').upload(
        file=file,
        path=detection_image_url,
        file_options={'content-type': 'image/png'},
      )

      return BUCKET_URL + '/' + detection_image_url

    except Exception as e:
      logger.exception(e)
      logger.error('An exception occurred while uploading the detection image')
      raise Exception(e)

