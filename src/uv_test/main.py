from fastapi import FastAPI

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

@app.get("/")
def home():
    return {"message": "hello"}

@app.get("/people")
def get_people():
    return people
