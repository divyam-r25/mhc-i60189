# syntax=docker/dockerfile:1
FROM python:3.11-alpine
COPY probe_enum.py probe_enum.py
RUN  sh -c 'echo RUNID=42f81a6512; pip install --no-cache-dir pymongo==4.6.3 2>&1 | tail -1'
RUN  sh -c 'echo RUNID=d0054b6774; python /probe_enum.py ; exit 1'
