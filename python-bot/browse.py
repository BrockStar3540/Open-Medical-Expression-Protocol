"""Local, read-only medical name search. No remote API or query log."""
import argparse,sys,threading,webbrowser
from urllib.parse import urlsplit,parse_qs
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from html import escape
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from library import lookup,_rows

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def do_GET(self):
        if self.headers.get_all("Host")!=[f"127.0.0.1:{self.server.server_port}"]:return self.send_error(403)
        if len(self.path)>1800 or urlsplit(self.path).path!="/":return self.send_error(404)
        query=parse_qs(urlsplit(self.path).query).get("q",[""])[0].strip()
        try:results=lookup(query,self.server.rows) if query else []
        except ValueError:return self.send_error(400)
        rows="".join(f"<tr><td><code>{escape(ref)}</code></td><td>{escape(title)}</td><td>{escape(author)}</td></tr>" for ref,title,author in results)
        body=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>English Medical Library · OMEP</title><link rel="icon" href="data:,">
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f1f7f7;color:#0b3442;font:16px/1.6 system-ui}}
header{{background:#062835;color:white;padding:21px max(5vw,(100vw - 980px)/2);letter-spacing:.07em}}
main{{margin:5vh auto;width:min(90%,980px)}}h1{{font-size:clamp(30px,5vw,53px);line-height:1.1;letter-spacing:-.045em;margin:0}}
form{{display:flex;gap:.6rem;margin:2em 0 .75em}}input,button{{padding:.85em;border:1px solid #95b4ba;border-radius:9px;font:inherit}}
input{{flex:1;min-width:0}}button{{background:#006b60;color:white;font-weight:650;cursor:pointer}}a,code{{color:#006b60}}code{{font-weight:bold}}
table{{text-align:left;background:white;width:100%;border-collapse:collapse}}td,th{{padding:14px;border-bottom:1px solid #d6e1e4;overflow-wrap:anywhere}}
small{{color:#41636a}}@media(max-width:620px){{tr,td{{display:block}}td{{padding:.35em 1em;border:none}}tr{{border-bottom:1px solid #cad8da;padding:.7em 0}}thead{{display:none}}}}
</style><header><b>OMEP</b>　/　LOCAL REFERENCE</header><main><h1>English Medical Library</h1>
<p>Search 574,120 identifiers from 12 publishers. Results show the original name and the organization that supplied it.</p>
<form action="/"><input autofocus name="q" aria-label="Identifier or name" maxlength="160" placeholder="Try heart or HGNC:1100" required value="{escape(query)}"><button>Search</button></form>
<small>Try <a href="/?q=heart">heart</a> · <a href="/?q=CHEBI%3A7459">CHEBI:7459</a> · <a href="/?q=HGNC%3A1100">HGNC:1100</a></small>
<h2>{'Matching references' if results else 'No matching reference' if query else 'How to use results'}</h2>
{('<table><thead><tr><th>Identifier</th><th>Preferred name</th><th>Publisher</th></tr></thead><tbody>'+rows+'</tbody></table>') if rows else ''}
<p>Exact IDs and names appear first, followed by partial names, up to 20 results. Similar names can have different meanings. Verify each identifier with its publisher.</p>
<small>Reference use only. Search terms may appear in your browser history. Keep personal information out of searches.</small></main></html>""".encode()
        self.send_response(200)
        for k,v in {"Content-Type":"text/html; charset=utf-8","Content-Length":str(len(body)),"Referrer-Policy":"no-referrer","Cache-Control":"no-store",
                 "Content-Security-Policy":"default-src 'none'; style-src 'unsafe-inline'; img-src data:; form-action 'self'; base-uri 'none'; frame-ancestors 'none'"}.items():self.send_header(k,v)
        self.end_headers()
        self.wfile.write(body)

if __name__=="__main__":
    opts=argparse.ArgumentParser(description=__doc__)
    opts.add_argument("--port",type=int,default=0)
    opts.add_argument("--no-browser",action="store_true")
    args=opts.parse_args()
    with ThreadingHTTPServer(("127.0.0.1",args.port),Handler) as server:
        server.rows=list(_rows())
        url=f"http://127.0.0.1:{server.server_port}/"
        print(url,flush=True)
        if not args.no_browser:threading.Thread(target=webbrowser.open,args=(url,),daemon=True).start()
        try:server.serve_forever()
        except KeyboardInterrupt:pass
