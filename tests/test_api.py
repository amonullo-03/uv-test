import pytest
from fastapi.testclient import TestClient

import uv_test.main as main_module

client = TestClient(app=main_module.app)

# data for test api
base_person = [
        {
            "name": "Alexia",
            "age": 21
        },
        {
            "name": "Alex",
            "age": 23
        }
    ]

bad_path = ['abc', 3.5, -4.5, '3.3', '-3.2']

person_for_test_err_age = [
    {
        "name": "Anna",
        "age": "abc"
    },
    {
        "name": "Anna",
        "age": 0
    },
    {
        "name": "Anna",
        "age": 121
    },
    {
        "name": "Anna",
        "age": " "
    },
    {
        "name": "Anna",
        "age": ""
    },
    {
        "name": "Anna"
    }
    ]

person_for_test_err_name = [
    {
        "name": 123,
        "age": 20
    },
    {
        "name": "A",
        "age": 20
    },
    {
        "name": "A" * 51,
        "age": 21
    },
    {
        "name": " ",
        "age": 23
    },
    {
        "name": "",
        "age": 24
    },
    {
        "age": 22
    },
    {
        "name": "Anna-Maria",
        "age": 22
    }
    ]

person_for_test_ok = [
    {
        "name": "Li",
        "age": 20
    },
    {
        "name": "A" * 50,
        "age": 20
    },
    {
        "name": "Anna",
        "age": 1
    },
    {
        "name": "Anna",
        "age": 120
    },
    {
        "name": "Anna",
        "age": 21
    }
    ]

# fixture for test
@pytest.fixture(autouse=True)
def reset_state():
    main_module.people.clear()
    main_module.next_id = 1
    # добавьте двух стартовых людей через функцию из main_module
    main_module.add_person_to_people(
        person=main_module.CreatePerson(
            name=base_person[0].get('name'),
            age=base_person[0].get('age')),
        dct=main_module.people)
    main_module.add_person_to_people(
        person=main_module.CreatePerson(
            name=base_person[1].get('name'),
            age=base_person[1].get('age')),
        dct=main_module.people)

# test api method: get
def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "hello"}

def test_get_people():
    response = client.get("/people")
    expected = [{**p, "id": i} for i, p in enumerate(base_person, 1)]
    assert response.status_code == 200
    assert response.json() == expected

def test_get_person_by_id():
    response = client.get("/people/1")
    expected ={**base_person[0], "id": 1}
    assert response.status_code == 200
    assert response.json() == expected

@pytest.mark.parametrize("id", [0, 99, -1])
def test_get_person_by_id_not_found(id):
    response = client.get("/people/" + str(id))
    assert response.status_code == 404
    assert response.json() == {"detail": "Пользователь не найден"}

@pytest.mark.parametrize("id", bad_path)
def test_get_person_by_id_bad_path(id):
    response = client.get("/people/" + str(id))
    assert response.status_code == 422
    expected = {
                'type': 'int_parsing',
                'loc': [
                    'path',
                    'id'
                ]
            }
    detail = response.json().get('detail', None)[0]
    response_req = {'type': detail['type'], 'loc': detail['loc']}
    assert response_req == expected

# test api method: post
@pytest.mark.parametrize("value", person_for_test_ok)
def test_create(value):
    response = client.post("/people", json=value)
    expected ={**value, "id": 3}
    assert response.status_code == 201
    assert response.json() == expected

# test api method: delete
def test_delete_person():
    assert client.delete("/people/1").status_code == 204
    assert client.get("/people/1").status_code == 404

def test_delete_person_not_found():
    response = client.delete("/people/99")
    assert response.status_code == 404
    assert response.json() == {'detail': 'Пользователь не найден'}

@pytest.mark.parametrize("id", bad_path)
def test_delete_bad_path(id):
    response = client.delete("/people/" + str(id))
    assert response.status_code == 422
    expected = {
                'type': 'int_parsing',
                'loc': [
                    'path',
                    'id'
                ]
            }
    detail = response.json().get('detail', None)[0]
    response_req = {'type': detail['type'], 'loc': detail['loc']}
    assert response_req == expected

# test api method: put
def test_put():
    test_person_create = {
        "name": "Anna",
        "age": 1
    }
    response = client.post("/people", json=test_person_create)
    expected = {
        **test_person_create,
        'id': 3
        }
    assert response.status_code == 201
    assert response.json() == expected
    test_person_update = {
        "name": "Maria",
        "age": 3
        }
    res = client.put('/people/3', json=test_person_update)
    assert res.status_code == 204
#    assert client.get('/people/3').json() == {**test_person_update, 'id': 3}

def test_pun_not_found():
    response = client.put("/people/3", json=base_person[0])
    assert response.status_code == 404
    assert response.json() == {'detail': 'Пользователь не найден'}

@pytest.mark.parametrize("id", bad_path)
def test_put_bad_path(id):
    response = client.put("/people/" + str(id), json=base_person[0])
    assert response.status_code == 422
    expected = {
                'type': 'int_parsing',
                'loc': [
                    'path',
                    'id'
                ]
            }
    detail = response.json().get('detail', None)[0]
    response_req = {'type': detail['type'], 'loc': detail['loc']}
    assert response_req == expected

lst_data_for_test_method_put_post = [
    # put: name
    ({"name": 123, "age": 20}, "string_type", "name"),
    ({"name": "A", "age": 21}, "string_too_short", "name"),
    ({"name": "A" * 51, "age": 22}, "string_too_long", "name"),
    ({"name": "", "age": 23}, "string_too_short", "name"),
    ({"name": " ", "age": 24}, "string_too_short", "name"),
    ({"age": 25},"missing", "name"),

    # put: age
    ({"name": "Anna", "age": "abc"}, "int_parsing", "age"),
    ({"name": "Anna", "age": 0}, "greater_than_equal", "age"),
    ({"name": "Anna", "age": 123}, "less_than_equal", "age"),
    ({"name": "Anna", "age": ""}, "int_parsing", "age"),
    ({"name": "Anna", "age": " "}, "int_parsing", "age"),
    ({"name": "Anna"}, "missing", "age")
    ]

@pytest.mark.parametrize("method", ["post", "put"])
@pytest.mark.parametrize("payload, err_type, field", lst_data_for_test_method_put_post)
def test_invalid_body(method, payload, err_type, field):
    url = "/people" if method == "post" else "/people/2"
    response = getattr(client, method)(url, json=payload)
    assert response.status_code == 422
    # затем type и loc из detail[0]
    expected = {
                'type': err_type,
                'loc': [
                    'body',
                    field
                ]
            }
    detail = response.json()['detail'][0]
    res = {'type': detail['type'], 'loc': detail['loc']}
    assert res == expected
