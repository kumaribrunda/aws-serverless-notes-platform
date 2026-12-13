import json
from app.main import handler

def test_lambda_handler():
    event = {
        "version" : "2.0",
        "routeKey" : "$default",
        "rawPath" : "/",
        "rawQueryString" : "",
        "headers" : {
            "host" : "example.com",
            "x-forwarded-proto" : "https"
        },
        "requestContext" : {
            "http" : {
                "method" : "GET",
                "path" : "/",
                "protocol" : "HTTP/1.1",
                "sourceIp" : "127.0.0.1",
                "userAgent" : "test"
            }
        },
        "isBase64Encoded" : False 

    }
    response = handler(event,None)

    assert response["statusCode"] == 200
    body = json.loads(response["body"])

    assert body["message"] == "Hello! My Cloud DevOps project is running."
