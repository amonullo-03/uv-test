import pytest
from fastapi.testclient import TestClient

import uv_test.main as main_module

client = TestClient(app=main_module.app)

def test_home():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "hello"}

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

def test_get_people():
    response = client.get("/people")
    expected_1 = {**base_person[0], "id": 1}
    expected_2 = {**base_person[1], "id": 2}
    expected = [expected_1, expected_2]
    assert response.status_code == 200
    assert response.json() == expected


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

@pytest.mark.parametrize("value", person_for_test_ok)
def test_create(value):
    response = client.post("/people", json=value)
    expected ={**value, "id": 3}
    assert response.status_code == 201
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

@pytest.mark.parametrize("id", ['abc', 3.5, -4.5, '3.3', '-3.2'])
def test_get_person_by_id_req_bad(id):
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
    }
    ]

def test_create_age_abc():
    response = client.post("/people", json=person_for_test_err_age[0])
    assert response.status_code == 422
    expected = {
                'type': 'int_parsing',
                'loc': [
                    'body',
                    'age'
                ],
                'input': person_for_test_err_age[0].get('age')
            }
    detail = response.json().get('detail', None)[0]
    response_req = {'type': detail['type'], 'loc': detail['loc'], 'input': detail.get('input')}
    assert response_req == expected


def test_create_bad_req_age_min():
    response = client.post("/people", json=person_for_test_err_age[1])
    assert response.status_code == 422
    expected = {
                'type': 'greater_than_equal',
                'loc': [
                    'body',
                    'age'
                ]
            }
    detail = response.json().get('detail', None)[0]
    response_req = {'type': detail['type'], 'loc': detail['loc']}
    assert response_req == expected

def test_create_bad_req_age_max():
    response = client.post("/people", json=person_for_test_err_age[2])
    assert response.status_code == 422
    expected = {
                'type': 'less_than_equal',
                'loc': [
                    'body',
                    'age'
                ]
            }
    detail = response.json().get('detail', None)[0]
    response_req = {'type': detail['type'], 'loc': detail['loc']}
    assert response_req == expected

def test_update_person():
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
    url = '/people/3'
    res = client.put(url, json=test_person_update)
    assert res.status_code == 204


