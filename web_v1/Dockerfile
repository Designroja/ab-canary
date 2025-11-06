FROM python:3.10-alpine
WORKDIR /app
COPY . .
RUN pip install flask pillow
EXPOSE 5000
CMD ["python", "app.py"]
