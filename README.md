Как запустить CinemaManager
1. Скачайте проект с GitHub и откройте папку CinemaManager_Django в PyCharm.
2. Откройте терминал PyCharm.
3. Создайте и активируйте виртуальное окружение:
python -m venv .venv
.venv\Scripts\activate


4. Установите необходимые зависимости:
pip install -r requirements.txt


5. Создайте файл .env в корневой папке проекта и укажите настройки подключения:
DJANGO_SECRET_KEY=ваш_секретный_ключ
DJANGO_DEBUG=1
CINEMA_DB_NAME=cinema_manager
CINEMA_DB_USER=root
CINEMA_DB_PASSWORD=ваш_пароль_mysql
CINEMA_DB_HOST=127.0.0.1
CINEMA_DB_PORT=3306


6. Убедитесь, что сервер MySQL запущен, а база данных cinema_manager создана.
7. Выполните миграции Django:
python manage.py migrate


8. Создайте учётную запись администратора:
python manage.py createsuperuser


9. Запустите локальный сервер:
python manage.py runserver


10. Откройте браузер и перейдите по адресу:

http://127.0.0.1:8000/
