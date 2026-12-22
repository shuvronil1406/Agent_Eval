from test63 import *
def test():
    f=Fixture()
    with TemporaryDirectory() as tmp:
        bank=Bank(Path(tmp)/"fixture.sqlite")
        bank.start()
        raw,p=quote("A",OBS,*f.metadata())
        req,t=bank.reserve63(raw,p)
        calls=[]
        class HTTP:
            def __init__(self,host,timeout):
                check(host=="openrouter.ai" and timeout==25,"host")
            def request(self,method,url,data,headers):
                check(method=="POST" and data==raw and bank.monitor()[0]["state"]=="uncertain","consume first")
                calls.append(url)
            def getresponse(self):return self
            status=200
            def read(self,n):return b'{"id":"gen-fixture"}'
            def getheader(self,k):return None
            def close(self):pass
        with patch.object(provider,"permitted",return_value=True),patch.object(provider,"key",return_value="synthetic-only-credential"),patch("http.client.HTTPSConnection",HTTP),patch.object(socket.socket,"connect",side_effect=AssertionError()):
            bank._scope="actual"
            with patch.object(bank,"tx",side_effect=lambda:fixture_tx(bank)):
                check(Wire().send(bank,raw,req,t)[0]==200,"fixture")
                try:Wire().send(bank,raw,req,t)
                except Blocked:pass
                else:raise AssertionError()
            check(len(calls)==1,"single dispatch")
    print("HTTP fixture passed")
from contextlib import contextmanager
@contextmanager
def fixture_tx(bank):
    bank._scope="fixture"
    try:
        with Authority.tx(bank) as db:yield db
    finally:bank._scope="actual"
if __name__=="__main__":test()

