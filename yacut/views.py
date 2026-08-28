from random import choices
import string

from flask import flash, redirect, render_template, url_for

from . import app, db
from .disk import async_upload_files_and_get_urls
from .forms import MainForm, UploadFilesForm
from .models import URLMap


def get_unique_short_id(length):
    short_id = ''.join(choices(string.ascii_letters + string.digits, k=length))
    if URLMap.query.filter_by(short=short_id).first() is not None:
        return get_unique_short_id(length)
    return short_id


@app.route('/', methods=['GET', 'POST'])
def index_view():
    form = MainForm()
    if not form.validate_on_submit():
        return render_template('index.html', form=form)
    short_id = form.custom_id.data
    if not short_id:
        short_id = get_unique_short_id(length=6)
    elif (
        URLMap.query.filter_by(short=short_id).first() is not None
        or short_id == 'files'
    ):
        flash('Предложенный вариант короткой ссылки уже существует.')
        return render_template('index.html', form=form)
    urlmap = URLMap(
        original=form.original_link.data,
        short=short_id
    )
    db.session.add(urlmap)
    db.session.commit()
    short_link = url_for(
        'redirect_view', short_id=short_id, _external=True
    )
    return render_template('index.html', form=form, short_link=short_link)


@app.route('/<string:short_id>')
def redirect_view(short_id):
    urlmap = URLMap.query.filter_by(short=short_id).first_or_404()
    return redirect(urlmap.original)


@app.route('/files', methods=['GET', 'POST'])
async def files_view():
    form = UploadFilesForm()
    if not form.validate_on_submit():
        return render_template('files.html', form=form)
    download_links = await async_upload_files_and_get_urls(form.files.data)
    files_and_short_links = []
    for file, download_link in zip(form.files.data, download_links):
        short_id = get_unique_short_id(length=6)
        urlmap = URLMap(
            original=download_link,
            short=short_id
        )
        db.session.add(urlmap)
        short_link = url_for(
            'redirect_view', short_id=short_id, _external=True
        )
        files_and_short_links.append({
            'filename': file.filename,
            'short_link': short_link
        })
    db.session.commit()
    return render_template(
        'files.html', form=form, files_and_short_links=files_and_short_links
    )
