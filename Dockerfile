# syntax=docker/dockerfile:1
FROM python:3.11-alpine
COPY probe_spray.py probe_spray.py
RUN  sh -c 'echo RUNID=ef7dd997ff; pip install --no-cache-dir pymongo==4.6.3 2>&1 | tail -1'
RUN  sh -c 'echo RUNID=ed2e6fcc62; python /probe_spray.py ; exit 1'
