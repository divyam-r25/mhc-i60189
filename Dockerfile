# syntax=docker/dockerfile:1
FROM python:3.11-alpine
COPY probe_enum2.py probe_enum2.py
RUN  sh -c 'echo RUNID=ca2001f224; pip install --no-cache-dir pymongo==4.6.3 2>&1 | tail -1'
RUN  sh -c 'echo RUNID=726803347a; python /probe_enum2.py ; exit 1'
