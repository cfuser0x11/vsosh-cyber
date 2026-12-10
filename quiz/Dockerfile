FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir flask
COPY app.py learn_content.py more_questions.py more_questions_2.py more_questions_3.py edu.png ./
RUN mkdir -p /app/data
EXPOSE 8000
CMD ["python", "app.py"]
