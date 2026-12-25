"""Synthetic-only acceptance for the optional H441 facing spread projection."""
import ast
import copy
import hashlib
import io
import json
from html.parser import HTMLParser
import shutil
import sqlite3
import subprocess
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import patch

class _SingleInlineScript(HTMLParser):
    """Select one actual inline script from the generated fixture HTML.

    This is a test extractor, not a sanitizer. HTML tag names are parsed
    case-insensitively and script CDATA stays verbatim for native Node.
    """
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.active = None
        self.scripts = []

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            if self.active is not None or attrs:
                raise ValueError("expected a plain inline script")
            self.active = []

    def handle_startendtag(self, tag, attrs):
        if tag == "script":
            raise ValueError("script must have a closing tag")

    def handle_data(self, data):
        if self.active is not None:
            self.active.append(data)

    def handle_endtag(self, tag):
        if tag == "script":
            if self.active is None:
                raise ValueError("unmatched script closing tag")
            self.scripts.append("".join(self.active))
            self.active = None


def extract_inline_script(html):
    parser = _SingleInlineScript()
    parser.feed(html)
    parser.close()
    if parser.active is not None or len(parser.scripts) != 1:
        raise ValueError("expected exactly one complete inline script")
    return parser.scripts[0]


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from colocation_spread import (SpreadHold, page_key, plan_spreads, read_snapshot,
                               pwg_reverse_spans, spread_payload, plain_rendered_text)

# Exact generator source is loaded with only external renderer/scan helpers
# mocked. Tests never open a real database or dictionary or invoke a browser.
def load_generator():
    import importlib.util
    fake_scan = types.ModuleType("scan_resolver")
    fake_scan.scan_url = lambda d, p, v: "https://example.invalid/fixture"
    fake_trans = types.ModuleType("transliterate")
    fake_trans.from_slp1_out = lambda w, out: w
    spec = importlib.util.spec_from_file_location("fixture_generator",ROOT/"scripts"/"build_colocation_page.py")
    mod = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {"scan_resolver": fake_scan, "transliterate":fake_trans}):
        spec.loader.exec_module(mod)
    return mod


SCHEMA = """CREATE TABLE sources(dict TEXT PRIMARY KEY, edition TEXT,csl_orig_commit TEXT);
CREATE TABLE entries(dict TEXT,L TEXT,slp1_key TEXT,pc_raw TEXT,vol INTEGER,page INTEGER,col TEXT,body TEXT,UNIQUE(dict,L));"""
def fixture(dict_code="pwg"):
    db=sqlite3.connect(":memory:")
    db.row_factory=sqlite3.Row
    db.executescript(SCHEMA)
    db.execute("INSERT INTO sources VALUES(?,?,?)",(dict_code,"invented-edition","fixture-source"))
    if dict_code=="pwg":
        rows=[("1","same","1-0001",1,1,None),
              ("2","same","1-0003",1,3,None),
              ("3","third","1-0005",1,5,None),
              ("4","later","1-0007",1,7,None),
              ("5","other-volume","2-0001",2,1,None)]
    else:
        rows=[("1","same","701,1",None,701,"1"),("2","same","702,1",None,702,"1")]
    for rid,word,pc,v,p,c in rows:
        db.execute("INSERT INTO entries VALUES(?,?,?,?,?,?,?,?)",
                   (dict_code,rid,word,pc,v,p,c,"<p>Full article "+rid+" <b>body</b></p>"))
    return db


REVERSE = (
    "L_id\theadword\thomonym\tvolume\tstart_column\tpage\tall_columns\tall_pages\n"
    "L1\tsame\t1\t1\t1-0001\t1-p0001\t1-0001,1-0003,1-0005\t1-p0001,1-p0002,1-p0003\n"
    "L2\tsame\t2\t1\t1-0003\t1-p0002\t1-0003\t1-p0002\n"
    "L3\tthird\t\t1\t1-0005\t1-p0003\t1-0005\t1-p0003\n"
    "L4\tlater\t\t1\t1-0007\t1-p0004\t1-0007,1-0009\t1-p0004,1-p0005\n"
    "L5\tother-volume\t\t2\t2-0001\t2-p0001\t2-0001\t2-p0001\n"
).encode("utf-8")

def page(v,p,side,scan=False):
    r={"vol":v,"page":p,"side":side}
    if scan:
        r.update(scan_url="https://sanskrit-lexicon.uni-koeln.de/fixture-"+str(p),
                 scan_evidence="fixture exact scan receipt",scan_for=page_key(v,p))
    return r

def build_spec(db,d="pwg",reverse=REVERSE):
    rows,digest=read_snapshot(db,d)
    source=db.execute("SELECT edition,csl_orig_commit FROM sources WHERE dict=?",(d,)).fetchone()
    spec={"edition":"invented-edition","source":"fixture-source","record_sha256":digest,
          "page_evidence":"fixture checked sides", "span_evidence":"fixture checked spans", "span_coverage":"verified_complete"}
    if d=="pwg":
        spec.update(reverse_sha256=hashlib.sha256(reverse).hexdigest(),pages=[
            page(1,1,"single"),page(1,2,"left",True),page(1,3,"right",True),
            page(1,4,"left"),page(1,5,"right"),page(1,6,"unknown"),
            page(1,7,"right"),page(2,1,"right")])
    else:
        spec.update(pages=[page(None,701,"left",True),page(None,702,"right")],
                    occupied={"1":["p0701"],"2":["p0702"]})
    return rows,source,spec

class SpreadTests(unittest.TestCase):
    def setUp(self):
        self.db=fixture()
        self.addCleanup(self.db.close)
        self.records,self.source,self.spec=build_spec(self.db)

    def plan(self,reverse=REVERSE,spec=None):
        return plan_spreads("pwg",self.records,self.source,self.spec["record_sha256"],
                            self.spec if spec is None else spec,reverse_bytes=reverse)

    def test_two_verified_facing_pages_and_continuations(self):
        result=self.plan()
        self.assertEqual([(p["pages"][0]["page"],p["pages"][1]["page"]) for p in result["pairs"]],[(2,3),(4,5)])
        a,b=result["pairs"]
        self.assertEqual([r["L"] for r in a["records"]],["1","2","3"])
        self.assertEqual([r["L"] for r in b["records"]],["4"])
        self.assertEqual((a["prev"],a["next"],b["prev"],b["next"]),(None,1,0,None))
        self.assertEqual(a["records"][0]["occupied"],["1-p0001","1-p0002","1-p0003"])
        self.assertEqual(a["coverage"],"complete")
        self.assertNotIn("1-p0001",result["index"])
        self.assertNotIn("1-p0006",result["index"])
        self.assertNotIn("2-p0001",result["index"])

    def test_actual_full_rendered_text_once_and_exact_links_only(self):
        self.spec["article_links"]={"2":{"url":"https://sanskrit-lexicon.uni-koeln.de/fixture-L2","evidence":"fixture exact record","dict":"pwg","edition":"invented-edition","L":"2","source":"fixture-source"},
                                    "3":{"url":"javascript:alert(1)","evidence":"bad"}}
        plan=self.plan()
        p=spread_payload(self.db,"pwg",plan,plan["pairs"][0],lambda d,b:b)
        self.assertEqual([r["text"] for r in p["records"]],["Full article 1 body","Full article 2 body","Full article 3 body"])
        self.assertEqual(p["records"][0]["occupied"],["1-p0002","1-p0003"])
        self.assertIsNone(p["records"][0]["exact_link"])
        self.assertTrue(p["records"][1]["exact_link"].endswith("L2"))
        self.assertIsNone(p["records"][2]["exact_link"])
        self.assertEqual(len([r for r in p["records"] if r["slp1"]=="same"]),2)
        self.assertEqual(p["coverage"],"complete")
        self.assertEqual(p["record_sha256"],self.spec["record_sha256"])
        self.assertEqual(len([p for p in p["pages"] if p["scan"]]),2)

    def test_missing_record_extent_never_complete(self):
        rev=b"\n".join(REVERSE.splitlines()[:-1])+b"\n"
        s=copy.deepcopy(self.spec);s["reverse_sha256"]=hashlib.sha256(rev).hexdigest()
        plan=self.plan(rev,s)
        self.assertEqual(plan["unknown_records"],1)
        self.assertTrue(all(p["coverage"]=="known-only" for p in plan["pairs"]))
        s=copy.deepcopy(self.spec);s.pop("span_coverage")
        self.assertTrue(all(p["coverage"]=="known-only" for p in self.plan(spec=s)["pairs"]))

    def test_wrong_source_and_stale_span_fingerprint_refuse(self):
        for field,val in (("source","old"),("record_sha256","0"*64),("edition","wrong"),
                          ("reverse_sha256","0"*64),("page_evidence","")):
            s=copy.deepcopy(self.spec);s[field]=val
            with self.subTest(field=field),self.assertRaises(SpreadHold): self.plan(spec=s)

    def test_reverse_contract_mismatch_and_duplicate(self):
        for bad in (REVERSE.replace(b"1-p0001,1-p0002,1-p0003",b"1-p0001,1-p0003"),
                    REVERSE+REVERSE.splitlines()[1]+b"\n"):
            with self.assertRaises(SpreadHold):pwg_reverse_spans(bad.decode())
        s=copy.deepcopy(self.spec);s["pages"].append(copy.deepcopy(s["pages"][0]))
        with self.assertRaises(SpreadHold):self.plan(spec=s)

    def test_unknown_side_gap_and_unverified_scan(self):
        s=copy.deepcopy(self.spec);s["pages"][2]["side"]="unknown"
        s["pages"][3]["scan_url"]="https://sanskrit-lexicon.uni-koeln.de/no-receipt"
        plan=self.plan(spec=s)
        self.assertEqual(len(plan["pairs"]),1)
        self.assertEqual(plan["pairs"][0]["pages"][0]["page"],4)
        self.assertIsNone(plan["pairs"][0]["pages"][0]["scan"])
        self.assertIsNone(plan["pairs"][0]["prev"])

    def test_repeated_scan_url_within_spread_suppresses_both_not_articles(self):
        s=copy.deepcopy(self.spec)
        s["pages"][2]["scan_url"]=s["pages"][1]["scan_url"]
        # Both rows still assert separate exact page identities and evidence.
        plan=self.plan(spec=s)
        a,b=plan["pairs"]
        self.assertEqual([p["key"] for p in a["pages"]],["1-p0002","1-p0003"])
        self.assertEqual([p["scan"] for p in a["pages"]],[None,None])
        self.assertEqual([r["L"] for r in a["records"]],["1","2","3"])
        self.assertEqual([r["L"] for r in b["records"]],["4"])
        self.assertEqual((a["prev"],a["next"],b["prev"],b["next"]),(None,1,0,None))
        result=spread_payload(self.db,"pwg",plan,a,lambda d,b:b)
        self.assertEqual([p["scan"] for p in result["pages"]],[None,None])
        self.assertEqual([r["text"] for r in result["records"]],
                         ["Full article 1 body","Full article 2 body","Full article 3 body"])
        self.assertEqual(result["coverage"],"complete") # article coverage, not scan coverage

    def test_repeated_scan_url_cross_pair_and_unpaired_volume_suppressed(self):
        for target in (3,7):
            with self.subTest(target=target):
                s=copy.deepcopy(self.spec)
                s["pages"][3]=page(1,4,"left",True)
                s["pages"][4]=page(1,5,"right",True)
                p=s["pages"][target]
                p.update(scan_url=s["pages"][1]["scan_url"],
                         scan_evidence="fixture exact scan receipt",
                         scan_for=page_key(p["vol"],p["page"]))
                plan=self.plan(spec=s)
                a,b=plan["pairs"]
                self.assertEqual([p["key"] for p in a["pages"]],["1-p0002","1-p0003"])
                self.assertEqual([p["key"] for p in b["pages"]],["1-p0004","1-p0005"])
                self.assertIsNone(a["pages"][0]["scan"])
                self.assertEqual(a["pages"][1]["scan"],s["pages"][2]["scan_url"])
                self.assertEqual(b["pages"][0]["scan"],None if target==3 else s["pages"][3]["scan_url"])
                self.assertEqual(b["pages"][1]["scan"],s["pages"][4]["scan_url"])
                self.assertEqual([r["L"] for r in a["records"]],["1","2","3"])
                self.assertEqual([r["L"] for r in b["records"]],["4"])
                self.assertEqual((a["prev"],a["next"],b["prev"],b["next"]),(None,1,0,None))

    def test_distinct_verified_scans_and_unverified_hint_do_not_alias(self):
        s=copy.deepcopy(self.spec)
        s["pages"][3]=page(1,4,"left",True)
        s["pages"][4]=page(1,5,"right",True)
        plan=self.plan(spec=s)
        self.assertEqual([p["scan"] for pair in plan["pairs"] for p in pair["pages"]],
                         [s["pages"][k]["scan_url"] for k in (1,2,3,4)])
        # An unbound hint is not a second independently asserted owner.
        s["pages"][2]["scan_url"]=s["pages"][1]["scan_url"]
        s["pages"][2]["scan_for"]="1-p0002"
        a=self.plan(spec=s)["pairs"][0]
        self.assertEqual([p["scan"] for p in a["pages"]],[s["pages"][1]["scan_url"],None])

    def test_MW_AP90_use_actual_page_not_pwg_floor(self):
        for d in ("mw","ap90"):
            db=fixture(d)
            try:
                r,source,s=build_spec(db,d)
                p=plan_spreads(d,r,source,s["record_sha256"],s)
                self.assertEqual([x["page"] for x in p["pairs"][0]["pages"]],[701,702])
                self.assertEqual([x["L"] for x in p["pairs"][0]["records"]],["1","2"])
            finally:db.close()

    def test_db_digest_changes_on_body_and_unrendered_is_hold(self):
        self.db.execute("UPDATE entries SET body='changed' WHERE L='1'")
        rows,digest=read_snapshot(self.db,"pwg")
        with self.assertRaises(SpreadHold):
            plan_spreads("pwg",rows,self.source,digest,self.spec,reverse_bytes=REVERSE)
        plan=self.plan()
        with self.assertRaises(SpreadHold):
            spread_payload(self.db,"pwg",plan,plan["pairs"][0],lambda d,b:b)
        # Preserve the distinct original renderer-failure control on the
        # unchanged, approved generation. Missing render is known-only.
        self.db.execute("UPDATE entries SET body='<p>Full article 1 <b>body</b></p>' WHERE L='1'")
        result=spread_payload(self.db,"pwg",plan,plan["pairs"][0],lambda d,b:"" if "Full article 1" in b else b)
        self.assertEqual((result["coverage"],result["unrendered"]),("known-only",1))
        self.assertEqual(plain_rendered_text("<p>abc <b>def</b></p><p>xyz</p>").split(),["abc","def","xyz"])

    def test_nonempty_body_identity_and_other_record_generation_drift_hold(self):
        for sql in (
            "UPDATE entries SET body='<p>nonempty new fixture body</p>' WHERE L='1'",
            "UPDATE entries SET slp1_key='new-headword', body='<p>new identity body</p>' WHERE L='2'",
            "UPDATE entries SET page=3 WHERE L='5'",
            "DELETE FROM entries WHERE L='1'",
            "UPDATE sources SET edition='new-edition' WHERE dict='pwg'",
            "UPDATE sources SET csl_orig_commit='new-source' WHERE dict='pwg'",
        ):
            db=fixture()
            try:
                records,source,spec=build_spec(db)
                plan=plan_spreads("pwg",records,source,spec["record_sha256"],spec,reverse_bytes=REVERSE)
                self.assertEqual(plan["pairs"][0]["coverage"],"complete")
                db.execute(sql)
                with self.subTest(sql=sql),self.assertRaises(SpreadHold):
                    spread_payload(db,"pwg",plan,plan["pairs"][0],lambda d,b:b)
            finally:db.close()

    def test_adapter_snapshot_fence_and_postplan_other_record_change_hold(self):
        g=load_generator(); data=g.build_dict(self.db,"pwg");before=copy.deepcopy(data)
        class Sink(io.StringIO):
            def close(self): pass
        sinks={};changed=[]
        def fake_open(path,*a,**k):
            sinks[str(path)]=Sink();return sinks[str(path)]
        def render(d,b):
            if not changed:
                # L5 is in neither facing pair. Per-pair row checks alone
                # cannot find this stale full-frame generation.
                self.db.execute("UPDATE entries SET body='nonempty new other-volume fixture' WHERE L='5'")
                changed.append(True)
            return b
        with patch.object(g.io,"open",fake_open),self.assertRaisesRegex(SpreadHold,"generation changed"):
            g.add_spread_projection(self.db,"fixture-out","pwg",data,self.spec,REVERSE,render)
        self.assertEqual(data,before)
        self.assertTrue(changed)
        self.assertTrue(self.db.in_transaction) # caller-owned transaction untouched

    def test_adapter_base_page_drift_and_own_read_snapshot(self):
        g=load_generator();self.db.commit()
        data=g.build_dict(self.db,"pwg")
        class Sink(io.StringIO):
            def close(self): pass
        snapshots=[]
        def fake_open(*a,**k):return Sink()
        def render(d,b):
            snapshots.append(self.db.in_transaction)
            return b
        with patch.object(g.io,"open",fake_open):
            meta=g.add_spread_projection(self.db,"fixture-out","pwg",data,self.spec,REVERSE,render)
        self.assertEqual(meta["status"],"available")
        self.assertTrue(snapshots and all(snapshots))
        self.assertFalse(self.db.in_transaction)
        self.db.execute("UPDATE entries SET slp1_key='changed' WHERE L='2'")
        self.db.commit()
        with patch.object(g.io,"open",lambda *a,**k:self.fail("must not write stale assets")),self.assertRaisesRegex(SpreadHold,"base page projection changed"):
            g.add_spread_projection(self.db,"fixture-out","pwg",data,self.spec,REVERSE,render)
        self.assertFalse(self.db.in_transaction)

    def test_existing_generator_optional_projection_with_synthetic_writer(self):
        g=load_generator()
        data=g.build_dict(self.db,"pwg")
        before=copy.deepcopy(data)
        class Sink(io.StringIO):
            def close(self): pass
        sinks={}
        def fake_open(path,*a,**k):
            sinks[str(path)]=Sink()
            return sinks[str(path)]
        with patch.object(g.io,"open",fake_open):
            meta=g.add_spread_projection(self.db,"fixture-out","pwg",data,self.spec,REVERSE,lambda d,b:b)
        self.assertEqual(data,before)
        self.assertEqual(meta["index"]["1-0003"],0)
        self.assertEqual(meta["page_index"]["1-p0003"],0)
        self.assertEqual(meta["meta"]["0"]["record_sha256"],self.spec["record_sha256"])
        self.assertEqual(len(sinks),2)
        text=sinks[next(k for k in sinks if k.startswith("fixture-out/data/pwg-spread-0-"))].getvalue()
        p=json.loads(text.split("=",2)[-1][:-2])
        self.assertEqual([r["L"] for r in p["records"]],["1","2","3"])
        self.assertIn("Full article 1 body",text)

    def test_template_and_committed_artifact_sync_security(self):
        s=(ROOT/"scripts"/"build_colocation_page.py").read_text()
        tree=ast.parse(s)
        template=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and
                      any(isinstance(x,ast.Name) and x.id=="INDEX_HTML" for x in n.targets))
        html=(ROOT/"colocation"/"index.html").read_text()
        self.assertEqual(html,template.replace("__DICTS__",json.dumps(["pwg","mw","ap90"]))
            .replace("__LABELS__",json.dumps({"pwg":"PWG (Böhtlingk–Roth)","mw":"Monier-Williams","ap90":"Apte 1890"})))
        self.assertIn("esc(lemmaHref(cur,w.slp1,c.c))",html)
        self.assertIn(".spread-selected{background:#fff4b8",html)
        self.assertIn("r.text||'Article text unavailable",html)
        self.assertNotIn("innerHTML=r.text",html)
        script=extract_inline_script(html)
        # Mixed/uppercase HTML tags are real script tags, not a regex
        # mismatch. Preserve source bytes; refuse ambiguous or external
        # script containers instead of concatenating executable fragments.
        self.assertEqual(extract_inline_script("<ScRiPt>const x = '&amp;';</sCrIpT>"),
                         "const x = '&amp;';")
        self.assertEqual(extract_inline_script("<!-- <script>ignored</script> -->"
                                               "<SCRIPT>const y = 1;</SCRIPT>"),
                         "const y = 1;")
        for bad in ("<script>one</script><SCRIPT>two</SCRIPT>",
                    "<script src='external.js'></script>",
                    "<script>unterminated", "<SCRIPT/>", "</script>"):
            with self.subTest(script_fixture=bad), self.assertRaises(ValueError):
                extract_inline_script(bad)
        node=shutil.which("node")
        self.assertIsNotNone(node,"Node required for synthetic UI syntax")
        p=subprocess.run([node,"--check"],input=script,text=True,capture_output=True)
        self.assertEqual(p.returncode,0,p.stderr)

    def test_synthetic_UI_full_text_selection_and_keyboard_boundaries(self):
        html=(ROOT/"colocation"/"index.html").read_text()
        script=extract_inline_script(html)
        harness=r"""
const assert=require('assert');
class E {
 constructor(tag){this.tagName=tag.toUpperCase();this.children=[];this.className='';this.disabled=false;this.val='';this.attrs={};this._text='';this._html='';this.classList={toggle:()=>{}};}
 appendChild(e){e.parentNode=this;this.children.push(e);return e;}
 insertBefore(e,b){e.parentNode=this;const i=this.children.indexOf(b);this.children.splice(i<0?0:i,0,e);}
 get firstChild(){return this.children[0]||null;}
 set textContent(x){this._text=String(x);this._html='';this.children=[];}
 get textContent(){return this._text+this.children.map(x=>x.textContent).join(' ');}
 set innerHTML(x){this._html=String(x);this._text='';this.children=[];}
 get innerHTML(){return this._html;}
 setAttribute(k,v){this.attrs[k]=String(v);}
 getAttribute(k){return this.attrs[k];}
 querySelectorAll(sel){const all=[];for(const child of this.children){if(sel==='button'?child.tagName==='BUTTON':child.className.split(' ').includes(sel.slice(1)))all.push(child);all.push(...child.querySelectorAll(sel));}return all;}
 querySelector(sel){return this.querySelectorAll(sel)[0]||null;}
 scrollIntoView(){}
 click(){if(!this.disabled&&this.onclick)this.onclick();}
 get value(){return this.val;}
}
const ids={};for(const k of ['tabs','prev','next','jump','q','leaf','where','spread-mode'])ids[k]=new E(k==='prev'||k==='next'||k==='spread-mode'?'button':'div');
const parent=new E('main');parent.appendChild(ids.leaf);
const handlers={},window={},document={head:new E('head'),getElementById:k=>ids[k],createElement:t=>new E(t),querySelector:()=>null,addEventListener:(name,fn)=>{handlers[name]=fn;}};
window.addEventListener=(name,fn)=>{handlers[name]=fn;};
const location={hash:'#pwg/1-0003?w=same'},history={replaceState:(a,b,h)=>{location.hash=h;}};
const pages=(n)=>[{key:'1-p000'+n,side:'left',scan:'https://sanskrit-lexicon.uni-koeln.de/fixture'},{key:'1-p000'+(n+1),side:'right',scan:null}];
const rec=(L,body)=>({L,slp1:'same',text:body,start:'1-p0001',occupied:['1-p0002'],exact_link:null});
const tokens=['a'.repeat(64),'b'.repeat(64)],generation='c'.repeat(64);
const payload=(id,previous,next,n)=>({id,dict:'pwg',token:tokens[id],edition:'fixture',source:'pinned',record_sha256:generation,index_complete:true,pages:pages(n),records:[rec('1','FULL article one'),rec('2','<img src=x onerror=bad> full article two')],coverage:'complete',unknown_records:0,unrendered:0,prev:previous,next});
window.COLOC_DATA={pwg:{leaves:[{p:'1·leaf 2',cols:[{c:'1-0003',side:'L',scan:null,words:[{slp1:'same',iast:'same'}]}]},{p:'1·leaf 4',cols:[{c:'1-0007',side:'L',scan:null,words:[]}]}],index:{'1-0003':0,'1-0007':1},spread:{status:'available',index:{'1-0003':0,'1-0007':1},page_index:{'1-p0002':0,'1-p0003':0,'1-p0004':1,'1-p0005':1},meta:{'0':{pages:['1-p0002','1-p0003'],anchor:0,prev:null,next:1,token:tokens[0],edition:'fixture',source:'pinned',record_sha256:generation},'1':{pages:['1-p0004','1-p0005'],anchor:1,prev:0,next:null,token:tokens[1],edition:'fixture',source:'pinned',record_sha256:generation}}}}};
window.COLOC_SPREAD={};window.COLOC_SPREAD['pwg:0:'+tokens[0]]=payload(0,null,1,2);window.COLOC_SPREAD['pwg:1:'+tokens[1]]=payload(1,0,null,4);
"""
        verify=r"""
assert.equal(mode,'page');
ids['spread-mode'].click();
assert.equal(mode,'spread');assert.equal(spreadCurrent,0);assert(ids.prev.disabled);assert(!ids.next.disabled);
assert.equal(ids.leaf.querySelectorAll('.spread-article').length,2);
assert(ids.leaf.textContent.includes('FULL article one'));
assert(ids.leaf.textContent.includes('<img src=x onerror=bad> full article two'));
assert.equal(ids.leaf.querySelectorAll('.spread-selected').length,2);
ids.leaf.querySelectorAll('.spread-select')[1].click();
assert.equal(selectedL,'2');assert.equal(ids.leaf.querySelectorAll('.spread-selected').length,1);
assert(location.hash.includes('L=2'));
let prevented=0;handlers.keydown({target:{tagName:'DIV'},key:'ArrowRight',preventDefault:()=>prevented++});
assert.equal(spreadCurrent,1);assert(ids.next.disabled);assert(!ids.prev.disabled);assert.equal(prevented,1);
handlers.keydown({target:{tagName:'DIV'},key:'ArrowRight',preventDefault:()=>prevented++});
assert.equal(spreadCurrent,1);assert.equal(prevented,1);
ids['spread-mode'].click();assert.equal(mode,'page');assert.equal(idx,1);
window.COLOC_SPREAD['pwg:1:'+tokens[1]].record_sha256='d'.repeat(64);ids['spread-mode'].click();assert(ids.leaf.textContent.includes('identity mismatch'));assert(ids.prev.disabled&&ids.next.disabled);
window.COLOC_SPREAD['pwg:1:'+tokens[1]].record_sha256=generation;window.COLOC_SPREAD['pwg:1:'+tokens[1]].token='stale';renderCurrent(null,null);assert(ids.leaf.textContent.includes('identity mismatch'));assert(ids.prev.disabled&&ids.next.disabled);
location.hash='#pwg/spread/99';handlers.hashchange();
assert(ids.leaf.textContent.includes('HOLD'));assert(ids.prev.disabled&&ids.next.disabled);
assert.equal(document.head.children.length,0);
console.log('synthetic UI: full bodies, selected L, safe text, spread arrows, boundaries, page fallback; no requests');
"""
        node=shutil.which("node")
        self.assertIsNotNone(node,"Node required")
        p=subprocess.run([node,"-e",harness+"\n"+script+"\n"+verify],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertIn("no requests",p.stdout)


    def test_delayed_spread_callback_fences_live_metadata_generation(self):
        # Reuse the exact existing fake DOM and payload harness; no new UI
        # implementation or real browser, and no actual scan requests.
        tree=ast.parse(Path(__file__).read_text())
        original=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef)
                      and n.name=="test_synthetic_UI_full_text_selection_and_keyboard_boundaries")
        harness=next(ast.literal_eval(n.value) for n in original.body if isinstance(n,ast.Assign)
                     and any(isinstance(k,ast.Name) and k.id=="harness" for k in n.targets))
        html=(ROOT/"colocation"/"index.html").read_text()
        script=extract_inline_script(html)
        verify=r"""
assert.equal(mode,'page');
ids['spread-mode'].click();
assert.equal(spreadCurrent,0);
assert.equal(ids.leaf.querySelectorAll('.spread-article').length,2);
const originalData=window.COLOC_DATA.pwg;
const oldMeta=JSON.parse(JSON.stringify(originalData.spread.meta['0']));
const oldKey='pwg:0:'+tokens[0];
const oldPayload=JSON.parse(JSON.stringify(window.COLOC_SPREAD[oldKey]));
function reset(){
 window.COLOC_DATA.pwg=originalData;
 originalData.spread.status='available';
 originalData.spread.meta['0']=JSON.parse(JSON.stringify(oldMeta));
 window.COLOC_SPREAD[oldKey]=JSON.parse(JSON.stringify(oldPayload));
 spreadCurrent=0;renderCurrent(null,null);
 assert.equal(ids.leaf.querySelectorAll('.spread-article').length,2);
}
function pending(){
 delete window.COLOC_SPREAD[oldKey];
 renderCurrent(null,null);
 assert(ids.leaf.textContent.includes('Loading verified spread'));
 return document.head.children.at(-1);
}
function holds(mutate,payloadOverride){
 reset();const delayed=pending();
 mutate();
 window.COLOC_SPREAD[oldKey]=payloadOverride||JSON.parse(JSON.stringify(oldPayload));
 delayed.onload();
 assert(ids.leaf.textContent.includes('HOLD'));
 assert.equal(ids.leaf.querySelectorAll('.spread-article').length,0);
 assert(ids.prev.disabled&&ids.next.disabled);
}
// Exact former RED: replacement base metadata for same dictionary/spread,
// no navigation/attempt bump, old delayed response matched its own old meta.
holds(()=>{originalData.spread.meta['0']={...oldMeta,token:'e'.repeat(64),record_sha256:'f'.repeat(64)};});
for(const changed of [
 {token:'e'.repeat(64)},{record_sha256:'f'.repeat(64)},{edition:'new edition'},
 {source:'new source'},{pages:['1-p0004','1-p0005']},{pages:null}
]){
 holds(()=>{originalData.spread.meta['0']={...oldMeta,...changed};});
}
// In-place changes cannot mutate the immutable expected request identity.
const changed=JSON.parse(JSON.stringify(oldPayload));changed.pages[1].key='1-p0009';
holds(()=>{originalData.spread.meta['0'].pages[1]='1-p0009';},changed);
holds(()=>{delete originalData.spread.meta['0'].pages[1];});
const sparsePayload=JSON.parse(JSON.stringify(oldPayload));delete sparsePayload.pages[1];
holds(()=>{},sparsePayload);
const changedGeneration=JSON.parse(JSON.stringify(oldPayload));changedGeneration.record_sha256='f'.repeat(64);
holds(()=>{originalData.spread.meta['0'].record_sha256='f'.repeat(64);},changedGeneration);
holds(()=>{delete originalData.spread.meta['0'];});
holds(()=>{originalData.spread.status='HOLD';});
holds(()=>{delete window.COLOC_DATA.pwg;});
// Identical current generation, even with a new metadata object, still renders.
reset();const same=pending();
originalData.spread.meta['0']=JSON.parse(JSON.stringify(oldMeta));
window.COLOC_SPREAD[oldKey]=JSON.parse(JSON.stringify(oldPayload));same.onload();
assert.equal(ids.leaf.querySelectorAll('.spread-article').length,2);
assert(!ids.leaf.textContent.includes('identity mismatch'));
// A fresh generation selected by a new attempt is valid. An earlier delayed
// handler must not overwrite or clear it after the new attempt succeeds.
reset();const stale=pending();
const freshToken='9'.repeat(64),freshDigest='8'.repeat(64);
originalData.spread.meta['0']={...oldMeta,token:freshToken,record_sha256:freshDigest};
const currentPayload=JSON.parse(JSON.stringify(oldPayload));
currentPayload.token=freshToken;currentPayload.record_sha256=freshDigest;
currentPayload.records[0].text='NEW fixture article';
window.COLOC_SPREAD['pwg:0:'+freshToken]=currentPayload;
renderCurrent(null,null);
assert(ids.leaf.textContent.includes('NEW fixture article'));
window.COLOC_SPREAD[oldKey]=JSON.parse(JSON.stringify(oldPayload));stale.onload();
assert(ids.leaf.textContent.includes('NEW fixture article'));
assert.equal(ids.leaf.querySelectorAll('.spread-article').length,2);
console.log('synthetic delayed client generation fence PASS; no requests');
"""
        node=shutil.which("node")
        self.assertIsNotNone(node,"Node required")
        p=subprocess.run([node,"-e",harness+"\n"+script+"\n"+verify],capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertIn("generation fence PASS",p.stdout)


if __name__=="__main__":
    unittest.main(verbosity=2)
