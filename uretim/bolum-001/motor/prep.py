# Kare hazirlama: buyutme (Real-ESRGAN genel, gurultulu/temiz karisim), derinlik, arka katman (LaMa)
import sys,os,cv2,numpy as np,torch,torch.nn as nn,time
sys.path.insert(0,'/home/claude/ww3/engine'); from depth import depth
torch.set_num_threads(2); M='/home/claude/ww3/models/'
class SR(nn.Module):
    def __init__(s,nf=64,nc=32,up=4):
        super().__init__(); b=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): b+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        b+=[nn.Conv2d(nf,3*up*up,3,1,1)]; s.body=nn.ModuleList(b); s.up=nn.PixelShuffle(up)
    def forward(s,x):
        o=x
        for l in s.body: o=l(o)
        return s.up(o)+nn.functional.interpolate(x,scale_factor=4,mode='nearest')
_n=None
def upscale(im,W=1620,mix=.62):
    global _n
    if _n is None:
        a=torch.load(M+'esr.pth',map_location='cpu')['params']; b=torch.load(M+'esr_dn.pth',map_location='cpu')['params']
        _n=SR().eval(); _n.load_state_dict({k:a[k]*.5+b[k]*.5 for k in a})
    x=torch.from_numpy(im[:,:,::-1].copy()).permute(2,0,1)[None].float()/255
    with torch.no_grad(),torch.autocast('cpu',dtype=torch.bfloat16): y=_n(x)
    y=(y.float().clamp(0,1)[0].permute(1,2,0).numpy()[:,:,::-1]*255).round().astype(np.uint8)
    H=int(round(im.shape[0]*W/im.shape[1])); a=cv2.resize(y,(W,H),interpolation=cv2.INTER_AREA); b=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)
    return cv2.addWeighted(a,mix,b,1-mix,0)
_l=None
def lama(im,mask):
    global _l
    if _l is None: _l=torch.jit.load(M+'big-lama.pt',map_location='cpu').eval()
    h,w=im.shape[:2]; S=8; H,Wd=(h+S-1)//S*S,(w+S-1)//S*S
    a=cv2.copyMakeBorder(im,0,H-h,0,Wd-w,cv2.BORDER_REFLECT); m=cv2.copyMakeBorder(mask,0,H-h,0,Wd-w,cv2.BORDER_REFLECT)
    x=torch.from_numpy(a[:,:,::-1].copy()).permute(2,0,1)[None].float()/255; k=torch.from_numpy((m>0).astype(np.float32))[None,None]
    with torch.no_grad(): y=_l(x,k)[0].permute(1,2,0).numpy()[:,:,::-1]
    return (np.clip(y,0,1)*255).astype(np.uint8)[:h,:w]
def prep(name,W=1620,R=46,thr=.055,mix=.62):
    t=time.time(); im=cv2.imread(f'assets/{name}.jpg'); up=im.copy() if im.shape[1]==W else upscale(im,W,mix); d=depth(im); H=up.shape[0]
    # derinligi kenara yasla: rehberli filtre
    D=cv2.resize(d,(W,H),interpolation=cv2.INTER_CUBIC); g=cv2.cvtColor(up,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
    D=cv2.ximgproc.guidedFilter(g,D.astype(np.float32),9,1e-4); D=np.clip(D,0,1).astype(np.float32)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*R+1,2*R+1)); s=4 # on plan kenar bandi (1/4 cozunurlukte)
    ds=cv2.resize(D,(W//s,H//s),interpolation=cv2.INTER_AREA); ks=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*R//s+1,2*R//s+1))
    mn=cv2.erode(ds,ks); m=((ds-mn)>thr).astype(np.uint8)*255; m=cv2.dilate(m,np.ones((3,3),np.uint8)); m=cv2.resize(m,(W,H),interpolation=cv2.INTER_NEAREST)
    q=2; torch.set_grad_enabled(False); bg=lama(cv2.resize(up,(W//q,H//q),interpolation=cv2.INTER_AREA),cv2.resize(m,(W//q,H//q),interpolation=cv2.INTER_NEAREST)); bg=cv2.resize(bg,(W,H),interpolation=cv2.INTER_CUBIC)
    ms=cv2.GaussianBlur(m,(0,0),4).astype(np.float32)[:,:,None]/255; B=(up*(1-ms)+bg*ms).astype(np.uint8)
    Bd=np.where(m>0,cv2.resize(cv2.GaussianBlur(mn,(0,0),3),(W,H)),D).astype(np.float32); Bd=cv2.GaussianBlur(Bd,(0,0),2)
    cv2.imwrite(f'assets/{name}_u.png',up); cv2.imwrite(f'assets/{name}_b.png',B); np.savez(f'assets/{name}_d.npz',d=D,b=Bd)
    cv2.imwrite(f'test/{name}_prep.jpg',np.hstack([cv2.resize(z,(400,int(400*H/W))) for z in (up,cv2.cvtColor((D*255).astype(np.uint8),cv2.COLOR_GRAY2BGR),B)])); print(name,up.shape,round(time.time()-t,1),'sn',flush=True)
if __name__=='__main__':
    for n in sys.argv[1:]: prep(n)
