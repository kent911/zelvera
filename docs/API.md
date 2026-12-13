# API Zelvera

Полная справка по HTTP API. Русскоязычная версия; пути и методы идентичны для всех движков.

## API

| Метод | Путь | Описание |
|---|---|---|
| GET | `/api/auth/status` | Есть ли пользователь и активна ли сессия |
| POST | `/api/auth/setup` | Создать единственный логин и пароль |
| POST | `/api/auth/login` | Войти |
| POST | `/api/auth/logout` | Выйти |
| POST | `/api/auth/password` | Сменить пароль |
| POST | `/api/auth/reset/request` | Отправить код сброса пароля на почту |
| POST | `/api/auth/reset/confirm` | Сменить пароль по коду из письма |
| GET | `/api/health` | Статус и активная модель |
| GET | `/api/config` | Текущий бэкенд/модель для UI |
| POST | `/api/chat` | Диалог, ответ стримится по SSE (`data: {content}`) |
| POST | `/api/documents/extract` | Фото/PDF/DOCX → распознанный текст + маркеры здоровья (JSON) |
| POST | `/api/records` | Сохранить запись анализов (маркеры) в мед. карту |
| GET | `/api/records` | Список записей карты (`?profile_id=` — только профиля, `critical_count`) |
| GET | `/api/records/trends` | Динамика маркеров по датам (`?profile_id=`), включая коридор нормы `ref_low`/`ref_high` |
| GET | `/api/records/compare` | Сравнение двух записей (`?a=&b=`) — изменения по показателям |
| GET | `/api/records/longterm` | Годовая сводка показателей за период (`?from=&to=`) |
| POST | `/api/records/longterm/report` | ИИ-отчёт о здоровье за период по годовой сводке (SSE-стриминг) |
| GET | `/api/records/export.pdf` | Экспорт мед. карты в PDF (`?profile_id=`) |
| GET | `/api/records/{id}` | Запись с маркерами (с полем `critical` у критических) |
| GET | `/api/records/{id}/image` | Оригинал фото бланка, привязанный к записи |
| DELETE | `/api/records/{id}` | Удалить запись из карты |
| GET | `/api/markers/catalog` | Каталог показателей: категории, канонические имена, синонимы |
| POST | `/api/articles` | Загрузить научную статью (PDF/DOCX/TXT) → чанки + эмбеддинги + резюме |
| GET | `/api/articles` | Список статей |
| POST | `/api/articles/search` | Смысловой поиск по всем статьям |
| POST | `/api/articles/{id}/search` | Поиск внутри одной статьи (для «Обсудить с ИИ») |
| DELETE | `/api/articles/{id}` | Удалить статью |
| POST | `/api/analysis` | Аналитический отчёт «анализы ↔ статьи» (SSE-стриминг, `?profile_id=`) |
| GET | `/api/settings` | Текущие настройки ИИ (секреты замаскированы) |
| POST | `/api/settings` | Сохранить выбранные модели и параметры |
| POST | `/api/settings/ollama-models` | Список моделей из запущенной Ollama |
| POST | `/api/settings/openai-models` | Список моделей OpenAI-совместимого API (llama-server) |
| POST | `/api/settings/kiwix-books` | Проверить Kiwix и список ZIM-книг |
| GET | `/api/kiwix/image` | Прокси изображений из ZIM-статей (`?zim=&path=`) |
| POST | `/api/settings/telegram-test` | Проверить токен Telegram-бота (`getMe`) |
| GET | `/api/settings/telegram-status` | Статус Telegram-бота: настроен/запущен, STT/TTS |
| POST | `/api/settings/smtp-test` | Проверить SMTP для сброса пароля |
| GET | `/api/logs` | Последние строки журнала приложения |
| GET | `/api/logs/download` | Скачать журнал (.log) |
| POST | `/api/logs/client` | Записать ошибку с фронтенда в журнал/аудит |
| DELETE | `/api/logs` | Очистить журнал приложения |
| GET | `/api/logs/kiwix` | Журнал запросов ИИ к офлайн-Википедии (`data/kiwix.log`) |
| GET | `/api/logs/kiwix/download` | Скачать журнал Kiwix |
| DELETE | `/api/logs/kiwix` | Очистить журнал Kiwix |
| GET | `/api/notes` | Список заметок (выводы ИИ) |
| POST | `/api/notes` | Сохранить заметку (можно привязать к статье) |
| DELETE | `/api/notes/{id}` | Удалить заметку |
| GET | `/api/memory` | Снимок долгой памяти (факты, саммари, портрет) |
| POST | `/api/memory/facts` | Добавить/обновить факт (L1) |
| DELETE | `/api/memory/facts/{id}` | Удалить факт |
| DELETE | `/api/memory` | Очистить память профиля (L0–L3) |
| GET | `/api/notes/export.pdf` | Экспорт заметок в PDF |
| GET | `/api/profiles` | Список профилей + текущий (один профиль) |
| POST | `/api/profiles` | Не поддерживается: профиль всегда один (403) |
| PATCH | `/api/profiles/{id}` | Обновить профиль (name, birth_year, sex, height_cm, weight_kg, blood_type) |
| POST | `/api/profiles/{id}/activate` | Сделать профиль текущим |
| GET | `/api/profiles/current` | Текущий профиль |
| DELETE | `/api/profiles/{id}` | Не поддерживается: профиль всегда один (403) |
| GET | `/api/reminders` | Список напоминаний (`?profile_id=`) |
| POST | `/api/reminders` | Создать напоминание о пересдаче анализа |
| DELETE | `/api/reminders/{id}` | Удалить напоминание |
| GET | `/api/audit` | Журнал аудита действий (с фильтром по типу) |
| DELETE | `/api/audit` | Очистить журнал аудита |
| GET | `/api/backup/export` | Скачать ZIP-архив всех данных (БД, фото, статьи, настройки) |
| POST | `/api/backup/import` | Восстановить данные из ZIP-архива |
