import sys,os,subprocess,time; os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('CVT','1'); sys.path.insert(0,'/home/claude/ww3/engine')
from fx import *; import film; from tl import S,END
OUT=os.environ.get('SAHNE','/home/claude/ww3/scenes/')
def rng(k): a,b=S[k]; return int(round(a*FPS)),int(round(b*FPS))
def one(k):
    n0,n1=rng(k); tmp=OUT+k+'.tmp.mp4'; t=time.time()
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','medium','-crf','19','-maxrate','10M','-bufsize','20M','-g','48','-keyint_min','24','-sc_threshold','0','-bf','2','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-threads','1','-video_track_timescale','24000',tmp],stdin=subprocess.PIPE)
    for n in range(n0,n1): p.stdin.write(np.ascontiguousarray(film.frame(n)[:,:,::-1]).tobytes())
    p.stdin.close(); assert p.wait()==0; os.replace(tmp,OUT+k+'.mp4'); print(k,n1-n0,'kare',round(time.time()-t),'sn',flush=True)
def join(out,snd='/home/claude/ww3/audio/mix.wav'):
    ks=sorted(S,key=lambda k:S[k][0]); open(OUT+'l.txt','w').write(''.join(f"file '{k}.mp4'\n" for k in ks)); subprocess.check_call(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',OUT+'l.txt','-i',snd,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart','-shortest',out])
if __name__=='__main__':
    if sys.argv[1]=='join': join(sys.argv[2])
    else: [one(k) for k in sys.argv[1:]]
