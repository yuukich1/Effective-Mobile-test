# Effective Mobile Test API

## ��� Описание проекта

Это примерный backend-сервис на FastAPI с архитектурой "слои + unit of work".
Цель: реализовать управление пользователями, постами, аутентификацию/авторизацию с JWT.

### Структура проекта

- `src/main.py` — точка входа, инициализация FastAPI и маршрутов
- `src/api/` — HTTP-роуты (FastAPI routers)
- `src/appliocation/` — бизнес-логика (сервисы)
- `src/infrastructure/` — подключение к БД, репозитории, unit of work
- `src/domain/` — ORM-модели
- `src/core/` — конфигурация и безопасность
- `tests/` — тесты для домена и HTTP API

## ��� Запуск

1. Установите зависимости (Poetry ожидается):
   ```bash
   poetry install
   ```
2. Запустите приложение:
   ```bash
   poetry run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
   ```
3. Откройте Swagger UI:
   `http://localhost:8000/docs`

## ��� Аутентификация и авторизация

Центр `AuthService` в `src/appliocation/auth.py` реализует:
- `login` — проверка email/password + `is_active`.
- `generate_access_token` + `generate_refresh_jwt` — JWT на основе секретного ключа, алгоритм `settings.algorithm`.
- `refresh` — ротация refresh-токена (удаление старого, создание нового в БД)
- `exit` — выход: удаление refresh-токенов пользователя в БД.

### JWT схема

Payload токена:
- `user_id`
- `email`
- `role` (`user` / `admin`)
- `exp` (срок годности)

### Проверка и декодирование

В `AuthService`:
- `__decode_jwt` — декодирует JWT, возвращает данные пользователя,
  при ошибке возвращает `401`.

### FastAPI зависимости (dependency injection)

- `UOWdep` — `SQLAlchemyUnitOfWork` из `src/api/dependencies.py`
- `UserDep` — `AuthService().get_user_by_jwt` (все авторизованные пользователи)
- `AdminDep` — `AuthService().get_admin_by_jwt` (только администраторы)

## ��� Схема управления доступом (Access Control)

1. `Authorization: Bearer <access_token>` в заголовке.
2. В соответствующих эндпойнтах (`/users/me`, `/posts`, `/users/`, `/users/patch`) передаётся `UserDep` или `AdminDep`.
3. `UserDep` позволяет получить `user_id`:
   - `create post` (`POST /posts`) — только авторизованный пользователь
   - `delete post` (`DELETE /posts/{id}`) — проверка на `user_id` в сервисе (удаление
     собственного поста)
   - `GET /users/me`, `PATCH /users` и `DELETE /users/delete` — персональные операции
4. `AdminDep` защищает админ-функции
   - `GET /users` — список всех пользователей только для роли `admin`
   - При неверной роли `403`.

### Политика ролей

- `user`:
  - регистрируется через `POST /users/registration`
  - авторизуется через `POST /auth/login`
  - обновляет и просматривает свои данные
  - работает с постами
- `admin`:
  - может выполнять специальные операции, защищённые через `AdminDep`

## ��� Роуты API

### Auth
- `POST /auth/login` (form data `email`, `password`) -> access/refresh
- `POST /auth/refresh` (`refresh_token`) -> новые access/refresh
- `DELETE /auth/exit` -> logout

### Users
- `POST /users/registration`
- `GET /users/me`
- `DELETE /users/delete`
- `GET /users` (admin)
- `PATCH /users` (изменить себя)

### Posts
- `POST /posts` (user)
- `GET /posts`
- `GET /posts/{id}`
- `DELETE /posts/{id}` (user, проверка в сервисе)

## ��� Тесты

Файлы:
- `tests/test_http_user.py`
- `tests/test_http_post.py`
- `tests/test_user_domain.py`
- `tests/test_post_domain.py`

Запуск:
```bash
poetry run pytest -q
```

## ��� Советы по безопасности

- Секрет JWT хранить во внешних переменных (`.env`), а не в репозитории.
- Хэшировать пароли (в `src/core/security.py` уже используется `verify_password`).
- Ограничение доступа через `AdminDep` ещё можно расширить на RBAC/ACL.

