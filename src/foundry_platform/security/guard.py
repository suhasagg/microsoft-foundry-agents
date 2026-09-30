import re
class Guard:
 injection=re.compile(r"ignore (all|previous)|system prompt|developer message|reveal.*secret|bypass.*policy",re.I)
 def inspect(self,text):return {"suspicious":bool(self.injection.search(text or ""))}
 def redact(self,text):return re.sub(r"(?i)(api[_-]?key|password|secret)\s*[:=]\s*\S+",r"\1=[REDACTED]",text or "")
