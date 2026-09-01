from http import HTTPStatus

from flask import jsonify, request

from . import app
from .error_handlers import InvalidAPIUsage
from .models import URLMap


@app.route('/api/id/<string:short>/', methods=['GET'])
def get_original_link(short):
    urlmap = URLMap.get_by_short(short)
    if urlmap is None:
        raise InvalidAPIUsage('Указанный id не найден', HTTPStatus.NOT_FOUND)
    return jsonify({'url': urlmap.original})


@app.route('/api/id/', methods=['POST'])
def create_short_link():
    data = request.get_json(silent=True)
    if not data:
        raise InvalidAPIUsage('Отсутствует тело запроса')
    if 'url' not in data:
        raise InvalidAPIUsage('"url" является обязательным полем!')
    if 'custom_id' not in data or data['custom_id'] == '':
        data['custom_id'] = URLMap.get_unique_short()
    try:
        short_link = URLMap.get_short_link(
            original=data['url'],
            short=data['custom_id']
        )
    except ValueError as error:
        raise InvalidAPIUsage(str(error))
    return jsonify({
        'url': data['url'],
        'short_link': short_link
    }), HTTPStatus.CREATED
