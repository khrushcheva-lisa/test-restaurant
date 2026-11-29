# Restaurant API

## Установка и запуск (Windows)

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m uvicorn app.main:main_app --reload
```

Перед запуском настрой `backend/.env` по образцу `.env.example` и укажи свой `DATABASE_URL` и `SECRET_KEY`.

При первом запуске API автоматически создаёт отсутствующие таблицы по текущим SQLModel-моделям и добавляет демонстрационные данные через Faker. Заполнение идемпотентно: если таблица уже содержит данные, повторно её записи не генерируются. Существующие таблицы и данные не удаляются.


Документация API: http://127.0.0.1:8000/docs
