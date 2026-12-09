import pytest

pytestmark = pytest.mark.asyncio(loop_scope='session')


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
