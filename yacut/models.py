from datetime import datetime
from random import choices
import re

from flask import url_for

from yacut import db
from settings import (
    MAX_GENERATED_ATTEMPTS, MAX_GENERATED_SHORT_LENGTH, MAX_ORIGINAL_LENGTH,
    MAX_SHORT_LENGTH, RESERVED_LINK, SHORT_CHARACTERS, VALID_SHORT_CHARACTERS
)


class URLMap(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original = db.Column(db.String(MAX_ORIGINAL_LENGTH), nullable=False)
    short = db.Column(
        db.String(MAX_SHORT_LENGTH), unique=True, nullable=False
    )
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    @classmethod
    def get_unique_short(cls, length=MAX_GENERATED_SHORT_LENGTH):
        for _ in range(MAX_GENERATED_ATTEMPTS):
            short = ''.join(choices(SHORT_CHARACTERS, k=length))
            try:
                return cls.validate_short(short)
            except ValueError:
                continue
        raise RuntimeError('Не удалось сгенерировать уникальный короткий URL.')

    @classmethod
    def get_by_short(cls, short):
        return cls.query.filter_by(short=short).first()

    @classmethod
    def validate_short(cls, short):
        if cls.get_by_short(short):
            raise ValueError(
                'Предложенный вариант короткой ссылки уже существует.'
            )
        if short == RESERVED_LINK:
            raise ValueError(
                'Предложенный вариант короткой ссылки уже существует.'
            )
        if len(short) > MAX_SHORT_LENGTH:
            raise ValueError('Указано недопустимое имя для короткой ссылки')
        if not re.fullmatch(VALID_SHORT_CHARACTERS, short):
            raise ValueError('Указано недопустимое имя для короткой ссылки')
        return short

    @classmethod
    def create(cls, original, short=None):
        if short is None:
            short = cls.get_unique_short()
        else:
            short = cls.validate_short(short)
        urlmap = cls(original=original, short=short)
        db.session.add(urlmap)
        db.session.commit()
        return urlmap

    @classmethod
    def get_short_link(cls, original, short=None):
        urlmap = cls.create(original=original, short=short)
        return url_for(
            'redirect',
            short=urlmap.short,
            _external=True
        )
