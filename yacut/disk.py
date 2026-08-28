import asyncio
import urllib

import aiohttp

from . import app


API_HOST = 'https://cloud-api.yandex.net/'
API_VERSION = 'v1'
REQUEST_UPLOAD_URL = f'{API_HOST}{API_VERSION}/disk/resources/upload'
DOWNLOAD_LINK_URL = f'{API_HOST}{API_VERSION}/disk/resources/download'
AUTH_HEADERS = {'Authorization': f'OAuth {app.config["DISK_TOKEN"]}'}


async def async_upload_files_and_get_urls(files):
    if files is not None:
        tasks = []
        async with aiohttp.ClientSession() as session:
            for file in files:
                tasks.append(
                    asyncio.ensure_future(
                        get_url_and_upload_file(session, file)
                    )
                )
            locations = await asyncio.gather(*tasks)
            tasks = []
            for location in locations:
                tasks.append(
                    asyncio.ensure_future(
                        get_download_link(session, location)
                    )
                )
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
