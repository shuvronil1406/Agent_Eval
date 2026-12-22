import socket,ssl,time,urllib.request
print('proxy configured',any(k in urllib.request.getproxies() for k in ('http','https','all')))
ctx=ssl.create_default_context();ctx.set_alpn_protocols(['h2','http/1.1'])
for i in range(2):
    try:
        start=time.monotonic()
        with socket.create_connection(('openrouter.ai',443),10) as raw,ctx.wrap_socket(raw,server_hostname='openrouter.ai') as s:
            print(s.version(),s.selected_alpn_protocol(),round(time.monotonic()-start,2))
    except Exception as e:print(type(e).__name__)
