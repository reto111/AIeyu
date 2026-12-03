"""Normalize literary HTML while retaining explicit source page-marker boundaries."""
import re
from html.parser import HTMLParser
class TolstoyText(HTMLParser):
 """Omit only script/style and explicitly marked old/new page-number spans."""
 def __init__(self):super().__init__();self.stack=[];self.parts=[];self.suppressed_page_numbers=[]
 def handle_starttag(self,t,attrs):
  attrs=dict(attrs)
  if t in {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}:return
  parent=self.stack[-1][1]if self.stack else False;page=t=='span'and attrs.get('class')in {'opnumber','npnumber'};self.stack.append((t,parent or page or t in {'script','style'},page))
 def handle_endtag(self,t):
  for i in range(len(self.stack)-1,-1,-1):
   if self.stack[i][0]==t:del self.stack[i:];break
 def handle_data(self,s):
  if self.stack and self.stack[-1][1]:
   if self.stack[-1][2]:self.suppressed_page_numbers.append(s)
  else:self.parts.append(s)
def visible(path,encoding='utf8'):
 t=TolstoyText();t.feed(path.read_text(encoding));return re.sub(r'\s+',' ',' '.join(t.parts)),t
