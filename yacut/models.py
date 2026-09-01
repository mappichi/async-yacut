from datetime import datetime
from random import choices
import re

from flask import url_for

from yacut import db
from settings import (
    MAX_GENERATED_ATTEMPTS, MAX_GENERATED_SHORT_LENGTH, MAX_ORIGINAL_LENGTH,
    MAX_SHORT_LENGTH, REDIRECT_ENDPOINT, RESERVED_SHORT, SHORT_CHARACTERS,
    SHORT_PATTERN
)


class URLMap(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.String(MAX_ORIGINAL_LENGTH), nullable=False)
    short = db.Column(
        db.String(MAX_SHORT_LENGTH), unique=True, nullable=False
    )
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    @staticmethod
    def get_unique_short():
        for _ in range(MAX_GENERATED_ATTEMPTS):
            short = ''.join(choices(
                SHORT_CHARACTERS, k=MAX_GENERATED_SHORT_LENGTH)
            )
            if URLMap.get(short) or short == RESERVED_SHORT:
                continue
            return short
        raise RuntimeError(
            'Не удалось сгенерировать уникальный короткий URL.\n'
            f'{MAX_GENERATED_ATTEMPTS} попыток'
        )

    @staticmethod
    def get(short):
        return URLMap.query.filter_by(short=short).first()

    @staticmethod
    def create(original, short=None):
        if not short:
            short = URLMap.get_unique_short()
        elif URLMap.get(short) or short == RESERVED_SHORT:
            raise ValueError(
                'Предложенный вариант короткой ссылки уже существует.'
            )
        elif (
            len(short) > MAX_SHORT_LENGTH
            or not re.fullmatch(SHORT_PATTERN, short)
        ):
            raise ValueError('Указано недопустимое имя для короткой ссылки')
        if len(original) > MAX_ORIGINAL_LENGTH:
            raise ValueError('Указана невалидная длинная ссылка')
        url_map = URLMap(original=original, short=short)
        db.session.add(url_map)
        db.session.commit()
        return url_map

    def get_short_link(self):
        return url_for(
            REDIRECT_ENDPOINT,
            short=self.short,
            _external=True
        )
