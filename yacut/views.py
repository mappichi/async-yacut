from http import HTTPStatus

from flask import abort, flash, redirect, render_template

from . import app
from .disk import async_upload_files_and_get_urls
from .forms import MainForm, UploadFilesForm
from .models import URLMap
from settings import REDIRECT_ENDPOINT


@app.route('/', methods=['GET', 'POST'])
def index_view():
    form = MainForm()
    if not form.validate_on_submit():
        return render_template('index.html', form=form)
    try:
        url_map = URLMap.create(
            original=form.original_link.data,
            short=form.custom_id.data,
            validate=False
        )
    except (RuntimeError, ValueError) as error:
        flash(str(error))
        return render_template('index.html', form=form)
    return render_template(
        'index.html', form=form, short_link=url_map.get_short_link()
    )


@app.route('/<string:short>', endpoint=REDIRECT_ENDPOINT)
def redirect_view(short):
    url_map = URLMap.get(short)
    if url_map is None:
        abort(HTTPStatus.NOT_FOUND)
    return redirect(url_map.original)


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    form = UploadFilesForm()
    if not form.validate_on_submit():
        return render_template('files.html', form=form)
    try:
        download_links = await async_upload_files_and_get_urls(form.files.data)
    except Exception as error:
        flash('Не удалось загрузить файлы', str(error))
        return render_template('files.html', form=form)
    try:
        files_and_short_links = [
            {
                'filename': file.filename,
                'short_link': URLMap.create(
                    original=download_link,
                    validate=False,
                    commit=index == len(form.files.data) - 1
                ).get_short_link()
            }
            for index, (file, download_link) in enumerate(
                zip(form.files.data, download_links)
            )
        ]
    except (RuntimeError, ValueError) as error:
        flash(str(error))
        return render_template('files.html', form=form)
    return render_template(
        'files.html', form=form, files_and_short_links=files_and_short_links
    )
