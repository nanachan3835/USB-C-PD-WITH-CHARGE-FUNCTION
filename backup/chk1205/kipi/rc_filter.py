import sys, pickle, numpy as np
sys.path.insert(0, r"C:\KiCad\10.0\3rdparty\plugins\com_github_drewsum_kipi")
res = pickle.load(open(sys.argv[1], "rb"))
f = None
for k in ("freqs","f","harmonic_freqs"):
    if hasattr(res,k): f=np.asarray(getattr(res,k)); break
cases = {"/CHG_TEMP":[("RT1 10k (25C)",10e3),("RT1 4.2k (49C)",4.2e3),("RT1 32k (0C)",32e3)], "/BMS_VM":[("R33 220k",220e3)]}
for v in res.victims:
    if v.name not in cases: continue
    c = np.asarray(v.receiver_v["total"].c if isinstance(v.receiver_v,dict) else v.receiver_v.total.c)
    ff = f if f is not None and len(f)==len(c) else None
    if ff is None:
        for k in dir(res):
            a=getattr(res,k,None)
            if isinstance(a,np.ndarray) and a.ndim==1 and len(a)==len(c) and a[0]>1e3: ff=a; break
    fund=ff[0]; t=np.linspace(0,1/fund,40000,endpoint=False)
    def peak(cc): return np.max(np.abs(np.real(cc[None,:]*np.exp(2j*np.pi*ff[None,:]*t[:,None]))).sum(axis=1)) if False else np.max(np.abs((cc[None,:]*np.exp(2j*np.pi*ff[None,:]*t[:,None])).real.sum(axis=1)))
    print(v.name, "f0 %.0f kHz, %d hai" % (fund/1e3,len(ff)), "peak khong tu: %.3f mV" % (peak(c)*1e3))
    for lab,R in cases[v.name]:
        for C,esl,esr in ((1e-9,0.7e-9,0.05),(10e-9,0.7e-9,0.03),(100e-9,0.8e-9,0.02)):
            Zc = esr + 1j*2*np.pi*ff*esl + 1/(1j*2*np.pi*ff*C)
            H = Zc/(Zc+R)
            print("   %-15s C=%-6s tau=%7.3f ms  peak %.4f mV (giam %.0f dB)" % (lab, "%gnF"%(C*1e9), R*C*1e3, peak(c*H)*1e3, 20*np.log10(peak(c)/peak(c*H))))
