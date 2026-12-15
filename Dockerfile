FROM python:3.12-slim

WORKDIR /opt/ml04
ENV PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1

COPY requirements.txt .
RUN --mount=type=secret,id=build_ca \
    if [ -f /run/secrets/build_ca ]; then export PIP_CERT=/run/secrets/build_ca; fi; \
    pip install --no-cache-dir -r requirements.txt
COPY src/ src/
COPY app/dashboard.py app/dashboard.py

RUN python -m src.demo_fixture /opt/ml04/demo \
    && python -m src.member2 train \
       --train demo/train_features.csv \
       --validation demo/validation_features.csv \
       --transactions demo/development_transactions.csv \
       --extra avg_order_value avg_days_between_orders unique_products cancel_rate q4_purchase_share tenure_days avg_units_per_order \
       --output demo/development

EXPOSE 8501
CMD ["python", "-m", "streamlit", "run", "app/dashboard.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true", "--server.maxUploadSize=5", "--browser.gatherUsageStats=false", "--", "--run", "demo/development", "--synthetic"]
