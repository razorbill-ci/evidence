FROM python:3.9-bookworm
COPY --from=ghcr.io/astral-sh/uv:0.9.28 /uv /usr/local/bin/uv
RUN uv venv -q --python 3.9 /opt/runner && uv pip install -q --python /opt/runner nbclient nbformat ipykernel \
 && useradd -m -u 1000 nb && mkdir /work && chown nb /work
COPY run_nb.py setup.sh inside.sh /opt/
USER nb
ENV UV_CACHE_DIR=/work/cache UV_PYTHON_DOWNLOADS=never MPLBACKEND=agg
