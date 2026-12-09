import pytest

pytestmark = pytest.mark.asyncio(loop_scope='session')


@pytest.mark.integration
async def test_alt_price_happy_lifecycle(
    api_client, create_client_fixture, create_offering_fixture
):
    client_id = create_client_fixture
    offering_id = create_offering_fixture

    # create alt price
    create_request_body = {'client_id': client_id, 'offering_id': offering_id, 'alt_price': 70}
    response = await api_client.post('/alt-price', json=create_request_body)
    assert response.status_code == 201
    data = response.json()
    assert len(data) > 0

    created_alt_price = data

    assert type(created_alt_price['id']) is int
    assert created_alt_price['client_id'] == client_id
    assert created_alt_price['offering_id'] == offering_id
    assert created_alt_price['alt_price'] == create_request_body['alt_price']

    # read created alt price
    response = await api_client.get(f'/alt-price/{created_alt_price["id"]}')
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert data['client_id'] == created_alt_price['client_id']
    assert data['offering_id'] == created_alt_price['offering_id']
    assert data['alt_price'] == created_alt_price['alt_price']

    # read all existing alt prices
    response = await api_client.get('/alt-price')
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert created_alt_price in data

    # update alt price
    update_request_body = {'alt_price': 73}
    response = await api_client.patch(
        f'/alt-price/{created_alt_price["id"]}', json=update_request_body
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert data['id'] == created_alt_price['id']
    assert data['client_id'] == client_id
    assert data['offering_id'] == offering_id
    assert data['alt_price'] == update_request_body['alt_price']

    # delete alt price
    response = await api_client.delete(f'/alt-price/{created_alt_price["id"]}')
    assert response.status_code == 200
    assert response.json() is None

    response = await api_client.get(f'/alt-price/{created_alt_price["id"]}')
    assert response.status_code == 404
