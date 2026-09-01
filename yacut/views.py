from http import HTTPStatus

import aiohttp
from flask import abort, flash, redirect, render_template

from . import app
from .disk import async_upload_files_and_get_urls
from .forms import MainForm, UploadFilesForm
from .models import URLMap


@app.route('/', methods=['GET', 'POST'])
def index_view():
    form = MainForm()
    if not form.validate_on_submit():
        return render_template('index.html', form=form)
    try:
        short_link = URLMap.get_short_link(
            original=form.original_link.data,
            short=form.custom_id.data
        )
    except ValueError as error:
        flash(str(error))
        return render_template('index.html', form=form)
    return render_template('index.html', form=form, short_link=short_link)


@app.route('/<string:short>', endpoint='redirect')
def redirect_view(short):
    urlmap = URLMap.get_by_short(short)
    if urlmap is None:
        abort(HTTPStatus.NOT_FOUND)
    return redirect(urlmap.original)


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    form = UploadFilesForm()
    if not form.validate_on_submit():
        return render_template('files.html', form=form)
    try:
        download_links = await async_upload_files_and_get_urls(form.files.data)
    except aiohttp.ClientError:
        flash('Не удалось загрузить файлы')
        return render_template('files.html', form=form)
    files_and_short_links = [
        {
            'filename': file.filename,
            'short_link': URLMap.get_short_link(download_link)
        }
        for file, download_link in zip(form.files.data, download_links)
    ]
    return render_template(
        'files.html', form=form, files_and_short_links=files_and_short_links
    )
