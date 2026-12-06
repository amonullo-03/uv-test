from fastapi import FastAPI, HTTPException, status

app = FastAPI()

people = [
    {
        "name": "Alexia",
        "age": 21
    },
    {
        "name": "Alex",
        "age": 23
    }
]

def get_obj_by_index(index: int, lst: list) -> dict |  None:
    if 0 <= index < len(lst):
        return lst[index]
    return None

@app.get("/")
def home() -> dict:
    return {"message": "hello"}

@app.get("/people")
def get_people() -> list:
    return people

@app.get("/people/{index}")
def get_people_by_index(index: int) -> dict:
    person = get_obj_by_index(index=index, lst=people)
    if person is None:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_FOUND,
            detail = "Пользователь не найден"
        )
    return person
