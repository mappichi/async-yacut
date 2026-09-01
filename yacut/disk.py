import asyncio
import urllib

import aiohttp

from . import app


API_HOST = app.config['API_HOST']
API_VERSION = app.config['API_VERSION']
REQUEST_UPLOAD_URL = f'{API_HOST}{API_VERSION}/disk/resources/upload'
DOWNLOAD_LINK_URL = f'{API_HOST}{API_VERSION}/disk/resources/download'
AUTH_HEADERS = {'Authorization': f'OAuth {app.config["DISK_TOKEN"]}'}


async def async_upload_files_and_get_urls(files):
    async with aiohttp.ClientSession() as session:
        tasks = [
            asyncio.ensure_future(get_url_and_upload_file(session, file))
            for file in files
        ]
        locations = await asyncio.gather(*tasks)
        tasks = [
            asyncio.ensure_future(get_download_link(session, location))
            for location in locations
        ]
        download_links = await asyncio.gather(*tasks)
    return download_links


async def get_url_and_upload_file(session, file):
    async with session.get(
        REQUEST_UPLOAD_URL,
        headers=AUTH_HEADERS,
        params={
            'path': f'app:/{file.filename}',
            'overwrite': 'True'
        }
    ) as response:
        href = (await response.json())['href']
    async with session.put(href, data=file.read()) as response:
        location = response.headers['Location']
        location = urllib.parse.unquote(location)
        location = location.replace('/disk', '')
        return location


async def get_download_link(session, location):
    async with session.get(
        DOWNLOAD_LINK_URL,
        headers=AUTH_HEADERS,
        params={'path': location}
    ) as response:
        download_link = (await response.json())['href']
        return download_link
