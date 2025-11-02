import os
import cv2
import urllib
import logging
import numpy as np

from pathlib import Path
from ultralytics import YOLO
from pymongo import MongoClient
from datetime import date, datetime

from .ImageUploadService import *

MONGO_CONNECTION_STRING: str  = 'mongodb+srv://digi-torque-admin:mOZlvw1I3hjCkMmU@digi-torque-dev.r6ksejk.mongodb.net'

logger = logging.getLogger('uvicorn.error')
logger.setLevel(logging.DEBUG)

class DetectDashboardService:
  async def save_detection(interpretation):
    try:
      client = MongoClient(MONGO_CONNECTION_STRING)
      wld_db = client['digi-torque-wld-dev']
      detections = wld_db['detections']
      x = detections.insert_one(interpretation)
      interpretation['_id'] = str(interpretation['_id'])
      logger.debug(x)
    except Exception as e:
      logger.exception(e)
      logger.error('An exception occurred while saving detection')
      raise Exception(e)


  async def interpret_detection(detection, image_details):
    try:
      interpretation = {
        'user_id': image_details['user_id'],
        'uuid': image_details['image_id'],
        'classes': detection,
        'images': {
          'original': {
            'image_url': image_details['original_image_url'],
          },
          'detection': {
            'image_url': image_details['detection_image_url'],
          },
        },
        'assessment': 'NO-DETECTION',
        'recommendations': [],
        'status': 'ACTIVE',
        'date': date.today().isoformat(),
        'createdAt': datetime.now(),
        'updatedAt': datetime.now()
      }

      # await save_detection(interpretation)

      return interpretation
    except Exception as e:
      logger.exception(e)
      logger.error('An exception occurred while interpreting the detection')
      raise Exception(e)


  async def detect_dashboard(image_details):
    detection = []
    text_thickness = 1
    rectangle_thickness = 2

    url_response = urllib.request.urlopen(image_details['original_image_url'])

    img_array = np.asarray(bytearray(url_response.read()), dtype=np.uint8)
    img = cv2.imdecode(img_array, -1) # 'Load it as it is'
    img = cv2.resize(img, (0, 0), fx=0.5, fy=0.5)
    stretch_near = cv2.resize(img, (612, 406), interpolation=cv2.INTER_LINEAR)

    path, filename = os.path.split(os.path.realpath(__file__))
    logger.debug(f'current path: {path}')
    detection_model = Path(path + '/ai-models/dashboard_detect.pt')
    model = YOLO(detection_model)

    results = model(img)[0]

    for result in results.boxes.data.tolist():
      # Each detection in the format [x1, y1, x2, y2, conf, class]
      x1, y1, x2, y2, conf, cls = result[:6]
      label = f'{model.names[cls]} {conf:.2f}'
      
      detection.append({
        'class': model.names[cls],
        'comment': None,
        'confidence': f'{conf:.2f}'
      })

    for result in results:
      for box in result.boxes:
        cv2.rectangle(img, (int(box.xyxy[0][0]), int(box.xyxy[0][1])), (int(box.xyxy[0][2]), int(box.xyxy[0][3])), (0, 225, 250), rectangle_thickness)

        '''cv2.putText(img, f'{result.names[int(box.cls[0])]}', (int(box.xyxy[0][0]), int(box.xyxy[0][1]) - 10), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), text_thickness)'''

    image_details['detection_image_url'] = await ImageUploadService.upload_detection(cv2.imencode('.jpg', img)[1].tostring(), {'image_id': image_details['image_id'], 'user_id': image_details['user_id']})

    #return await interpret_detection(detection, image_details)
    return detection, image_details
    
