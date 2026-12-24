import sys,numpy as np,cv2,onnxruntime as ort
def depth(img,S=518,sess=[None]):
    if sess[0] is None:
        o=ort.SessionOptions(); o.intra_op_num_threads=2
        sess[0]=ort.InferenceSession('/home/claude/ww3/models/dav2l.onnx',o,providers=['CPUExecutionProvider'])
    h,w=img.shape[:2]; r=S/min(h,w); H=int(round(h*r/14))*14; W=int(round(w*r/14))*14
    x=cv2.resize(img,(W,H),interpolation=cv2.INTER_AREA if r<1 else cv2.INTER_CUBIC)[:,:,::-1].astype(np.float32)/255
    x=(x-[0.485,0.456,0.406])/[0.229,0.224,0.225]
    d=sess[0].run(None,{sess[0].get_inputs()[0].name:x.transpose(2,0,1)[None].astype(np.float32)})[0].squeeze()
    d=(d-np.percentile(d,.5))/(np.percentile(d,99.5)-np.percentile(d,.5)); d=np.clip(d,0,1).astype(np.float32)
    return d
if __name__=='__main__':
    import time
    for p in sys.argv[1:]:
        t=time.time(); im=cv2.imread(p); d=depth(im); np.save(p.rsplit('.',1)[0]+'_d.npy',d)
        cv2.imwrite(p.rsplit('.',1)[0]+'_d.jpg',(d*255).astype(np.uint8)); print(p,d.shape,round(time.time()-t,1),'sn')
