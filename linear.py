# FastAPI
# FastAPI is the predefined class
# FastAPI, used to create API Calls
from fastapi import FastAPI

# pydantic - used to define the schema with the help of BaseModel class
from pydantic import BaseModel


# import numpy
import numpy as np


# import model (LinearRegression)
# y = mx + c
from sklearn.linear_model import LinearRegression


# create Rest API Object
# app called as Rest API Object
# app, used to build API Calls
# @app.get().  @app.post().  @app.put()         @app.delete()
app = FastAPI(title="Linear Regression Model")


# read the data from csv file
import pandas as pd
df = pd.read_csv("data.csv")
# Feature
X = df[["Hours"]]
# label
y = df[["Marks"]]
print(X)
print(y)

# initiate model
model = LinearRegression()

# Train the model
model.fit(X,y)


# read slope(m) and intercept(c)
m = model.coef_[0][0]
c = model.intercept_[0]
print(f"Slope:{m}")
print(f"Intercept:{c}")


# Define Schema
class PredictionInput(BaseModel):
    x: float        # x = 6


# Home API
@app.get("/")
def home():
    return {"message":"welcome to fastapi with linear regression"}

@app.get("/test")
def test():
    return {"message":"test message"}


@app.get("/model-info")
def model_info():
    return {
        "scope" : float(m),
        "intercept" : float(c),
        "formula" : f"y = {m}x + {c}"
    }

# uvicorn linear:app --reload

# prediction api
@app.post("/marks")
def predict_marks(hours:PredictionInput):
    # hours = {"x":6}
    print(hours.x)  # 6.0
    res = model.predict([[hours.x]])
    # res = [[60.0000001]]
    return{
        "predicted marks" : float(res[0][0])
    }
    








