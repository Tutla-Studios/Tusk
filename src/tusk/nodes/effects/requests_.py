from tusk.token import Token
from tusk.node import Node
from tusk.nodes.expressions import ExpressionNode
from tusk.variable import Variable

import requests

class Reponse(Variable):
    """
    @tusk.type response
    What a [request](/tusk/reference/effects#request) gets back from a website. Used as text, a response
    is its body.
    """
    def __init__(self,response:requests.Response):
        self.name = "reponse"
        
        self.properties = {
            "status_code": response.status_code,  # The HTTP status, like 200 for OK or 404 for not found
            "headers": response.headers,  # The response's headers
            "content": response.content,  # The body as raw bytes
            "text": response.text,  # The body as text
            "url": response.url,  # The address the response came from, after any redirects
        }
        try:
            self.properties["tson"] = response.json()  # The body read as JSON, when it is JSON
        except Exception:
            pass

        self.value = response.text
        


class RequestNode(Node):
    """
    @tusk.effect request
    Sends a GET or POST request to a web address. After `with` you can pass `headers`, `tson` (a JSON
    body), `params`, `cookies`, `data` and `files`, joined with `and`.
    @tusk.group web
    @tusk.syntax request <url> get
    @tusk.syntax request <url> get with <option> as <value> and ...
    @tusk.syntax request <url> post
    @tusk.syntax request <url> post with <option> as <value> and ...
    @tusk.returns a [response](/tusk/reference/types#response)
    @tusk.example
        set page to request "https://example.com" get
        print page's status_code
    """
    def __init__(self, token: Token):
        self.interpreter= token.interpreter
        self.token = token
        
    async def create(self):
        self.interpreter.debug_msg(self.token)
        url = (await ExpressionNode(self.interpreter.next_token()).create()).value
        self.url = url.replace(" ","")
        data = {
            "headers": {},
            "data": {},
            "tson": {},
            "files": {},
            "params": {},
            "cookies": {},
        }


        typ = self.interpreter.next_token()
        
        if typ.type == "KEYWORD" and typ.value == "get":
            if self.interpreter.get_next_token().type == "KEYWORD" and self.interpreter.get_next_token().value == "with":
                self.interpreter.next_token()
                while self.interpreter.get_next_token().value in data.keys():
                    name = self.interpreter.next_token().value.replace(" ","")
                    self.interpreter.expect_token("KEYWORD:as")
                    data[name] = (await ExpressionNode(self.interpreter.next_token()).create()).value
                    if self.interpreter.get_next_token().value == "and":
                        self.interpreter.next_token()
                    else:
                        break

            if "headers" in data:
                if "origin" in data["headers"]:
                    data["headers"]["origin"] = data["headers"]["origin"].replace(" ","")
                if "user-agent" in data["headers"]:
                    data["headers"]["user-agent"] = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/104.0.5112.79 Safari/537.36"

            self.value = Reponse(requests.get(self.url, params=data["params"], files=data["files"], cookies=data["cookies"], headers=data["headers"], json=data["tson"]))

            
        elif typ.type == "KEYWORD" and typ.value == "post": 
            if self.interpreter.get_next_token().type == "KEYWORD" and self.interpreter.get_next_token().value == "with":
                self.interpreter.next_token()
                while self.interpreter.get_next_token().value in data.keys():
                    name = self.interpreter.next_token().value.replace(" ","")
                    self.interpreter.expect_token("KEYWORD:as")
                    data[name] = (await ExpressionNode(self.interpreter.next_token()).create()).value
                    if self.interpreter.get_next_token().value == "and":
                        self.interpreter.next_token()
                    else:
                        break

            if "headers" in data:   
                if "origin" in data["headers"]:
                    data["headers"]["origin"] = data["headers"]["origin"].replace(" ","")
                for i in data["headers"].copy().keys():
                    if "-" in i:
                        data["headers"][i.replace(" - ","-")] = data["headers"][i]
                        data["headers"].pop(i)
                if "user-agent" in data["headers"]:
                    data["headers"]["user-agent"] = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/104.0.5112.79 Safari/537.36"

            self.value = Reponse(requests.post(self.url,headers=data["headers"], json=data["tson"]))
                    
        else: 
            raise Exception(f"Invalid request type: {typ.value}")

        self.returned_var = None
        return self
        
        