import pytest

pytestmark = pytest.mark.asyncio(loop_scope='session')


@pytest.mark.integration
@pytest.mark.parametrize(
    argnames='alt_price', argvalues=(-100, 3.141592, 1_000_001, None, 'String')
)
async def test_create_alt_price_validation_edge_cases(
    api_client, alt_price, create_client_fixture, create_offering_fixture
):
    client_id = create_client_fixture
    offering_id = create_offering_fixture
    create_request_body = {
        'client_id': client_id,
        'offering_id': offering_id,
        'alt_price': alt_price,
    }
    result = await api_client.post('/alt-price', json=create_request_body)
    assert result.status_code == 422


@pytest.mark.integration
async def test_create_alt_price_already_exists(
    api_client, create_client_fixture, create_offering_fixture
):
    client_id = create_client_fixture
    offering_id = create_offering_fixture
    create_request_body = {'client_id': client_id, 'offering_id': offering_id, 'alt_price': 100}
    successfull_request = await api_client.post('/alt-price', json=create_request_body)
    assert successfull_request.status_code == 201
    failed_result = await api_client.post('/alt-price', json=create_request_body)
    assert failed_result.status_code == 409


@pytest.mark.integration
@pytest.mark.parametrize(argnames='id', argvalues=(-1, 3.141592, 1_000_001, 'string', None, dict))
async def test_read_alt_price_validation_edge_cases(api_client, id):
    result = await api_client.get(f'/alt-price/{id}')
    assert result.status_code == 422


@pytest.mark.integration
async def test_read_alt_price_not_found(api_client):
    result = await api_client.get('/alt-price/100000')
    assert result.status_code == 404


@pytest.mark.integration
@pytest.mark.parametrize(
    argnames='alt_price', argvalues=(-100, 3.141592, 1_000_001, None, 'String')
)
async def test_update_alt_price_validation_edge_cases(
    api_client, alt_price, create_alt_price_fixture
):
    id = create_alt_price_fixture
    create_request_body = {'alt_price': alt_price}
    result = await api_client.patch(f'/alt-price/{id}', json=create_request_body)
    assert result.status_code == 422


@pytest.mark.integration
async def test_update_alt_price_not_found(api_client):
    update_request_body = {'alt_price': 1000}
    result = await api_client.patch('/alt-price/100000', json=update_request_body)
    assert result.status_code == 404
