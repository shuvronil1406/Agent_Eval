from channel import *
from h2.config import H2Configuration
from h2.events import StreamEnded,DataReceived
from concurrent.futures import ThreadPoolExecutor
import threading,json
def test(i):
    left,right=socket.socketpair()
    channel=Channel(left);info={};raw=b'{"input":"test"}'
    def peer():
        with right:
            h=H2Connection(config=H2Configuration(client_side=False))
            h.initiate_connection();right.sendall(h.data_to_send())
            request=b'';end=None
            while end is None:
                for e in h.receive_data(right.recv(65536)):
                    if isinstance(e,DataReceived):request+=e.data
                    if isinstance(e,StreamEnded):end=time.monotonic()+[0,0,16,31,1][i]
            assert request==raw
            def finish():
                right.shutdown(socket.SHUT_WR);right.settimeout(2)
                while right.recv(65536):pass
            if i==0:return finish()
            if i==1:h.send_headers(1,[(b':status',b'200')])
            if i==1:
                h.send_data(1,b'{"incomplete":');right.sendall(h.data_to_send());return finish()
            right.settimeout(.1)
            while time.monotonic()<end:
                try:h.receive_data(right.recv(65536))
                except TimeoutError:pass
                wire=h.data_to_send()
                if wire:right.sendall(wire)
            h.send_headers(1,[(b":status",b"200")]);h.send_data(1,json.dumps([i]).encode(),end_stream=True);right.sendall(h.data_to_send());finish()
    t=threading.Thread(target=peer,daemon=True);t.start()
    try:
        channel.post(raw,'mock')
        try:channel.post(raw,'mock')
        except ValueError:pass
        else:raise AssertionError
        try:
            r,data=channel.read(info,lambda r:None)
            assert i>=2 and json.loads(data)==[i]
            if i in (2,3):assert info['first_data_ms']>=[16000,31000][i-2] and info['ping_acks']>=3
        except http.client.RemoteDisconnected:assert i in (0,1) and ('http_status' in info)==bool(i)
    finally:channel.close();t.join(2);assert not t.is_alive()
    return info
with ThreadPoolExecutor(5) as pool:out=list(pool.map(test,range(5)))
Path('TRANSPORT.json').write_text(json.dumps(dict(simulated=True,tests=out),indent=2))
