import os,sys,subprocess,time; os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('CVT','1'); sys.path[:0]=['/home/claude/ww3/engine','/home/claude/ww3/kisa']
from film_kisa import *
O='/home/claude/ww3/kisa/sahne/'
def one(k):
    n0,n1=round(T0[k]*FPS),round(NXT[k]*FPS); tmp=O+k+'.tmp.mp4'; t=time.time()
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','15','-maxrate','26M','-bufsize','52M','-g','48','-keyint_min','24','-sc_threshold','0','-bf','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-threads','1','-video_track_timescale','24000',tmp],stdin=subprocess.PIPE)
    for n in range(n0,n1): p.stdin.write(np.ascontiguousarray(frame(n)[:,:,::-1]).tobytes())
    p.stdin.close(); assert p.wait()==0; os.replace(tmp,O+k+'.mp4'); print(k,n1-n0,'kare',round(time.time()-t),'sn',flush=True)
def join(out):
    open(O+'l.txt','w').write(''.join(f"file '{k}.mp4'\n" for k in ORD)); subprocess.check_call(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',O+'l.txt','-i','/home/claude/ww3/kisa/ses.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',out])
if __name__=='__main__':
    if sys.argv[1]=='join': join(sys.argv[2])
    else: [one(k) for k in sys.argv[1:]]
