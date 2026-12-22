import sys,os,time,threading,subprocess,http.server,functools
from playwright.sync_api import sync_playwright
W,H=1080,1920; sink=None
class Hd(http.server.SimpleHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a):pass
    def do_POST(s):
        d=s.rfile.read(int(s.headers['Content-Length'])); sink(d); s.send_response(200); s.send_header('Content-Length','0'); s.end_headers()
def go(mode,args):
    global sink
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Hd); threading.Thread(target=srv.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path='/opt/pw-browsers/chromium' if os.path.isfile('/opt/pw-browsers/chromium') else None,args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=b.new_page(); pg.on('console',lambda m:print('C',m.text[:400]) if m.type in('error','warning') and 'GPU stall' not in m.text else None)
        pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html')
        pg.wait_for_function('window.ready||window.err',timeout=120000)
        e=pg.evaluate('window.err'); 
        if e: print(e); return
        pg.set_default_timeout(0)
        if mode=='still':
            import numpy as np,cv2
            ims=[]
            def s(d): ims.append(cv2.cvtColor(np.frombuffer(d,np.uint8).reshape(H,W,4),cv2.COLOR_RGBA2BGR))
            sink=s
            for t in args: ms=pg.evaluate(f'frame({t})'); print(t,round(ms))
            if len(ims)==1: cv2.imwrite('still.png',ims[0])
            else:
                n=len(ims);c=min(5,n);r=-(-n//c);sh=np.zeros((r*1440,c*810,3),np.uint8)
                for i,m in enumerate(ims): sh[i//c*1440:i//c*1440+1440,i%c*810:i%c*810+810]=cv2.resize(m,(810,1440),interpolation=cv2.INTER_AREA)
                cv2.imwrite('sheet.png',sh)
        else:
            a,z,o=int(args[0]),int(args[1]),args[2]; tmp=o.replace('.mp4','.tmp.mp4')
            ff=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',tmp],stdin=subprocess.PIPE)
            sink=ff.stdin.write
            for i in range(a,z):
                pg.evaluate(f'frame({i}/30)')
                if i%30==0: print(i,time.strftime('%X'),flush=True)
            ff.stdin.close()
            if ff.wait()==0: os.rename(tmp,o)
        b.close()
if __name__=='__main__': go(sys.argv[1],sys.argv[2:])
