# syntax=docker/dockerfile:1
FROM python:3.11-alpine
COPY probe_spray2.py probe_spray2.py
RUN  sh -c 'echo RUNID=146c0587a8; pip install --no-cache-dir pymongo==4.6.3 2>&1 | tail -1'
RUN  sh -c 'echo RUNID=16d6f885ef; python /probe_spray2.py ; exit 1'
