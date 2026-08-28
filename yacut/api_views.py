import re

from flask import jsonify, request

from . import app, db
from .error_handlers import InvalidAPIUsage
from .models import URLMap
from .views import get_unique_short_id


def validate_custom_id(custom_id):
    if (
        URLMap.query.filter_by(short=custom_id).first() is not None
        or custom_id == 'files'
    ):
        raise InvalidAPIUsage(
            'Предложенный вариант короткой ссылки уже существует.'
        )
    if len(custom_id) > 16:
        raise InvalidAPIUsage(
            'Указано недопустимое имя для короткой ссылки'
        )
    if not re.fullmatch(r'[A-Za-z0-9]+', custom_id):
        raise InvalidAPIUsage(
            'Указано недопустимое имя для короткой ссылки'
        )


@app.route('/api/id/<string:short_id>/', methods=['GET'])
def get_original_link(short_id):
    urlmap = URLMap.query.filter_by(short=short_id).first()
    if urlmap is None:
        raise InvalidAPIUsage('Указанный id не найден', 404)
    return jsonify(urlmap.to_dict_for_get())


@app.route('/api/id/', methods=['POST'])
def create_short_link():
    data = request.get_json(silent=True)
    if not data:
        raise InvalidAPIUsage('Отсутствует тело запроса')
    elif 'url' not in data:
        raise InvalidAPIUsage('"url" является обязательным полем!')
    elif not data.get('custom_id'):
        data['custom_id'] = get_unique_short_id(length=6)
    validate_custom_id(data['custom_id'])
    urlmap = URLMap()
    urlmap.from_dict(data)
    db.session.add(urlmap)
    db.session.commit()
    return jsonify(urlmap.to_dict_for_post()), 201
