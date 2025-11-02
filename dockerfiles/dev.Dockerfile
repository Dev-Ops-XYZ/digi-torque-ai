FROM python:2

# installing a couple extra packages in order to actually use opencv
RUN apt-get update && apt-get install -y libglib2.0-0 libgl1-mesa-glx && rm -rf /var/lib/apt/lists/*

ENV PYTHONUNBUFFERED=True

# set the working directory
WORKDIR /usr/src/app

# install dependencies
COPY ./requirements.txt ./

# Install the Python dependencies on the virtual environment
RUN python3 -m pip install --upgrade pip \
  && pip install --no-cache-dir -r requirements.txt \
  && rm requirements.txt

# copy src code
COPY ./src ./src

EXPOSE 443

# start the uvicorn web server
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "443", "--proxy-headers"]