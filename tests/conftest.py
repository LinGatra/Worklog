import pytest
from testcontainers.core.container import DockerContainer
from testcontainers.core.image import DockerImage
from testcontainers.core.network import Network
from testcontainers.core.wait_strategies import LogMessageWaitStrategy
from testcontainers.postgres import PostgresContainer


@pytest.fixture(scope='session')
def dev_image():
    with DockerImage(path='.', tag='dev') as image:
        yield image


def apply_env(container: DockerContainer, env: dict) -> DockerContainer:
    for key, value in env.items():
        container = container.with_env(key, value)
    return container


@pytest.fixture(scope='session')
def network():
    with Network() as network:
        yield network


@pytest.fixture(scope='session')
def postgres(network):
    with (
        PostgresContainer('postgres:16')
        .with_network(network=network)
        .with_network_aliases('test-db')
    ) as pg:
        yield pg


@pytest.fixture(scope='session')
def common_env(postgres):
    return {
        'POSTGRES_USER': postgres.username,
        'POSTGRES_PASSWORD': postgres.password,
        'POSTGRES_HOST': 'test-db',
        'POSTGRES_PORT': '5432',
        'POSTGRES_DB': postgres.dbname,
        'SECRET_KEY': '123123123123123123123123123123123',
        'ACCESS_TOKEN_EXPIRE_MINUTES': '30',
        'APP_HOST': '0.0.0.0',
        'APP_PORT': '8000',
    }


@pytest.fixture(scope='session')
def migrated_db(postgres, dev_image, network, common_env):
    alembic = apply_env(
        DockerContainer('dev').with_network(network=network).with_command('alembic upgrade head'),
        common_env,
    )
    alembic.start()
    exit_code = alembic.get_wrapped_container().wait()['StatusCode']
    if exit_code != 0:
        raise RuntimeError(alembic.get_logs())
    alembic.stop()
    yield postgres


@pytest.fixture(scope='session')
def app_environment(migrated_db, dev_image, network, common_env):
    app = apply_env(
        DockerContainer('dev')
        .with_network(network=network)
        .with_network_aliases('test-worklog')
        .with_exposed_ports(8000)
        .with_command(
            f'uvicorn app.main:app --host {common_env["APP_HOST"]} --port {common_env["APP_PORT"]}'
        )
        .waiting_for(LogMessageWaitStrategy('Application startup complete')),
        common_env,
    )
    with app:
        yield {'app_url': f'http://{app.get_container_host_ip()}:{app.get_exposed_port(8000)}'}
