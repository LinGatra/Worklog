import pytest

pytestmark = pytest.mark.asyncio(loop_scope='session')


@pytest.mark.integration
async def test_create_history_client_not_found(api_client, create_offering_fixture):
    offering_id = create_offering_fixture
    create_request_body = {'client_id': 100, 'offering_ids': [offering_id]}
    result = await api_client.post('/history', json=create_request_body)
    assert result.status_code == 404


@pytest.mark.integration
async def test_create_history_offering_not_found(api_client, create_client_fixture):
    client_id = create_client_fixture
    create_request_body = {'client_id': client_id, 'offering_ids': [3400, 5122, 7211]}
    result = await api_client.post('/history', json=create_request_body)
    assert result.status_code == 404
    result_body = result.json()
    assert result_body['error']['message'] == 'Offerings not found: [3400, 5122, 7211]'


@pytest.mark.integration
async def test_read_history_not_found(api_client):
    result = await api_client.get('/history/999')
    assert result.status_code == 404
