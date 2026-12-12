from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI()

next_id = 1

class Person(BaseModel):
    name: str = Field(..., min_length=2, max_length=50)
    age: int = Field(..., ge=1, le=120)

class CreatePerson(Person):
    pass

class ResponsePerson(Person):
    id: int

class UpdatePerson(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=50)
    age: int | None = Field(None, ge=1, le=120)

people = {}

def get_person_by_id(id: int, dct: dict) -> ResponsePerson | None:
    person = dct.get(id)
    if person is None:
        return None
    return ResponsePerson(id=id, name=person.name, age=person.age)

def add_person_to_people(person: CreatePerson, dct:  dict) -> ResponsePerson | None:
    global next_id
    id = next_id
    dct[id] = person
    next_id += 1
    return get_person_by_id(id=id, dct=dct)

def del_person_by_id(id: int, dct: dict) -> dict | None:
    return dct.pop(id, None)

def update_person_by_id(id: int, person: CreatePerson, dct: dict) -> ResponsePerson | None:
    if id not in dct:
        return None
    dct[id] = person
    return get_person_by_id(id=id, dct=dct)

add_person_to_people(CreatePerson(name="Alexia", age=21), people)
add_person_to_people(CreatePerson(name="Alex", age=23), people)

@app.get("/")
def home() -> dict:
    return {"message": "hello"}

@app.get("/people")
def get_people() -> list:
    return [ResponsePerson(id=id, name=p.name, age=p.age) for id, p in people.items()]

@app.get("/people/{id}", response_model=ResponsePerson, status_code=status.HTTP_200_OK)
def get_people_by_id(id: int):
    result = get_person_by_id(id=id, dct=people)
    if result is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Пользователь не найден"
        )
    return result

@app.post("/people", response_model=ResponsePerson, status_code=status.HTTP_201_CREATED)
def create_person(person: CreatePerson):
    person = add_person_to_people(person=person, dct=people)
    return person

@app.delete("/people/{id}", status_code=status.HTTP_204_NO_CONTENT)
def del_people_by_id(id: int):
    result = del_person_by_id(id=id, dct=people)
    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail = "Пользователь не найден"
        )

@app.put("/people/{id}", status_code=status.HTTP_204_NO_CONTENT)
def update_people_by_id(id: int, person: CreatePerson):
    result = update_person_by_id(id=id, person=person, dct=people)
    if result is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Пользователь не найден"
        )

