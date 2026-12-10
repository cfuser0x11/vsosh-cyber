FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir flask
COPY app.py ./
RUN printf 'vsosh{practice_command_injection}\n' > /flag.txt
EXPOSE 8000
CMD ["python", "app.py"]
