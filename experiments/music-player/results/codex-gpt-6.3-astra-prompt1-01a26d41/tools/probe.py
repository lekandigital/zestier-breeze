from check import *
with chrome() as b:
 p=pageFor(b,390,844,2)
 print(p.evaluate("""()=>[play.getBoundingClientRect(),previous.getBoundingClientRect(),...Array.from({length:21},(_,i)=>[144+i/10,document.elementFromPoint(144+i/10,503.35).id])]"""))
 for x in (144.25,145.03,145.8,146.65,147.75):
  p.mouse.move(x,503.35);print(x,p.evaluate('()=>[...document.querySelectorAll("button:hover")].map(e=>e.id)'))
