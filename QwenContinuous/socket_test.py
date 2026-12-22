from coordinator import *
import socket,http.client
def exchange(i):
    left,right=socket.socketpair()
    conn=http.client.HTTPConnection('localhost',timeout=1)
    conn.sock=left;left.settimeout(1);conn.auto_open=0
    w=Wire();w.conn=conn;w.turn=type('Local',(),dict(headers=lambda self,r:None))()
    raw=json.dumps({'worker':i}).encode()
    def peer():
        with right:
            data=b''
            while not data.endswith(raw):data+=right.recv(4096)
            assert data.count(b'POST ')==1 and data.split(b'\r\n\r\n')[1]==raw
            if i:
                time.sleep(.3)
                right.sendall(b'HTTP/1.1 200 OK\r\nConnection: close\r\nContent-Length: '+str(len(raw)).encode()+b'\r\n\r\n'+raw)
    worker=threading.Thread(target=peer);worker.start()
    try:
        w.post(conn,raw,'fixture-only');w.telemetry={'sent_at':time.time()}
        try:
            code,r,_=w.receive(conn,'fixture-only')
            assert i and code==200 and r['worker']==i and w.telemetry['header_ms']>=250
        except http.client.RemoteDisconnected:assert not i
    finally:
        worker.join(2);w.close()
    assert not worker.is_alive() and not w.conn
    return i
with ThreadPoolExecutor(5) as pool:assert list(pool.map(exchange,range(5)))==list(range(5))
save('TRANSPORT.json',dict(simulated=True,connections=5,delayed=4,remote_close=1,repeat_posts=0,isolated=True,closed=True))
