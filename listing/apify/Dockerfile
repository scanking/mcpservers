FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt

COPY a-share-mcp/ /app/a-share-mcp/

ENV PYTHONUNBUFFERED=1
EXPOSE 8000

COPY listing/apify/run.sh /app/run.sh
RUN chmod +x /app/run.sh
CMD ["/app/run.sh"]
