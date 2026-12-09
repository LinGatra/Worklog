import pytest

pytestmark = pytest.mark.asyncio(loop_scope='session')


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
