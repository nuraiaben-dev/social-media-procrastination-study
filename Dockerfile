# Reproduces all tables and figures of the paper.
#   docker build -t socialmedia-study .
#   docker run --rm -v "$PWD":/work socialmedia-study
FROM python:3.13-slim
WORKDIR /work
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["bash", "run_all.sh"]
