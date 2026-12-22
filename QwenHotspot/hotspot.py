from coordinator import *
import ssl,socket,urllib.request,http.client
out=dict(environment='mobile hotspot reported by operator',proxy=any(k in urllib.request.getproxies() for k in ['http','https','all']),winhttp='direct',user_proxy=False,pac=False,checks=[])
for i in range(3):
    x={};out['checks'].append(x)
    try:
        t=time.monotonic()
        x['dns']=bool(socket.getaddrinfo('openrouter.ai',443));x['dns_ms']=round((time.monotonic()-t)*1000)
        ctx=ssl.create_default_context();ctx.set_alpn_protocols(['h2'])
        with socket.create_connection(('openrouter.ai',443),10) as conn,ctx.wrap_socket(conn,server_hostname='openrouter.ai') as tls:
            x.update(protocol=tls.selected_alpn_protocol(),tls=tls.version(),handshake_ms=round((time.monotonic()-t)*1000))
        t=time.monotonic()
        meta,room=provider.acquire(tuple(provider.paths) if i==0 else ['endpoint'],phase='hotspot')
        x.update(metadata_ms=round((time.monotonic()-t)*1000),route=meta['routes'][0]['tag'],authenticated=meta.get('key_checked'),credit_checked=meta.get('credit_sufficient'))
    except Exception as e:x['error']=type(e).__name__
save('HOTSPOT.json',out);print(out)
