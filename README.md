# Отбор кандидатов в AI-команду

Дашборд ДЗ № 3 на полностью синтетических данных.

## Локальный запуск

    python -m pip install -r requirements.txt
    python -m streamlit run streamlit_app.py

Отбор считается по дате регистрации, ошибки ИИ — по дате завершения задачи. Период по умолчанию 16–29.11.2026.
Для приватного локального импорта снимка установите переменную DASHBOARD_LOCAL_IMPORT=1 перед запуском.
Для публичной версии оставьте встроенный учебный снимок.

## Публикация

Загрузите файлы из архива в отдельный репозиторий GitHub. В Streamlit Community Cloud выберите Create app,
Yup, I have an app, репозиторий, ветку main и файл streamlit_app.py. Выберите Python 3.11 или 3.12.
После запуска проверьте адрес streamlit.app и скачивание DOCX в блоке «Правила расчёта».

[Инструкция Streamlit Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
