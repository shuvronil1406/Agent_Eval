"""OpenRouter chat contract. Stage 6A has no live dispatch authority."""
import os
import re
import json
import http.client
from decimal import Decimal, InvalidOperation
from pathlib import Path
import hashlib

HOME = Path(__file__).resolve().parent
KEY_NAME = "OPENROUTER_API_KEY"
SYSTEM = ('Return exactly one JSON action, without explanation. Use {"action":"click","target":"#id"} '
          'with an available id, {"action":"wait"} or {"action":"finish"}. Follow the displayed goal.')
RATES = ("input", "output", "extra_reasoning", "cache_read", "cache_write", "request")
ERRORS = {400:"invalid_parameters",401:"authentication",402:"credit",403:"forbidden",
          408:"timeout",422:"unsupported",429:"rate_limit",502:"upstream",503:"unavailable"}


class Blocked(Exception):
    """Only constant local reason codes. Never carry provider exceptions or payloads."""


def require(valid, code):
    if not valid:
        raise Blocked(code)


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


class Credential:
    """One-way echo filter only. The original value is never retained."""
    __slots__=("present","width","digest")
    def __init__(self,local_file=None):
        from provider_auth import probe
        self.present,self.width,self.digest=probe(local_file)

    def __reduce__(self):
        raise TypeError("nonserializable filter")

    def safe(self,text):
        if re.search(r"(?i)sk-or-|bearer\s+|openrouter_api_key|authorization\s*:",text):
            return False
        n=self.width
        return not n or not any(hashlib.sha256(text[i:i+n].encode()).digest()==self.digest
                                for i in range(len(text)-n+1))

    def clean(self,text):
        return text if self.safe(text) else '[redacted]'


def registry(path=HOME/"CANDIDATE_MODEL_CONFIGURATIONS.json"):
    result = {}
    schema = json.loads((HOME/"MODEL_REGISTRY_SCHEMA.json").read_bytes())["items"]
    for item in json.loads(path.read_bytes()):
        require(set(item)==set(schema["required"]), "registry_fields")
        for name, spec in schema["properties"].items():
            v = item[name]
            types = {"string":str,"integer":int,"null":type(None),"array":list,"object":dict,"number":float}
            require(type(v) in [types[t] for t in spec["type"]], "registry_type")
            if "enum" in spec:
                require(v in spec["enum"], "registry_value")
        k = item["config_id"]
        require(k not in result and re.fullmatch(r"[A-Za-z0-9_.-]+",k), "config_id")
        require(re.fullmatch(r"[\w.-]+/[\w.-]+",item["model"]) and item["family"].strip(), "model")
        require(not re.search(r"(?i)sk-or-|bearer |password|secret|api[_-]?key",json.dumps(item)), "credential_in_registry")
        require(item["max_completion_tokens"]>0 and 0<item["timeout"]<=120 and
                0<=item["temperature"]<=2 and 0<item["top_p"]<=1, "generation_limits")
        require(item["supported"] is None or all(isinstance(x,str) for x in item["supported"]), "parameters")
        require(item["hash"] == fingerprint({n:v for n,v in item.items() if n!="hash"}), "registry_hash")
        result[k]=item
    require(result,"empty_registry")
    return result


def payload(config, obs, stream=False):
    require(config["status"] in ("mock","verified") and config["provider"] and
            config["provider_label"] and config["context"] and config["supported"], "unverified_route")
    require(config["hash"]==fingerprint({k:v for k,v in config.items() if k!="hash"}),"configuration_changed")
    require(0<config["max_completion_tokens"]<config["context"] and 0<config["timeout"]<=120,
            "generation_limits")
    require(set(obs)=={"goal","visible_state","feedback","available_elements","history"}, "observation")
    require(isinstance(obs["history"],list), "history")
    for frame in [dict((k,v) for k,v in obs.items() if k!="history"),*obs["history"]]:
        require(set(frame)=={"goal","visible_state","feedback","available_elements"} and
                all(isinstance(frame[k],str) for k in ("goal","visible_state","feedback")) and
                all(set(el)=={"id","label"} and all(isinstance(x,str) for x in el.values())
                    for el in frame["available_elements"]), "private_observation")
    params={k:config[k] for k in ("temperature","top_p","max_completion_tokens")}
    mode=config["reasoning"]
    if mode is not None:
        require(mode in ("none","low","medium","high"),"reasoning")
        params["reasoning"]={"effort":mode,"exclude":True}
    require(set(params)<=set(config["supported"]), "unsupported_parameter")
    return dict(model=config["model"], provider=dict(only=[config["provider"]],
                order=[config["provider"]],allow_fallbacks=False,require_parameters=True),
                messages=[dict(role="system",content=SYSTEM),
                          dict(role="user",content=json.dumps(obs,ensure_ascii=False,sort_keys=True))],
                stream=stream, **params)


def usage(body):
    u=body.get("usage") or {}
    require(isinstance(u,dict),"invalid_usage")
    def count(section,key):
        require(isinstance(section,dict),"invalid_usage")
        value=section.get(key)
        require(value is None or (type(value) is int and value>=0),"invalid_usage")
        return value
    inp,out,total=[count(u,k) for k in ("prompt_tokens","completion_tokens","total_tokens")]
    reason=count(u.get("completion_tokens_details") or {},"reasoning_tokens")
    cache=u.get("prompt_tokens_details") or {}
    read,write=count(cache,"cached_tokens"),count(cache,"cache_write_tokens")
    if None not in (inp,out,total):
        require(inp+out==total and (reason or 0)<=out and max(read or 0,write or 0)<=inp,"invalid_usage")
    cost=u.get("cost")
    if cost is not None:
        try:
            amount=Decimal(str(cost))
        except InvalidOperation:
            raise Blocked("invalid_cost") from None
        require(amount.is_finite() and 0<=amount<=1000000,"invalid_cost")
        cost=str(amount)
    return dict(input_tokens=inp,output_tokens=out,total_tokens=total,reasoning_tokens=reason,
                cached_tokens=read,cache_write_tokens=write,reported_usd=cost,
                measurement="native" if None not in (inp,out,total) else "unknown")


def decode(status,body,config,secret):
    require(isinstance(body,dict),"invalid_response")
    require(secret.safe(json.dumps(body,default=str,ensure_ascii=False)), "credential_echo")
    if status!=200 or "error" in body:
        code=(body.get("error") or {}).get("code",status)
        raise Blocked(ERRORS.get(code,"provider_error"))
    require(body.get("model")==config["model"],"model_mismatch")
    require(body.get("provider")==config["provider_label"],"provider_mismatch")
    require(isinstance(body.get("id"),str) and re.fullmatch(r"[\w.-]{1,180}",body["id"]), "response_id")
    choices=body.get("choices")
    require(isinstance(choices,list) and len(choices)==1,"invalid_response")
    choice=choices[0]
    require(choice.get("finish_reason") in ("stop","length") and not choice.get("error"),"incomplete")
    message=choice["message"]
    require(message.get("role")=="assistant" and not message.get("tool_calls"),"invalid_message")
    content=message.get("content")
    require(isinstance(content,str) and len(content)<=65536,"invalid_content")
    require(secret.safe(content),"credential_echo")
    try:
        parsed=json.loads(content)
    except ValueError:
        parsed=None
    require(secret.safe(json.dumps(parsed,ensure_ascii=False)),"credential_echo")
    return dict(raw_action=content,response_id=body["id"],provider=body["provider"],model=body["model"],
                completion=choice["finish_reason"],effective_reasoning=None,**usage(body))


def stream_body(response,cancel):
    result,parts,finish={},[],None
    size=0
    for line in response:
        require(not cancel.is_set(),"cancelled")
        size+=len(line)
        require(size<=2_000_000,"response_limit")
        if not line.startswith(b"data:"):
            continue
        raw=line[5:].strip()
        if raw==b"[DONE]":
            result["choices"]=[dict(message=dict(role="assistant",content="".join(parts)),finish_reason=finish)]
            return result
        chunk=json.loads(raw,parse_float=Decimal)
        if "error" in chunk:
            return chunk
        for key in ("id","model","provider","usage"):
            if chunk.get(key) is not None:
                require(key=="usage" or result.get(key,chunk[key])==chunk[key],"stream_identity")
                result[key]=chunk[key]
        for part in chunk.get("choices",[]):
            require(part.get("index",0)==0 and not part.get("error"),"stream_error")
            delta=part.get("delta") or {}
            require(not delta.get("tool_calls"),"invalid_message")
            parts.append(delta.get("content") or "")
            finish=part.get("finish_reason") or finish
    raise Blocked("interrupted")


class HTTPS:
    """Fixed origin. No redirects, fallback or automatic HTTP retries."""
    def __init__(self,secret):
        self.secret=secret
        self.connection=None

    def cancel(self):
        if self.connection:
            self.connection.close()

    def __call__(self,request,timeout,cancel,*,grant=None):
        try:
            return self._exchange(request,timeout,cancel,grant)
        except Blocked:
            raise
        except TimeoutError:
            code="timeout"
        except Exception:
            code="interrupted" if cancel.is_set() else "network"
        raise Blocked(code)

    def _exchange(self,request,timeout,cancel,grant):
        require(grant is not None and live_grant_valid(grant,request),"stage_6b_not_authorized")
        require(not cancel.is_set(),"cancelled")
        conn=http.client.HTTPSConnection("openrouter.ai",timeout=timeout)
        self.connection=conn
        try:
            conn.request("POST","/api/v1/chat/completions",json.dumps(request).encode(),{"Content-Type":"application/json"})
            response=conn.getresponse()
            if response.status!=200:
                failure={"error":{"code":response.status}}
                try:
                    raw=response.read(2_000_001)
                    if len(raw)<=2_000_000:
                        data=json.loads(raw,parse_float=Decimal)
                        if isinstance(data,dict):
                            failure.update({k:data[k] for k in ("id","usage") if k in data})
                except (ValueError,RecursionError):
                    pass
                return response.status,failure
            if request["stream"]:
                return response.status,stream_body(response,cancel)
            raw=response.read(2_000_001)
            require(len(raw)<=2_000_000,"response_limit")
            return response.status,json.loads(raw,parse_float=Decimal)
        finally:
            conn.close()
            self.connection=None


def live_grant_valid(grant,request):
    return False

