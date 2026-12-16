# Блогикум. Часть 3 — формы в Django

Учебный блог на Python 3.12 и Django 5.1.1. Пользователь может зарегистрироваться, изменить профиль, создать публикацию с изображением, запланировать её выход и оставить комментарий.

Автор видит в своём профиле все свои записи. Для остальных читателей доступны опубликованные записи из открытых категорий, время выхода которых уже наступило. Редактировать и удалять публикации и комментарии могут только их авторы.

## Локальный запуск

Выполните команды из корня репозитория в macOS или Linux.

```bash
python3.12 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
python blogicum/manage.py migrate
python blogicum/manage.py loaddata db.json
python blogicum/manage.py runserver
```

В Windows создайте окружение командой `py -3.12 -m venv venv` и активируйте его в PowerShell командой `.\venv\Scripts\Activate.ps1`. Загрузка тестовых данных из db.json необязательна.

Откройте http://127.0.0.1:8000/ в браузере. Страница регистрации находится по адресу /auth/registration/. Для управления категориями и местоположениями создайте администратора командой `python blogicum/manage.py createsuperuser` и перейдите на /admin/.

## Проверка

```bash
python blogicum/manage.py check
python -m pytest
python -m flake8
```

Настройки предназначены для локальной разработки. Письма для сброса пароля сохраняются в blogicum/sent_emails/, изображения — в blogicum/media/. Оба каталога исключены из Git.
