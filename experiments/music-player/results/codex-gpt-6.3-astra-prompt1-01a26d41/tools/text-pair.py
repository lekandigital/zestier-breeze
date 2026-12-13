exec(open('tools/text-diff.py').read().split('if __name__==')[0])
for j,ii in enumerate([[3,8,0,2,10],[16,17,19,21,22],[23,24,25,26,27,28]]):
 a=[]
 for i in ii:
  s,roi=cases[i]
  aa=np.vstack([mask(r,*roi),mask(t,*roi)])
  a.append(np.pad(aa,((0,8),(0,900-aa.shape[1]))))
 z=np.vstack(a); im=Image.fromarray((z*255).astype('uint8'))
 im.resize((im.width*2,im.height*2)).save('tmp/text-pair-%d.png'%j)
