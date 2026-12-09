import pytest

pytestmark = pytest.mark.asyncio(loop_scope='session')


@pytest.mark.integration
async def test_client_happy_lifecycle(api_client):
    # create valid client
    create_request_body = {'client_name': 'Valid Client'}
    response = await api_client.post('/client', json=create_request_body)
    assert response.status_code == 201
    data = response.json()
    assert len(data) > 0
    assert type(data['id']) is int
    assert (type(data['client_name']) is str) and (1 <= len(data['client_name']) <= 100)

    created_client = data

    # read created client
    response = await api_client.get(f'/client/{created_client["id"]}')
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert (type(data['client_name']) is str) and (1 <= len(data['client_name']) <= 100)

    # read all existing clients
    response = await api_client.get('/client')
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert created_client in data

    # update created client
    update_request_body = {'client_name': 'Updated Client'}
    response = await api_client.patch(f'/client/{created_client["id"]}', json=update_request_body)
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert data['id'] == created_client['id']
    assert data['client_name'] != created_client['client_name']
    assert (type(data['client_name']) is str) and (1 <= len(data['client_name']) <= 100)

    # delete client
    response = await api_client.delete(f'/client/{created_client["id"]}')
    assert response.status_code == 200
    assert response.json() is None

    response = await api_client.get(f'/client/{created_client["id"]}')
    assert response.status_code == 404
