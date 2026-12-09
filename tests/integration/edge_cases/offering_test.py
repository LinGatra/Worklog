import pytest

pytestmark = pytest.mark.asyncio(loop_scope='session')


@pytest.mark.integration
@pytest.mark.parametrize(
    argnames=('offering_name', 'offering_price'),
    argvalues=(
        ('Valid Name', None),  # price can not be Null
        ('', 100),  # name can not be empty
        (
            'This string is definitely longer than one hundred characters, so it should not pass the validation filter',
            1000,
        ),  # name must be shorter than 100 symbols
        ('象形文字で書かれた抽象的な一行', 100),  # only english and cyrillic letters
        ('Valid Name', -100),  # price must be greather or equal 0
        ('Valid Name', 1_000_001),  # price must be less than 1.000.000
        ('Valid Name', 3.141592),  # ?
        ('Valid Name', 'This is a string...'),  # price must be an integer
        # ('valid_name_1', 100),  # already exists
    ),
)
async def test_create_offering_validation_edge_cases(api_client, offering_name, offering_price):
    create_request_body = {'offering_name': offering_name, 'offering_price': offering_price}
    result = await api_client.post('/offering', json=create_request_body)
    assert result.status_code == 422


@pytest.mark.integration
async def test_create_offering_already_exists(api_client):
    create_request_body = {'offering_name': 'Offering', 'offering_price': 1000}
    successfull_request = await api_client.post('/offering', json=create_request_body)
    assert successfull_request.status_code == 201
    failed_result = await api_client.post('/offering', json=create_request_body)
    assert failed_result.status_code == 409


@pytest.mark.integration
@pytest.mark.parametrize(argnames='id', argvalues=(-1, 3.141592, 1_000_001, 'string', None, dict))
async def test_read_offering_validation_edge_cases(api_client, id):
    result = await api_client.get(f'/offering/{id}')
    assert result.status_code == 422


@pytest.mark.integration
async def test_read_offering_not_found(api_client):
    result = await api_client.get('/offering/100000')
    assert result.status_code == 404


@pytest.mark.integration
@pytest.mark.parametrize(
    argnames=('offering_name', 'offering_price'),
    argvalues=(
        ('Valid Name', None),  # price can not be Null
        ('', 100),  # name can not be empty
        (
            'This string is definitely longer than one hundred characters, so it should not pass the validation filter',
            1000,
        ),  # name must be shorter than 100 symbols
        ('象形文字で書かれた抽象的な一行', 100),  # only english and cyrillic letters
        ('Valid Name', -100),  # price must be greather or equal 0
        ('Valid Name', 1_000_001),  # price must be less than 1.000.000
        ('Valid Name', 3.141592),  # ?
        ('Valid Name', 'This is a string...'),  # price must be an integer
        # ('valid_name_1', 100),  # already exists
    ),
)
async def test_update_offering_validation_edge_cases(
    api_client, offering_name, offering_price, create_offering_fixture
):
    id = create_offering_fixture
    update_request_body = {'offering_name': offering_name, 'offering_price': offering_price}
    result = await api_client.patch(f'/offering/{id}', json=update_request_body)
    assert result.status_code == 422


@pytest.mark.integration
async def test_update_offering_not_found(api_client):
    update_request_body = {'offering_name': 'Valid Name', 'offering_price': 1000}
    result = await api_client.patch('/offering/100000', json=update_request_body)
    assert result.status_code == 404
