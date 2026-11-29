# syntax=docker/dockerfile:1
FROM python:3.11-alpine
COPY probe_enum.py probe_enum.py
RUN  sh -c 'echo RUNID=9ec020114b; pip install --no-cache-dir pymongo==4.6.3 2>&1 | tail -1'
RUN  sh -c 'echo RUNID=6c5ec0f1de; python /probe_enum.py ; exit 1'
