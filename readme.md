### Как запустить проект Yacut:

Клонировать репозиторий и перейти в него в командной строке:

```
git clone https://github.com/mappichi/async-yacut.git
```

```
cd async-yacut
```

Cоздать и активировать виртуальное окружение:

```
python3 -m venv venv
```

* Если у вас Linux/macOS

    ```
    source venv/bin/activate
    ```

* Если у вас windows

    ```
    source venv/scripts/activate
    ```

Установить зависимости из файла requirements.txt:

```
python3 -m pip install --upgrade pip
```

```
pip install -r requirements.txt
```

Создать в директории проекта файл .env с переменными окружения:

```
FLASK_DEBUG=1
SECRET_KEY='your-secret-key'
DISK_TOKEN='your-yandex-disk-token'
```

Создать базу данных и применить миграции:

```
flask db upgrade
```

Запустить проект:

```
flask --app=yacut run
```

### Автор:

Анна Балашкина. [Github](github.com/mappichi). [Почта](mappichi@yandex.ru)

### Стек технологий:

– Python 3.12 ;
– Flask 3.0 ;
– Jinja2 3.1 ;
– SQLAlchemy 2.0