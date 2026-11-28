FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir 'gunicorn==23.0.0' && useradd --create-home ivy
COPY . /app
USER ivy
ENV PORT=8080
EXPOSE 8080
CMD ["sh", "-c", "exec gunicorn --chdir scripts --bind 0.0.0.0:$PORT --workers 1 --threads 8 --timeout 65 sicar_api:application"]
