import sys, socket, ssl, time, http.client, os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'.private/lib'))
from h2.connection import H2Connection
from h2.events import ResponseReceived, DataReceived, StreamEnded, StreamReset, ConnectionTerminated, PingAckReceived
from hpack import NeverIndexedHeaderTuple
class Reply:
    def getheader(self,k):return self.fields.get(k.lower())
class Channel:
    def __init__(self,sock):
        self.sock=sock;self.used=False;self.h=H2Connection()
        self.h.initiate_connection();self.flush()
    def flush(self):
        data=self.h.data_to_send()
        if data:self.sock.sendall(data)
    def close(self):self.sock.close()
    def post(self,raw,secret):
        if self.used or len(raw)>65535:raise ValueError('single use')
        self.used=True
        self.h.send_headers(1,[(b':method',b'POST'),(b':authority',b'openrouter.ai'),(b':scheme',b'https'),(b':path',b'/api/v1/chat/completions'),NeverIndexedHeaderTuple(b'authorization',b'Bearer '+secret.encode()),(b'content-type',b'application/json'),(b'content-length',str(len(raw)).encode())])
        for i in range(0,len(raw),16384):self.h.send_data(1,raw[i:i+16384],end_stream=i+16384>=len(raw))
        self.flush();self.start=time.monotonic()
    def read(self,info,headers):
        reply=Reply();body=bytearray();done=False
        deadline=self.start+180;ping=self.start+5
        info.update(protocol='h2',ping_acks=0)
        while not done:
            now=time.monotonic()
            if now>=deadline:raise TimeoutError()
            if now>=ping:
                self.h.ping(os.urandom(8));self.flush();ping=now+5
            self.sock.settimeout(max(.001,min(ping,deadline)-now))
            try:data=self.sock.recv(65536)
            except TimeoutError:continue
            if not data:raise http.client.RemoteDisconnected()
            dt=round((time.monotonic()-self.start)*1000,2)
            info.setdefault('first_frame_ms',dt)
            for e in self.h.receive_data(data):
                if isinstance(e,PingAckReceived):info['ping_acks']+=1
                elif isinstance(e,ResponseReceived):
                    reply.fields={k.decode():v.decode('latin1') for k,v in e.headers}
                    reply.status=int(reply.fields[':status'])
                    info.update(http_status=reply.status,phase='body',header_ms=dt)
                    headers(reply)
                elif isinstance(e,DataReceived):
                    info.setdefault('first_data_ms',dt)
                    body.extend(e.data);self.h.acknowledge_received_data(e.flow_controlled_length,e.stream_id)
                    if len(body)>2000000:raise ValueError('response limit')
                elif isinstance(e,StreamEnded):done=True
                elif isinstance(e,(StreamReset,ConnectionTerminated)) and not done:
                    info['h2_error']=int(e.error_code);raise http.client.RemoteDisconnected()
            if not done:self.flush()
        if not hasattr(reply,'status') or len(body)!=int(reply.getheader('content-length') or len(body)):raise http.client.IncompleteRead(b'')
        info.update(phase='complete',response_bytes=len(body))
        return reply,bytes(body)
def connect():
    context=ssl.create_default_context();context.set_alpn_protocols(['h2'])
    raw=socket.create_connection(('openrouter.ai',443),timeout=10)
    try:
        raw=context.wrap_socket(raw,server_hostname='openrouter.ai')
        if raw.selected_alpn_protocol()!='h2':raise ssl.SSLError('ALPN')
        raw.setsockopt(socket.SOL_SOCKET,socket.SO_KEEPALIVE,1)
        return Channel(raw)
    except BaseException:
        raw.close();raise
