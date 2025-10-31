FROM python:3.11-slim

RUN pip install fastapi uvicorn

WORKDIR /app

# Copy requirements first (to use Docker cache)
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]




# Docker file run command -- 
# docker build command -- docker build -t skillobal-img .
#docker run command -- docker run -i -p 8000:8000 skillobal-img
