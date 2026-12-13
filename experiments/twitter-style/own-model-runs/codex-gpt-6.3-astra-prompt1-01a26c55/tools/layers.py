from capture import *
with session() as sess:
 for k in (sys.argv[2:] or ['wall','frame','panels','controls','search']):
  snap(sess,root/'artifacts'/sys.argv[1]/k,query='?pass='+k)
