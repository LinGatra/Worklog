from random import randint

import pytest
import pytest_asyncio
from httpx import AsyncClient
from sqlalchemy import NullPool, text
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine


@pytest.fixture(scope='function')
async def api_client(app_environment):
    async with AsyncClient(base_url=app_environment['app_url'], timeout=10) as api_client:
        yield api_client


@pytest.fixture(scope='function')
async def create_client_fixture(api_client):

    create_request_body = {'client_name': f'{randint(1, 2**16)}'}
    response = await api_client.post('/client/', json=create_request_body)
    created_client_id = response.json()['id']
    return created_client_id


@pytest.fixture(scope='function')
async def create_offering_fixture(api_client):

    create_request_body = {'offering_name': f'{randint(1, 2**16)}', 'offering_price': 100}
    response = await api_client.post('/offering/', json=create_request_body)
    created_offering_id = response.json()['id']
    return created_offering_id


@pytest.fixture(scope='function')
async def create_alt_price_fixture(api_client, create_client_fixture, create_offering_fixture):

    client_id = create_client_fixture
    offering_id = create_offering_fixture
    create_request_body = {'client_id': client_id, 'offering_id': offering_id, 'alt_price': 1000}
    response = await api_client.post('/alt-price/', json=create_request_body)
    created_alt_price_id = response.json()['id']
    return created_alt_price_id


@pytest_asyncio.fixture
async def engine(migrated_db):
    url = migrated_db.get_connection_url(driver='asyncpg')
    engine = create_async_engine(url, poolclass=NullPool)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture
async def session(engine):
    async with engine.connect() as conn:
        outer = await conn.begin()
        async with AsyncSession(
            bind=conn,
            join_transaction_mode='create_savepoint',
            expire_on_commit=False,
        ) as s:
            yield s
        await outer.rollback()


@pytest_asyncio.fixture(loop_scope='session')
async def get_logs(migrated_db):
    engine = create_async_engine(
        migrated_db.get_connection_url(driver='asyncpg'), poolclass=NullPool
    )

    async def _get(entity: str, entity_id: int) -> list[dict]:
        async with engine.connect() as conn:
            result = await conn.execute(
                text(
                    'select action::text as action, changes from business_event_log '
                    'where entity = :entity and entity_id = :entity_id order by log_id'
                ),
                {'entity': entity, 'entity_id': entity_id},
            )
            return [dict(row._mapping) for row in result]

    yield _get
    await engine.dispose()
