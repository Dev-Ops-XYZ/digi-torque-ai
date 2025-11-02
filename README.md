```
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
```

`uvicorn src.main:app --host 0.0.0.0 --port 4000 --reload`

If error while attempting to bind on address ('0.0.0.0', 4000): address already in use `sudo lsof -i :5000` then `kill -9 <PID>`

Docker

An image is a snapshot of an environment,
Container is the instance of the image.

```
docker build -t digi-torque-ai:tag -f ./dockerfiles/dev.Dockerfile .
```
