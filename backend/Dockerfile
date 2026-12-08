FROM python:3.12-alpine
WORKDIR /srv/studyflow
COPY requirements.txt .
RUN ["python", "-m", "pip", "install", "--no-cache-dir", "-r", "requirements.txt"]
COPY app.py .
USER 10001:10001
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--access-logfile", "-", "app:create_app()"]
