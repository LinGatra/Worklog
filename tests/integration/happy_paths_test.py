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


@pytest.mark.integration
async def test_offering_happy_lifecycle(api_client):
    # create valid offering
    create_request_body = {'offering_name': 'Valid Offering', 'offering_price': 1000}
    response = await api_client.post('/offering', json=create_request_body)
    assert response.status_code == 201
    data = response.json()
    assert len(data) > 0
    assert type(data['id']) is int
    assert (type(data['offering_name']) is str) and (len(data['offering_name']) >= 1)
    assert data['offering_price'] == create_request_body['offering_price']

    created_offering = data

    # read created offering
    response = await api_client.get(f'/offering/{created_offering["id"]}')
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert (type(data['offering_name']) is str) and (1 <= len(data['offering_name']) <= 100)
    assert data['offering_price'] == created_offering['offering_price']

    # read all existing offerings
    response = await api_client.get('/offering')
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert created_offering in data

    # update created offering
    update_request_body = {'offering_name': 'Updated Offering', 'offering_price': 2000}
    response = await api_client.patch(
        f'/offering/{created_offering["id"]}', json=update_request_body
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) > 0
    assert data['id'] == created_offering['id']
    assert (data['offering_name'] != created_offering['offering_name']) and (
        (type(data['offering_name']) is str) and (1 <= len(data['offering_name']) <= 100)
    )
    assert data['offering_price'] == update_request_body['offering_price']

    # delete offering
    response = await api_client.delete(f'/offering/{created_offering["id"]}')
    assert response.status_code == 200
    assert response.json() is None

    response = await api_client.get(f'/offering/{created_offering["id"]}')
    assert response.status_code == 404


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


@pytest.mark.integration
async def test_history_happy_lifecycle(api_client, create_client_fixture, create_offering_fixture):

    # create history
    client_id = create_client_fixture
    first_offering_id = create_offering_fixture
    second_offering_id = create_offering_fixture

    create_alt_price_body = {
        'client_id': client_id,
        'offering_id': second_offering_id,
        'alt_price': 100,
    }
    alt_price = await api_client.post('/alt-price', json=create_alt_price_body)
    second_offering_alt_price_id = alt_price.json()['id']

    first_offering_price = await api_client.get(f'/offering/{first_offering_id}')
    first_offering_price = first_offering_price.json()['offering_price']

    second_offering_alt_price = await api_client.get(f'/alt-price/{second_offering_alt_price_id}')
    second_offering_alt_price = second_offering_alt_price.json()['alt_price']

    expected_final_price = first_offering_price + second_offering_alt_price

    create_request_body = {
        'client_id': client_id,
        'offering_ids': [first_offering_id, second_offering_id],
    }
    response = await api_client.post('/history', json=create_request_body)
    assert response.status_code == 201
    data = response.json()

    assert len(data) > 0
    assert data['id'] >= 1

    created_event_id = data['id']
    created_event_datestamp = data['created_at']

    assert data['client_id'] == client_id
    assert data['final_price'] == expected_final_price
    assert len(created_event_datestamp) > 0

    response = await api_client.get('/history')
    assert response.status_code == 200
    data = response.json()

    assert len(data) > 0

    assert any(event['id'] == created_event_id for event in data)

    response = await api_client.get(f'/history/{created_event_id}')
    assert response.status_code == 200
    data = response.json()

    assert data['final_price'] == expected_final_price
    assert data['created_at'] == created_event_datestamp
