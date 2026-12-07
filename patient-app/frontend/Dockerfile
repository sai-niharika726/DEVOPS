FROM python:alpine
WORKDIR /frontend
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8080
ENTRYPOINT ["python"]
CMD ["app.py"] 

