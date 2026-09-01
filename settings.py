import os
import string

MAX_GENERATED_ATTEMPTS = 10
MAX_GENERATED_SHORT_LENGTH = 6
MAX_ORIGINAL_LENGTH = 512
MAX_SHORT_LENGTH = 16
RESERVED_LINK = 'files'
SHORT_CHARACTERS = string.ascii_letters + string.digits
VALID_SHORT_CHARACTERS = r'^[A-Za-z0-9]+$'


class Config(object):
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URI', 'sqlite:///yacut.db')
    SECRET_KEY = os.getenv('SECRET_KEY', 'development-secret-key')
    DISK_TOKEN = os.getenv('DISK_TOKEN')
    API_HOST = 'https://cloud-api.yandex.net/'
    API_VERSION = 'v1'
