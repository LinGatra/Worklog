import pytest

pytestmark = pytest.mark.asyncio(loop_scope='session')


@pytest.mark.integration
@pytest.mark.parametrize(
    argnames='client_name',
    argvalues=[
        '',  # name can not be empty
        'This string is definitely longer than one hundred characters, so it should not pass the validation filter',  # name must be shorter than 100 symbols
        '象形文字で書かれた抽象的な一行',  # only english and cyrillic letters
    ],
)
async def test_create_client_validation_edge_cases(api_client, client_name):
    create_request_body = {'client_name': client_name}
    result = await api_client.post('/client', json=create_request_body)
    assert result.status_code == 422


@pytest.mark.integration
async def test_create_client_already_exists(api_client):
    create_request_body = {'client_name': 'Client'}
    successfull_request = await api_client.post('/client', json=create_request_body)
    assert successfull_request.status_code == 201
    failed_result = await api_client.post('/client', json=create_request_body)
    assert failed_result.status_code == 409


@pytest.mark.integration
@pytest.mark.parametrize(argnames='id', argvalues=(-1, 3.141592, 1_000_001, 'string', None, dict))
async def test_read_client_validation_edge_cases(api_client, id):
    result = await api_client.get(f'/client/{id}')
    assert result.status_code == 422


@pytest.mark.integration
async def test_read_client_not_found(api_client):
    result = await api_client.get('/client/100000')
    assert result.status_code == 404


@pytest.mark.integration
@pytest.mark.parametrize(
    argnames='client_name',
    argvalues=[
        '',
        'This string is definitely longer than one hundred characters, so it should not pass the validation filter',
        '象形文字で書かれた抽象的な一行',
    ],
)
async def test_update_client_validation_edge_cases(api_client, create_client_fixture, client_name):
    create_request_body = {'client_name': client_name}
    id = create_client_fixture
    result = await api_client.patch(f'/client/{id}', json=create_request_body)
    assert result.status_code == 422


@pytest.mark.integration
async def test_update_client_not_found(api_client):
    update_request_body = {'client_name': 'Valid Name'}
    result = await api_client.patch('/client/100000', json=update_request_body)
    assert result.status_code == 404


# async def test_delete_client_edge_cases(api_client, create_client_fixture): ...
# IN ALL CASES THE `DELETE` REQUESTS RETURNS [200, Null].
# IS IT SUPPOSED TO BE LIKE THIS?
