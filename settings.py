import os
import string

MAX_GENERATED_ATTEMPTS = 10
MAX_GENERATED_SHORT_LENGTH = 6
MAX_ORIGINAL_LENGTH = 2048
MAX_SHORT_LENGTH = 16
REDIRECT_ENDPOINT = 'redirect'
RESERVED_SHORT = 'files'
SHORT_CHARACTERS = string.ascii_letters + string.digits
SHORT_PATTERN = f'^[{SHORT_CHARACTERS}]+$'
SHORT_PATTERN_MESSAGE_ERROR = 'Используйте только латинские буквы и цифры'


class Config(object):
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URI', 'sqlite:///yacut.db')
    SECRET_KEY = os.getenv('SECRET_KEY', 'development-secret-key')
    DISK_TOKEN = os.getenv('DISK_TOKEN')
    API_HOST = 'https://cloud-api.yandex.net/'
    API_VERSION = 'v1'
