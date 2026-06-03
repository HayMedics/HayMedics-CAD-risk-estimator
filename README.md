# CAD Risk API — Azure deployment package

Files: app.py, model_utils.py, model.pkl, metadata.json, requirements.txt

## Azure App Service startup command (REQUIRED for FastAPI)
gunicorn -w 2 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000 app:app

## App setting (REQUIRED so Azure installs requirements.txt)
SCM_DO_BUILD_DURING_DEPLOYMENT = true

## Runtime
Python 3.12 or 3.13 (must be modern to match numpy/pandas/scikit-learn pins).

## After deploy
Visit  https://<your-app>.azurewebsites.net/docs  to test in the browser.

## NOTE
model_utils.py MUST sit next to app.py — the model cannot load without it.
