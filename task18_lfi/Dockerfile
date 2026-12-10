FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir flask
COPY app.py ./
RUN mkdir -p /app/files && \
    printf 'Добро пожаловать в архив фабрики. Здесь лежат только отчёты.\n' > /app/files/note.txt && \
    printf 'Секретный отчёт: vsosh{practice_path_traversal}\n' > /flag.txt
EXPOSE 8000
CMD ["python", "app.py"]
