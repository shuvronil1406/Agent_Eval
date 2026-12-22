import os,sys,secrets,pickle,json,threading,subprocess,unittest,http.client,zipfile,hashlib
from transport import Credential,KEY_NAME,HTTPS,Blocked,HOME
from console import server

class Isolation(unittest.TestCase):
    def setUp(self):
        self.value=secrets.token_hex(30)
        os.environ[KEY_NAME]=self.value
        self.f=Credential()

    def test_snapshot(self):
        with zipfile.ZipFile(HOME/'accepted-6A.1.0.zip') as z:
            data=z.read('Stage6A/INTEGRATION_SOURCE_MANIFEST.json')
            self.assertEqual(hashlib.sha256(data).hexdigest(),'b919e79be2bd4f79c901014e5cfd93b828b7aead83f26502da25bcfa52fad68a')
            self.assertEqual(len(z.namelist()),24)
            for k,h in json.loads(data)['files'].items():
                self.assertFalse(k.endswith('/.env'))
                self.assertEqual(hashlib.sha256(z.read(k)).hexdigest(),h)

    def test_capabilities(self):
        self.assertFalse(hasattr(self.f,"headers"))
        self.assertTrue(self.f.present)
        self.assertEqual(self.f.clean("echo "+self.value),"[redacted]")
        with self.assertRaises(TypeError):pickle.dumps(self.f)
        subprocess.run([sys.executable,"-c","import os,sys;sys.exit('OPENROUTER_API_KEY' in os.environ)"],check=True)
        with self.assertRaises(Blocked) as cm:
            HTTPS(self.f)({},1,threading.Event(),grant=self.value)
        self.assertEqual(str(cm.exception),"stage_6b_not_authorized")

    def test_http_sse(self):
        srv=server(self.f,0)
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        try:
            self.assertNotIn(self.f,vars(srv.panel).values())
            self.assertFalse(hasattr(srv.panel,'secret'))
            self.assertTrue(srv.panel.state()['configured'])
            for path in ('/','/profiles','/provider-state','/stream'):
                c=http.client.HTTPConnection('127.0.0.1',srv.server_port,timeout=4)
                c.request('GET',path)
                r=c.getresponse()
                self.assertEqual(r.status,200)
                raw=r.readline()+r.readline() if path=='/stream' else r.read()
                self.assertNotIn(self.value.encode(),raw)
                self.assertNotIn(b'Bearer ',raw)
                r.close()
                c.close()
        finally:
            srv.shutdown()
            srv.server_close()
