
#mengambil pondasi dari python yang sudah ada 
FROM python:3.9-slim 
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
#app utamanya 
ENV FLASK_APP=app.py
EXPOSE 5000
CMD ["python", "app.py"]



