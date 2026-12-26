"""Safe provider errors and per-session, user-initiated retries."""
import json
import random
import time
from email.utils import parsedate_to_datetime
from http.client import HTTPException

MESSAGES = {
    'rate':'Groq is temporarily rate-limited.',
    'auth':'Groq authentication failed. Check the local configuration.',
    'permission':'Groq access was denied. Check model permissions.',
    'server':'Groq reported a temporary service error.',
    'timeout':'Groq request timeout.',
    'network':'Could not connect to Groq. Check the connection.',
    'invalid':'Groq returned an invalid model response.',
    'json':'Groq returned malformed JSON.',
    'empty':'Groq returned an empty response.',
    'request':'Groq could not accept the request.',
    'offline':'Groq is not configured.',
}


def retry_seconds(header):
    if not isinstance(header,str):
        return 0
    try:
        if header.strip().isdigit():
            return int(header)
        return max(0,parsedate_to_datetime(header).timestamp()-time.time())
    except (ValueError,TypeError,OverflowError,OSError):
        return 0


def failure(code,delay=0):
    from hybrid import Unavailable
    exc=Unavailable(MESSAGES[code])
    exc.code,exc.delay=code,delay
    return exc


class Gate:
    def __init__(self,call,state):
        self.call,self.state,self.problem=call,state,None

    def __call__(self,prompt,data):
        from hybrid import Unavailable
        if self.problem:
            raise self.problem
        if self.state.get('until',0)>time.time():
            self.problem=failure(self.state['code'])
            raise self.problem
        try:
            if not self.call:
                raise failure('offline')
            result=self.call(prompt,data)
            if (not isinstance(result,dict) or not result or
                    prompt.startswith('You are a helpful teacher') and not (isinstance(result.get('answer'),str) or result.get('unavailable') is True) or
                    prompt.startswith('Route the question') and not isinstance(result.get('intent'),str)):
                raise failure('invalid')
            self.state.clear()
            return result
        except Unavailable as exc:
            code=getattr(exc,'code','rate' if 'rate limit' in str(exc).lower() else 'server')
            self.problem=failure(code,getattr(exc,'delay',0))
        except TimeoutError:
            self.problem=failure('timeout')
        except (HTTPException,OSError):
            self.problem=failure('network')
        except json.JSONDecodeError:
            self.problem=failure('json')
        except (TypeError,ValueError,IndexError,KeyError,AttributeError):
            self.problem=failure('invalid')
        code=self.problem.code
        if code in ('rate','server') or self.problem.delay:
            count=min(6,self.state.get('count',0)+1)
            wait=max(self.problem.delay,min(60,2**count+random.uniform(0,1)))
            self.state.update(code=code,count=count,until=time.time()+wait)
        raise self.problem

    def finish(self,q,out):
        out['question']=q
        if not self.problem:
            return out
        code=self.problem.code
        msg=str(self.problem)+' Conversational assistance is unavailable. Verified Night Owl questions still work locally.'
        if 'claims' in out:
            out['notice']=msg+' Showing verified calculations only.' if out.get('facts') else msg+' '+out.get('notice','')
        else:
            retry=code in ('rate','timeout','server','network','json','empty','invalid')
            out.update(error=msg+(' Please retry later.' if retry else ''),retry=retry,
                       retry_at=self.state.get('until',0),failure=code)
        return out
