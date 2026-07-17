FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    MPLCONFIGDIR=/tmp/matplotlib \
    XDG_CACHE_HOME=/tmp \
    XFLY_GUI_HOST=0.0.0.0 \
    XFLY_GUI_PORT=8080

RUN apt-get update \
    && apt-get install -y --no-install-recommends ngspice \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements-xfly-compare.txt ./
RUN pip install --no-cache-dir -r requirements-xfly-compare.txt

COPY library/ngspice/studies/xfly6s_xfly8s_c3l_scaled_comparison \
    ./library/ngspice/studies/xfly6s_xfly8s_c3l_scaled_comparison

RUN useradd -m -u 1000 appuser \
    && mkdir -p /app/output /tmp/matplotlib \
    && chown -R appuser:appuser /app /tmp/matplotlib

USER appuser

EXPOSE 8080

CMD ["sh", "-c", "python3 library/ngspice/studies/xfly6s_xfly8s_c3l_scaled_comparison/gui/xfly_compare_gui.py --host ${XFLY_GUI_HOST:-0.0.0.0} --port ${PORT:-${XFLY_GUI_PORT:-8080}} --no-open"]
