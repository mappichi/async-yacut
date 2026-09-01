from flask_wtf import FlaskForm
from flask_wtf.file import MultipleFileField
from wtforms import StringField, SubmitField, URLField
from wtforms.validators import DataRequired, Length, Optional, Regexp, URL

from settings import (
    MAX_ORIGINAL_LENGTH, MAX_SHORT_LENGTH, VALID_SHORT_CHARACTERS
)


class MainForm(FlaskForm):
    original_link = URLField(
        'Длинная ссылка',
        validators=[
            Length(max=MAX_ORIGINAL_LENGTH),
            DataRequired(message='Обязательное поле'),
            URL(require_tld=True, message='Невалидная длинная ссылка')
        ]
    )
    custom_id = StringField(
        'Ваш вариант короткой ссылки',
        validators=[
            Length(max=MAX_SHORT_LENGTH),
            Optional(),
            Regexp(
                VALID_SHORT_CHARACTERS,
                message='Используйте только латинские буквы и цифры'
            )
        ]
    )
    submit = SubmitField('Создать')


class UploadFilesForm(FlaskForm):
    files = MultipleFileField(
        validators=[DataRequired(message='Обязательное поле')]
    )
    submit = SubmitField('Загрузить')
