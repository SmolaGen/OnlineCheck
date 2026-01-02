FROM python:3.11-slim

# Устанавливаем системные зависимости
# ffmpeg необходим для pydub (обработка аудио)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    tzdata \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Создаем пользователя, чтобы не запускать от root
RUN useradd -m appuser

# Копируем зависимости и устанавливаем их
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код приложения
COPY main.py .
COPY generate_session.py .

# Назначаем права пользователю
RUN chown -R appuser:appuser /app

# Переключаемся на пользователя
USER appuser

# Запуск
CMD ["python", "main.py"]
