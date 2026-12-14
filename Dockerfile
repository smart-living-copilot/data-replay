FROM python:3.12-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY providers/ providers/
COPY pyproject.toml build_fixtures.py td_generator.py replay_server.py cli.py ./
COPY LICENSE NOTICE.md THIRD_PARTY_NOTICES.md /usr/share/doc/wot-replay/
COPY licenses/ /usr/share/doc/wot-replay/licenses/

EXPOSE 9000
CMD ["python", "cli.py", "serve"]
